"""STEP-6, RED-9 and FMT-13: over ``EX``, what a step says has to be about something.

An element of ``EX`` is an expression. ``hidden`` is zero, and SymPy does not see
it, so ``EX`` divides by it. ``e`` is zero or one, so ``e`` and ``1 - e`` are
units at different values and at no common one.
"""

from collections.abc import Callable
from itertools import permutations

import pytest
import sympy as sp

from kellermap import (
    Certificate,
    Collision,
    CompressionStep,
    DescentStep,
    Dilation,
    ElementaryAutomorphism,
    ElementaryFactor,
    InvariantError,
    LinearAutomorphism,
    LinearStep,
    PolynomialMap,
    Reduction,
    SymmetricLiftStep,
    TranslationStep,
    Transposition,
    Transvection,
    VerificationError,
    collision_hull,
)
from kellermap.bcw import (
    BCWStep,
    Carried,
    Fresh,
    HomogenizationStep,
    UnipotentStep,
)
from kellermap.canonical import shown_together
from kellermap.reduction import Provenance, Step
from kellermap.search import conjugate

x, y, u, v, w, t = sp.symbols("x y u v w t")
hidden = sp.sin(1) ** 2 + sp.cos(1) ** 2 - 1
e = sp.Symbol("e", integer=True, nonnegative=True, prime=False, composite=False)

RING, X, Y = sp.ring((x, y), sp.EX)


def over_EX(*components: sp.Expr) -> PolynomialMap:  # noqa: N802
    """Return the map in ``x`` and ``y`` over ``EX``, whatever it holds."""
    return PolynomialMap.from_ring(
        RING, tuple(RING.from_expr(sp.sympify(c)) for c in components)
    )


def scaling(*entries: sp.Expr) -> LinearAutomorphism:
    """Return the diagonal with ``entries``."""
    return LinearAutomorphism(Dilation(RING, i, c) for i, c in enumerate(entries))


def test_hidden_is_zero_and_EX_does_not_see_it() -> None:  # noqa: N802
    """What the cases below rest on."""
    assert sp.trigsimp(hidden) == 0
    assert sp.EX(hidden) != sp.EX.zero
    assert sp.EX(hidden) * (1 / sp.EX(hidden)) == sp.EX.one
    assert [n for n in range(-3, 10) if e.subs(e, n) == n and _allowed(n)] == [0, 1]


def _allowed(number: int) -> bool:
    n = sp.Integer(number)
    return bool(n.is_nonnegative and not n.is_prime and not n.is_composite)


# --------------------------------------------------------------------------
# A unit over EX, FAC-1
# --------------------------------------------------------------------------


UNITS = (sp.pi, sp.sqrt(2), sp.sin(1), sp.exp(t), t, 1 / (t - 1), e, 1 - e)
"""Elements that have a value other than zero somewhere."""

NO_UNITS = (hidden, 1 / hidden, sp.pi * hidden, sp.erf(1), e * (1 - e))
"""The third is zero as well. The fourth is a unit, and nothing here shows it.
The last is zero for both values of ``e``."""


@pytest.mark.parametrize("value", UNITS)
def test_FAC1_a_shown_unit_is_a_unit(value: sp.Expr) -> None:  # noqa: N802
    factor = Dilation(RING, 0, value)
    assert factor.inverse().inverse() == factor

    matrix = [[0, value], [1, sp.pi]]
    factored = LinearAutomorphism.factorize(RING, matrix)
    assert all(
        sp.EX(a) == sp.EX(b)
        for a, b in zip(factored.matrix(), sp.Matrix(matrix), strict=True)
    )
    conjugate(over_EX(x + y**2, y), (value, 1))


@pytest.mark.parametrize("value", NO_UNITS)
def test_FAC1_an_expression_that_may_be_zero_is_no_unit(  # noqa: N802
    value: sp.Expr,
) -> None:
    with pytest.raises(ValueError, match=r"not shown to be a unit.*FAC-1"):
        Dilation(RING, 0, value)
    with pytest.raises(ValueError, match="No unit pivot .* over EX a unit"):
        LinearAutomorphism.factorize(RING, [[value, 0], [0, 1]])
    with pytest.raises(ValueError, match="does not factor over EX"):
        LinearStep.normalize(over_EX(x * value, y))
    with pytest.raises(ValueError, match="not shown to be units of EX"):
        conjugate(over_EX(x + y**2, y), (value, 1))


