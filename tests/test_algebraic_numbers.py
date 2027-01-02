"""MAP-5: no expression of the library holds an ``AlgebraicNumber`` of SymPy.

Such a number holds a root and a polynomial. SymPy finds two of them equal if
their roots are, and its cache returns one for the other. ``prepared`` returns a
right field after a number with the same root and the polynomial ``T - 1`` was
used. SymPy computes with ``1`` for that number. Then ``sqrt(n) + 1`` was read as
``2``, and ``sqrt(n) - 1`` as ``0``.

Each case takes a root of its own. The cache keeps what it has seen first, so a
root that was used before would hide the defect.
"""

from collections.abc import Callable, Iterator

import pytest
import sympy as sp

from kellermap import (
    Collision,
    CompressionStep,
    Dilation,
    ElementaryFactor,
    InvariantError,
    LinearAutomorphism,
    LinearStep,
    PolynomialMap,
    SymmetricLiftStep,
    TranslationStep,
    Transvection,
    VerificationError,
)
from kellermap.bcw import BCWStep, Fresh, UnipotentStep
from kellermap.canonical import agree
from kellermap.reduction import Step

x, y, u, v, t = sp.symbols("x y u v t")
Claims = tuple[Step, Step]


def _primes() -> Iterator[int]:
    prime = 200
    while True:
        prime = int(sp.nextprime(prime))
        yield prime


PRIMES = _primes()


def prepared() -> tuple[sp.Expr, object]:
    """Return a new root and its field, and use a wrong number with that root."""
    root = sp.sqrt(next(PRIMES))
    field = sp.QQ.algebraic_field(sp.AlgebraicNumber(root))
    wrong = sp.AlgebraicNumber((sp.Poly(t - 1, t), root))
    for expression in (wrong - 1, -1 + wrong, wrong + 1, 1 + wrong):
        sp.expand(expression)
        sp.cancel(expression)

    return root, field


def shear(field: object, entry: object, degree: int = 3) -> PolynomialMap:
    """Return ``(x + entry y^degree, y)`` for an element of the field."""
    ring, first, second = sp.ring((x, y), field)
    return PolynomialMap.from_ring(ring, (first + second**degree * entry, second))


def test_the_cache_exchanges_the_numbers() -> None:
    """What the cases below rest on. The element is not ``2``, and the way through
    its expression makes it ``2``."""
    _, field = prepared()
    entry = field.unit + field.one

    assert entry != field.from_sympy(sp.Integer(2))
    assert field.from_sympy(field.to_sympy(entry)) == field.from_sympy(sp.Integer(2))


# --------------------------------------------------------------------------
# A step with a wrong target
# --------------------------------------------------------------------------


def translation(root: sp.Expr, field: object) -> Claims:
    F = shear(field, field.one)
    right = TranslationStep.build(F, (root + 1, 0))
    other = TranslationStep.build(F, (2, 0))
    return right, TranslationStep(F, other.target, (root + 1, 0))


def coefficient(root: sp.Expr, field: object) -> Claims:
    F, slots = shear(field, field.one, 4), (Fresh(y**2, u), Fresh(y**2, v))
    right = BCWStep.build(F, 0, *slots, coefficient=root + 1)
    other = BCWStep.build(F, 0, *slots, coefficient=sp.Integer(2))
    return right, BCWStep(F, other.target, 0, *slots, coefficient=root + 1)


def factor(root: sp.Expr, field: object) -> Claims:
    F = shear(field, field.one, 4)
    slots = Fresh((root + 1) * y**2, u), Fresh(y**2, v)
    right = BCWStep.build(F, 0, *slots)
    other = BCWStep.build(F, 0, Fresh(2 * y**2, u), slots[1])
    return right, BCWStep(F, other.target, 0, *slots)


def unipotent(root: sp.Expr, field: object) -> Claims:
    F = shear(field, field.unit + field.one)
    other = UnipotentStep.build(shear(field, field.one * 2))
    return UnipotentStep.build(F), UnipotentStep(F, other.target, other.variables)


def lift(root: sp.Expr, field: object) -> Claims:
    F = shear(field, field.unit + field.one)
    other = SymmetricLiftStep.build(shear(field, field.one * 2))
    return (
        SymmetricLiftStep.build(F),
        SymmetricLiftStep(F, other.target, other.variables),
    )


def compression(root: sp.Expr, field: object) -> Claims:
    """``F`` fixes each point of the line through ``(1, 0)``, and not of the one
    through ``(1, root - 1)``."""
    F = shear(field, field.one)
    ring, generator = sp.ring((u,), field)
    line = PolynomialMap.from_ring(ring, (generator,))
    return (
        CompressionStep(F, line, ((root - 1, 0),), (u,)),
        CompressionStep(F, line, ((1, root - 1),), (u,)),
    )


@pytest.mark.parametrize(
    ("claims", "obligation"),
    [
        (translation, "TRA-1"),
        (coefficient, "BCW-1"),
        (factor, "BCW-1"),
        (unipotent, "UNI-1"),
        (lift, "SYM-1"),
        (compression, "CHC-1"),
    ],
)
def test_MAP5_a_wrong_number_does_not_verify_a_step(  # noqa: N802
    claims: Callable[[sp.Expr, object], Claims], obligation: str
) -> None:
    """Each wrong target is the right one for the number of the cache. The first
    step is the control, with the right target."""
    right, wrong = claims(*prepared())

    right.verify()
    with pytest.raises(VerificationError, match=rf"\[{obligation}\]"):
        wrong.verify()


