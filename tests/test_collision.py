"""Collisions: the evidence that a map is not injective.

Two things are checked. The constructor invariants, so that a ``Collision``
object with coinciding points does not come into existence at all. And the
three obligations COL-1 to COL-3 of ``docs/contracts.md`` that ``verify``
checks against a map.

The regression part at the end works with Alpoege's counterexample, so that the
type is exercised once on the object it exists for.
"""

from collections.abc import Callable
from itertools import combinations, permutations

import pytest
import sympy as sp

from kellermap import Collision, InvariantError, PolynomialMap, VerificationError
from kellermap.canonical import COMBINATIONS, SAMPLES, _put_in

from .roots import kept

x, y = sp.symbols("x y")

# F(x, y) = (x^2, y) identifies (1, 0) and (-1, 0).
SQUARE = PolynomialMap((x, y), (x**2, y))

POINTS = ((1, 0), (-1, 0))
IMAGE = (1, 0)


@pytest.fixture
def collision() -> Collision:
    return Collision(POINTS, IMAGE)


# --------------------------------------------------------------------------
# Construction
# --------------------------------------------------------------------------


def test_coordinates_are_sympified(collision: Collision) -> None:
    """Python numbers come back out as SymPy expressions."""
    assert collision.points == (
        (sp.Integer(1), sp.Integer(0)),
        (-sp.Integer(1), sp.Integer(0)),
    )
    assert all(isinstance(c, sp.Expr) for point in collision.points for c in point)


def test_dimension_and_length(collision: Collision) -> None:
    assert collision.dimension == 2
    assert len(collision) == 2


def test_rationals_survive_construction() -> None:
    """Exact arithmetic, with no floating point on the way."""
    points = ((sp.Rational(-1, 4), 0), (sp.Rational(1, 4), 0))
    assert Collision(points, (0, 0)).points[0][0] == sp.Rational(-1, 4)


def test_one_point_is_not_a_collision() -> None:
    with pytest.raises(ValueError, match="at least two points"):
        Collision((POINTS[0],), IMAGE)


def test_points_must_be_distinct() -> None:
    with pytest.raises(ValueError, match="distinct points"):
        Collision((POINTS[0], POINTS[0]), IMAGE)


def test_distinctness_compares_values_not_syntax() -> None:
    """(1/2, 0) and (2/4, 0) are one point, written differently."""
    with pytest.raises(ValueError, match="distinct points"):
        Collision(
            ((sp.Rational(1, 2), 0), (sp.Rational(2, 4), sp.Integer(0))),
            (0, 0),
        )


def test_points_must_have_equal_length() -> None:
    with pytest.raises(ValueError, match="same number of coordinates"):
        Collision(((1, 0), (-1, 0, 0)), IMAGE)


def test_image_must_have_the_same_length() -> None:
    with pytest.raises(ValueError, match="same number of coordinates"):
        Collision(POINTS, (1, 0, 0))


def test_a_point_must_be_iterable() -> None:
    """A single expression is not a point, even if it were iterable."""
    with pytest.raises(TypeError, match="iterable of coordinates"):
        Collision((sp.Integer(1), sp.Integer(-1)), IMAGE)


def test_a_point_needs_a_coordinate() -> None:
    with pytest.raises(ValueError, match="at least one coordinate"):
        Collision(((), ()), ())


def test_at_needs_points() -> None:
    with pytest.raises(ValueError, match="got none"):
        Collision.at(SQUARE, ())


def test_repr_names_the_points(collision: Collision) -> None:
    assert "Collision(points=" in repr(collision)
    assert "image=" in repr(collision)


def test_a_coordinate_that_cannot_be_sympified() -> None:
    with pytest.raises(TypeError, match="not a SymPy expression"):
        Collision(((1, 0), (-1, object())), IMAGE)


def test_coordinates_must_be_expressions() -> None:
    with pytest.raises(TypeError, match="not a SymPy expression"):
        Collision(((1, 0), (-1, [])), IMAGE)


# --------------------------------------------------------------------------
# COL-1 to COL-3
# --------------------------------------------------------------------------


def test_verify_accepts_a_genuine_collision(collision: Collision) -> None:
    assert collision.verify(SQUARE) is None


def test_COL1_dimension_mismatch(collision: Collision) -> None:  # noqa: N802
    z = sp.Symbol("z")
    three_dimensional = PolynomialMap((x, y, z), (x**2, y, z))

    with pytest.raises(VerificationError) as failure:
        collision.verify(three_dimensional)

    assert failure.value.obligation == "COL-1"
    assert failure.value.step is None


def test_COL2_a_coordinate_carrying_a_variable_of_the_map() -> None:  # noqa: N802
    """Otherwise evaluation would substitute the point into itself."""
    suspect = Collision(((x, 0), (-x, 0)), (x**2, 0))

    with pytest.raises(VerificationError) as failure:
        suspect.verify(SQUARE)

    assert failure.value.obligation == "COL-2"


def test_COL2_allows_a_coefficient_parameter() -> None:  # noqa: N802
    """A parameter of the coefficient domain is not a variable."""
    T = sp.Symbol("T")
    scaled = PolynomialMap((x, y), (x**2, T * y))
    parametric = Collision(((T, 0), (-T, 0)), (T**2, 0))

    assert parametric.verify(scaled) is None


def test_COL3_wrong_image(collision: Collision) -> None:  # noqa: N802
    wrong = Collision(POINTS, (0, 0))

    with pytest.raises(VerificationError) as failure:
        wrong.verify(SQUARE)

    assert failure.value.obligation == "COL-3"
    assert "coordinates [0]" in str(failure.value)


def test_COL3_points_that_do_not_collide() -> None:  # noqa: N802
    """Two distinct points with distinct images."""
    apart = Collision(((1, 0), (1, 1)), (1, 0))

    with pytest.raises(VerificationError) as failure:
        apart.verify(SQUARE)

    assert failure.value.obligation == "COL-3"


def test_the_error_names_its_obligation(collision: Collision) -> None:
    """The identifier is in the message and not only in the attribute."""
    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Collision(POINTS, (0, 0)).verify(SQUARE)