def test_FAC1_another_entry_of_the_column_is_the_pivot() -> None:  # noqa: N802
    """The first entry is passed over and not divided by."""
    matrix = sp.Matrix([[hidden, 1], [1, 0]])
    factored = LinearAutomorphism.factorize(RING, matrix)
    assert factored.matrix() == matrix


def test_FAC1_the_factors_are_units_at_one_choice() -> None:  # noqa: N802
    """Each of them is one alone. The product is ``e (1 - e)``, which is zero."""
    for entries in ((e, e), (1 - e, 1 - e), (e, sp.pi)):
        scaling(*entries)
    with pytest.raises(ValueError, match=r"not shown to be invertible together"):
        scaling(e, 1 - e)
    with pytest.raises(ValueError, match="not shown to be units"):
        conjugate(over_EX(x, y), (e, 1 - e))

    # A coefficient of a transvection takes part, and a transposition has none.
    swap = Transposition(RING, 0, 1)
    LinearAutomorphism((swap, Dilation(RING, 0, e), Transvection(RING, 0, 1, 1 / e)))
    with pytest.raises(ValueError, match="together"):
        LinearAutomorphism(
            (swap, Dilation(RING, 0, e), Transvection(RING, 0, 1, 1 / (1 - e)))
        )


def test_an_error_of_sympy_shows_no_value(monkeypatch: pytest.MonkeyPatch) -> None:
    def stops(*_: object) -> None:
        raise RuntimeError

    assert shown_together((sp.pi, 1 / sp.pi))
    monkeypatch.setattr("kellermap.canonical._shown_values", stops)
    assert not shown_together((sp.pi, 1 / sp.pi))
    assert shown_together(())


# --------------------------------------------------------------------------
# STEP-6
# --------------------------------------------------------------------------


def translation(source: sp.Expr, data: sp.Expr) -> Step:
    return TranslationStep.build(over_EX(x + source * y**2, y), (data, 0))


def linear(source: sp.Expr, data: sp.Expr) -> Step:
    shear = LinearAutomorphism((Transvection(RING, 0, 1, data),))
    return LinearStep.build(over_EX(x + source * y**2, y), shear)


def bcw_factor(source: sp.Expr, data: sp.Expr) -> Step:
    F = over_EX(x + source * x**2 * y**2, y)  # noqa: N806
    return BCWStep.build(F, 0, Fresh(data * x**2, u), Fresh(y**2, v))


def bcw_constant(source: sp.Expr, data: sp.Expr) -> Step:
    F = over_EX(x + source * x**2 * y**2, y)  # noqa: N806
    return BCWStep.build(F, 0, Fresh(x**2, u), Fresh(y**2, v), coefficient=data)


def bcw_carried(source: sp.Expr, data: sp.Expr) -> Step:
    F = over_EX(x + source * y**2, y + data)  # noqa: N806
    return BCWStep.build(F, 0, Carried(1), Fresh(y**2, v), 0)


def descent(source: sp.Expr, data: sp.Expr) -> Step:
    F = over_EX(x + source * y**2, y)  # noqa: N806
    change = ElementaryAutomorphism((ElementaryFactor(RING, 0, data * y),))
    return DescentStep(F, 0, change, ElementaryAutomorphism(()))


def descent_right(source: sp.Expr, data: sp.Expr) -> Step:
    F = over_EX(x + source * y**2, y)  # noqa: N806
    change = ElementaryAutomorphism((ElementaryFactor(RING, 0, data * y),))
    return DescentStep(F, 0, ElementaryAutomorphism(()), change)


def compression(source: sp.Expr, data: sp.Expr) -> Step:
    F = over_EX(x + source * y**3, y)  # noqa: N806
    ring, generator = sp.ring((u,), sp.EX)
    target = PolynomialMap.from_ring(ring, (generator,))
    return CompressionStep(F, target, ((data, 0),), (u,))


WITH_DATA: tuple[Callable[[sp.Expr, sp.Expr], Step], ...] = (
    translation,
    linear,
    bcw_factor,
    bcw_constant,
    bcw_carried,
    descent,
    descent_right,
    compression,
)


