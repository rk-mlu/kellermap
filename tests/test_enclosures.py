"""What COL-4 assumes of ``mpmath``, compared with exact arithmetic.

COL-4 calls two points distinct if an interval that ``mpmath`` computes does
not hold zero. That is a proof only if the interval holds the value, and
``docs/contracts.md`` names this as an assumption. The tests here cannot prove
it. They compare the rectangles of ``kellermap.canonical`` with a reference at
fixed points, and they run with every version of ``mpmath`` the suite runs
with.

The reference uses integers only, and nothing of ``mpmath`` or of the numerical
part of SymPy. It has the four functions that a power series gives at once. The
logarithm, ``pi`` and the roots are checked by the inverse function, so there
is no second formula for them that could be wrong.
"""

from __future__ import annotations

from fractions import Fraction
from functools import cache
from typing import Any

import pytest
import sympy as sp
from mpmath.ctx_iv import MPIntervalContext
from mpmath.libmp import to_rational

from kellermap.canonical import PRECISIONS, _enclosure, _logarithm, _widened

BITS = 3600
ERROR = Fraction(1, 2 ** (BITS - 100))
"""A bound for the error of ``series`` at arguments up to 40.

The series of the absolute value has positive terms. Each of the fewer than
2000 terms is rounded down by less than one unit, and later terms carry that on
by a factor below ``e**40``, which is less than ``2**58``. What is left out
after the first term below one unit is less than two units. Together that is
less than ``2**70`` units.
"""


@cache
def series(x: Fraction) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """Return ``cosh``, ``sinh``, ``cos`` and ``sin`` of ``x``."""
    assert abs(x) <= 40
    p, q = abs(x.numerator), x.denominator
    term, k, sums = 1 << BITS, 0, [0, 0, 0, 0]
    while term:
        sums[k % 4] += term
        k += 1
        term = term * p // (q * k)
    assert k < 2000

    sign = -1 if x < 0 else 1
    return (
        Fraction(sums[0] + sums[2], 1 << BITS),
        Fraction(sign * (sums[1] + sums[3]), 1 << BITS),
        Fraction(sums[0] - sums[2], 1 << BITS),
        Fraction(sign * (sums[1] - sums[3]), 1 << BITS),
    )


def bounds(interval: Any) -> tuple[Fraction, Fraction]:
    """Return the ends of an interval. They are dyadic, so this is exact."""
    lower, upper = (
        Fraction(*map(int, to_rational(end._mpi_[0])))
        for end in (interval.a, interval.b)
    )
    return lower, upper


def holds(interval: Any, value: Fraction, error: Fraction = ERROR) -> bool:
    """Return whether the interval holds everything near ``value``. Zero is
    exact, since it only comes from an argument that is zero."""
    lower, upper = bounds(interval)
    if value == 0:
        return lower <= 0 <= upper
    return lower <= value - error and value + error <= upper


Point = tuple[Fraction, Fraction]

POINTS: list[Point] = [
    *(
        (Fraction(p, 7), Fraction(q, 5))
        for p in (-17, -3, 0, 2, 26)
        for q in (-9, 0, 8)
    ),
    *((Fraction(p, 997), Fraction(q, 3)) for p, q in ((1, 40), (-1, -40), (5000, 1))),
    *((Fraction(1, 2**20), Fraction(p, 2**70)) for p in (1, -3)),
]
POINTS.remove((Fraction(0), Fraction(0)))

BESIDE_THE_AXIS: list[Point] = [
    (Fraction(x), Fraction(y, 2**j))
    for x in (-1, 1)
    for y in (-1, 1)
    for j in (20, 63, 64, 65, 255, 256, 257, 1023, 1024, 1025)
]


def number(z: Point) -> sp.Expr:
    return sp.Rational(*z[0].as_integer_ratio()) + sp.I * sp.Rational(
        *z[1].as_integer_ratio()
    )


@pytest.fixture(params=PRECISIONS, ids=lambda bits: f"{bits} bits")
def context(request: pytest.FixtureRequest) -> Any:
    made = MPIntervalContext()
    made.prec = request.param
    return made


def exponential(z: Point) -> Point:
    cosh, sinh, _, _ = series(z[0])
    _, _, cos, sin = series(z[1])
    return (cosh + sinh) * cos, (cosh + sinh) * sin


def is_exponential(rectangle: Any, z: Point) -> bool:
    """Return whether the rectangle holds ``exp(z)``. A factor is at most
    ``e**40``, so the error of the product is below ``2**60`` errors."""
    real, imag = exponential(z)
    error = ERROR * 2**60
    return holds(rectangle.real, real, error) and holds(rectangle.imag, imag, error)