def test_located_at_attaches_a_step_index() -> None:
    original = VerificationError("COL-3", "something failed")
    located = original.located_at(4)

    assert located.obligation == "COL-3"
    assert located.step == 4
    assert "in step 4" in str(located)
    assert original.step is None


# --------------------------------------------------------------------------
# COL-8
# --------------------------------------------------------------------------

# The map x + 10^20 over ZZ is injective, with the inverse x - 10^20. An audit
# of 0.10.0rc3 found that Collision.at accepted it at 0.25 and 0.5, because
# both images round to 10^20.
SHIFT = PolynomialMap((x,), (x + 10**20,))

ROUNDED_PAIRS = [
    pytest.param(SHIFT, (0.25,), (0.5,), id="large shift"),
    pytest.param(
        PolynomialMap((x,), (x + 1,)),
        (sp.Float("1e-30"),),
        (sp.Float("2e-30"),),
        id="small points",
    ),
    pytest.param(
        PolynomialMap((x,), (x + sp.Rational(1, 2),)),
        (sp.Float("0.1", 15),),
        (sp.Float("0.1", 40),),
        id="one point twice over QQ",
    ),
]


@pytest.mark.parametrize(("F", "first", "second"), ROUNDED_PAIRS)
def test_COL8_at_refuses_a_floating_point_coordinate(  # noqa: N802
    F: PolynomialMap, first: tuple[object, ...], second: tuple[object, ...]
) -> None:
    """Each pair was accepted until ``0.10.0rc3``, and none is a collision."""
    with pytest.raises(InvariantError) as refusal:
        Collision.at(F, (first, second))

    assert refusal.value.obligation == "COL-8"


@pytest.mark.parametrize(("F", "first", "second"), ROUNDED_PAIRS)
def test_COL8_the_exact_points_are_no_collision(  # noqa: N802
    F: PolynomialMap, first: tuple[object, ...], second: tuple[object, ...]
) -> None:
    """The control: written exactly, every pair is refused for what it is.

    Two distinct points are refused under COL-3, since the map separates them.
    The third pair is one point, and the constructor refuses it under COL-4.
    """
    exact = [tuple(sp.nsimplify(c, rational=True) for c in p) for p in (first, second)]

    with pytest.raises((InvariantError, VerificationError)) as refusal:
        Collision.at(F, exact)

    assert refusal.value.obligation in ("COL-3", "COL-4")


@pytest.mark.parametrize(
    ("points", "image"),
    [
        pytest.param(((sp.Float(1), 0), (-1, 0)), (1, 0), id="in a point"),
        pytest.param(POINTS, (sp.Float(1), 0), id="in the image"),
        pytest.param(((sp.sqrt(sp.Float(2)), 0), (-1, 0)), IMAGE, id="in a root"),
        pytest.param(((1 + sp.Float(0.5) * sp.I, 0), (-1, 0)), IMAGE, id="complex"),
    ],
)
def test_COL8_the_constructor_refuses_a_float_anywhere(  # noqa: N802
    points: tuple[tuple[object, ...], ...], image: tuple[object, ...]
) -> None:
    with pytest.raises(InvariantError, match=r"\[COL-8\]"):
        Collision(points, image)


@pytest.mark.parametrize(
    ("F", "collision"),
    [
        pytest.param(
            PolynomialMap((x,), (x + sp.Float(10**20),)),
            Collision(((0,), (1,)), (10**20,)),
            id="over RR",
        ),
        pytest.param(
            PolynomialMap((x, y), (x**2 + sp.Float(1.5) * sp.sqrt(2), y)),
            Collision(POINTS, (1 + sp.Rational(3, 2) * sp.sqrt(2), 0)),
            id="a float in EX",
        ),
    ],
)
def test_COL8_verify_refuses_a_map_with_a_float(  # noqa: N802
    F: PolynomialMap, collision: Collision
) -> None:
    """The first was accepted until ``0.10.0rc3``, though it is no collision.

    The second is a collision of the exact map. SymPy puts that map in
    ``EX``, which counts as exact, so the domain alone would not find the
    ``Float``.
    """
    with pytest.raises(VerificationError) as failure:
        collision.verify(F)

    assert failure.value.obligation == "COL-8"


def test_COL8_reads_the_domain_where_no_component_shows_a_float() -> None:  # noqa: N802
    """Over ``RR`` every coefficient is written as a ``Float``, except in a
    component that is zero. So the zero map over ``RR`` is the case in which
    only the domain shows that the map is evaluated by rounding."""
    real, u, v = sp.ring("u v", sp.RR)
    zero = PolynomialMap.from_ring(real, (real.zero, real.zero))

    assert not any(component.has(sp.Float) for component in zero.components)
    with pytest.raises(VerificationError, match=r"\[COL-8\]"):
        Collision(((0, 0), (1, 0)), (0, 0)).verify(zero)


ZERO = PolynomialMap((x,), (sp.S.Zero,))
t = sp.Symbol("t")
UNDECIDED = sp.Sum(1 / t**2, (t, 1, sp.oo))

NO_NUMBERS = [
    sp.oo,
    -sp.oo,
    sp.zoo,
    sp.nan,
    float("inf"),
    float("nan"),
    sp.oo * sp.I,
    t + sp.oo,
    sp.AccumBounds(0, 1),
    sp.sin(sp.oo),
    sp.Order(t),
    1 + sp.Order(t),
]


@pytest.mark.parametrize("value", NO_NUMBERS, ids=str)
def test_COL8_refuses_a_value_that_is_no_number(value: object) -> None:  # noqa: N802
    """The first refusal is the defect: the zero map had a collision at one
    point given twice. The other two are the value beside a number and the
    value in the image, where no point is given twice."""
    with pytest.raises(InvariantError, match=r"\[COL-8\]"):
        Collision.at(ZERO, ((value,), (value,)))
    with pytest.raises(InvariantError, match=r"\[COL-8\]"):
        Collision(((0,), (value,)), (0,))
    with pytest.raises(InvariantError, match=r"\[COL-8\]"):
        Collision(((0,), (1,)), (value,))