@pytest.mark.parametrize("build", WITH_DATA)
def test_STEP6_the_data_have_values(  # noqa: N802
    build: Callable[[sp.Expr, sp.Expr], Step],
) -> None:
    """``1/hidden`` is ``1/0``. The identity of the step holds all the same."""
    for data in (sp.pi, sp.sqrt(2), 1 / t, e, 1 / e):
        build(sp.pi, data).verify()

    # Two constructors ask for units, and there the data come no further.
    messages = {
        linear: "The factors are not shown to be invertible",
        compression: r"\[CHC-2\] .* not shown to be linearly",
    }
    expected = messages.get(build, r"\[STEP-6\] The expression ")
    with pytest.raises((ValueError, VerificationError), match=expected):
        build(sp.pi, 1 / hidden).verify()


@pytest.mark.parametrize("build", WITH_DATA)
def test_STEP6_the_data_and_the_maps_have_values_together(  # noqa: N802
    build: Callable[[sp.Expr, sp.Expr], Step],
) -> None:
    """There is no map at ``e = 1``, and nothing to divide by at ``e = 0``."""
    build(1 / (1 - e), sp.pi).verify()
    build(sp.pi, 1 / e).verify()
    with pytest.raises(VerificationError, match=r"\[STEP-6\]"):
        build(1 / (1 - e), 1 / e).verify()


def test_STEP6_the_inverse_has_a_value() -> None:  # noqa: N802
    """The coefficients of the maps have values at ``e = 0``. The inverses of the
    scaling and of the basis have none there."""
    F = over_EX(x + y**3 / (1 - e), y)  # noqa: N806
    LinearStep.build(F, scaling(1, 1 - e)).verify()
    with pytest.raises(VerificationError, match=r"\[STEP-6\] No choice"):
        LinearStep.build(F, scaling(1, e)).verify()

    compression(1 / (1 - e), 1 - e).verify()
    with pytest.raises(VerificationError, match=r"\[STEP-6\] No choice"):
        compression(1 / (1 - e), e).verify()


ONLY_MAPS: tuple[Callable[[PolynomialMap], Step], ...] = (
    UnipotentStep.build,
    HomogenizationStep.build,
    SymmetricLiftStep.build,
)


@pytest.mark.parametrize("build", ONLY_MAPS)
def test_STEP6_the_maps_have_values(  # noqa: N802
    build: Callable[[PolynomialMap], Step],
) -> None:
    build(over_EX(x + sp.pi * y**3, y)).verify()
    build(over_EX(x + y**3 / e, y)).verify()
    with pytest.raises(VerificationError, match=r"\[STEP-6\] The expression 1/"):
        build(over_EX(x + y**3 / hidden, y)).verify()


def test_STEP6_the_target_has_values() -> None:  # noqa: N802
    """The shift takes the constant without a value out of the source."""
    F = over_EX(x + 1 / hidden, y)  # noqa: N806
    step = TranslationStep.normalize(F)
    assert step.target == over_EX(x, y)
    with pytest.raises(VerificationError, match=r"\[STEP-6\]"):
        step.verify()


def test_STEP6_is_not_asked_outside_EX() -> None:  # noqa: N802
    """In a field of fractions ``e`` is an indeterminate, as COL-9 says."""
    F = PolynomialMap((x, y), (x + y**3 / (1 - e), y))  # noqa: N806
    assert F.ring.domain != sp.EX
    step = LinearStep.build(F, LinearAutomorphism((Dilation(F.ring, 1, e),)))
    step.verify()
    Reduction((step, step.build(step.target, step.transformation))).verify()


def test_LIN6_the_linear_part_is_shown_to_be_invertible() -> None:  # noqa: N802
    """The transformation is one that can be built, and the source is not."""
    F = over_EX(hidden * x, y)  # noqa: N806
    step = LinearStep(F, F, LinearAutomorphism(()), normalizing=True)
    with pytest.raises(VerificationError, match=r"\[LIN-6\] .* not a unit of EX"):
        step.verify()


# --------------------------------------------------------------------------
# RED-9
# --------------------------------------------------------------------------


