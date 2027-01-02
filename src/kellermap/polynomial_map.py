"""Polynomial maps, and the arithmetic every other module in this package uses.

``PolynomialMap`` is a tuple of components over a ``sympy`` ``PolyRing``, with
value semantics: two maps are equal when their rings and their components are,
and nothing mutates. Everything else here -- automorphisms, steps, chains,
searches -- is built on it and adds no arithmetic of its own.

Three decisions in this file are the ones the rest of the package depends on,
and ``docs/architecture.md`` gives the reasons at length.

The ring is the map's, not the caller's. Construction clones it, recursively
through a composite coefficient domain, so a map cannot be changed by changing
the ring it was built from.

``PolyElement`` is the internal representation and ``sp.Expr`` the boundary.
Callers pass and receive expressions; the arithmetic happens in the ring, where
zero has one answer and a degree is not a guess about cancellation.

The Jacobian determinant is computed and not asserted, by strategies that pick
themselves from the shape of the matrix. Which one ran is not part of the
answer.

This module is the substrate the obligations are stated over rather than a
verification surface. MAP-1 to MAP-4 are promises about its arithmetic, and
DOM-1 to DOM-4 are about what a caller may say about the coefficient ring. One
obligation can fail on supplied data: MAP-5, on which rings a map may have.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from functools import cached_property, lru_cache, partial
from graphlib import CycleError, TopologicalSorter
from typing import Any, cast, overload

import sympy as sp
from sympy.polys.fields import FracElement
from sympy.polys.polyerrors import CoercionFailed, PolynomialError, UnificationFailed
from sympy.polys.rings import PolyElement, PolyRing, sring

from .canonical import written_out
from .errors import InvariantError, shown
from .variables import (
    DEFAULT_VARIABLE_FACTORY,
    VariableFactory,
    domain_symbol_names,
    expression_names,
    reserved_names,
)

# A matrix of sparse polynomials, row by row.
Block = tuple[tuple["PolyElement", ...], ...]


def copy_polynomial(
    polynomial: PolyElement, ring: PolyRing | None = None
) -> PolyElement:
    """Recursively copy a polynomial and its coefficients.

    ``PolyElement`` inherits from ``dict`` and is mutable, and so are the
    coefficients over the domains this project uses: over ``k[T]`` a
    coefficient is another ``PolyElement``, over ``k(T)`` a ``FracElement``
    whose numerator and denominator are again mutable. A copy stopping at the
    top level would still share those inner objects -- and a domain's ``one``
    is a single shared instance, so one mutation there reaches every term with
    coefficient one, in every map over that domain.

    ``ring`` rebinds the copy to a value-equal ring. Rebinding cannot go
    through ``PolyElement.set_ring``, which short-circuits on value-equal
    rings and hands back the original, still bound to the original object --
    a defensive clone built on it would look effective without being so.
    """
    target = polynomial.ring if ring is None else ring

    return target.from_terms(
        [
            (monomial, _copy_coefficient(coefficient, target.domain))
            for monomial, coefficient in polynomial.iterterms()
        ]
    )


def _copy_coefficient(coefficient: Any, domain: Any) -> Any:
    """Copy a coefficient, rebinding it to ``domain``.

    Rebinding matters once the domain itself is cloned: a coefficient carries
    a reference to the ring or field it lives in, so copies left on the
    original would hand that object back out through ``to_polynomials()``.
    """
    if isinstance(coefficient, PolyElement):
        return copy_polynomial(coefficient, getattr(domain, "ring", None))

    if isinstance(coefficient, FracElement):
        field = getattr(domain, "field", coefficient.field)
        return field.raw_new(
            copy_polynomial(coefficient.numer, field.ring),
            copy_polynomial(coefficient.denom, field.ring),
        )

    return coefficient


def _evaluate_at(polynomial: PolyElement, point: list[Any], domain: Any) -> Any:
    """Return the value of a polynomial at a point of the coefficient domain.

    Term by term, and by exponentiation rather than by repeated
    multiplication, which is what ``0.7.0rc7`` did: an audit of it observed
    that a sparse ``x**N`` cost ``N`` multiplications where the public API sets
    no bound on the degree.

    A zero exponent is skipped rather than raised to. That is the same saving
    read the other way -- a variable absent from a monomial contributes
    nothing -- and it is also what keeps this correct: over every polynomial
    and fraction domain here, ``domain.zero ** 0`` raises ``ValueError``
    instead of returning one, which is why ``PolyElement.evaluate`` could not
    be used for this in the first place.
    """
    total = domain.zero
    for monomial, coefficient in polynomial.iterterms():
        term = coefficient
        for value, exponent in zip(point, monomial, strict=True):
            if exponent:
                term = term * value**exponent
        total = total + term

    return total


def reindex(
    polynomial: PolyElement,
    ring: PolyRing,
    positions: tuple[int, ...],
) -> PolyElement:
    """Rewrite a polynomial for a ring whose generators are read by position.

    ``positions[j]`` is the position the ``j``-th generator of ``ring`` held
    before. An exponent vector is indexed by position, so carrying a term over
    means reading the exponents in that order; the coefficients are untouched
    apart from being rebound to the new domain.

    ``positions`` need not be a permutation. It may be shorter than the source
    ring, in which case the generators it leaves out are dropped, and that is
    what ``peeling.undo`` uses to remove a coordinate. Dropping is sound only
    where the omitted exponents are all zero, which the caller establishes;
    here an omitted exponent would be discarded without a word.

    The polynomial is the same polynomial as long as that holds. Only the
    encoding of its monomials follows the new generator order.
    """
    return ring.from_terms(
        [
            (
                tuple(monomial[position] for position in positions),
                _copy_coefficient(coefficient, ring.domain),
            )
            for monomial, coefficient in polynomial.iterterms()
        ]
    )


# SymPy's older ``old_poly_ring`` domains carry their coefficients as ``DMP``
# objects rather than as ``PolyElement``. They could be neither cloned nor
# computed with reliably here: ``from_ring`` failed with a ``CoercionFailed``
# deep inside SymPy. Better to refuse early and readably.
_UNSUPPORTED_DOMAIN = (
    "Coefficient domain {domain} is not supported: it is one of SymPy's "
    "older dense domains. Use QQ[T] or QQ.frac_field(T) instead of "
    "QQ.old_poly_ring(T)."
)


class CopiedDomain:
    """A dataclass field that copies the coefficient ring in both directions.

    Under the name ``domain`` it is a real field: the generated ``__init__``
    writes it, ``dataclasses.fields`` reports it, ``dataclasses.replace`` can
    pass it, and the generated equality, hash, ``repr`` and ``__match_args__``
    all include it. The copy lives in ``_domain``, which is not a field.

    Why a descriptor and not a property. A SymPy domain is not a value object:
    its generators are ``PolyElement``, so mutable dicts, and ``gens`` is
    public. A caller who reads ``outcome.domain`` and clears a generator would
    change what a frozen result reports. Copying on read prevents that, and a
    plain property cannot be named ``domain`` while a field is.

    That name clash cost four release candidates. The copy was first made at
    construction, which left the read sharing; then stored in a field called
    ``_domain``, which put the underscore into the public signature; then
    reached through an ``InitVar`` beside a property of the same name, which
    made the property object the parameter's default; then through a
    hand-written constructor, which broke ``dataclasses.replace`` because the
    field name and the parameter name disagreed. An external audit of
    0.5.0rc4 pointed out that a descriptor is a field and can carry the name,
    which is what dataclasses call a descriptor-typed field and what Python
    3.10 already supports.

    Raising ``AttributeError`` on class access is how a descriptor says it has
    no default, so ``domain`` stays a required argument.
    """

    @overload
    def __get__(
        self, instance: None, owner: type[Any] | None = None
    ) -> CopiedDomain: ...

    @overload
    def __get__(self, instance: object, owner: type[Any] | None = None) -> Any: ...

    def __get__(
        self, instance: object | None, owner: type[Any] | None = None
    ) -> CopiedDomain | Any:
        """Return a copy, or say there is no default."""
        if instance is None:
            raise AttributeError("domain has no default")

        return clone_domain(object.__getattribute__(instance, "_domain"))

    def __set__(self, instance: object, domain: Any) -> None:
        """Store a copy, so the store does not alias the argument.

        Not observable, and that is said rather than left to be discovered. A
        read clones again, and ``clone_domain`` rebuilds a composite domain
        from its symbols, so a mutation of the argument does not survive into
        what a reader sees: dropping this line passes the whole suite, measured.

        It stays because the reading is what makes it unobservable, not the
        writing. A ``clone_domain`` that copied instead of rebuilding would
        leave the store aliased and this is the line that would still hold.
        """
        object.__setattr__(instance, "_domain", clone_domain(domain))


def clone_domain(domain: Any) -> Any:
    """Return a fresh, value-equal coefficient domain.

    Composite domains own generators as mutable ``PolyElement`` instances,
    exactly like a ring does, and they nest: ``QQ[X3][S]`` carries mutable
    state at two levels. Ground domains such as ``ZZ`` and ``QQ`` are
    stateless singletons and are returned unchanged.

    The monomial order is carried over at every level. Dropping it does not
    merely lose a preference: a domain built with ``grlex`` came back as
    ``lex``, so the clone did not compare equal to its original, and two maps
    over genuinely different domains compared equal to each other.
    """
    if domain.is_AlgebraicField:
        return _written_by_roots(domain)
    if not domain.is_Composite:
        return domain

    if domain.is_FractionField:
        field = getattr(domain, "field", None)
        if field is None:
            raise ValueError(_UNSUPPORTED_DOMAIN.format(domain=shown(domain)))
        return clone_domain(domain.dom).frac_field(*domain.symbols, order=field.order)

    sparse_ring = getattr(domain, "ring", None)
    if sparse_ring is None:
        raise ValueError(_UNSUPPORTED_DOMAIN.format(domain=shown(domain)))

    return clone_domain(domain.dom).poly_ring(*domain.symbols, order=sparse_ring.order)


def _written_by_roots(field: Any) -> Any:
    """Return a copy of ``field`` that writes and reads no ``AlgebraicNumber``.

    SymPy writes an element with the generator of its field, and the generator can
    hold such a number. The cache of SymPy can then put a number with the same
    root and another polynomial into every later expression. An audit of
    ``0.10.0rc14`` found steps with a wrong target that verified in this way.

    The copy equals ``field`` and has the same elements. Only its two conversions
    differ. They are those of the same field with the root as the generator.
    """
    copied = copy.copy(field)
    plain = _plain_field(written_out(field.ext.as_expr()), tuple(field.mod.to_list()))
    copied.to_sympy = plain.to_sympy
    copied.from_sympy = partial(_from_written, plain)

    return copied


@lru_cache
def _plain_field(generator: sp.Expr, modulus: tuple[Any, ...]) -> Any:
    """Return the field of the polynomial ``modulus`` with this generator."""
    polynomial = sp.Poly.from_list(list(modulus), sp.Dummy(), domain=sp.QQ)

    return sp.QQ.algebraic_field((polynomial, generator))


def _from_written(field: Any, value: Any) -> Any:
    """Return the element of ``field`` with this value, read by its roots."""
    return field.from_sympy(written_out(sp.sympify(value)))


def determinant_without_division(
    block: Sequence[Sequence[Any]], zero: Any, one: Any
) -> Any:
    """Return the determinant of a square block using only ring arithmetic.

    MAP-4. Bird's algorithm: ``mu(X)`` keeps the strict upper triangle of
    ``X`` and carries minus the trailing diagonal sum on its diagonal, and
    ``size - 1`` rounds of ``X -> mu(X) block`` leave the determinant in the
    corner, up to the sign of the size. Addition, subtraction and
    multiplication and nothing else, so a domain with zero divisors is not a
    case here and is neither detected nor refused. The empty block has
    determinant ``one``.

    One function for two callers, because it answers one question: the
    determinant of the Jacobian in the polynomial ring, and the determinant
    of the linear part at the origin in the coefficient domain, which LIN-6
    needs. The elements differ and the arithmetic does not.

    ``DomainMatrix.det()`` stood in both places until ``0.7.0rc12``. Its
    fraction-free elimination divides exactly, and over ``Z/nZ`` with
    composite ``n`` that division meets a zero divisor: sometimes SymPy
    raises, and sometimes the elimination finishes and the answer is wrong.
    ``[[0, 0, 1], [0, 1, 0], [2, 0, 0]]`` over ``Z/4Z`` has determinant ``2``
    and was answered with ``0``. An audit of ``0.7.0rc11`` found the
    exception; the wrong answers were found while checking whether it could
    be caught and the old route kept for the rest, which is what rules that
    out.

    The determinant alone, and not a characteristic polynomial it is one
    coefficient of. Both are division-free and what differs is what they
    hold. The determinant of a map this library reduces is a unit, so it is
    the coefficient that cancels to almost nothing while the ones in the
    middle do not: on the six-by-six complement of the ``spacerat11`` chain
    the determinant has one term and the largest middle coefficient has 147.
    ``docs/milestones.md`` records what the difference costs on the lift.
    """
    size = len(block)
    if not size:
        return one

    current = [list(row) for row in block]

    for _ in range(size - 1):
        shaped = [[zero] * size for _ in range(size)]
        for row in range(size):
            trailing = zero
            for index in range(row + 1, size):
                trailing = trailing - current[index][index]
            shaped[row][row] = trailing
            for column in range(row + 1, size):
                shaped[row][column] = current[row][column]
        current = [
            [
                sum(
                    (
                        shaped[row][index] * block[index][column]
                        for index in range(size)
                    ),
                    zero,
                )
                for column in range(size)
            ]
            for row in range(size)
        ]

    corner = current[0][0]

    return corner if size % 2 else -corner


def ground_domain(domain: Any) -> Any:
    """Return the domain at the bottom of a tower of domains.

    A polynomial or fraction domain carries the one it was built over, and
    that one may carry another. This walks down until a domain carries
    nothing, which is where a claim about zero divisors has to be made.

    Measured over ``ZZ``, ``QQ``, ``RR``, ``EX``, ``GF(4)``, ``GF(5)``,
    ``GF(4)[T]``, ``GF(4)(T)``, ``ZZ[T]``, ``QQ[T]``, ``ZZ(T)``, ``ZZ[i]``,
    ``QQ(sqrt(2))`` and the sparse polynomial domains this library builds: the
    deepest of them is two levels down and every one of them terminates.
    """
    current = domain

    while True:
        below = getattr(current, "domain", None)
        if below is None or below == current:
            return current
        current = below


def has_zero_divisors(domain: Any) -> bool:
    """Return whether the domain is known to have zero divisors.

    One case, and it is the one that matters: SymPy calls ``Z/nZ`` a finite
    field for every ``n`` and sets ``is_Field`` only when ``n`` is prime, so a
    finite-field domain that is not a field is a residue ring with a composite
    modulus.

    Asked of the ground domain, since ``0.7.0rc12``. A polynomial or fraction
    domain reports neither predicate for itself and says nothing about the
    ring underneath it, so a question asked at the outermost level answers
    ``False`` for ``(Z/4Z)[T]``, where ``2 * 2`` is zero. An audit of
    ``0.7.0rc11`` found the widening accepting that domain. The fold in
    ``linear.py`` asked the same question the same way and does not run there
    only because ``is_PID`` is ``False`` for it, which is the other half of a
    conjunction and not an argument.

    This exists because ``0.7.0rc9`` gated the Euclidean fold on
    ``domain.is_PID``, and SymPy reports ``is_PID`` for ``Z/6Z``, which is not
    even an integral domain. The fold then divided by a zero divisor and
    SymPy's ``NotInvertible`` escaped: an audit of ``0.7.0rc9`` counted 48
    invertible matrices over ``Z/6Z`` refused that way, 320 over ``Z/10Z`` and
    768 over ``Z/12Z``. The lesson is wider than the fix: a domain predicate is
    a claim like any other, and is checked against the domain rather than
    trusted.

    One function for both callers. FAC-1 and WID-1 ask one question, and two
    predicates that disagree about the same ring are how the audits of
    ``0.7.0rc9`` and ``0.7.0rc11`` both began.
    """
    ground = ground_domain(domain)

    return bool(ground.is_FiniteField) and not bool(ground.is_Field)


def field_of_fractions(domain: Any) -> Any | None:
    """Return the field of fractions of ``domain``, or ``None`` where it has none.

    ``get_field`` is asked and its answer is checked. SymPy answers for
    ``Z/nZ`` with composite ``n`` by handing that ring back, which has zero
    divisors and is no field, and ``0.7.0rc10`` passed that on as a widening:
    ``field_ring`` over ``Z/4Z`` returned a ring with zero divisors under a
    name and a docstring that promise a field. An audit found it. WID-1 makes
    the answer something to check, which is the rule FAC-1 states for
    ``is_PID``: a domain predicate is a claim like any other.

    Measured over ``ZZ``, ``QQ``, ``RR``, ``EX``, ``GF(4)``, ``GF(5)``,
    ``GF(6)``, ``GF(9)``, ``ZZ[T]``, ``QQ[T]``, ``ZZ[i]`` and ``ZZ(T)``:
    ``get_field`` answers all twelve and raises for none of them, so nothing
    here catches an exception it has never seen.
    """
    widened = clone_domain(domain).get_field()

    if not widened.is_Field:
        return None
    if has_zero_divisors(widened):
        return None

    return widened


def widening_advice(domain: Any) -> str:
    """Return the sentence naming ``over_field()``, or the empty string.

    WID-2. A message tells a caller to widen only where the widening exists
    and changes the domain. Over ``GF(5)`` the domain already is a field and
    the advice moves nothing; over ``Z/4Z`` there is no field of fractions and
    the advice cannot be followed at all. Both have been given: an audit of
    ``0.7.0rc6`` enumerated 392 matrices over ``GF(5)`` refused with it, and an
    audit of ``0.7.0rc9`` found a shear over ``Z/4Z`` refused with it.

    The sentence begins with a space, so that a caller appends it to a message
    that is complete without it. Where no widening exists the message ends at
    the fact it reports, and nothing is said about a remedy that is none.
    """
    widened = field_of_fractions(domain)

    if widened is None or widened == domain:
        return ""

    return f" over_field() moves a map to {shown(widened)}."


def _normalized(element: PolyElement) -> PolyElement:
    """Return ``element`` with any zero-coefficient term dropped.

    ``PolyElement.diff`` leaves them behind in positive characteristic, and a
    sparse polynomial carrying one compares unequal to the same polynomial
    without it. ``strip_zero`` mutates in place, so this copies first: the
    argument may be a component of a map and those are not the caller's to
    change.
    """
    stripped = element.copy()
    stripped.strip_zero()

    return stripped


def clone_ring(
    polynomial_ring: PolyRing, symbols: tuple[sp.Symbol, ...] | None = None
) -> PolyRing:
    """Return a fresh, value-equal ring with its own generators and domain.

    Deliberately not ``PolyRing.clone``: that goes through SymPy's ``cacheit``,
    and cloning a ring that is itself a clone hands the same object straight
    back. Defensive isolation built on it would do nothing at all for every
    map produced by ``from_ring`` -- which is every result of ``compose`` and
    ``extend``.

    The domain is cloned too. Sharing it would leave the ring able to consult
    a caller's mutable object: after ``caller_domain.gens[0].clear()`` the
    supposedly isolated ring converted ``T*u`` to ``0``.
    """
    return PolyRing(
        polynomial_ring.symbols if symbols is None else symbols,
        clone_domain(polynomial_ring.domain),
        polynomial_ring.order,
    )


def validate_ring(polynomial_ring: PolyRing) -> None:
    """Reject a ring that cannot serve as the context of a polynomial map.

    ``PolyRing`` accepts more than this project can work with: a composite
    expression as a generator, or two generators printing identically. Both
    surface far from their cause -- a composite generator only fails once
    something converts back to expressions -- so every entry point checks the
    ring here rather than each on its own.

    The coefficient domain is checked under MAP-5. ``PolyRing`` treats the
    parameters of a domain as independent, whatever they are. Over
    ``QQ(t, t**2)`` the coefficient ``V - U**2`` is not zero, and its
    expression is. The map ``(V - U**2) x`` was invertible in the ring, and
    ``Collision`` accepted ``0`` and ``1`` as two points with one image. An
    audit of ``0.10.0rc10`` found it.

    The base of the domain is compared with a list. ``FiniteExtension`` writes
    the class of ``x`` modulo ``x**2 - 2`` as the symbol ``x``, and the relation
    is lost. An audit of ``0.10.0rc11`` found it.

    The generator of an algebraic field is compared with its polynomial, since
    SymPy takes both from a caller and does not compare them.
    """
    if not polynomial_ring.ngens:
        raise ValueError("A polynomial map needs at least one variable.")

    if not all(isinstance(symbol, sp.Symbol) for symbol in polynomial_ring.symbols):
        raise TypeError("Ring generators must be SymPy symbols.")

    if not _names_are_distinct(polynomial_ring.symbols):
        raise ValueError("Ring generators must be pairwise distinct.")

    parameters, base = _parameters(polynomial_ring.domain)

    if not _is_admitted(base):
        raise InvariantError(
            "MAP-5",
            "A coefficient domain must be built over the integers, the rationals, "
            "the Gaussian integers or rationals, a domain GF(n), an algebraic "
            f"field, RR, CC or EX, and not over {shown(base)}.",
        )

    if base.is_AlgebraicField and not _fits_its_generator(base):
        raise InvariantError(
            "MAP-5",
            f"The polynomial of the algebraic field {shown(base)} is not shown to be "
            "the minimal polynomial of its generator.",
        )

    if not all(isinstance(parameter, sp.Symbol) for parameter in parameters):
        raise InvariantError(
            "MAP-5",
            "Every parameter of the coefficient domain must be a SymPy symbol. "
            "The domain EX holds coefficients such as pi or sin(t).",
        )

    names = {parameter.name for parameter in parameters}
    if len(names) < len(parameters) or names & domain_symbol_names(base):
        raise InvariantError(
            "MAP-5",
            "The parameters of the coefficient domain must have distinct names, "
            "also at different levels of the domain.",
        )

    if parameters and holds_expressions(base):
        raise InvariantError(
            "MAP-5",
            "A coefficient domain with parameters must not be built over EX, "
            "whose elements can hold the same symbols.",
        )

    # SymPy rejects a collision with the top level of a composite domain, but
    # not with a nested one: over QQ[X3][S] a generator named X3 is accepted.
    clashes = {
        symbol.name
        for symbol in polynomial_ring.symbols
        if isinstance(symbol, sp.Symbol)
    } & domain_symbol_names(polynomial_ring.domain)
    if clashes:
        raise InvariantError(
            "MAP-5",
            "Ring generators must not share a name with a coefficient "
            f"indeterminate: {sorted(clashes)}.",
        )


def _parameters(domain: Any) -> tuple[tuple[Any, ...], Any]:
    """Return the parameters of every level of ``domain``, and its base."""
    found: list[Any] = []
    while domain.is_Composite:
        found.extend(domain.symbols)
        domain = domain.dom

    return tuple(found), domain


def _is_admitted(base: Any) -> bool:
    """Return whether an element of ``base`` and its expression are the same.

    A list of what is admitted. A list of what is not would miss the next type.
    """
    return bool(
        base.is_ZZ
        or base.is_QQ
        or base.is_ZZ_I
        or base.is_QQ_I
        or base.is_FiniteField
        or base.is_AlgebraicField
        or base.is_RR
        or base.is_CC
        or holds_expressions(base)
    )


def _fits_its_generator(field: Any) -> bool:
    """Return whether ``field`` has the minimal polynomial of its generator.

    The generator can be written with an ``AlgebraicNumber``, which holds a
    polynomial of its own. ``minimal_polynomial`` returns that one, and SymPy reads
    it when it writes an element of the field as an expression. So each of them is
    compared with its root first. An audit of ``0.10.0rc13`` found one that was
    compared with itself.
    """
    generator = field.ext.as_expr()

    return all(
        _is_minimal(number.root, tuple(number.minpoly.rep.to_list()))
        for number in generator.atoms(sp.AlgebraicNumber)
    ) and _is_minimal(generator, tuple(field.mod.to_list()))


@lru_cache
def _is_minimal(generator: sp.Expr, modulus: tuple[Any, ...]) -> bool:
    """Return whether ``modulus`` is the minimal polynomial of ``generator``.

    Up to a constant factor: the modulus of the field of ``3/2`` is ``2*T - 3``.
    The coefficients are a part of the arguments, since SymPy compares two
    fields by their generators only.
    """
    unknown = sp.Dummy()
    try:
        found = sp.minimal_polynomial(generator, unknown, polys=True)
        given = sp.Poly.from_list(list(modulus), unknown, domain=sp.QQ)
        return bool(found.monic() == given.monic())
    except Exception:  # noqa: BLE001 - a failed comparison shows nothing
        return False


def _common_domain(left: Any, right: Any) -> Any:
    """Return a domain for the coefficients of two maps, MAP-6.

    It is found from the two domains, and not from the coefficients. An
    expression does not show where it comes from: ``1`` is written over ``GF(5)``
    as it is over ``ZZ``. An audit of ``0.10.0rc13`` found maps over ``GF(5)``
    whose composition was a map over ``ZZ``.
    """
    if left == right:
        return left

    (ours, first), (theirs, second) = _parameters(left), _parameters(right)
    if first.is_ZZ and not _denominators(left):
        base = second
    elif second.is_ZZ and not _denominators(right):
        base = first
    else:
        base = first.unify(second)

    parameters = tuple(dict.fromkeys((*ours, *theirs)))
    inverted = {*_denominators(left), *_denominators(right)}
    for domain, own, held in ((left, first, ours), (right, second, theirs)):
        if (
            own == base
            and len(held) == len(parameters)
            and len(_denominators(domain)) == len(inverted)
        ):
            return domain
    if not parameters or holds_expressions(base):
        return base

    units = [parameter for parameter in parameters if parameter in inverted]
    others = [parameter for parameter in parameters if parameter not in inverted]
    if units:
        base = base.frac_field(*units)

    return base.poly_ring(*others) if others else base


def _denominators(domain: Any) -> tuple[Any, ...]:
    """Return the parameters that an element of ``domain`` can have in a denominator.

    They are those of the outermost field of fractions and of every level below
    it. A polynomial ring over that field has no further units.
    """
    while domain.is_PolynomialRing:
        domain = domain.dom

    return _parameters(domain)[0]


def _moved(polynomial: PolyElement, ring: PolyRing) -> PolyElement:
    """Return the polynomial in ``ring``, which has the same generators."""
    source, target = polynomial.ring.domain, ring.domain
    if source == target:
        return cast(PolyElement, ring.from_dict(dict(polynomial)))

    return cast(
        PolyElement,
        ring.from_dict(
            {
                monomial: _image(coefficient, source, target)
                for monomial, coefficient in polynomial.items()
            }
        ),
    )


def _image(element: Any, source: Any, target: Any) -> Any:
    """Return the image of ``element`` in ``target``, a domain of MAP-6.

    Each parameter goes to itself, and an element of the base by its expression.
    So this is a homomorphism by its construction. SymPy does not read every
    element of a domain with several levels from an expression. Over
    ``GF(5)[q](s)`` it does not read ``q``.
    """
    if not source.is_Composite:
        return _atom(source.to_sympy(element), target)
    if source.is_FractionField:
        ring = source.field.ring
        numerator, denominator = (
            _image(part, ring.to_domain(), target)
            for part in (element.numer, element.denom)
        )
        return target.exquo(numerator, denominator)

    total = target.zero
    images = [_atom(symbol, target) for symbol in source.symbols]
    for monomial, coefficient in element.iterterms():
        term = _image(coefficient, source.dom, target)
        for image, exponent in zip(images, monomial, strict=True):
            if exponent:
                term = term * image**exponent
        total = total + term

    return total


def _atom(value: sp.Expr, target: Any) -> Any:
    """Return a parameter or an element of the base in ``target``, level by level."""
    if not target.is_Composite:
        return target.from_sympy(value)
    if value in target.symbols:
        return target.gens[target.symbols.index(value)]

    inner = _atom(value, target.dom)
    if target.is_FractionField:
        return target.field.raw_new(target.field.ring.ground_new(inner))

    return target.ring.ground_new(inner)


def holds_expressions(domain: Any) -> bool:
    """Return whether the elements of ``domain`` are arbitrary expressions."""
    return bool(domain.is_EX or domain.is_EXRAW)


def held_names(domain: Any, coefficients: Iterable[Any]) -> set[str]:
    """Return the names in ``coefficients`` that ``domain`` does not show.

    Only ``EX`` has them. In any other domain the parameters are symbols, and
    ``domain_symbol_names`` returns their names.
    """
    if not holds_expressions(domain):
        return set()

    return {
        name
        for coefficient in coefficients
        for name in expression_names(domain.to_sympy(coefficient))
    }


def held_generators(ring: PolyRing, coefficients: Iterable[Any]) -> list[str]:
    """Return the generators of ``ring`` whose names occur in ``coefficients``.

    ``validate_ring`` compares the names that the domain shows.
    """
    return sorted(
        held_names(ring.domain, coefficients) & {symbol.name for symbol in ring.symbols}
    )


def held_expressions(domain: Any, coefficients: Iterable[Any]) -> list[sp.Expr]:
    """Return the ``coefficients`` as expressions over ``EX``, else nothing.

    These are the elements that need not have a value. See STEP-6.
    """
    if not holds_expressions(domain):
        return []

    return [domain.to_sympy(coefficient) for coefficient in coefficients]


def coefficients_of(source: PolynomialMap) -> Iterator[Any]:
    """Yield the coefficients of all components, as elements of the domain."""
    for part in source._poly_components:
        yield from part.values()


def names_in_use(source: PolynomialMap, ring: PolyRing) -> frozenset[str]:
    """Return the names a new variable of a step from ``source`` must not take.

    The reserved names of the ring, and over ``EX`` the names its coefficients
    hold. The ring alone does not show those. The caller passes ``source.ring``,
    since each reading of it is a new copy.
    """
    return reserved_names(ring) | held_names(ring.domain, coefficients_of(source))


def validate_coefficients(ring: PolyRing, components: Iterable[PolyElement]) -> None:
    """Refuse a coefficient whose expression is another element, MAP-5.

    Over ``EX`` that is one that holds a generator of ``ring``, or an
    ``AlgebraicNumber``, which SymPy can exchange for another number. Over an
    algebraic field it is one that is not reduced, or that belongs to another
    field.
    """
    _, base = _parameters(ring.domain)
    values = [value for component in components for value in component.values()]
    if base.is_AlgebraicField:
        modulus = base.mod.to_list()
        for value in values:
            _validate_algebraic(value, base, modulus)

    held = held_generators(ring, values)
    if held:
        raise InvariantError(
            "MAP-5",
            f"A coefficient holds {shown(held)}, the name of a generator of the ring. "
            "If the ring was extended, name the new generators differently.",
        )
    if any(
        value.has(sp.AlgebraicNumber) for value in held_expressions(ring.domain, values)
    ):
        raise InvariantError(
            "MAP-5",
            "A coefficient over EX holds an AlgebraicNumber of SymPy, which does not "
            "determine its value. Write it with its root, or give the components as "
            "expressions.",
        )


def _validate_algebraic(value: Any, field: Any, modulus: list[Any]) -> None:
    """Check the elements of ``field`` in ``value``, at every level of it.

    The generator of ``QQ.cyclotomic_field(2)`` is stored as ``T`` and not as
    ``-1``, and its expression is ``0``. So this looks at what is stored. An audit
    of ``0.10.0rc12`` found it.
    """
    if isinstance(value, FracElement):
        _validate_algebraic(value.numer, field, modulus)
        _validate_algebraic(value.denom, field, modulus)
    elif isinstance(value, PolyElement):
        for coefficient in value.values():
            _validate_algebraic(coefficient, field, modulus)
    elif value.mod_to_list() != modulus:
        raise InvariantError(
            "MAP-5",
            "A coefficient belongs to another algebraic field than "
            f"{shown(field)}, the field of the ring.",
        )
    elif len(value.to_list()) >= len(modulus):
        raise InvariantError(
            "MAP-5",
            f"A coefficient over {shown(field)} is not reduced modulo the polynomial "
            "of the field, so its expression is another element. Its product with "
            "the one of the field is reduced.",
        )


def substituted(polynomial: PolyElement, images: Sequence[PolyElement]) -> PolyElement:
    """Return ``polynomial`` with ``images`` in the place of its generators.

    SymPy 1.14 raises ``KeyError`` in ``compose`` where the product of two
    coefficients is zero, as for ``2 (2 x)`` over ``Z/4Z``. It keeps the zero in
    the term and then deletes an entry that is not there. A product of two
    polynomials leaves such a term out.
    """
    ring = polynomial.ring
    if not has_zero_divisors(ring.domain):
        pairs = dict(zip(ring.gens, images, strict=True))
        return cast(PolyElement, polynomial.compose(pairs))

    total = ring.zero
    for monomial, coefficient in polynomial.iterterms():
        term = ring.ground_new(coefficient)
        for image, exponent in zip(images, monomial, strict=True):
            if exponent:
                term = term * image**exponent
        total = total + term

    return cast(PolyElement, total)


def _readable(domain: Any, expression: sp.Expr) -> sp.Expr:
    """Return ``expression`` in a form that SymPy reads over ``domain``.

    With zero divisors the power of a single term can be zero, as for
    ``(2 t + 2)^2`` over ``(Z/4Z)[t]``. SymPy 1.14 keeps that zero in the term and
    raises ``KeyError`` when the term is added. So powers of sums are written out.
    """
    written = written_out(expression)
    if has_zero_divisors(domain):
        written = sp.expand_multinomial(written)

    return written


def to_coefficient(ring: PolyRing, value: sp.Expr) -> Any:
    """Return ``value`` in the domain of ``ring``, or raise ``CoercionFailed``.

    ``EX`` converts every expression, so ``from_sympy`` takes one that holds a
    generator for a constant. This refuses it, as every other domain does.
    """
    coefficient = ring.domain.from_sympy(_readable(ring.domain, value))
    held = held_generators(ring, (coefficient,))
    if held:
        raise CoercionFailed(f"the value holds the generators {shown(held)}")

    return coefficient


def to_polynomial(ring: PolyRing, expression: sp.Expr) -> PolyElement:
    """Return ``expression`` in ``ring``, or raise ``ValueError``.

    Over ``EX`` ``from_expr`` reads ``1/x`` as a coefficient. This refuses it,
    as every other domain does.
    """
    written = _readable(ring.domain, expression)
    polynomial = cast(PolyElement, ring.from_expr(written))
    held = held_generators(ring, polynomial.values())
    if held:
        raise ValueError(f"the expression is no polynomial in {shown(held)}")

    return polynomial


def _names_are_distinct(symbols: Iterable[sp.Symbol]) -> bool:
    """Return whether no two symbols share a name.

    Names, not symbols: two ``Symbol`` objects carrying different assumptions
    compare unequal but print identically, and a ring generated by both has
    two generators that no expression can tell apart.
    """
    names = [symbol.name for symbol in symbols]
    return len(set(names)) == len(names)


@dataclass(frozen=True, eq=False)
class PolynomialMap:
    """A polynomial endomorphism of an affine space.

    The public boundary uses SymPy expressions, while polynomial arithmetic is
    performed internally in a sparse :class:`~sympy.polys.rings.PolyRing`.

    Parameters
    ----------
    variables
        Pairwise distinct generators of the polynomial ring.
    components
        Polynomial coordinate functions in ``variables``. Symbols not listed
        in ``variables`` are placed in the coefficient domain.
    """

    _ring: PolyRing
    _poly_components: tuple[PolyElement, ...]

    def __init__(
        self, variables: Iterable[sp.Symbol], components: Iterable[sp.Expr]
    ) -> None:
        variables_tuple = tuple(variables)
        components_tuple = tuple(components)

        self._validate_expr_input(variables_tuple, components_tuple)
        components_tuple = tuple(map(written_out, components_tuple))

        try:
            polynomial_ring, polynomial_components = sring(
                components_tuple, *variables_tuple
            )

            # SymPy takes ``pi`` or ``sin(t)`` as a parameter of its own, and
            # MAP-5 refuses that. In ``EX`` they are what they are written as.
            parameters, _ = _parameters(polynomial_ring.domain)
            if not all(isinstance(value, sp.Symbol) for value in parameters):
                polynomial_ring, polynomial_components = sring(
                    components_tuple, *variables_tuple, domain=sp.EX
                )
        except PolynomialError as exc:
            raise ValueError(
                "Components must be polynomials in the specified variables."
            ) from exc
        except Exception as error:  # noqa: BLE001 - no ring holds the components
            # ``oo`` lies in no domain, and SymPy can divide by zero when it
            # simplifies a coefficient.
            raise InvariantError(
                "MAP-5",
                f"An error of type {shown(type(error).__name__)} occurred while the "
                "coefficients were converted into a domain.",
            ) from error

        # sring may additionally take a symbol that is already a generator into
        # the coefficient domain when it appears with other assumptions, that
        # is under the same name as a different object. Without this check a map
        # would arise that looks valid, whose ``components`` print the same
        # character for two things, and on which ``extend()`` would later
        # fail.
        validate_ring(polynomial_ring)
        validate_coefficients(polynomial_ring, polynomial_components)

        object.__setattr__(self, "_ring", polynomial_ring)
        object.__setattr__(
            self,
            "_poly_components",
            tuple(copy_polynomial(polynomial) for polynomial in polynomial_components),
        )

    @classmethod
    def identity(cls, variables: Iterable[sp.Symbol]) -> PolynomialMap:
        """Return the identity map on ``variables``.

        Written out, the identity repeats its own variable list: the tuple
        appears once as the coordinates and again as the components. A typo in
        the second copy gives a map that is not the identity and still
        constructs. Twenty-one places in this repository wrote it that way.

        ``from_ring(ring, ring.gens)`` is the other spelling. It repeats
        nothing and it keeps its ring explicit, so it stays as it is. This
        constructor covers only the spelling that repeated something.
        """
        generators = tuple(variables)

        return cls(generators, generators)

    @classmethod
    def from_ring(
        cls,
        polynomial_ring: PolyRing,
        components: Iterable[PolyElement],
    ) -> PolynomialMap:
        """Construct a map directly from elements of ``polynomial_ring``.

        This is the efficient construction path for internal algorithms. The
        ring is cloned and the components are copied onto the clone, so that
        the immutable ``PolynomialMap`` shares no mutable object with its
        caller -- neither the coordinate polynomials nor, through the ring,
        its generators.
        """
        components_tuple = tuple(components)

        validate_ring(polynomial_ring)

        if polynomial_ring.ngens != len(components_tuple):
            raise ValueError("Number of variables and components differ.")

        if not all(polynomial_ring.is_element(f) for f in components_tuple):
            raise ValueError("All components must belong to the specified ring.")

        validate_coefficients(polynomial_ring, components_tuple)

        owned = clone_ring(polynomial_ring)

        instance = object.__new__(cls)
        object.__setattr__(instance, "_ring", owned)
        object.__setattr__(
            instance,
            "_poly_components",
            tuple(copy_polynomial(component, owned) for component in components_tuple),
        )
        return instance

    @staticmethod
    def _validate_expr_input(
        variables: tuple[sp.Symbol, ...],
        components: tuple[sp.Expr, ...],
    ) -> None:
        """Validate the expression-level constructor arguments."""
        if not variables:
            raise ValueError("A polynomial map needs at least one variable.")

        if len(variables) != len(components):
            raise ValueError("Number of variables and components differ.")

        if not all(isinstance(variable, sp.Symbol) for variable in variables):
            raise TypeError("Variables must be SymPy symbols.")

        if not _names_are_distinct(variables):
            raise ValueError("Variables must be pairwise distinct.")

        if not all(isinstance(component, sp.Expr) for component in components):
            raise TypeError("Components must be SymPy expressions.")

    def _fresh_view_ring(self) -> PolyRing:
        """A value-equal clone of the internal ring, for handing out.

        Deliberately not cached. A cached clone is shared between callers, so
        one caller mutating it corrupts what every later caller sees: after
        ``F.ring.gens[0].clear()`` a subsequent ``F.ring`` returned the same,
        already broken object. Cloning costs microseconds even in dimension
        17, which is not worth trading a guarantee for.
        """
        return clone_ring(self._ring)

    @property
    def ring(self) -> PolyRing:
        """Return the sparse polynomial ring the map lives over.

        A clone of the internal one, not the internal one itself. ``PolyRing``
        is not a value object: its ``gens`` are ``PolyElement`` instances and
        therefore mutable dicts, and SymPy reads them in ``from_expr`` and
        ``ring_new``. Handing out the internal ring would let a caller change
        what the map computes -- ``F.ring.gens[0].clear()`` used to alter
        ``F.displacement()`` while ``F.components`` still reported the
        original map.

        The clone is value-equal, so it composes, compares and coerces
        interchangeably with the internal one.
        """
        return self._fresh_view_ring()

    @property
    def variables(self) -> tuple[sp.Symbol, ...]:
        """Return the polynomial variables."""
        return cast(tuple[sp.Symbol, ...], self._ring.symbols)

    @cached_property
    def components(self) -> tuple[sp.Expr, ...]:
        """Return the coordinate functions as immutable SymPy expressions."""
        return tuple(component.as_expr() for component in self._poly_components)

    def to_polynomials(self) -> tuple[PolyElement, ...]:
        """Return defensive copies of the internal coordinate polynomials.

        Bound to the clone returned by ``ring``: a ``PolyElement`` carries a
        reference to its ring, so copies bound to the internal one would leak
        it straight back out.
        """
        # One ring for all components of one call: they belong to the same map
        # and have to be computable with each other. Between two calls the ring
        # is different.
        view = self._fresh_view_ring()

        return tuple(
            copy_polynomial(component, view) for component in self._poly_components
        )

    @property
    def dimension(self) -> int:
        """Return the dimension of the polynomial endomorphism."""
        return int(self._ring.ngens)

    @cached_property
    def matrix(self) -> sp.ImmutableMatrix:
        """Return the components as an expression-valued column matrix.

        Immutable, and not by convention only: the result is cached, so a
        mutable matrix handed out here would let a caller alter the value of
        every later evaluation. ``sp.Matrix(F.matrix)`` yields a mutable copy
        where one is wanted.
        """
        return sp.ImmutableMatrix(self.components)

    @cached_property
    def _jacobian_polynomials(self) -> tuple[tuple[PolyElement, ...], ...]:
        """Return the Jacobian entries, each in the ring's normal form.

        ``PolyElement.diff`` can leave a term with a zero coefficient in the
        sparse dictionary, and in positive characteristic it does: over
        ``GF(2)`` the derivative of ``x + x**2`` is stored as ``0*x + 1`` and
        compares unequal to the ring's one. An audit of ``0.7.0rc5`` found the
        consequences reaching four public operations -- ``carrier_indices``
        empty on a map whose Jacobian is the identity, and a raw
        ``ExactQuotientFailed`` out of ``determinant``, ``search`` and
        ``BCWStep.verify``. Everything downstream compares these entries, so
        they are normalized here and once.
        """
        return tuple(
            tuple(_normalized(component.diff(variable)) for variable in self._ring.gens)
            for component in self._poly_components
        )

    def jacobian(self) -> sp.ImmutableMatrix:
        """Return the Jacobian matrix as SymPy expressions.

        Built afresh on each call, so mutability could not corrupt any state
        here. Immutable for consistency with the rest of the public boundary,
        which promises immutable SymPy objects throughout.
        """
        return sp.ImmutableMatrix(
            [[entry.as_expr() for entry in row] for row in self._jacobian_polynomials]
        )

    # ----------------------------------------------------------------------
    # Jacobian determinant
    # ----------------------------------------------------------------------

    @cached_property
    def carrier_indices(self) -> tuple[int, ...]:
        """Return coordinates spanning a unipotent block of the Jacobian.

        An index ``i`` qualifies when ``dF_i/dX_i == 1`` and the dependencies
        among the qualifying coordinates are acyclic. The induced block is
        then ``I + L`` with ``L`` nilpotent, because an acyclic dependency
        graph makes ``L`` permutation-similar to a strictly triangular matrix.

        Stable extensions and elementary automorphisms produce exactly this
        shape, so BCW-reduced maps carry a large unipotent block by
        construction. The result is a valid, not necessarily maximal, such
        set: breaking a cycle drops every coordinate on it.
        """
        rows = self._jacobian_polynomials
        one = self._ring.one

        candidates = {
            index for index in range(self.dimension) if rows[index][index] == one
        }

        while candidates:
            try:
                TopologicalSorter(self._dependency_graph(candidates)).prepare()
            except CycleError as error:
                candidates -= set(error.args[1])
            else:
                break

        return tuple(sorted(candidates))

    @property
    def carrier_indices_for_factors(self) -> tuple[int, ...]:
        """Return every coordinate BCW-10 admits as a carried factor.

        An index ``j`` qualifies when ``F_j - X_j`` is free of ``X_j``. That is
        the third clause of BCW-10, word for word, and the whole of what a step
        asks of a carried slot. It is decided on the monomial support of the
        displacement and not on ``dF_j/dX_j``.

        The two are the same question in characteristic zero and not otherwise,
        and this property claimed they were the same until ``0.7.0rc6``. Over
        ``GF(2)`` the map ``(x + x^2, y + y^2, z + z^2)`` has the identity for
        its Jacobian, so every diagonal entry is one, while no displacement is
        free of its own variable: the block is the whole map and no coordinate
        is a carried factor. An audit of ``0.7.0rc5`` found the claim, and
        found that it came out right only because the unnormalized derivative
        compared unequal to one.

        A coordinate whose displacement is zero qualifies, as it does for
        ``carrier_indices``. A caller that needs a factor of positive order
        filters for one, which is where that belongs. This property no longer
        contains ``carrier_indices`` in general: in positive characteristic
        neither contains the other.

        Not ``carrier_indices``, which asks for more. That property picks out a
        unipotent block, so it drops every coordinate on a dependency cycle and
        says of itself that it is not maximal. A step does not need the block.
        On ``(x + y^2, y + x + z, z + 2x + y^2, w + y^4)`` all four coordinates
        qualify here and two of them there; on a linear Keller map whose
        coordinates depend on each other in a cycle, all of them qualify here
        and none there.

        Audits of ``0.7.0rc2`` and ``0.7.0rc3`` found four places asking the
        stronger question: the untargeted enumerator, the targeted one, the
        multi-affine walk and one pruning rule in ``peel``. The last turned it
        into a wrong claim rather than a missed step, reporting an exhausted
        space where a verified chain existed.
        """
        generators = self._ring.gens

        return tuple(
            index
            for index in range(self.dimension)
            if not any(
                exponents[index]
                for exponents in (
                    self._poly_components[index] - generators[index]
                ).itermonoms()
            )
        )

    def _dependency_graph(self, indices: Iterable[int]) -> dict[int, set[int]]:
        """Return, for each of ``indices``, the others it differentiates against."""
        rows = self._jacobian_polynomials
        index_set = set(indices)

        return {
            index: {
                other for other in index_set if other != index and rows[index][other]
            }
            for index in index_set
        }

    def _is_unipotent_block(self, indices: Sequence[int]) -> bool:
        """Return whether ``J[indices, indices]`` is ``I + L`` with ``L`` nilpotent.

        Nilpotency is decided on the dependency graph, not by taking powers:
        an acyclic graph orders the block strictly triangular, so ``L`` raised
        to the block size vanishes. That is a boolean test on monomial
        supports and costs no polynomial arithmetic.
        """
        rows = self._jacobian_polynomials

        if not all(rows[index][index] == self._ring.one for index in indices):
            return False

        try:
            TopologicalSorter(self._dependency_graph(indices)).prepare()
        except CycleError:
            return False

        return True

    def _determinant_of_block(self, block: Block) -> PolyElement:
        """Return ``det(block)`` in the polynomial ring, without dividing.

        MAP-4, through ``determinant_without_division``. The empty matrix has
        determinant one, which that function returns for the empty block.
        """
        return cast(
            PolyElement,
            determinant_without_division(block, self._ring.zero, self._ring.one),
        )

    def _schur_complement(self, carrier: Sequence[int]) -> Block | None:
        """Return ``A - B D^-1 C`` for the split induced by ``carrier``.

        With ``D = I + L`` unipotent, the block determinant formula

            det J = det(D) * det(A - B D^-1 C) = det(A - B D^-1 C)

        replaces an ``n x n`` determinant by one of size ``n - len(carrier)``.

        Only ``D^-1 C`` is formed, never ``D^-1``: the Neumann series
        ``sum_k (-L)^k C`` keeps every intermediate result as narrow as the
        head block.

        ``None`` signals that ``carrier`` does not induce a unipotent block.
        The precondition is checked here and not merely inherited from
        ``carrier_indices``, because the identity above needs ``det(D) = 1``.
        Terminating the series is not evidence for that: with an empty head
        block the series terminates immediately whatever ``L`` is, and the
        empty Schur complement would then claim determinant one for a map
        whose determinant is anything at all.
        """
        if not self._is_unipotent_block(carrier):
            return None

        rows = self._jacobian_polynomials
        carrier_set = set(carrier)
        head = tuple(i for i in range(self.dimension) if i not in carrier_set)

        displacement = tuple(
            tuple(
                rows[i][j] - self._ring.one if i == j else rows[i][j] for j in carrier
            )
            for i in carrier
        )
        lower_right = tuple(tuple(rows[i][j] for j in head) for i in carrier)

        # L^len(carrier) = 0 by the precondition, so the loop always breaks.
        solution = lower_right
        term = lower_right
        for _ in range(len(carrier)):
            term = self._negated_product(displacement, term)
            if not any(entry for row in term for entry in row):
                break
            solution = tuple(
                tuple(a + b for a, b in zip(left, right, strict=True))
                for left, right in zip(solution, term, strict=True)
            )

        upper_right = tuple(tuple(rows[i][j] for j in carrier) for i in head)
        correction = self._product(upper_right, solution)

        return tuple(
            tuple(rows[i][j] - entry for j, entry in zip(head, row, strict=True))
            for i, row in zip(head, correction, strict=True)
        )

    @staticmethod
    def _product(left: Block, right: Block) -> Block:
        """Return the matrix product, computed on sparse polynomials."""
        if not left or not right:
            return tuple(() for _ in left)

        width = len(right[0])
        return tuple(
            tuple(
                sum(
                    (row[k] * right[k][j] for k in range(len(right))),
                    right[0][0].ring.zero,
                )
                for j in range(width)
            )
            for row in left
        )

    @classmethod
    def _negated_product(cls, left: Block, right: Block) -> Block:
        return tuple(
            tuple(-entry for entry in row) for row in cls._product(left, right)
        )

    @cached_property
    def _determinant_polynomial(self) -> PolyElement:
        carrier = self.carrier_indices

        if carrier:
            schur_complement = self._schur_complement(carrier)
            if schur_complement is not None:
                return self._determinant_of_block(schur_complement)

        return self._determinant_of_block(self._jacobian_polynomials)

    def determinant(self) -> sp.Expr:
        """Return the Jacobian determinant.

        The determinant is computed over the sparse polynomial-ring domain,
        not through an expression-valued SymPy matrix.

        Where the Jacobian has a unipotent block -- which BCW-reduced maps
        always do -- the computation is reduced to the Schur complement of
        that block. An elementary automorphism is unipotent throughout, so
        its determinant is one by structure rather than by expansion.
        """
        return self._determinant_polynomial.as_expr()

    def compose(self, other: PolynomialMap) -> PolynomialMap:
        """Return the simultaneous composition ``self o other``.

        Over different coefficient domains the result is over one that holds the
        coefficients of both, MAP-6. A ``ValueError`` says that there is none.
        """
        if self.variables != other.variables:
            raise ValueError("Polynomial maps have different variables.")

        left, right, common_ring = self._coerce_to_common_ring(other)
        components = tuple(substituted(component, right) for component in left)

        return PolynomialMap.from_ring(common_ring, components)

    def _coerce_to_common_ring(
        self, other: PolynomialMap
    ) -> tuple[
        tuple[PolyElement, ...],
        tuple[PolyElement, ...],
        PolyRing,
    ]:
        """Return both maps in one compatible polynomial ring."""
        if self._ring == other._ring:
            return self._poly_components, other._poly_components, self._ring

        ours, theirs = self._ring.domain, other._ring.domain
        try:
            domain = _common_domain(ours, theirs)
            common_ring = PolyRing(self._ring.symbols, domain, self._ring.order)
            return (
                tuple(_moved(part, common_ring) for part in self._poly_components),
                tuple(_moved(part, common_ring) for part in other._poly_components),
                common_ring,
            )
        except (CoercionFailed, UnificationFailed, ValueError) as error:
            raise ValueError(
                f"No domain is known for the coefficients over {shown(ours)} and "
                f"over {shown(theirs)} together."
            ) from error

    def degree(self) -> int:
        """Return the largest total degree of a coordinate function."""
        return max(
            (
                sum(monomial)
                for component in self._poly_components
                for monomial in component.itermonoms()
            ),
            default=0,
        )

    def order(self) -> int | float:
        """Return the smallest occurring total degree.

        The order of the zero map is ``math.inf``.
        """
        return min(
            (
                sum(monomial)
                for component in self._poly_components
                for monomial in component.itermonoms()
            ),
            default=math.inf,
        )

    def displacement(self) -> PolynomialMap:
        """Return ``F - X``."""
        components = tuple(
            component - variable
            for component, variable in zip(
                self._poly_components, self._ring.gens, strict=True
            )
        )
        return PolynomialMap.from_ring(self._ring, components)

    def filtration_degree(self) -> int | float:
        """Return the largest ``d`` such that the map lies in ``MA^d``."""
        return self.displacement().order() - 1

    def is_in_MA(self, d: int) -> bool:  # noqa: N802
        """Return whether the map lies in ``MA^d``."""
        return self.filtration_degree() >= d

    def extend(
        self,
        number: int = 2,
        factory: VariableFactory | None = None,
    ) -> PolynomialMap:
        """Extend the map by ``number`` identity coordinates.

        ``factory`` names the new generators; see
        :class:`~kellermap.variables.VariableFactory` for the purity requirement it
        must satisfy. Passing one explicitly is how an identity such as

            (F o G)^[m] = F^[m] o G^[m]

        states that all three extensions share a naming policy, instead of
        relying on equal-dimensional maps happening to agree.
        """
        # bool is a subclass of int: extend(True) would otherwise be an
        # extension by one variable, which is almost certainly a typing slip.
        if isinstance(number, bool) or not isinstance(number, int):
            raise TypeError("The extension size must be an integer.")
        if number < 0:
            raise ValueError("The extension size must be non-negative.")
        if number == 0:
            return self

        make_variables = DEFAULT_VARIABLE_FACTORY if factory is None else factory
        # The factory is handed the view and not the internal ring.
        new_variables = make_variables(self._fresh_view_ring(), number)
        self._validate_fresh_variables(new_variables, number)

        new_ring = clone_ring(self._ring, self.variables + new_variables)
        old_components = tuple(
            component.set_ring(new_ring) for component in self._poly_components
        )
        components = old_components + new_ring.gens[-number:]
        return PolynomialMap.from_ring(new_ring, components)

    def _validate_fresh_variables(
        self, fresh: tuple[sp.Symbol, ...], number: int
    ) -> None:
        """Check what a factory promised but is not trusted to have delivered.

        A colliding name would not raise anywhere downstream: ``clone`` would
        accept it and produce a ring in which two coordinates silently denote
        the same generator.
        """
        if len(fresh) != number:
            raise ValueError(
                f"The variable factory returned {len(fresh)} names, expected {number}."
            )

        if not all(isinstance(symbol, sp.Symbol) for symbol in fresh):
            raise TypeError("The variable factory must return SymPy symbols.")

        if len(set(fresh)) != len(fresh):
            raise ValueError("The variable factory returned duplicate names.")

        collisions = {symbol.name for symbol in fresh} & reserved_names(self._ring)
        if collisions:
            raise ValueError(
                "The variable factory returned names already in use: "
                f"{sorted(collisions)}."
            )

    def reordered(self, variables: Iterable[sp.Symbol]) -> PolynomialMap:
        """Return the same map with its generators listed in a given order.

        A change of presentation, not of value. Coordinate ``i`` of the result
        carries ``variables[i]`` together with the component that belonged to
        that generator, so the two objects describe one map on ``k^n`` and
        differ only in the order the coordinates are listed. No polynomial
        changes, and nothing is certified: there is nothing to certify. See
        SEA-4 in ``docs/contracts.md``.

        It exists because a chain built step by step lists its generators in
        the order the steps introduced them, which need not be the order in
        which a published map lists the same generators. Comparing the two
        then needs one of them rewritten, and rewriting a presentation is
        cheaper and more honest than a second notion of equality.

        ``variables`` must be a permutation of ``self.variables``. Anything
        else raises ``ValueError``: dropping, adding or substituting a
        generator would be a different map, which this method has no business
        producing quietly.
        """
        order = tuple(variables)

        if (
            len(order) != self.dimension
            or any(symbol not in self.variables for symbol in order)
            or any(symbol not in order for symbol in self.variables)
        ):
            raise ValueError(
                f"The order {order} is not a permutation of {self.variables}."
            )

        if order == self.variables:
            return self

        # By position and not through ``set_ring``: that maps monomials by
        # position and would silently reinterpret the exponents of a reordered
        # ring instead of carrying them over.
        positions = tuple(self.variables.index(symbol) for symbol in order)
        new_ring = clone_ring(self._ring, order)

        return PolynomialMap.from_ring(
            new_ring,
            tuple(
                reindex(self._poly_components[source], new_ring, positions)
                for source in positions
            ),
        )

    def __call__(self, *args: sp.Expr) -> sp.ImmutableMatrix:
        """Evaluate the map, allowing arbitrary symbolic arguments.

        In the coefficient domain wherever the arguments lie in it, and by
        substitution into the expressions otherwise. The two agree in
        characteristic zero and do not agree above it: over ``GF(2)`` the map
        ``X + X**2`` sends the point ``1`` to ``0``, while substituting into
        ``x**2 + x`` yields ``2``. Until ``0.7.0rc7`` only the substitution
        existed, and the wrong answer reached ``Collision`` through COL-3,
        which then discarded a true collision. An audit of ``0.7.0rc6`` built
        exactly that map.

        The fallback is not a lapse but the case the domain cannot take. A
        point may legitimately lie outside the coefficient domain: Gao's map
        has a collision over ``Q(sqrt(-23))`` whose coordinates carry a radical
        the domain ``QQ`` does not hold, and ``kellermap.canonical`` exists to
        decide equality for those. Substitution is right for them, because a
        field into which ``QQ`` embeds has characteristic zero as well.

        An argument that is a polynomial in the map's own variables takes the
        fallback too, and that is what ``COL-2`` refuses on behalf of a
        collision.
        """
        if len(args) != self.dimension:
            raise ValueError(f"Expected {self.dimension} arguments, got {len(args)}.")

        args = tuple(
            written_out(argument) if isinstance(argument, sp.Expr) else argument
            for argument in args
        )
        evaluated = self._evaluate_in_domain(args)
        if evaluated is not None:
            return evaluated

        substitutions = dict(zip(self.variables, args, strict=True))
        return self.matrix.xreplace(substitutions)

    def _evaluate_in_domain(
        self, args: tuple[sp.Expr, ...]
    ) -> sp.ImmutableMatrix | None:
        """Return the value in the coefficient domain, or ``None``.

        ``None`` where any coordinate does not lie in the domain. All or
        nothing, and not coordinate by coordinate: a mixed evaluation would
        reduce part of a sum modulo the characteristic and leave the rest,
        which is neither of the two answers.

        The exception list is measured and not guessed, and ``0.7.0rc7``
        guessed it. ``from_sympy`` raises three different things across the
        domains this package supports: ``CoercionFailed`` over ``ZZ``, ``QQ``,
        ``GF(p)``, ``QQ_I`` and an algebraic field; a bare ``ValueError`` over
        every polynomial and fraction domain, ``QQ[T]`` and ``GF(p)(T)``
        among them; and ``NotImplementedError`` over a fraction field when the
        argument is not an expression at all. Catching only the first turned
        the fallback into a crash on every composite domain, which an audit of
        ``0.7.0rc7`` found on ``QQ(T)``: ``F(s)`` for a free symbol ``s``
        returned ``s**2`` in ``0.7.0rc6`` and raised in ``0.7.0rc7``, and so
        did a legitimate characteristic-zero collision at ``+-sqrt(2)``.

        Broad, because the question this asks is a yes or no. Everything
        inside the loop is one conversion of one argument, and any way for it
        to fail is the same answer: this coordinate does not lie in the domain,
        so evaluate by substitution instead.
        """
        domain = self._ring.domain
        point = []
        for argument in args:
            try:
                point.append(domain.from_sympy(_readable(domain, sp.sympify(argument))))
            except (
                CoercionFailed,
                NotImplementedError,
                ValueError,
                TypeError,
                AttributeError,
                sp.SympifyError,
            ):
                return None

        return sp.ImmutableMatrix(
            [
                [domain.to_sympy(_evaluate_at(component, point, domain))]
                for component in self._poly_components
            ]
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PolynomialMap):
            return NotImplemented
        return (
            self.variables == other.variables
            and self._ring.domain == other._ring.domain
            and self.components == other.components
        )

    def __hash__(self) -> int:
        return hash((self.variables, self._ring.domain, self.components))

    def __repr__(self) -> str:
        return (
            f"PolynomialMap(variables={self.variables}, components={self.components})"
        )