@pytest.mark.usefixtures("sympy_forgets")
def test_COL8_reads_the_normal_form() -> None:  # noqa: N802
    """The denominator is zero, and the quotient does not show it."""
    p, q = 65537, 65539
    pole = 1 / (kept(p**2 * q) - p * sp.sqrt(q))

    assert pole - pole == 0
    with pytest.raises(InvariantError, match=r"\[COL-8\]"):
        Collision(((pole,), (0,)), (0,))


@pytest.mark.parametrize(
    "value",
    [t, 1 / (t + 1), sp.I, sp.sqrt(-23), sp.pi],
    ids=str,
)
def test_COL8_accepts_a_value_that_equals_itself(value: sp.Expr) -> None:  # noqa: N802
    """The control: a parameter and a number. Given twice, each is one point,
    and COL-4 refuses it. The second coordinate tells the points apart."""
    flat = PolynomialMap((x, y), (sp.S.Zero, sp.S.Zero))
    assert Collision.at(flat, ((value, 0), (value, 1))).verify(flat) is None
    with pytest.raises(InvariantError, match=r"\[COL-4\]"):
        Collision(((value,), (value,)), (0,))


nought = sp.Symbol("z", zero=True)
two, too = sp.symbols("a b", even=True, prime=True)
bit = sp.Symbol("e", integer=True, nonnegative=True, prime=False, composite=False)
whole = sp.Symbol("n", integer=True)
unreal = sp.Symbol("v", complex=True, real=False)
FLAT = PolynomialMap((x, y), (sp.S.Zero, sp.S.Zero))


@pytest.mark.parametrize(
    "value",
    [
        1 / nought,
        sp.exp(1 / nought),
        t / nought,
        1 / (two - 2),
        1 / (two - too),
        1 / bit + 1 / (1 - bit),
        1 / sp.Function("h", zero=True)(t),
        sp.Symbol("w", infinite=True),
        1 / ((unreal**2 + sp.I * unreal + 2) * (unreal**2 - 2 * sp.I)),
        1
        / ((sp.Symbol("c", composite=True) - 4) * (sp.Symbol("c", composite=True) - 9)),
    ],
    ids=str,
)
def test_COL8_refuses_a_value_that_the_assumptions_exclude(  # noqa: N802
    value: sp.Expr,
) -> None:
    """The second coordinate tells the points apart, and they were accepted.
    The last two are defined at values that are not put in, such as 6 for the
    composite one. The first of them has a pole at ``1 + I`` that only the
    normal form shows."""
    with pytest.raises(InvariantError, match=r"\[COL-8\] .* under the assumptions"):
        Collision.at(FLAT, ((value, 0), (value, 1)))
    with pytest.raises(InvariantError, match=r"\[COL-8\] .* under the assumptions"):
        Collision(((0,), (1,)), (value,))


@pytest.mark.parametrize(
    "value",
    [
        1 / (nought + 1),
        1 / two,
        1 / bit,
        1 / sp.Symbol("r", real=True),
        sp.bell(whole, sp.Symbol("u"), t),
    ],
    ids=str,
)
def test_COL8_accepts_a_value_that_the_assumptions_allow(  # noqa: N802
    value: sp.Expr,
) -> None:
    """The control. Each has a value for some choice."""
    assert Collision.at(FLAT, ((value, 0), (value, 1))).verify(FLAT) is None


def test_COL8_the_same_maps_written_exactly() -> None:  # noqa: N802
    """The control: the exact maps are judged on their images."""
    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Collision(((0,), (1,)), (10**20,)).verify(SHIFT)

    exact = PolynomialMap((x, y), (x**2 + sp.Rational(3, 2) * sp.sqrt(2), y))
    assert (
        Collision(POINTS, (1 + sp.Rational(3, 2) * sp.sqrt(2), 0)).verify(exact) is None
    )


def test_COL8_comes_after_COL7() -> None:  # noqa: N802
    """A map outside characteristic zero is answered as such first."""
    binary, u = sp.ring("u", sp.GF(2))
    F = PolynomialMap.from_ring(binary, (u + u**2,))

    with pytest.raises(VerificationError, match=r"\[COL-7\]"):
        Collision(((0,), (1,)), (0,)).verify(F)


def test_COL8_comes_before_COL1(collision: Collision) -> None:  # noqa: N802
    """A map with a float is refused before its dimension is compared."""
    z = sp.Symbol("z")
    rounded = PolynomialMap((x, y, z), (sp.Float(1) * x**2, y, z))

    with pytest.raises(VerificationError, match=r"\[COL-8\]"):
        collision.verify(rounded)


# --------------------------------------------------------------------------
# at()
# --------------------------------------------------------------------------


def test_at_computes_the_image(collision: Collision) -> None:
    assert Collision.at(SQUARE, POINTS) == collision


def test_at_verifies_before_returning() -> None:
    """at() cannot make a collision out of points that are not one."""
    with pytest.raises(VerificationError) as failure:
        Collision.at(SQUARE, ((1, 0), (1, 1)))

    assert failure.value.obligation == "COL-3"


# --------------------------------------------------------------------------
# Value semantics
# --------------------------------------------------------------------------


def test_equality_ignores_the_order_of_the_points(collision: Collision) -> None:
    assert Collision(tuple(reversed(POINTS)), IMAGE) == collision
    assert hash(Collision(tuple(reversed(POINTS)), IMAGE)) == hash(collision)


def test_a_different_image_is_a_different_collision(collision: Collision) -> None:
    assert Collision(POINTS, (1, 1)) != collision


def test_equality_with_other_types(collision: Collision) -> None:
    assert collision != object()


def test_extended_appends_coordinates(collision: Collision) -> None:
    """What a stabilising step needs."""
    wider = collision.extended(((2, 3), (-2, 3)), (0, 0))

    assert wider.dimension == 4
    assert wider.points[0] == (1, 0, 2, 3)
    assert wider.image == (1, 0, 0, 0)


def test_extended_checks_the_number_of_points(collision: Collision) -> None:
    with pytest.raises(ValueError, match="coordinates for 2 points"):
        collision.extended(((2, 3),), (0, 0))


def test_extended_checks_the_width(collision: Collision) -> None:
    with pytest.raises(ValueError, match="same number of coordinates"):
        collision.extended(((2, 3), (-2,)), (0, 0))


