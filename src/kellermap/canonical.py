"""What "the same value" means for expressions outside a polynomial ring.

Almost everything in this package is compared inside a ``PolyRing``, where the
question does not arise: the domain canonicalizes on the way in, so
``(T^2 - 1)/(T - 1)`` is already ``T + 1`` by the time anything looks at it,
and two equal elements are the same object in the same normal form.

``Collision`` is the exception, and it is the exception on purpose. Its
coordinates are points, not polynomials; they belong to the coefficient field
rather than to the ring, and forcing them through a domain would tie a
collision to one map, which COL-5 exists to prevent. So they arrive as SymPy
expressions and are compared as expressions -- and ``expand`` is the wrong tool
for that, because it does not clear a denominator. Over ``k(T)`` it reports two
spellings of one point as two points, which is COL-4 read backwards.

``cancel(together(...))`` decides equality for rational functions, which is
what most of the coefficient domains of this project are: ``QQ``, ``QQ[T]``,
``QQ(T)`` and their nestings. Milestone 0.6 added ``QQ_I``, where a point of a
collision carries ``I`` because the symmetric lift puts it there; ``cancel``
handles that, since ``I`` is a coefficient and not a radical it treats as an
atom.

It is not enough for a point over a number field, and that was measured rather
than foreseen. ``sqrt(2) + sqrt(3)`` and ``sqrt(5 + 2*sqrt(6))`` are the same
number, and ``cancel`` treats a radical as an atom and reports them as two.
Both directions of that are serious. COL-4 says a ``Collision`` whose points
coincide cannot be built, and one could be: two spellings of one point passed
the constructor, so the counterexample it certifies would have had two
"distinct" preimages that are one. And COL-3 rejected a correct image written
as a nested radical, which is the false negative its own wording warns about
one class of number earlier.

``sqrtdenest(expand(...))`` runs first since 0.5 and closes that case.

Since work package 7.3 of milestone 0.10 two further steps follow, and they
make the normal form of a number in a quadratic field its form
``a + b*sqrt(d)``. FMT-12 asks that a collision read back from its file is the
collision that was written, and the readers give every coordinate in that
form. The audit of ``0.10.0rc2`` led to the case: ``1/(1 + sqrt(2))`` was
written and read back as ``sqrt(2) - 1``, and the two collisions compared
unequal.

* A number written with a radical of higher index, or with a function such as
  ``cos``, is replaced by a root of a factor of degree one or two of its
  minimal polynomial. The root is taken only when the minimal polynomial of
  the difference is ``z``, which proves the two equal. SymPy does not always
  return an irreducible polynomial: for ``-(-1)**(1/3)`` it returned
  ``z**3 - 1``. The test does not depend on that. Over ``k(T)`` the
  coefficients are treated one by one.
* A square root in a denominator is cleared. Numerator and denominator are
  multiplied by the conjugates of the denominator, one for each generator
  of the field of its square roots, and ``cancel`` then gives the rational
  denominator of least degree. Until work package 8.2 ``radsimp`` did this.
  It stops at four terms in the denominator, and an audit of ``0.10.0rc3``
  found ``sqrt(2)`` written as a quotient with five square roots below,
  which kept its spelling.

Since work package 9.1 a third step takes square factors out of a radicand,
after the others. SymPy leaves ``sqrt(65537**2 * 65539)`` as it is.

Before all of them the expression is built again, since work package 10.2, so
that ``sqrtdenest`` meets no part that SymPy has not evaluated. An audit of
``0.10.0rc5`` found that ``sqrt(-23, evaluate=False)`` stopped it.

Each of the three steps runs only where the expression holds such a radical, a
function, a square root in its denominator or a square factor. Everything else
takes the path of 0.5, unchanged.

What the normal form claims is therefore:

* rational functions, decided by ``cancel`` as before;
* square roots, including nested ones, denested by ``sqrtdenest``;
* a number of degree one or two written with rationals, ``I`` and square
  roots of integers, as ``a + b*sqrt(d)``. After the square factors are
  taken out and the denominator is cleared, the number is a sum of distinct
  square roots with rational coefficients, and those are linearly
  independent, so the sum is ``a + b*sqrt(d)``. No minimal polynomial is
  computed for it. ``d`` is square-free if it has at most
  ``RADICAND_DIGITS`` digits;
* a number of degree one or two in any other spelling whose minimal
  polynomial SymPy computes, and rational functions with such numbers as
  coefficients.

What it does not claim, and this is the honest boundary rather than a defect:

* a number of degree above two. Two spellings of one such number keep two
  normal forms. ``agree`` may still find them equal, since their difference
  is zero, and Ramanujan's identity of cube roots is such a case. A file
  cannot hold such a number;
* a number whose minimal polynomial SymPy cannot compute;
* a square factor of a radicand of more than ``RADICAND_DIGITS`` digits, if
  no other radicand shows it. SymPy takes small square factors out of a
  radicand, and a large one only where the rest is a perfect power.
  ``square_factors`` takes out the others where it can. It splits the
  radicands it is given by greatest common divisors, without a limit, and it
  factors a radicand within the limit. So ``sqrt(p**2 * q)`` alone, for a
  prime ``p`` of 21 digits and a prime ``q`` of 10, is not written as
  ``p*sqrt(q)``, and ``dumps`` refuses it under FMT-5. Beside ``sqrt(q)`` it
  is written so. ``Collision`` therefore passes the radicands of all its
  coordinates together. Until work package 9.1 of milestone 0.10 this page
  said that no file holds such a root. An audit of ``0.10.0rc4`` found a
  radicand of 15 digits whose file read back unequal.

Gao's map, which is why this was measured, has a collision over ``Q(sqrt(-23))``
-- a quadratic extension, inside what is claimed. A later example over a cubic
extension would need this decided again, and the answer would be a measurement
and not this sentence. ``sp.minimal_polynomial`` is a decision procedure for
algebraic numbers and was measured in 0.5: it costs twenty times ``cancel`` and
does not answer for ``k(T)`` at all, so it would have to sit behind a case
distinction. That was the reason not to use it then. Work package 7.3 uses it
behind one, on the numbers that are not plain, and FMT-12 is the reason: a
normal form that leaves ``cbrt(7 + 5*sqrt(2))`` as it is reads back unequal to
itself.

The cost of ``sqrtdenest`` in 0.5, measured by alternating the two on the path
that transports a collision through the eight steps of the BCW17 chain, three
pairs taken back to back: 0.032/0.034, 0.027/0.043, 0.025/0.033 seconds.
Between a quarter and a half more on that path, which is the only one where it
shows; over the whole suite the difference is not measurable. A single
absolute number would not reproduce here, so the pairs stand rather than an
average.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator, Sequence
from functools import lru_cache
from itertools import combinations, product
from typing import Any, cast

import sympy as sp
from mpmath.ctx_iv import MPIntervalContext
from sympy.core.assumptions import assumptions, check_assumptions
from sympy.core.function import AppliedUndef
from sympy.functions.elementary.hyperbolic import HyperbolicFunction
from sympy.functions.elementary.trigonometric import TrigonometricFunction
from sympy.polys.polyerrors import NotAlgebraic, PolynomialError

RADICAND_DIGITS = 20
"""The most digits of a radicand that is factored, FMT-5.