def test_RED9_the_steps_have_values_together() -> None:  # noqa: N802
    """The chain went from determinant one to ``e (1 - e)``, which is zero."""
    first = LinearStep.build(over_EX(x + y**3, y), scaling(e))
    second = LinearStep.build(first.target, scaling(1 - e))
    assert first.source.determinant() == 1
    assert {second.target.determinant().subs(e, n) for n in (0, 1)} == {0}

    first.verify()
    second.verify()
    with pytest.raises(VerificationError, match=r"\[RED-9\] No choice") as failure:
        Reduction((first, second)).verify()
    assert failure.value.step is None

    Reduction((first, LinearStep.build(first.target, scaling(sp.pi)))).verify()


class Unchanged:
    """A step of a caller, which leaves the map alone."""

    provenance = Provenance.SUPPLIED
    filtration_level = 1

    def __init__(self, source: PolynomialMap) -> None:
        self.source = self.target = source

    def verify(self) -> None:
        """Check nothing."""

    def transport(self, collision: Collision) -> Collision:
        return collision


def test_RED9_looks_at_the_maps_of_a_step_of_a_caller() -> None:  # noqa: N802
    Reduction((Unchanged(over_EX(x + y / t, y)),)).verify()
    with pytest.raises(VerificationError, match=r"\[RED-9\] .* of the chain is not"):
        Reduction((Unchanged(over_EX(x + y / hidden, y)),)).verify()


# --------------------------------------------------------------------------
# CHC-2 and CHC-8
# --------------------------------------------------------------------------


def test_CHC2_the_vectors_are_shown_to_be_independent() -> None:  # noqa: N802
    """The second row leaves ``hidden`` for a pivot, or a pivot at ``e = 1``
    beside one at ``e = 0``."""
    F = over_EX(x + sp.pi * y**3, y)  # noqa: N806

    def step(*basis: tuple[sp.Expr | int, sp.Expr | int]) -> CompressionStep:
        return CompressionStep(F, F, basis, (u, v))

    step((1, 1), (1, 1 + sp.pi))
    step((e, 0), (0, e))
    step((1, 1 / e), (0, 1))
    for basis in (
        ((1, 1), (1, 1 + hidden)),
        ((e, 0), (0, 1 - e)),
        ((1, 1 / hidden), (0, 1)),
    ):
        with pytest.raises(InvariantError, match=r"\[CHC-2\] .* independent: no"):
            step(*basis)


def test_CHC8_a_dimension_is_shown_or_there_is_none() -> None:  # noqa: N802
    """The points are ``(b, s)`` and ``(b, -s)``. The hull is the line of ``y``
    for ``b = 0`` and the plane otherwise."""
    F = over_EX(x, y - sp.pi * y**3)  # noqa: N806
    s = 1 / sp.sqrt(sp.pi)
    for b, dimension in ((0, 1), (1, 2), (sp.pi, 2), (e, 2)):
        pair = Collision.at(F, ((b, s), (b, -s)))
        assert collision_hull(F, pair)[1] == (dimension, dimension)

    pair = Collision.at(F, ((hidden, s), (hidden, -s)))
    with pytest.raises(VerificationError, match=r"\[CHC-8\] The dimension .* shown"):
        collision_hull(F, pair)


def test_CHC8_the_map_and_the_points_have_values_with_the_pivots() -> None:  # noqa: N802
    """The first pivot is ``e``. At ``e = 0`` the hull is a line, and at
    ``e = 1`` the map has no value, or the points have none."""
    s = 1 / sp.sqrt(sp.pi)
    points = ((e, s), (e, -s))
    for factor in (sp.pi, 1 / e, 1 / (1 - e)):
        F = over_EX(x + factor * x * y**2, y - sp.pi * y**3)  # noqa: N806
        pair = Collision.at(F, points)
        if factor.subs(e, 1).is_finite:
            assert collision_hull(F, pair)[1] == (2, 2)
            continue
        with pytest.raises(VerificationError, match=r"\[CHC-8\]"):
            collision_hull(F, pair)

    space = sp.symbols("x y w")
    G = PolynomialMap(space, (x, y - sp.pi * y**3, w))  # noqa: N806
    assert G.ring.domain == sp.EX
    pair = Collision.at(G, ((e, s, 1 / e), (e, -s, 1 / e)))
    assert collision_hull(G, pair)[1] == (2, 2)
    pair = Collision.at(G, ((e, s, 1 / (1 - e)), (e, -s, 1 / (1 - e))))
    with pytest.raises(VerificationError, match=r"\[CHC-8\]"):
        collision_hull(G, pair)