def test_extended_may_collapse_nothing(collision: Collision) -> None:
    """The appended coordinates must not make the points equal."""
    assert collision.extended(((), ()), ()) == collision


def test_with_image_keeps_the_points(collision: Collision) -> None:
    moved = collision.with_image((7, 8))

    assert moved.points == collision.points
    assert moved.image == (sp.Integer(7), sp.Integer(8))


def test_operations_return_new_objects(collision: Collision) -> None:
    before = collision.points

    collision.extended(((2, 3), (-2, 3)), (0, 0))
    collision.with_image((7, 8))

    assert collision.points == before


# --------------------------------------------------------------------------
# Regression: Alpoege's counterexample
# --------------------------------------------------------------------------

ALPOEGE_VARIABLES = sp.symbols("x1 x2 x3")
_1, _2, _3 = ALPOEGE_VARIABLES

ALPOEGE = PolynomialMap(
    ALPOEGE_VARIABLES,
    (
        (1 + _1 * _2) ** 3 * _3 + _2**2 * (1 + _1 * _2) * (4 + 3 * _1 * _2),
        _2 + 3 * _1 * (1 + _1 * _2) ** 2 * _3 + 3 * _1 * _2**2 * (4 + 3 * _1 * _2),
        2 * _1 - 3 * _1**2 * _2 - _1**3 * _3,
    ),
)

ALPOEGE_POINTS = (
    (0, 0, sp.Rational(-1, 4)),
    (1, sp.Rational(-3, 2), sp.Rational(13, 2)),
    (-1, sp.Rational(3, 2), sp.Rational(13, 2)),
)


def test_alpoeges_collision_verifies() -> None:
    """Three points, one image, constant determinant: the counterexample."""
    collision = Collision.at(ALPOEGE, ALPOEGE_POINTS)

    assert len(collision) == 3
    assert collision.dimension == 3
    assert collision.image == (sp.Rational(-1, 4), sp.Integer(0), sp.Integer(0))
    assert ALPOEGE.determinant() == -2


def test_the_normalized_image_is_the_one_bcw17_carries() -> None:
    """Normalisation moves the image only, not the preimages.

    This is the computation ``LinearStep`` records as a certificate in WP 3.
    Here it stands as a property of ``with_image``.
    """
    collision = Collision.at(ALPOEGE, ALPOEGE_POINTS)
    jacobian = ALPOEGE.jacobian().xreplace(
        {v: sp.Integer(0) for v in ALPOEGE_VARIABLES}
    )
    normalized = PolynomialMap(
        ALPOEGE_VARIABLES,
        tuple(
            sp.expand(e)
            for e in sp.Matrix(jacobian).inv() * sp.Matrix(ALPOEGE.components)
        ),
    )

    moved = collision.with_image(
        tuple(sp.Matrix(jacobian).inv() * sp.Matrix(collision.image))
    )

    assert moved.points == collision.points
    assert moved.image == (sp.Integer(0), sp.Integer(0), sp.Rational(-1, 4))
    assert moved.verify(normalized) is None


# --------------------------------------------------------------------------
# A square factor of a radicand, work package 9.1 of milestone 0.10
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize("p", [65537, 10**20 + 39], ids=["15 digits", "45 digits"])
def test_a_point_with_a_square_factor_is_not_a_second_point(p: int) -> None:
    """COL-4 at two spellings of one point, on an injective map. No release
    accepted this, and the pair with the sign changed is the control."""
    root, taken = kept(p**2 * 65539), p * sp.sqrt(65539)

    with pytest.raises(InvariantError, match="COL-4"):
        Collision([(root,), (taken,)], (0,))
    assert Collision([(root,), (-taken,)], (0,)).points == ((taken,), (-taken,))


@pytest.mark.usefixtures("sympy_forgets")
def test_the_image_shows_a_square_factor_of_a_point() -> None:
    """Equality and hash take every coordinate, and so does the common base of
    the radicands. Here only the image holds the short root."""
    p, root = 10**20 + 39, sp.sqrt(65539)
    long = Collision([(kept(p**2 * 65539),), (0,)], (root,))
    short = Collision([(p * root,), (0,)], (root,))

    assert long == short
    assert hash(long) == hash(short)


@pytest.mark.parametrize("radicand", [-23, -1, 1, 2])
def test_an_unevaluated_root_gives_the_same_collision(radicand: int) -> None:
    """The first three stopped the constructor with an ``AttributeError``. The
    last is the control."""
    square = PolynomialMap((x,), (x**2,))
    held, root = kept(radicand), sp.sqrt(radicand)

    made = Collision.at(square, ((held,), (-held,)))
    assert made == Collision.at(square, ((root,), (-root,)))
    assert made.image == (radicand,)


# --------------------------------------------------------------------------
# COL-4 asks for a proof, work package 10.3 of milestone 0.10
# --------------------------------------------------------------------------

ONE = sp.sin(1) ** 2 + sp.cos(1) ** 2


@pytest.mark.parametrize(
    ("left", "right"),
    [
        (ONE, 1),
        (sp.log(6), sp.log(2) + sp.log(3)),
        (sp.exp(sp.I), sp.cos(1) + sp.I * sp.sin(1)),
        (sp.sin(t) ** 2 + sp.cos(t) ** 2, 1),
    ],
    ids=str,
)
def test_COL4_refuses_points_not_shown_distinct(  # noqa: N802
    left: sp.Expr, right: sp.Expr
) -> None:
    """Each pair is one point in two spellings. The control adds a coordinate
    that tells the points apart."""
    with pytest.raises(InvariantError, match=r"\[COL-4\] .* not shown to be distinct"):
        Collision.at(ZERO, ((left,), (right,)))
    assert len(Collision([(left, 0), (right, 1)], (0, 0))) == 2


def test_COL4_finds_the_pair_among_three_points() -> None:  # noqa: N802
    """The first point differs from both others, which are one."""
    with pytest.raises(InvariantError, match="Points 1 and 2 are not shown"):
        Collision([(0,), (ONE,), (1,)], (0,))