A radicand is factored to find its square-free part, and the time that takes
grows quickly with its length.
"""


def canonical(value: sp.Expr | Any) -> sp.Expr:
    """Return the value in the normal form this package compares in.

    Applied when a coordinate enters, so that everything stored downstream is
    already comparable by ``==`` -- which is what keeps equality and hashing
    consistent with each other.

    A normal form and not an equality test, and that is why the module reads
    as it does. COL-6 ties the hash of a ``Collision`` to its equality as a
    set, so a procedure that decides ``a == b`` pairwise and produces no normal
    form would leave the two disagreeing. ``expr.equals`` and
    ``minimal_polynomial`` are both of that kind. Here a minimal polynomial
    only selects a root of degree one or two, and that root is the normal
    form.
    """
    expression = _rebuilt(_written_out(sp.sympify(value)))
    expression = _rational(sp.sqrtdenest(sp.expand(expression)))
    if not _plain(expression):
        expression = _rational(sp.expand(_reduced(expression)))
    if _plain(expression) and _rooted(sp.fraction(expression)[1]):
        expression = _rational(sp.expand(_cleared(expression)))

    # Last, since a product of two roots can bring a square into a radicand.
    return _extracted(expression)


def _written_out(value: sp.Expr) -> sp.Expr:
    """Return the value with each ``AlgebraicNumber`` written by its root.

    Such a number also holds a polynomial. A caller can supply it, SymPy does not
    compare it with the root, and ``minimal_polynomial`` returns it. SymPy
    compares two numbers by the root and the coefficients only, so its cache can
    return a number with another polynomial. This reads what SymPy compares.
    ``as_expr`` does not: its coefficients were reduced with the polynomial.
    """
    while numbers := value.atoms(sp.AlgebraicNumber):
        value = value.xreplace({number: _by_its_root(number) for number in numbers})

    return value


def _by_its_root(number: sp.AlgebraicNumber) -> sp.Expr:
    """Return the polynomial with the coefficients of the number, at its root."""
    root, coefficients = number.args[:2]
    highest = len(coefficients.args) - 1

    return sp.Add(*(c * root ** (highest - k) for k, c in enumerate(coefficients.args)))


def _rebuilt(expression: sp.Expr) -> sp.Expr:
    """Return the expression as SymPy writes it when it is built now.

    ``sqrtdenest`` of SymPy 1.14 builds each part of an expression again. At a
    square root it expects to get a square root, and it stops with an
    ``AttributeError`` if it gets something else. There are two ways to that.
    An expression can be made without evaluation, and then the root of -23
    becomes ``sqrt(23)*I`` and the root of 1 becomes 1. And SymPy remembers
    the factorizations it has made: a root it kept as ``sqrt(p**2 * q)``
    becomes ``p*sqrt(q)`` after the radicand was factored, and ``dumps``
    factors it. Here every part is built again before ``sqrtdenest`` runs, so
    building it once more changes nothing.

    Until work package 10.2 of milestone 0.10 the square factors were taken
    out at this place, which covers the second way only.

    An argument that is no expression, such as the limits of an integral,
    stays as it is. ``sqrtdenest`` does not enter it either.
    """
    if not isinstance(expression, sp.Expr) or not expression.args:
        return expression

    return cast(
        sp.Expr,
        expression.func(*(_rebuilt(argument) for argument in expression.args)),
    )


def square_factors(values: Iterable[sp.Expr]) -> dict[sp.Expr, sp.Expr]:
    """Return the square roots of ``values`` that hold a square factor, each
    with the form ``k*sqrt(m)`` that replaces it.

    The keys are the roots as they stand in ``values``. A root that SymPy
    would write otherwise if it were built now is among them, see
    ``_rebuilt``.

    The radicands of all the values are written over one base of pairwise
    coprime integers. A base element that is a square leaves the root, and so
    does the even part of the exponent of any other. What stays under a root
    is a product of distinct base elements, none of them a square. Two such
    products that differ have a quotient that is not a square, so their roots
    are linearly independent over the rationals.

    This finds a square factor that two radicands show together, at any
    length, and factors nothing. A square factor that no other radicand shows
    is found by ``_square_part``, within ``RADICAND_DIGITS``.
    """
    roots = {
        root
        for value in values
        for root in _roots(value)
        if root.base.is_Integer and root.base > 1
    }
    base = _coprime_base(sorted(int(root.base) for root in roots))

    changes = {}
    for root in roots:
        outside, inside = 1, 1
        for b in base:
            count = _multiplicity(b, int(root.base))
            half = math.isqrt(b)
            if half * half == b:
                outside *= half**count
            else:
                outside *= b ** (count // 2)
                inside *= b ** (count % 2)
        if inside < 10**RADICAND_DIGITS:
            part = _square_part(inside)
            outside, inside = outside * part, inside // part**2
        replacement = outside * sp.sqrt(inside)
        if replacement != root:
            changes[root] = replacement

    return changes


@lru_cache(maxsize=256)
def _square_part(n: int) -> int:
    """Return the largest integer whose square divides ``n``, by factoring.

    The cache is for the comparisons of one collision, which meet the same
    few radicands again and again.
    """
    return math.prod(int(p) ** (int(e) // 2) for p, e in sp.factorint(n).items())


def _extracted(expression: sp.Expr) -> sp.Expr:
    """Return the expression without the square factors of its radicands."""
    changes = square_factors([expression])
    if not changes:
        return expression

    return _rational(sp.expand(expression.xreplace(changes)))


def _rational(expression: sp.Expr) -> sp.Expr:
    return cast(sp.Expr, sp.cancel(sp.together(expression)))


def _plain(expression: sp.Expr) -> bool:
    """Return whether the expression holds only rationals, ``I``, symbols and
    square roots of integers, joined by sums, products and integer powers."""
    for node in sp.preorder_traversal(expression):
        if node.is_Add or node.is_Mul or node.is_Rational or node.is_Symbol:
            continue
        if node is sp.I:
            continue
        if node.is_Pow and (
            node.exp.is_Integer or (node.exp == sp.S.Half and node.base.is_Integer)
        ):
            continue
        return False

    return True


def _rooted(expression: sp.Expr) -> bool:
    """Return whether the expression holds a square root."""
    return bool(_roots(expression))


def _cleared(expression: sp.Expr) -> sp.Expr:
    """Return the expression with a denominator free of square roots.

    The square roots of the expression generate a field ``K`` over the
    rationals, or over ``QQ(I)`` where ``I`` occurs. Every automorphism of
    ``K`` over that field changes the sign of some of these roots. Numerator
    and denominator are multiplied by the image of the denominator under one
    such automorphism, then under the next. The product of an element with
    its image is fixed by that automorphism, and after the last one the
    denominator is fixed by all of them, so it holds no square root.

    The automorphisms come from a base of pairwise coprime integers of which
    every radicand is a product. Factoring the radicands into primes would do
    as well, but it can take very long, and SymPy does not split a large
    radicand, so ``sqrt(p*q) * sqrt(p)`` stays ``sqrt(p**2 * q)``. The
    automorphism of a base element ``b`` changes the sign of ``sqrt(n)``
    where ``b`` divides ``n`` an odd number of times. A base element that is
    a square changes no sign and is left out.

    An automorphism that fixes the current denominator is skipped. There can
    be more of them than square roots, since a base element belongs to a
    prime factor and not to a root, and the ones before can have fixed the
    denominator already. Until work package 9.2 of milestone 0.10 the
    denominator was multiplied by itself for each of these. An audit of
    ``0.10.0rc4`` found a sum of four roots with a denominator of 258424 bits
    where 127 suffice. The loop goes on after one that is skipped, since a
    later one can still change a sign.
    """
    numerator, denominator = sp.fraction(expression)
    for flip in _automorphisms(denominator):
        changes = flip(denominator)
        if not changes:
            continue
        image = denominator.xreplace(changes)
        numerator = sp.expand(numerator * image)
        denominator = sp.expand(denominator * image)

    return cast(sp.Expr, numerator / denominator)


def _automorphisms(expression: sp.Expr) -> list[Any]:
    """Return the sign changes that ``_cleared`` applies, one per generator.

    Each is a function from an expression to the substitution it makes in
    that expression. SymPy writes the square root of a negative integer as
    ``I`` times a root of a positive one, so every radicand here is positive.
    ``I`` is left in the denominator, and ``cancel`` takes it out, as it did
    before.

    The radicands are sorted, so that the base and the order of the sign
    changes do not depend on the order of a set.
    """
    radicands = sorted(int(root.base) for root in _roots(expression))
    return [_sign_change(b) for b in _coprime_base(radicands) if not _square(b)]


def _square(b: int) -> bool:
    return bool(sp.sqrt(b).is_Integer)


def _roots(expression: sp.Expr) -> set[sp.Expr]:
    return {
        node
        for node in sp.preorder_traversal(expression)
        if node.is_Pow and node.exp == sp.S.Half
    }


def _sign_change(b: int) -> Any:
    """Return the sign change of ``sqrt(b)`` for a base element ``b``."""

    def flip(expression: sp.Expr) -> dict[sp.Expr, sp.Expr]:
        return {
            root: -root
            for root in _roots(expression)
            if _multiplicity(b, int(root.base)) % 2
        }

    return flip


def _multiplicity(b: int, n: int) -> int:
    """Return how often ``b`` divides ``n``."""
    count = 0
    while n % b == 0:
        n //= b
        count += 1
    return count


def _coprime_base(numbers: Iterable[int]) -> list[int]:
    """Return pairwise coprime integers above 1 of which each number is a
    product, with repetition.

    Two elements ``b`` and ``m`` with ``g = gcd(b, m) > 1`` are replaced by
    ``g``, ``b / g`` and ``m / g``, each of which is a product of the next
    base. The product of all pending numbers falls by ``g`` each time, so
    the loop ends.
    """
    base: list[int] = []
    pending = [n for n in numbers if n > 1]
    while pending:
        m = pending.pop()
        for position, b in enumerate(base):
            g = math.gcd(b, m)
            if g > 1:
                del base[position]
                pending.extend(n for n in (g, b // g, m // g) if n > 1)
                break
        else:
            base.append(m)

    return base


def _reduced(expression: sp.Expr) -> sp.Expr:
    """Write each number of the expression in degree two or less, where it is.

    A number stands alone, or as a coefficient of the numerator or the
    denominator over its free symbols. An expression that is not a quotient of
    polynomials in its symbols stays as it is. Every free symbol is a
    generator, so every coefficient is a number.
    """
    symbols = sorted(expression.free_symbols, key=str)
    if not symbols:
        return _number(expression)

    parts = []
    for part in sp.fraction(expression):
        try:
            polynomial = sp.Poly(part, *symbols)
        except PolynomialError:
            return expression
        parts.append(
            sp.Add(
                *(
                    _number(coefficient)
                    * sp.Mul(*(s**k for s, k in zip(symbols, m, strict=True)))
                    for m, coefficient in polynomial.terms()
                )
            )
        )

    return cast(sp.Expr, parts[0] / parts[1])


def _number(value: sp.Expr) -> sp.Expr:
    """Return the number as a root of a factor of degree one or two, if it is.

    The root is taken only when ``_vanishes`` proves the two equal, so a
    reducible polynomial from SymPy cannot lead to a wrong root.
    """
    if _plain(value):
        return value

    z = sp.Dummy("z")
    try:
        polynomial = sp.minimal_polynomial(value, z, polys=True)
    except (NotAlgebraic, NotImplementedError):
        return value

    for factor, _ in polynomial.factor_list()[1]:
        if factor.degree() > 2:
            continue
        for root in sp.roots(factor, multiple=True):
            if _vanishes(value - root):
                return cast(sp.Expr, root)

    return value


def _vanishes(value: sp.Expr) -> bool:
    """Return whether the minimal polynomial of the number is ``z``.

    SymPy returns a multiple of the minimal polynomial, so ``z`` proves that
    the number is zero. Any other answer, and a failure, count as not zero.
    """
    z = sp.Dummy("z")
    try:
        return bool(sp.minimal_polynomial(value, z) == z)
    except (NotAlgebraic, NotImplementedError):  # pragma: no cover
        # value - root is algebraic whenever value is, and minimal_polynomial
        # succeeded on value before this is called.
        return False


def is_zero(value: sp.Expr | Any) -> bool:
    """Return whether the value is zero, clearing denominators first."""
    return bool(canonical(value) == 0)


def agree(left: sp.Expr | Any, right: sp.Expr | Any) -> bool:
    """Return whether two expressions denote the same value."""
    return is_zero(sp.sympify(left) - sp.sympify(right))


def differ(left: sp.Expr | Any, right: sp.Expr | Any) -> bool:
    """Return whether the two values are shown to be different.

    ``False`` means that nothing was shown, and not that the values are equal.
    ``agree`` is not the opposite: two spellings of one number for which the
    normal form finds no common one do not agree, and they do not differ.
    """
    return unproved_pair([(left,), (right,)], ()) is None


def unproved_pair(
    points: Sequence[Sequence[sp.Expr | Any]], image: Sequence[sp.Expr | Any]
) -> tuple[int, int] | None:
    """Return two points not shown to be distinct, for COL-4, or ``None``.

    ``None`` is a proof for the whole collision: there is one choice of the
    parameters at which every coordinate is shown to have a value and every two
    points are shown to differ.

    Until work package 12.1 of milestone 0.10 each pair had its own choice, and
    a coordinate counted unless it was seen to be undefined. Three audits found
    points that were accepted and differ only where one of them is undefined.
    """
    rows = [[sp.sympify(value) for value in point] for point in (*points, image)]
    values = list(dict.fromkeys(value for row in rows for value in row))
    unproved = list(combinations(range(len(points)), 2))
    for chosen in _settings(values):
        known = _shown_values(values, chosen)
        if len(known) < len(values):
            continue
        left = [
            pair
            for pair in combinations(range(len(points)), 2)
            if not _apart(rows[pair[0]], rows[pair[1]], known)
        ]
        if not left:
            return None
        unproved = min(unproved, left, key=len)

    return unproved[0]


def _apart(
    left: Sequence[sp.Expr], right: Sequence[sp.Expr], known: dict[sp.Expr, sp.Expr]
) -> bool:
    """Return whether two points are shown to differ where they are ``known``."""
    return any(_nonzero(known[a] - known[b]) for a, b in zip(left, right, strict=True))


def without_shown_value(values: Iterable[sp.Expr | Any]) -> sp.Expr | None:
    """Return a value that no choice shows to be one, or ``None``.

    COL-4 refuses such a coordinate whatever stands beside it. This is for the
    message, so that it names the coordinate and not two points.
    """
    for value in map(sp.sympify, values):
        if not any(_shown_values([value], chosen) for chosen in _settings([value])):
            return cast(sp.Expr, value)

    return None


def shown_together(
    values: Iterable[sp.Expr | Any], families: Iterable[Sequence[Sequence[Any]]] = ()
) -> bool:
    """Return whether one choice is found at which all values are shown to be one.

    For STEP-6 and the clauses that ask for a unit over ``EX``. A caller that
    needs ``c`` to be other than zero passes ``c`` and ``1/c``. An error of
    SymPy shows nothing, so the answer is ``False`` then.

    ``families`` are the points of collisions, for CHC-8 and FMT-13. Their
    coordinates have values at the choice too, and every two points of one
    collision are shown to differ there.
    """
    collisions = [[[*map(sp.sympify, p)] for p in points] for points in families]
    coordinates = [value for points in collisions for p in points for value in p]
    expressions = list(dict.fromkeys([*map(sp.sympify, values), *coordinates]))
    if not expressions:
        return True

    try:
        return any(
            len(known := _shown_values(expressions, chosen)) == len(expressions)
            and all(
                _apart(left, right, known)
                for points in collisions
                for left, right in combinations(points, 2)
            )
            for chosen in _settings(expressions)
        )
    except Exception:  # noqa: BLE001 - nothing is shown then
        return False


def has_value(value: sp.Expr | Any) -> bool:
    """Return whether the value is not seen to be undefined, for COL-8.

    ``1/z`` has no value if ``z`` is assumed to be zero. The symbols with
    assumptions are given values that satisfy them, and one value at which
    the expression is defined is enough. If no value can be put in, nothing
    is known, and the answer is ``True``.
    """
    expression = sp.sympify(value)
    parts = _free_parts([expression], restricted=True)
    if any(part.is_finite is False for part in parts):
        return False

    found = [_put_in(expression, chosen, {}) for chosen in _choices(parts)]
    known = [number for number in found if number is not None]
    return not known or not all(map(_undefined, known))


SAMPLES = (
    *(sp.Rational(p, q) for p, q in ((7, 3), (11, 5), (17, 7))),
    *(sp.Integer(n) for n in (3, 2, 5, 4)),
    *(sp.Rational(-p, q) for p, q in ((7, 3), (11, 5), (17, 7))),
    *(sp.Integer(-n) for n in (3, 2, 5, 4)),
    *(sp.Integer(n) for n in (1, 9, 0)),
    *(sp.I, -2 * sp.I, 1 + sp.I),
    *(sp.sqrt(2), -sp.sqrt(3), sp.pi, -sp.pi),
)
"""The values ``unproved_pair`` gives to a symbol.