PLANE = over_EX(x - x**3 / (1 + e + e**2), y - x**2 * y / (1 + e) ** 2)
"""``(1, 0)``, ``(e, 0)`` and ``(-1 - e, c)`` have one image for every ``c``."""


def test_CHC8_the_points_differ_where_the_hull_has_its_dimension() -> None:  # noqa: N802
    """At ``e = 0`` the points span a line. At ``e = 1`` they span the plane, and
    two of them are one point."""
    pair = Collision.at(PLANE, ((1, 0), (e, 0), (-1 - e, e)))
    pair.verify(PLANE)
    with pytest.raises(VerificationError, match=r"\[CHC-8\] .* the points differ"):
        collision_hull(PLANE, pair)

    line = over_EX(x - x**3, y - x**2 * y)
    fixed = Collision.at(line, ((1, 0), (0, 0), (-1, 0)))
    assert collision_hull(line, fixed)[1] == (1, 1)


@pytest.mark.parametrize("order", list(permutations(range(3))), ids=str)
@pytest.mark.parametrize("last", [1, 1 - e])
def test_CHC8_a_second_order_of_the_points_is_tried(  # noqa: N802
    order: tuple[int, ...], last: sp.Expr | int
) -> None:
    """With ``(e, 0)`` first the pivot is ``e``, and the points differ at
    ``e = 0`` only. With ``(1, 0)`` first there is a choice."""
    points = ((1, 0), (e, 0), (-1 - e, last))
    pair = Collision.at(PLANE, tuple(points[index] for index in order))
    basis, dimensions = collision_hull(PLANE, pair)
    assert dimensions == (2, 2)
    assert basis == ((1, 0), (0, 1))


# --------------------------------------------------------------------------
# FMT-13
# --------------------------------------------------------------------------

r = sp.Symbol("r", real=True)
positive, negative = sp.Abs(r) + r, sp.Abs(r) - r
"""The product is zero. The first is not zero for ``r > 0``, the other for
``r < 0``."""


def test_FMT13_the_chain_and_a_collision_have_values_together() -> None:  # noqa: N802
    """The source is the identity, and the step is an invertible scaling. The
    points are a collision of the target where the scaling is by zero."""
    step = LinearStep.build(over_EX(x, y), scaling(positive))
    chain = Reduction((step,))
    chain.verify()
    pair = Collision.at(step.target, ((0, 0), (negative, 0)))
    pair.verify(step.target)

    with pytest.raises(VerificationError, match=r"\[FMT-13\]") as failure:
        Certificate(chain, ((1, pair),)).verify()
    assert failure.value.step is None
    assert failure.value.location is None

    Certificate(step.target, ((0, pair),)).verify()
    step = LinearStep.build(over_EX(x**2, y), scaling(positive))
    pair = Collision.at(step.target, ((negative + 1, 0), (-negative - 1, 0)))
    Certificate(Reduction((step,)), ((1, pair),)).verify()


def test_FMT13_two_collisions_have_values_together() -> None:  # noqa: N802
    """Each of them is one, for another sign of ``r``."""
    F = over_EX(sp.pi * x**2, y)  # noqa: N806
    first, second = (
        Collision.at(F, ((value, 0), (-value, 0))) for value in (positive, negative)
    )
    for pair in (first, second):
        Certificate(F, ((0, pair),)).verify()
    Certificate(F, ((0, first), (0, first))).verify()
    with pytest.raises(VerificationError, match=r"\[FMT-13\]"):
        Certificate(F, ((0, first), (0, second))).verify()


def test_FMT13_a_single_map_has_values() -> None:  # noqa: N802
    Certificate(over_EX(x + y / e, y)).verify()
    with pytest.raises(VerificationError, match=r"\[FMT-13\]"):
        Certificate(over_EX(x + y / hidden, y)).verify()


def test_FMT13_is_not_asked_outside_EX() -> None:  # noqa: N802
    """In ``ZZ[r]`` and its like a parameter is an indeterminate."""
    F = PolynomialMap((x, y), (x**2, y))  # noqa: N806
    assert F.ring.domain == sp.ZZ
    pairs = tuple(
        (0, Collision.at(F, ((value, 0), (-value, 0)))) for value in (e, 1 - e)
    )
    Certificate(F, pairs).verify()