@pytest.mark.parametrize(
    "value",
    [
        sp.Derivative(sp.exp(t), t),
        sp.Integral(sp.exp(t), t),
        sp.Sum(1 / t**2, (t, 1, t)),
    ],
    ids=str,
)
def test_COL4_names_a_value_that_cannot_be_put_in(  # noqa: N802
    value: sp.Expr,
) -> None:
    """In ``0.10.0rc6`` the first order stopped with an error of SymPy, and the
    second was accepted. The two have one answer."""
    for points in (((value, 0), (0, 1)), ((0, value), (1, 0))):
        with pytest.raises(InvariantError, match=r"\[COL-4\] Coordinate .* to have a"):
            Collision.at(FLAT, points)


def test_COL4_tries_the_next_value_after_one_that_cannot_be_put_in() -> None:  # noqa: N802
    """The totient of 7/3 is a ``TypeError`` of SymPy, and that of 3 is 2."""
    assert len(Collision.at(ZERO, ((sp.totient(t),), (0,)))) == 2


@pytest.mark.parametrize(
    "value", [nought, t * nought, two - 2, two - too, sp.sqrt(3) * (two - 2)], ids=str
)
def test_COL4_reads_the_assumptions_of_a_parameter(value: sp.Expr) -> None:  # noqa: N802
    """The value is zero, so it is one point with its negative. The square map
    accepted the pair as a collision. A parameter without assumptions is the
    control, and so is the same value beside one."""
    square = PolynomialMap((x,), (x**2,))

    with pytest.raises(InvariantError, match=r"\[COL-4\] .* not shown to be distinct"):
        Collision.at(square, ((value,), (-value,)))
    assert Collision.at(square, ((t,), (-t,))).verify(square) is None
    assert Collision.at(ZERO, ((value,), (1,))).verify(ZERO) is None


@pytest.mark.parametrize(
    ("value", "pole", "defined"),
    [
        (bit, 1 / (1 - bit), 1 / bit),
        (sp.KroneckerDelta(t, 3), 1 / (t - 3), 1 / t),
        (two - 2 + bit, sp.sqrt(2) / (1 - bit), 1 / two),
    ],
    ids=str,
)
def test_COL4_asks_for_points_where_they_differ(  # noqa: N802
    value: sp.Expr, pole: sp.Expr, defined: sp.Expr
) -> None:
    """The value is not zero at one place only, and the pole is there. The
    control has a coordinate that is defined there."""
    for points in (((value, pole), (0, pole)), ((pole, value), (pole, 0))):
        with pytest.raises(InvariantError, match=r"\[COL-4\] .* one choice of its"):
            Collision.at(FLAT, points)
    made = Collision.at(FLAT, ((value, defined), (0, defined)))
    assert made.verify(FLAT) is None


u, k = sp.symbols("u k")
only_three = sp.KroneckerDelta(t, 3)

NOT_SHOWN_AT_THE_CHOICE = [
    (bit, sp.divisor_sigma(1 - bit)),
    (bit, sp.totient(1 - bit)),
    (bit, sp.exp(1 / (1 + 1 / (1 - bit)))),
    (bit, sp.Function("g")(1 / (1 - bit))),
    (bit, 1 / (bit - ONE)),
    (only_three, 1 / (t - 2 - ONE)),
]


@pytest.mark.parametrize(("value", "other"), NOT_SHOWN_AT_THE_CHOICE, ids=str)
def test_COL4_asks_for_a_proof_that_a_coordinate_has_a_value(  # noqa: N802
    value: sp.Expr, other: sp.Expr
) -> None:
    """Each is undefined where the points differ. The control has a difference
    that shares no parameter with the coordinate, and each coordinate has a
    value somewhere."""
    for points in (((value, other), (0, other)), ((other, value), (other, 0))):
        with pytest.raises(InvariantError, match=r"\[COL-4\] .* one choice of its"):
            Collision.at(FLAT, points)
    made = Collision.at(FLAT, ((u, other), (0, other)))
    assert made.verify(FLAT) is None


f = sp.Function("f")

NEVER_SHOWN = {
    "the case of the audit": sp.totient(bit * (1 - bit)),
    "a function at one argument": 1 / (f(1) - f(ONE)),
    "a parameter that is zero": 1 / (1 + nought - ONE),
    "an error function": sp.erf(1),
    "an error function with a pole": sp.erf(1 / (1 - bit)),
    "a derivative": sp.Derivative(sp.exp(bit), bit, evaluate=False) / (1 - bit),
    "an integral": sp.Integral(1 / (k - bit), (k, 1, 2)),
    "an integral without limits": sp.Integral(sp.exp(t), t),
    "a sum": sp.Sum(1 / k ** (2 - bit), (k, 1, sp.oo)),
    "a sum to infinity": UNDECIDED,
    "a sum over its own limit": sp.Sum(1 / whole**2, (whole, 1, whole)),
    "a parameter that does not commute": sp.Symbol("A", commutative=False),
}


@pytest.mark.parametrize("value", NEVER_SHOWN.values(), ids=NEVER_SHOWN)
def test_COL4_refuses_a_coordinate_that_is_not_shown_to_have_a_value(  # noqa: N802
    value: sp.Expr,
) -> None:
    """The other coordinate tells the points apart, and it shares no parameter
    with this one. The first three have no value at all. The message names the
    coordinate, in a point and in the image."""
    for points, image in (
        (((0, value), (1, value)), (0, 0)),
        (((value, u), (value, 0)), (0, 0)),
        (((0, 0), (1, 0)), (0, value)),
    ):
        with pytest.raises(InvariantError, match=r"\[COL-4\] Coordinate .* to have a"):
            Collision(points, image)


@pytest.mark.parametrize(
    "value",
    [
        sp.totient(bit + 1),
        1 / (f(1) - f(2)),
        1 / (2 + nought - ONE),
        sp.exp(1),
        sp.Symbol("i", irrational=True),
    ],
    ids=str,
)
def test_COL4_accepts_a_coordinate_beside_another_one(value: sp.Expr) -> None:  # noqa: N802
    """The control of the test before."""
    assert Collision.at(FLAT, ((0, value), (1, value))).verify(FLAT) is None


stops = sp.log(1 / sp.log(ONE)) + t