def is_logarithm(rectangle: Any, z: Point) -> bool:
    """Return whether the rectangle holds ``log(z)``.

    For the real part, ``exp`` of twice the ends has to have the square of the
    absolute value of ``z`` between them. For the imaginary part, ``z`` is
    turned back by each end. It has to lie on the upper side after the lower
    end and on the lower side after the upper one, both times in the right half
    plane. That leaves multiples of a full turn. The ends are less than half a
    turn apart, and the sign of the imaginary part of ``z`` excludes them. On
    the negative axis the value is ``pi``.
    """
    x, y = z
    lower, upper = bounds(rectangle.real)
    size = x * x + y * y
    if not grows(2 * lower) + slack(lower) <= size <= grows(2 * upper) - slack(upper):
        return False

    lower, upper = bounds(rectangle.imag)
    if (y >= 0 and upper < 0) or (y < 0 and lower > 0):
        return False
    if max(abs(lower), abs(upper)) > 4 or upper - lower > 3:
        return False

    margin = (abs(x) + abs(y)) * ERROR
    turned = []
    for end in (lower, upper):
        _, _, cos, sin = series(end)
        if x * cos + y * sin <= margin:
            return False
        turned.append((y * cos - x * sin, margin if end else 0))
    (first, before), (last, after) = turned
    return first >= before and last <= -after


def grows(x: Fraction) -> Fraction:
    cosh, sinh, _, _ = series(x)
    return cosh + sinh


def slack(x: Fraction) -> Fraction:
    return 2 * ERROR if x else Fraction(0)


@pytest.mark.parametrize("z", POINTS, ids=str)
def test_the_exponential_is_enclosed(z: Point, context: Any) -> None:
    value = _enclosure(sp.exp(number(z), evaluate=False), context)
    assert is_exponential(value, z)


@pytest.mark.parametrize("z", POINTS + BESIDE_THE_AXIS, ids=str)
def test_the_logarithm_is_enclosed(z: Point, context: Any) -> None:
    value = _enclosure(sp.log(number(z), evaluate=False), context)
    assert is_logarithm(value, z)


@pytest.mark.parametrize("z", POINTS, ids=str)
def test_the_functions_written_with_exp_are_enclosed(z: Point, context: Any) -> None:
    """``_enclosure`` writes them with ``exp``. The reference uses the addition
    theorems."""
    (cosh_x, sinh_x, cos_x, sin_x), (cosh_y, sinh_y, cos_y, sin_y) = map(series, z)
    expected = {
        sp.cos: (cos_x * cosh_y, -sin_x * sinh_y),
        sp.sin: (sin_x * cosh_y, cos_x * sinh_y),
        sp.cosh: (cosh_x * cos_y, sinh_x * sin_y),
        sp.sinh: (sinh_x * cos_y, cosh_x * sin_y),
    }
    for function, (real, imag) in expected.items():
        value = _enclosure(function(number(z), evaluate=False), context)
        assert holds(value.real, real, ERROR * 2**60)
        assert holds(value.imag, imag, ERROR * 2**60)


def test_the_constants_are_enclosed(context: Any) -> None:
    """The sine changes its sign at ``pi``, and nowhere else from 3 to 4."""
    lower, upper = bounds(_enclosure(sp.pi, context).real)
    assert 3 < lower < upper < 4
    assert series(lower)[3] > ERROR and series(upper)[3] < -ERROR
    assert holds(_enclosure(sp.E, context).real, grows(Fraction(1)), 2 * ERROR)


@pytest.mark.parametrize("value", [2, 3, Fraction(17, 7), Fraction(1, 10**30)], ids=str)
@pytest.mark.parametrize("degree", [2, 3, 7])
def test_a_root_is_enclosed(value: Fraction, degree: int, context: Any) -> None:
    root = sp.Pow(sp.Rational(str(value)), sp.Rational(1, degree), evaluate=False)
    held = _enclosure(root, context)
    lower, upper = bounds(held.real)
    assert 0 < lower and lower**degree < value < upper**degree
    assert bounds(held.imag) == (0, 0)