# --------------------------------------------------------------------------
# Values, matrices and expressions
# --------------------------------------------------------------------------


def field_ring(field: object) -> object:
    """Return the ring in ``x`` and ``y``."""
    return sp.ring((x, y), field)[0]


def test_MAP5_a_matrix_keeps_its_entry() -> None:  # noqa: N802
    """The entry was ``0``, and the normalization stopped under LIN-6."""
    root, field = prepared()
    linear = LinearAutomorphism((Transvection(field_ring(field), 0, 1, root - 1),))
    assert agree(linear.matrix(field_ring(field))[0, 1], root - 1)

    step = LinearStep.normalize(shear(field, field.unit - field.one, 1))
    step.verify()
    assert step.target.components == (x, y)


def test_MAP5_a_value_is_the_value_of_the_argument() -> None:  # noqa: N802
    """The argument is given with a number. SymPy reads ``0`` from the sum."""
    root, field = prepared()
    given = sp.AlgebraicNumber(root) - 1
    F = shear(field, field.one)
    assert agree(F(0, given)[0], (root - 1) ** 3)

    # Over QQ the argument is outside the domain and is substituted.
    value = PolynomialMap((x, y), (x + y**3, y))(0, given)
    assert agree(value[0], (root - 1) ** 3)
    assert not value.atoms(sp.AlgebraicNumber)


def test_MAP5_data_with_a_number_is_read_by_its_root() -> None:  # noqa: N802
    """The caller gives the number. Over a field and over ``EX`` its root is read."""
    root, field = prepared()
    given = sp.AlgebraicNumber(root) - 1

    F = PolynomialMap((x, y), (x + given * y, y))
    assert agree(F.components[0].coeff(y), root - 1)

    ring, generator = sp.ring((u,), field)
    line = PolynomialMap.from_ring(ring, (generator,))
    step = CompressionStep(shear(field, field.one), line, ((given, 0),), (u,))
    step.verify()

    over_EX = field_ring(sp.EX)  # noqa: N806
    for data in (
        Transvection(over_EX, 0, 1, given).coefficient,
        Dilation(over_EX, 0, given).coefficient,
        ElementaryFactor(over_EX, 0, given * y).polynomial.as_expr().coeff(y),
    ):
        assert not data.atoms(sp.AlgebraicNumber)
        assert agree(data, root - 1)


@pytest.mark.parametrize(
    "field",
    [
        sp.QQ.cyclotomic_field(5),
        sp.QQ.algebraic_field(sp.AlgebraicNumber(sp.sqrt(2)) + 1),
        sp.QQ.algebraic_field(sp.sqrt(2), sp.sqrt(3)),
    ],
    ids=str,
)
@pytest.mark.parametrize("level", ["field", "polynomials", "fractions"])
def test_MAP5_no_expression_holds_a_number(field: object, level: str) -> None:  # noqa: N802
    """The ring of the map equals the ring it was given, and has its elements."""
    domain = {
        "field": field,
        "polynomials": field[t],
        "fractions": field.frac_field(t),
    }[level]
    entry = domain.convert_from(field.unit + field.one, field)
    F = shear(domain, entry)
    assert F.ring.domain == domain
    assert hash(F.ring.domain) == hash(domain)
    assert shear(F.ring.domain, entry) == F

    value = field.to_sympy(field.unit + field.one)
    step = TranslationStep.build(F, (value, 0))
    step.verify()
    for expression in (*F.components, *F.compose(F).components, *F(t, 2), *step.shift):
        assert not expression.atoms(sp.AlgebraicNumber)
    assert agree(step.shift[0], value)
    assert agree(F.components[0].coeff(y**3), value)


def test_MAP5_a_ring_over_ex_does_not_bring_a_number() -> None:  # noqa: N802
    """The sum that the caller made can be wrong already, so it is refused. The
    constructor from expressions reads the number by its root."""
    root = sp.sqrt(next(PRIMES))
    number = sp.AlgebraicNumber(root)
    for entry in (number, number - 1, sp.pi * number):
        with pytest.raises(InvariantError, match=r"\[MAP-5\] .* AlgebraicNumber"):
            shear(sp.EX, sp.EX(entry))
        ring, _, second = sp.ring((x, y), sp.EX)
        with pytest.raises(InvariantError, match=r"\[MAP-5\] .* AlgebraicNumber"):
            ElementaryFactor(ring, 0, second * sp.EX(entry))

    F = PolynomialMap((x, y), (x + sp.pi * number * y, y))
    assert F.ring.domain.is_EX
    assert agree(F.components[0].coeff(y), sp.pi * root)
    shear(sp.EX, sp.EX(sp.pi * root))


def test_MAP5_a_collision_is_found_over_a_right_field() -> None:  # noqa: N802
    """The control: what is true stays accepted beside the wrong number."""
    root, field = prepared()
    ring, first, second = sp.ring((x, y), field)
    F = PolynomialMap.from_ring(ring, (first**2 - first * field.unit, second))
    Collision.at(F, ((0, 0), (root, 0))).verify(F)
    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Collision.at(F, ((0, 0), (1, 0)))