The first two lines are enough for a symbol without assumptions. The others
are for a symbol that can have few values, or none that is rational.
"""

PRECISIONS = (64, 256, 1024)
"""The precisions of the interval arithmetic of ``unproved_pair``, in bits."""

COMBINATIONS = 256
"""Up to this number, all combinations of the values of the parts are tried."""

Tables = dict[Any, list[tuple[tuple[sp.Expr, ...], sp.Expr]]]
"""The arguments and the values that each undefined function has at a choice."""


def _settings(values: Sequence[sp.Expr]) -> Iterator[dict[sp.Expr, sp.Expr]]:
    """Yield the choices at which the values are looked at together.

    First the symbols without assumptions stay as they are. That is enough
    where every value is then decided by the normal form, or is a number.
    Otherwise every part is given a value.
    """
    restricted, parts = (_free_parts(values, restricted=r) for r in (True, False))
    for chosen in _choices(restricted):
        put = [n for value in values if (n := _put_in(value, chosen, {})) is not None]
        if all(map(_plain, put)) or not any(map(_parameters, put)):
            yield chosen
    if parts != restricted:
        yield from _choices(parts)


def _parameters(value: sp.Expr) -> set[Any]:
    """Return the symbols and the undefined functions of the value."""
    return {*value.free_symbols, *(a.func for a in value.atoms(AppliedUndef))}


def _shown_values(
    values: Iterable[sp.Expr], chosen: dict[sp.Expr, sp.Expr]
) -> dict[sp.Expr, sp.Expr]:
    """Return what the values are at the choice, for those shown to have one."""
    tables: Tables = {}
    return {
        value: number
        for value in values
        if (number := _put_in(value, chosen, tables, proved=True)) is not None
        and _has_shown_value(number)
    }


def _free_parts(values: Iterable[sp.Expr], *, restricted: bool) -> list[sp.Expr]:
    """Return the free parts of the values, or those with assumptions only.

    A free part is a symbol, or an undefined function at an argument, such as
    ``f(t)`` or ``f(3)``. Two of the second kind can be one value, and
    ``_value_at`` sees to that.
    """
    parts = set()
    for value in values:
        parts |= value.free_symbols | value.atoms(AppliedUndef)

    return sorted(
        (part for part in parts if not restricted or _restricted(part)),
        key=sp.default_sort_key,
    )


def _restricted(part: sp.Expr) -> bool:
    """Return whether anything but ``commutative`` is assumed of the part."""
    return assumptions(part).keys() != {"commutative"} or not part.is_commutative


def _choices(parts: Sequence[sp.Expr]) -> Iterator[dict[sp.Expr, sp.Expr]]:
    """Yield choices of a value for each part, without a repetition.

    A value has to satisfy what is assumed of the part. ``cos(pi*n/2)`` is
    zero for an odd ``n``, and its value at 2 says nothing. A part for which
    no value is known is left out of the choice.

    The parts take different places of their lists first. Then they take the
    same place, for ``1 - a - b`` where ``a`` and ``b`` can be 0 and 1 only.
    At last all combinations are tried where they are few, since one choice
    has to serve all points. Where they are not few, that is done for the parts
    with the shortest lists, and the others go on taking different places.
    """
    allowed = {
        part: [value for value in SAMPLES if check_assumptions(value, part)]
        for part in parts
    }
    known = [part for part in parts if allowed[part]]
    lists = [allowed[part] for part in known]
    places = [
        tuple(
            values[(start + step * position) % len(values)]
            for position, values in enumerate(lists)
        )
        for step in (1, 0)
        for start in range(len(SAMPLES))
    ]
    few, count = [], 1
    for position in sorted(range(len(lists)), key=lambda p: len(lists[p])):
        count *= len(lists[position])
        if count <= COMBINATIONS:
            few.append(position)
    for start, combination in enumerate(product(*(lists[p] for p in few))):
        taken = dict(zip(few, combination, strict=True))
        places.append(
            tuple(
                taken.get(position, values[(start + position) % len(values)])
                for position, values in enumerate(lists)
            )
        )
    for chosen in dict.fromkeys(places):
        yield dict(zip(known, chosen, strict=True))


def _put_in(
    value: sp.Expr,
    chosen: dict[sp.Expr, sp.Expr],
    tables: Tables,
    *,
    proved: bool = False,
) -> sp.Expr | None:
    """Return the value at the choice, or ``None`` if it cannot be put in.

    It is ``nan`` if a part of the value has no value there. SymPy writes
    ``exp(1/(1 + 1/s))`` at zero as 1, although ``1/s`` has none.

    A number in place of the variable of a derivative or an integral is a
    ``ValueError``, and ``totient(7/3)`` is a ``TypeError``. Such a refusal
    counts before a part without a value, whichever comes first. An undefined
    function that is given no value at its argument is a refusal as well.

    ``tables`` holds the values of the undefined functions. It is filled here,
    and it has to be the same one for all values at one choice.

    With ``proved`` every part has to be shown to have a value before SymPy
    puts it together with the others, and anything else is a refusal. Zero
    times a quotient is zero for SymPy, also where the quotient has no value
    and SymPy does not see that. COL-4 asks for this. COL-8 does not, since a
    part that is not shown to have a value need not be undefined.
    """
    without: list[sp.Expr] = []

    def built(node: Any) -> Any:
        if node.is_Symbol:
            return chosen.get(node, node)
        args = [built(argument) for argument in node.args]
        if isinstance(node, AppliedUndef) and node in chosen and not without:
            if node.free_symbols & _variables(value):
                raise ArithmeticError("The argument is not one value.")
            return _value_at(args, chosen[node], tables.setdefault(node.func, []))
        if all(new is old for new, old in zip(args, node.args, strict=True)):
            return node
        if proved and not all(
            _has_shown_value(a) for a in args if isinstance(a, sp.Expr)
        ):
            raise ArithmeticError("A part is not shown to have a value.")
        made = node.func(*args)
        if isinstance(made, sp.Expr) and made - made != 0:
            without.append(made)
        return made

    try:
        number = built(value)
    except (ArithmeticError, NotImplementedError, TypeError, ValueError):
        return None
    return sp.nan if without else cast(sp.Expr, number)


def _variables(value: sp.Expr) -> set[Any]:
    """Return the symbols over which something is differentiated, integrated or
    summed in the value."""
    return {
        variable
        for node in sp.preorder_traversal(value)
        for variable in getattr(node, "variables", ())
    }


def _value_at(
    arguments: Sequence[Any],
    fresh: sp.Expr,
    table: list[tuple[tuple[sp.Expr, ...], sp.Expr]],
) -> sp.Expr:
    """Return the value of an undefined function at the arguments.

    It is ``fresh`` where the arguments are shown to differ from all in the
    table. Otherwise it is the value of those they may be equal to. If these
    have two values, the arguments cannot be equal to both, and it is not known
    to which. The table then stays the table of a function: arguments with
    different values are always shown to differ.
    """
    if not all(isinstance(a, sp.Expr) and _has_shown_value(a) for a in arguments):
        raise ArithmeticError("An argument is not shown to have a value.")

    near = {
        number: None
        for others, number in table
        if len(others) == len(arguments)
        and not any(_nonzero(a - b) for a, b in zip(arguments, others, strict=True))
    }
    if len(near) > 1:
        raise ArithmeticError("Two values are possible.")

    number = next(iter(near), fresh)
    table.append((tuple(arguments), number))
    return number


def _undefined(value: sp.Expr) -> bool:
    """Return whether the value is seen to be undefined, such as ``oo``.

    ``oo - oo`` is ``nan``, so such a value does not equal itself. The normal
    form can show that a denominator is zero, and it is taken where it is
    cheap.
    """
    if _plain(value):
        value = canonical(value)
    return not agree(value, value)


def _has_shown_value(value: sp.Expr) -> bool:
    """Return whether the value is shown to be a number, or a rational
    function of symbols without assumptions.

    A part with assumptions that is still there has no known value, so
    nothing is shown.
    """
    if _free_parts([value], restricted=True):
        return False
    if _plain(value):
        return not _undefined(value)
    return any(True for _ in _rectangles(value))


def _nonzero(value: sp.Expr) -> bool:
    """Return whether the difference of two shown values is shown not to be
    zero."""
    if _plain(value):
        return not is_zero(value)
    return any(
        part.a > 0 or part.b < 0
        for rectangle in _rectangles(value)
        for part in (rectangle.real, rectangle.imag)
    )


def _rectangles(number: sp.Expr) -> Iterator[Any]:
    """Yield rectangles that hold the number, one for a precision."""
    for precision in PRECISIONS:
        context = MPIntervalContext()
        context.prec = precision
        try:
            yield _enclosure(number, context)
        except (ArithmeticError, NotImplementedError):
            continue


def _enclosure(number: sp.Expr, context: Any) -> Any:
    """Return a bounded rectangle of the complex plane that holds the number.

    The rectangle of every part has to be bounded, and not only the last one.
    The exponential function takes an interval without a lower bound to a
    bounded one, and a pole in its argument would be lost.
    """
    value = _rectangle(number, context)
    if all(
        -context.inf < part.a and part.b < context.inf
        for part in (value.real, value.imag)
    ):
        return value
    raise ArithmeticError("The rectangle is not bounded.")


def _rectangle(number: sp.Expr, context: Any) -> Any:
    """Return a rectangle that holds the number, from those of its parts.

    ``evalf`` of SymPy is not used, not even with ``strict=True``. It takes a
    function such as ``erf`` as correct to the last digit, whatever its
    argument is. ``erf(sin(1)**2 + cos(1)**2 - 1)`` is zero, and ``evalf``
    returns a number near ``-3e-135``.
    """

    def enclosed(argument: sp.Expr) -> Any:
        return _enclosure(argument, context)

    if number.is_Rational:
        return context.mpc(context.mpf(int(number.p)) / int(number.q), 0)
    if number is sp.I:
        return context.mpc(0, 1)
    if number is sp.pi:
        return context.mpc(context.pi, 0)
    if number is sp.E:
        return context.mpc(context.e, 0)
    if number.is_Add:
        return sum(map(enclosed, number.args), context.mpc(0, 0))
    if number.is_Mul:
        return math.prod(map(enclosed, number.args), start=context.mpc(1, 0))
    if isinstance(number, sp.exp):
        return _widened(context.exp(enclosed(number.args[0])), context)
    if isinstance(number, sp.log) and len(number.args) == 1:
        return _logarithm(enclosed(number.args[0]), context)
    if number.is_Pow:
        base, exponent = map(enclosed, number.args)
        if number.exp.is_Integer:
            return base ** int(number.exp)
        power = context.exp(exponent * _logarithm(base, context))
        return _widened(power, context)
    if isinstance(number, sp.CRootOf):
        return _root_enclosure(number, context)
    if isinstance(number, TrigonometricFunction | HyperbolicFunction):
        written = number.rewrite(sp.exp)
        if not written.has(type(number)):
            return enclosed(written)

    raise NotImplementedError(f"No enclosure for {type(number).__name__}.")


def _logarithm(value: Any, context: Any) -> Any:
    """Return the logarithm of a rectangle that does not meet the cut.

    The cut is the negative real axis with zero. A rectangle that lies on the
    negative axis is fine. Any other one that meets the cut is refused, since
    ``mpmath`` 1.3 does not return an interval for all of them: where the axis
    is the upper edge, it returns the bounds ``pi`` and ``-pi`` in this order.
    """
    on_the_axis = value.imag.a == 0 == value.imag.b and value.real.b < 0
    if value.real.a <= 0 and value.imag.a <= 0 <= value.imag.b and not on_the_axis:
        raise ArithmeticError("The rectangle meets the cut of the logarithm.")

    return _widened(context.log(value), context)


def _widened(value: Any, context: Any) -> Any:
    """Return a larger rectangle, by 1024 units in the last place.

    ``mpmath`` 1.3 rounds the bounds of an argument outward, but not the
    quotient it takes the arc tangent of. The imaginary part of
    ``log(3/2 + I)`` is outside of the interval it returns at 80 bits, by
    about one unit. A bound that is exactly zero stays so.
    """
    factor = 1 + context.mpf([-1, 1]) * context.mpf(2) ** (10 - context.prec)
    return context.mpc(value.real * factor, value.imag * factor)


def _root_enclosure(root: sp.Expr, context: Any) -> Any:
    radius = sp.Rational(1, 2**context.prec)
    parts = root.eval_rational(radius, radius).as_real_imag()
    real, imag = (
        context.mpf(int(part.p)) / int(part.q) + context.mpf([-1, 1]) / 2**context.prec
        for part in parts
    )
    return context.mpc(real, 0 if root.is_real else imag)