def test_a_root_of_a_polynomial_is_enclosed(context: Any) -> None:
    """``CRootOf`` gives its own bounds. The polynomial changes its sign between
    the bounds of a real root. The other one is ``(-1 + sqrt(7)*I)/2``."""
    x = sp.Symbol("x")
    for polynomial, count in ((x**5 - x - 1, 1), (x**3 - 3 * x + 1, 3)):
        for index in range(count):
            held = _enclosure(sp.CRootOf(polynomial, index), context)
            lower, upper = bounds(held.real)
            signs = [polynomial.subs(x, sp.Rational(str(v))) for v in (lower, upper)]
            assert signs[0] * signs[1] < 0
            assert upper - lower < Fraction(1, 2**50)
            assert bounds(held.imag) == (0, 0)

    held = _enclosure(sp.CRootOf(x**2 + x + 2, 1, radicals=False), context)
    lower, upper = bounds(held.imag)
    assert holds(held.real, Fraction(-1, 2), Fraction(0))
    assert 0 < lower and lower**2 < Fraction(7, 4) < upper**2


@pytest.mark.parametrize("z", POINTS, ids=str)
def test_the_arithmetic_is_enclosed(z: Point, context: Any) -> None:
    """Sums, products and integer powers, against exact rational numbers."""
    w = (Fraction(22, 7), Fraction(-1, 3))
    a, b = (_enclosure(number(point), context) for point in (z, w))
    for held, exact in (
        (a, number(z)),
        (a + b, number(z) + number(w)),
        (a * b, sp.expand(number(z) * number(w))),
        (a**5, sp.expand(number(z) ** 5)),
        (a**-3, sp.expand(1 / sp.expand(number(z) ** 3), complex=True)),
    ):
        for part, value in zip(
            (held.real, held.imag), exact.as_real_imag(), strict=True
        ):
            assert holds(part, Fraction(int(value.p), int(value.q)), Fraction(0))


@pytest.mark.parametrize("width", [Fraction(1, 8), Fraction(1, 2**50)], ids=str)
@pytest.mark.parametrize("z", POINTS, ids=str)
def test_a_rectangle_with_a_width_is_enclosed(
    z: Point, width: Fraction, context: Any
) -> None:
    """The argument of a function is a rectangle in general. The values at its
    center and near its corners have to be in the result. The logarithm may
    refuse a rectangle that meets its cut, and no other."""

    def side(center: Fraction) -> Any:
        middle, half = (
            context.mpf(value.numerator) / value.denominator
            for value in (center, width)
        )
        return middle + context.mpf([-1, 1]) * half

    rectangle = context.mpc(side(z[0]), side(z[1]))
    inside = [
        (z[0] + s * width * Fraction(9, 10), z[1] + t * width * Fraction(9, 10))
        for s, t in ((0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))
    ]
    value = _widened(context.exp(rectangle), context)
    assert all(is_exponential(value, point) for point in inside)

    if z[0] <= width and abs(z[1]) <= width:
        with pytest.raises(ArithmeticError):
            _logarithm(rectangle, context)
    else:
        value = _logarithm(rectangle, context)
        assert all(is_logarithm(value, point) for point in inside)


def test_the_bounds_of_mpmath_are_widened_far_enough() -> None:
    """How far ``mpmath`` is off, in units in the last place. ``_widened`` adds
    1024. A sixteenth of that has to be enough at every point, so a version of
    ``mpmath`` with a larger error is seen before it does harm."""
    made = MPIntervalContext()
    for precision in range(60, 140, 8):
        made.prec = precision
        factor = 1 + made.mpf([-1, 1]) * made.mpf(2) ** (6 - made.prec)
        for z in POINTS + BESIDE_THE_AXIS:
            argument = _enclosure(number(z), made)
            raw = made.log(argument)
            assert is_logarithm(made.mpc(raw.real * factor, raw.imag * factor), z)
            raw = made.exp(argument)
            assert is_exponential(made.mpc(raw.real * factor, raw.imag * factor), z)


def test_the_reference_refuses_a_wrong_rectangle(context: Any) -> None:
    """The control. A rectangle moved by its own width does not hold the value,
    and one with a full turn added to the logarithm does not either."""
    z = (Fraction(3, 2), Fraction(1))
    for function, is_value in ((sp.exp, is_exponential), (sp.log, is_logarithm)):
        value = _enclosure(function(number(z), evaluate=False), context)
        assert is_value(value, z)
        for real, imag in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            moved = context.mpc(
                value.real + real * (value.real.b - value.real.a) * 2,
                value.imag + imag * (value.imag.b - value.imag.a) * 2,
            )
            assert not is_value(moved, z)

    turned = context.mpc(value.real, value.imag + 2 * context.pi)
    assert not is_logarithm(turned, z)
    beside = (Fraction(-1), Fraction(1, 2**20))
    value = _enclosure(sp.log(number(beside), evaluate=False), context)
    assert is_logarithm(value, beside)
    assert not is_logarithm(context.mpc(value.real, -value.imag), beside)