@pytest.mark.parametrize(
    "build",
    [
        lambda: Collision(((stops,), (1,)), (0,)),
        lambda: Collision(((0,), (1,)), (stops,)),
        lambda: Collision.at(ZERO, ((stops,), (1,))),
        lambda: Collision(((0,), (1,)), (0,)).with_image((stops,)),
        lambda: Collision(((0,), (1,)), (0,)).extended(((stops,), (1,)), (0,)),
    ],
    ids=["point", "image", "at", "with_image", "extended"],
)
def test_COL4_refuses_a_value_at_which_sympy_stops(  # noqa: N802
    build: Callable[[], Collision],
) -> None:
    """Each raised a ``ZeroDivisionError``. The control is the same expression
    with another number in it."""
    with pytest.raises(InvariantError, match=r"\[COL-4\] .* ZeroDivisionError") as held:
        build()
    assert isinstance(held.value.__cause__, ZeroDivisionError)

    fine = sp.log(1 / sp.log(ONE + 1)) + t
    assert Collision.at(ZERO, ((fine,), (1,))).verify(ZERO) is None


@pytest.mark.parametrize(
    "error", [RecursionError, TypeError, ValueError, AttributeError, KeyError]
)
def test_an_error_of_sympy_in_a_comparison_names_an_obligation(
    monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    """The error is made here, since the ones of SymPy depend on its version.
    COL-4 has the comparison of the points, and COL-3 that of the images."""

    def raises(*_: object) -> bool:
        raise error("from SymPy")

    made = Collision(((0,), (1,)), (0,))
    with monkeypatch.context() as patched:
        patched.setattr("kellermap.collision.agree", raises)
        with pytest.raises(VerificationError, match=rf"\[COL-3\] .*{error.__name__}"):
            made.verify(ZERO)
    with monkeypatch.context() as patched:
        patched.setattr("kellermap.collision.unproved_pair", raises)
        with pytest.raises(InvariantError, match=rf"\[COL-4\] .*{error.__name__}"):
            Collision(((0,), (1,)), (0,))
    assert made.verify(ZERO) is None


@pytest.mark.parametrize("order", [(0, 1), (1, 0)], ids=["pole first", "pole last"])
@pytest.mark.parametrize("power", [1, 2])
def test_at_names_an_obligation_for_a_pole_in_each_order(
    order: tuple[int, int], power: int
) -> None:
    """The domain of the map is ``EX``. SymPy 1.14 divides by zero when it adds
    the constant term to a pole at the first point."""
    F = PolynomialMap((x,), (x**power + sp.sqrt(2),))
    points = ((1 / sp.log(ONE),), (0,))

    with pytest.raises((InvariantError, VerificationError)) as held:
        Collision.at(F, tuple(points[place] for place in order))
    assert held.value.obligation in ("COL-3", "COL-4")

    square = PolynomialMap((x,), (x**2 + sp.sqrt(2),))
    assert Collision.at(square, ((1,), (-1,))).image == (1 + sp.sqrt(2),)


@pytest.mark.parametrize("error", [ZeroDivisionError, RecursionError, KeyError])
def test_at_names_COL3_for_an_error_at_the_first_point(  # noqa: N802
    monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    """The error is made here and does not come from SymPy, so the message must
    not say so."""
    cause = error("made here")

    def raises(*_: object) -> None:
        raise cause

    with monkeypatch.context() as patched:
        patched.setattr(PolynomialMap, "__call__", raises)
        with pytest.raises(
            VerificationError, match=rf"\[COL-3\] .*{error.__name__}"
        ) as held:
            Collision.at(SQUARE, POINTS)
    assert held.value.__cause__ is cause
    assert "SymPy" not in str(held.value)
    assert Collision.at(SQUARE, POINTS).image == IMAGE


@pytest.mark.parametrize("points", [((0,), (1,)), ((), ()), ((0, 1, 2), (1, 1, 2))])
def test_at_names_COL1_for_a_wrong_dimension(  # noqa: N802
    points: tuple[tuple[int, ...], ...],
) -> None:
    """It stays a ``ValueError``, which it was before it named an obligation."""
    with pytest.raises(InvariantError, match=r"\[COL-1\] Point 0 has dimension"):
        Collision.at(SQUARE, points)
    assert issubclass(InvariantError, ValueError)


above_one = 1 + sp.Rational(1, 10**400)
diverges = sp.Sum(1 / k ** (2 - bit), (k, 1, sp.oo))
quintic = sp.Poly(k**5 - k - 1, k)

ONE_VALUE_OF_A_FUNCTION = {
    "the case of the audit": (
        (only_three, 1 / (f(t) - f(3))),
        (0, 1 / (f(t) - f(3))),
    ),
    "the same argument": ((bit, 1 / (f(bit) - f(1))), (0, 1 / (f(bit) - f(1)))),
    "a multiple": ((bit, 1 / (f(2 * bit) - f(2))), (0, 1 / (f(2 * bit) - f(2)))),
    "two spellings": ((bit, 1 / (f(bit) - f(ONE))), (0, 1 / (f(bit) - f(ONE)))),
    "a function of a function": (
        (bit, 1 / (f(f(bit)) - f(f(1)))),
        (0, 1 / (f(f(bit)) - f(f(1)))),
    ),
    "two arguments": (
        (bit, 1 / (f(bit, 1) - f(1, bit))),
        (0, 1 / (f(bit, 1) - f(1, bit))),
    ),
    "without a parameter": ((f(ONE),), (f(1),)),
    "beside a value that is near": ((f(above_one), f(1)), (f(above_one), f(ONE))),
    "an argument without a value": ((bit, f(diverges)), (0, f(diverges))),
    "a function under a sum": (
        (sp.RootSum(quintic, sp.Lambda(k, f(k**5 - k)), auto=False),),
        (5 * f(1),),
    ),
}


@pytest.mark.parametrize(
    "points", ONE_VALUE_OF_A_FUNCTION.values(), ids=ONE_VALUE_OF_A_FUNCTION
)
def test_COL4_gives_a_function_one_value_at_one_argument(  # noqa: N802
    points: tuple[tuple[sp.Expr, ...], ...],
) -> None:
    """Each pair differs only where ``f`` has two values at one argument, or
    where a coordinate has no value."""
    zero = ZERO if len(points[0]) == 1 else FLAT
    for order in permutations(points):
        with pytest.raises(InvariantError, match=r"\[COL-4\] .* not shown to"):
            Collision.at(zero, order)


positive_function = sp.Function("h", positive=True)


@pytest.mark.parametrize(
    "points",
    [
        ((f(2),), (f(3),), (f(4),)),
        ((f(t),), (f(1 + t),), (f(2 * t),)),
        ((f(t),), (f(f(t)),)),
        ((f(2),), (f(2, 3),)),
        ((f(sp.exp(1)),), (f(sp.pi),)),
        ((positive_function(t),), (positive_function(u),), (0,)),
        ((1 / (f(bit) - f(0)),), (0,)),
        ((sp.exp(1 / (f(t) - f(3))),), (0,)),
    ],
    ids=str,
)
def test_COL4_gives_a_function_values_at_other_arguments(  # noqa: N802
    points: tuple[tuple[sp.Expr], ...],
) -> None:
    """The control of the test before. Work package 12.1 refused all of these
    but the sixth."""
    assert Collision.at(ZERO, points).verify(ZERO) is None


def test_COL8_reads_the_assumptions_of_a_function_at_a_number() -> None:  # noqa: N802
    """The control: a function that is positive has no zero."""
    nothing = sp.Function("z", zero=True)
    with pytest.raises(InvariantError, match=r"\[COL-8\]"):
        Collision(((1 / nothing(3), 0), (1 / nothing(3), 1)), (0, 0))
    value = 1 / positive_function(3)
    assert len(Collision(((value, 0), (value, 1)), (0, 0))) == 2


ANOTHER_ONE = 1 + sp.log(6) - sp.log(2) - sp.log(3)


@pytest.mark.parametrize("one", [ONE, ANOTHER_ONE], ids=["trigonometric", "log"])
@pytest.mark.parametrize(
    "write",
    [
        lambda pole: pole,
        lambda pole: sp.exp(pole),
        lambda pole: f(pole),
        lambda pole: 1 + 2 * pole,
    ],
    ids=["pole", "exp", "function", "sum"],
)
def test_COL4_sees_a_pole_beside_a_factor_that_is_zero(  # noqa: N802
    one: sp.Expr, write: Callable[[sp.Expr], sp.Expr]
) -> None:
    """At 1 the first factor is zero, and SymPy does not see that the second
    has no value. The controls: a pole that is near, and points that differ
    at 0 as well."""
    pole = write((1 - bit) / (bit - one) ** 2)
    beside = write((1 - bit) / (bit - one - sp.Rational(1, 10**20)) ** 2)

    with pytest.raises(InvariantError, match=r"\[COL-4\]"):
        Collision.at(FLAT, ((bit, pole), (0, pole)))
    for points in (((bit, beside), (0, beside)), ((1 - bit, pole), (0, pole))):
        assert Collision.at(FLAT, points).verify(FLAT) is None


@pytest.mark.parametrize(
    "points",
    [
        (((1 - bit) / (bit - ONE) ** 2,), (1,)),
        ((only_three, (t - 3) / (t - 2 - ONE) ** 2), (0, (t - 3) / (t - 2 - ONE) ** 2)),
        ((bit, (1 - bit) * sp.log(bit - ONE)), (0, (1 - bit) * sp.log(bit - ONE))),
        (
            (bit, (1 - bit) * sp.sin(1 / (bit - ONE))),
            (0, (1 - bit) * sp.sin(1 / (bit - ONE))),
        ),
    ],
    ids=["one coordinate", "no assumptions", "logarithm", "sine"],
)
def test_COL4_refuses_a_point_with_a_hidden_pole(  # noqa: N802
    points: tuple[tuple[sp.Expr, ...], ...],
) -> None:
    """The first is the smallest case of the audit: the coordinate is 1 at 0,
    and it has a pole at 1."""
    with pytest.raises(InvariantError, match=r"\[COL-4\]"):
        Collision.at(ZERO if len(points[0]) == 1 else FLAT, points)


def test_COL8_sees_a_part_without_a_value() -> None:  # noqa: N802
    """SymPy writes the inverse of an infinite logarithm as zero."""
    for value in (1 / sp.log(bit * (1 - bit)), sp.exp(1 / sp.log(bit * (1 - bit)))):
        with pytest.raises(InvariantError, match=r"\[COL-8\]"):
            Collision(((0,), (1,)), (value,))
    assert len(Collision(((0,), (1,)), (1 / sp.log(bit + 2),))) == 2


def test_a_function_under_a_sum_is_not_one_value() -> None:
    """``_put_in`` refuses it on its own, also where COL-4 would refuse the
    whole sum. The control takes the function out of the sum."""
    call = f(k)
    value = sp.RootSum(quintic, sp.Lambda(k, call), auto=False)

    assert _put_in(value, {call: sp.S.One}, {}) is None
    assert _put_in(call, {call: sp.S.One}, {}) == 1


bits = sp.symbols("e:3", integer=True, nonnegative=True, prime=False, composite=False)
total = bits[0] + bits[1]


@pytest.mark.parametrize(
    "points",
    [
        ((1 / total,), (1 / (total - 1),), (1 / (total - 2),)),
        ((0,), (1,), (bit,)),
    ],
    ids=["no common domain", "never three points"],
)
def test_COL4_asks_for_one_choice_for_all_points(  # noqa: N802
    points: tuple[tuple[sp.Expr], ...],
) -> None:
    """The control: every two of the points are a collision."""
    for order in permutations(points):
        with pytest.raises(InvariantError, match=r"\[COL-4\] .* one choice of its"):
            Collision.at(ZERO, order)
    for pair in combinations(points, 2):
        assert Collision.at(ZERO, pair).verify(ZERO) is None


def test_COL4_tries_the_combinations_of_few_values_beside_a_function() -> None:  # noqa: N802
    """The product is not zero at one of eight combinations. The two other parts
    have many values each."""
    value = bits[0] * bits[1] * (1 - bits[2]) * sp.exp(f(t))

    assert len(Collision(((value,), (0,)), (0,))) == 2
    with pytest.raises(InvariantError, match=r"\[COL-4\]"):
        Collision(((value * bits[2],), (0,)), (0,))


def test_COL4_reads_the_third_point_and_the_image() -> None:  # noqa: N802
    """The first two points differ at 1 only. There the third point, or the
    image, has no value. The control has its pole at 0."""
    for pole, accepted in ((1 / (1 - bit), False), (1 / bit, True)):
        for points, image in (
            (((0, 0), (bit, 0), (2, pole)), (0, 0)),
            (((0, 0), (bit, 0)), (0, pole)),
        ):
            if accepted:
                assert len(Collision(points, image)) == len(points)
                continue
            with pytest.raises(InvariantError, match=r"\[COL-4\] Points 0 and 1"):
                Collision(points, image)


def test_COL4_tries_all_combinations_where_they_are_few() -> None:  # noqa: N802
    """The product is not zero at 0, 0, 1 only."""
    first, second, third = bits
    value = (1 - first) * (1 - second) * third

    assert len(Collision(((value,), (0,)), (0,))) == 2


def test_COL4_gives_many_parameters_one_value() -> None:  # noqa: N802
    """The product is not zero only where all are 1, and there are too many
    parameters to try all combinations."""
    many = sp.symbols(
        "e:10", integer=True, nonnegative=True, prime=False, composite=False
    )
    assert 2 ** len(many) > COMBINATIONS
    assert len(Collision(((sp.prod(many),), (0,)), (0,))) == 2


def test_COL4_gives_no_value_where_the_normal_form_decides(  # noqa: N802
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The product is zero at every value of a list that is cut short here.
    Beside a coordinate that interval arithmetic has to read, it is given such
    a value."""
    short = SAMPLES[:3]
    monkeypatch.setattr("kellermap.canonical.SAMPLES", short)
    value = sp.prod([t - sample for sample in short])

    assert len(Collision(((value, 1 / t), (0, 1 / t)), (0, 0))) == 2
    with pytest.raises(InvariantError, match=r"\[COL-4\]"):
        Collision(((value, sp.exp(t)), (0, sp.exp(t))), (0, 0))


def test_COL4_accepts_numbers_of_higher_degree() -> None:  # noqa: N802
    """The control: a map with a collision at three cube roots."""
    cube = PolynomialMap((x,), (x**3,))
    root, unit = sp.cbrt(2), (-1 + sp.sqrt(-3)) / 2

    made = Collision.at(cube, ((root,), (root * unit,), (root * unit**2,)))
    assert made.image == (2,)


# --------------------------------------------------------------------------
# COL-9: the coefficients of the map have values, since work package 15.3
# --------------------------------------------------------------------------

UNIT = sp.sin(1) ** 2 + sp.cos(1) ** 2
"""``1``, which SymPy does not see."""


def over_EX(factor: sp.Expr, root: sp.Expr) -> PolynomialMap:  # noqa: N802
    """``factor * z * (z - root)``, which is zero at ``0`` and at ``root``."""
    z = sp.Symbol("z")
    ring, generator = sp.ring((z,), sp.EX)
    polynomial = generator**2 * ring.ground_new(sp.EX(factor)) - (
        generator * ring.ground_new(sp.EX(factor * root))
    )

    return PolynomialMap.from_ring(ring, (polynomial,))


@pytest.mark.parametrize(
    "factor",
    [
        1 / (UNIT - 1),
        1 / sp.log(UNIT),
        sp.log(UNIT - 1),
        sp.gamma(1 - UNIT),
        sp.tan(sp.pi * UNIT / 2),
        1 / (sp.sqrt(5 + 2 * sp.sqrt(6)) - sp.sqrt(2) - sp.sqrt(3)),
        sp.erf(1),
    ],
    ids=str,
)
def test_COL9_refuses_a_map_whose_coefficient_is_not_shown_to_have_a_value(  # noqa: N802
    factor: sp.Expr,
) -> None:
    """The last one has a value, and nothing here shows it."""
    points = Collision(((0,), (1,)), (0,))

    with pytest.raises(VerificationError, match=r"\[COL-9\] The coefficient .*"):
        points.verify(over_EX(factor, sp.Integer(1)))


@pytest.mark.parametrize(
    "factor",
    [
        sp.pi,
        1 / (UNIT + 1),
        sp.sin(sp.Symbol("t")),
        1 / sp.sin(sp.Symbol("t")),
        sp.Function("f")(sp.Symbol("t")),
        sp.cbrt(2),
    ],
    ids=str,
)
def test_COL9_takes_a_coefficient_with_a_value(factor: sp.Expr) -> None:  # noqa: N802
    """The control."""
    assert Collision.at(over_EX(factor, sp.Integer(1)), ((0,), (1,))).image == (0,)


def test_COL9_asks_for_one_choice_for_the_map_and_the_points() -> None:  # noqa: N802
    """``e`` is ``0`` or ``1``. The coefficient has a value at ``e = 0`` only,
    and the points differ at ``e = 1`` only."""
    e = sp.Symbol("e", integer=True, nonnegative=True, prime=False, composite=False)
    points = Collision(((0,), (e,)), (0,))

    with pytest.raises(VerificationError, match=r"\[COL-9\] No choice"):
        points.verify(over_EX(sp.sqrt(2) / (e - 1), e))
    points.verify(over_EX(sp.sqrt(2) / (e - 2), e))


def test_COL9_does_not_read_the_assumptions_outside_EX() -> None:  # noqa: N802
    """In ``QQ(q)`` the parameter is an indeterminate, as COL-4 says."""
    q = sp.Symbol("q", zero=True)
    z = sp.Symbol("z")
    F = PolynomialMap((z,), (z * (z - 1) / q,))

    assert F.ring.domain.is_FractionField
    assert Collision.at(F, ((0,), (1,))).image == (0,)


def test_COL9_is_named_where_the_check_stops_with_an_error(  # noqa: N802
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def stops(*_: object) -> None:
        raise RecursionError

    points = Collision(((0,), (1,)), (0,))
    monkeypatch.setattr("kellermap.collision.without_shown_value", stops)

    with pytest.raises(VerificationError, match=r"\[COL-9\] .* RecursionError") as held:
        points.verify(over_EX(sp.pi, sp.Integer(1)))
    assert isinstance(held.value.__cause__, RecursionError)
