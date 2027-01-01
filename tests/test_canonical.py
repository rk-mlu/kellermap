"""What "the same value" means in this package.

The occasion is a finding of the audit of 0.2.0rc1. ``Collision`` compared
coordinates with ``expand``, and that clears no denominator. Over ``k(T)`` the
identity ``(T^2 - 1)/(T - 1) = T + 1`` holds, and the old test saw two points
where one stands. That is COL-4 read backwards, and in the other direction a
correct image coordinate, merely written awkwardly, that COL-3 would have
rejected.

The regression tests at the end record exactly these two directions.
"""

import pytest
import sympy as sp
from mpmath.ctx_iv import MPIntervalContext
from sympy.core.cache import clear_cache

from kellermap import Collision, PolynomialMap, VerificationError
from kellermap.canonical import (
    RADICAND_DIGITS,
    _automorphisms,
    _cleared,
    _coprime_base,
    _enclosure,
    _logarithm,
    _rebuilt,
    agree,
    canonical,
    differ,
    is_zero,
    square_factors,
)

from .roots import kept

T = sp.Symbol("T")
x, y = sp.symbols("x y")

# The same number, written twice.
FOLDED = (T**2 - 1) / (T - 1)
PLAIN = T + 1


# --------------------------------------------------------------------------
# The test for zero itself
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("left", "right"),
    [
        (FOLDED, PLAIN),
        ((T * y + y) / y, T + 1),
        (sp.Rational(2, 4), sp.Rational(1, 2)),
        ((T**2 - 1) / ((T - 1) * (T + 1)), 1),
        (0, 0),
        (sp.sqrt(2) ** 2, 2),
    ],
)
def test_expressions_that_denote_one_value(left: sp.Expr, right: sp.Expr) -> None:
    assert agree(left, right)


@pytest.mark.parametrize(
    ("left", "right"),
    [
        (T + 1, T + 2),
        (FOLDED, T),
        (sp.Rational(1, 3), sp.Rational(1, 4)),
        (T, 0),
    ],
)
def test_expressions_that_do_not(left: sp.Expr, right: sp.Expr) -> None:
    assert not agree(left, right)


def test_expand_would_have_missed_it() -> None:
    """The control on the old test, so that the finding does not return."""
    assert sp.expand(FOLDED - PLAIN) != 0
    assert agree(FOLDED, PLAIN)


def test_canonical_normalizes() -> None:
    assert canonical(FOLDED) == PLAIN


def test_canonical_is_not_conversion() -> None:
    """A normal form is not a conversion: a float stays a float."""
    assert canonical(sp.Float(0.25)) != sp.Rational(1, 4)


def test_is_zero() -> None:
    assert is_zero((T**2 - 1) / (T - 1) - T - 1)
    assert not is_zero(T)


# --------------------------------------------------------------------------
# COL-4: two ways of writing it are one point
# --------------------------------------------------------------------------


def test_COL4_two_spellings_of_one_point() -> None:  # noqa: N802
    """The blocker from the audit, in its original form."""
    with pytest.raises(ValueError, match="distinct points"):
        Collision(((FOLDED, 0), (PLAIN, 0)), (0, 0))


def test_the_coordinates_are_stored_in_normal_form() -> None:
    """So that ``__eq__`` and ``__hash__`` can agree with each other."""
    collision = Collision(((FOLDED, 0), (T, 0)), (0, 0))

    assert collision.points[0] == (PLAIN, sp.Integer(0))


def test_equality_and_hash_survive_a_rewriting() -> None:
    """Two ways of writing down one collision are one object."""
    folded = Collision(((FOLDED, 0), (T, 0)), (FOLDED, 0))
    plain = Collision(((PLAIN, 0), (T, 0)), (PLAIN, 0))

    assert folded == plain
    assert hash(folded) == hash(plain)


# --------------------------------------------------------------------------
# COL-3: a correct image coordinate, merely written differently
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def parametric() -> PolynomialMap:
    """F(x, y) = ((T + 1) x^2, y) over ZZ(T), with a collision."""
    return PolynomialMap((x, y), ((T + 1) * x**2, y))


def test_COL3_an_image_written_the_long_way(parametric: PolynomialMap) -> None:  # noqa: N802
    """The image at x = 1 is T + 1, written here as (T^2 - 1)/(T - 1)."""
    collision = Collision(((1, 0), (-1, 0)), (FOLDED, 0))

    assert collision.verify(parametric) is None


def test_COL3_still_rejects_a_wrong_image(parametric: PolynomialMap) -> None:  # noqa: N802
    """The normal form does not make the check lenient."""
    with pytest.raises(VerificationError) as failure:
        Collision(((1, 0), (-1, 0)), (T, 0)).verify(parametric)

    assert failure.value.obligation == "COL-3"


def test_a_parametric_collision_carries_through(parametric: PolynomialMap) -> None:
    collision = Collision.at(parametric, ((1, 0), (-1, 0)))

    assert collision.image == (PLAIN, sp.Integer(0))
    assert parametric.determinant() == 2 * (T + 1) * x


# --------------------------------------------------------------------------
# Points over a number field
#
# The normal form decided rational functions and treated a radical as an atom.
# Both directions of that broke, and both were found by measuring rather than
# by a test failing: the premise of work package 6 was that a collision over a
# number field could not be carried at all, and it could.
# --------------------------------------------------------------------------


NESTED = (sp.sqrt(2) + sp.sqrt(3), sp.sqrt(5 + 2 * sp.sqrt(6)))


def test_two_spellings_of_one_algebraic_number_agree() -> None:
    """The case ``cancel`` alone reports as two numbers.

    ``(sqrt(2) + sqrt(3))**2 = 5 + 2*sqrt(6)``, and both are positive, so the
    two are one number. ``cancel`` treats a radical as an atom and cannot see
    it.
    """
    left, right = NESTED

    assert agree(left, right)
    assert canonical(left) == canonical(right)


def test_the_normal_form_is_a_normal_form() -> None:
    """Equal values have to reach the same expression, not merely compare equal.

    COL-6 ties the hash of a collision to its equality as a set. A procedure
    that decides ``a == b`` pairwise and leaves two spellings standing would
    let equality and hashing disagree.
    """
    left, right = NESTED

    assert hash(canonical(left)) == hash(canonical(right))


def test_the_quadratic_extension_of_the_second_source_map() -> None:
    """Gao's collision lives over ``Q(sqrt(-23))``, and its points are compared.

    Three spellings of the coordinate that appears in it.
    """
    root = sp.sqrt(23) * sp.I

    assert agree(2 * root / 23, 2 * sp.I / sp.sqrt(23))
    assert agree(root**2, sp.Integer(-23))
    assert agree(sp.sqrt(-23), root)


def test_rational_functions_are_still_decided() -> None:
    """The class the normal form handled before, unchanged.

    ``sqrtdenest`` runs first now, and it must not disturb the case the module
    existed for.
    """
    parameter = sp.Symbol("T")

    assert agree((parameter**2 - 1) / (parameter - 1), parameter + 1)
    assert agree(sp.Rational(1, 2), sp.Rational(2, 4))
    assert not agree(parameter, parameter + 1)


def contradictory(polynomial: sp.Expr, root: sp.Expr) -> sp.AlgebraicNumber:
    """Return a number that holds a polynomial in ``T`` of another number.

    Each test takes a root of its own. SymPy can return such a number in place of
    a right one with the same root, as long as the process runs.
    """
    return sp.AlgebraicNumber((sp.Poly(polynomial, T), root))


def test_a_number_is_read_by_its_root() -> None:
    """The polynomial it holds says ``a**2 = 2``, and the root says ``a**2 = 47``."""
    a = contradictory(T**2 - 2, sp.sqrt(47))

    assert not is_zero(a**2 - 2)
    assert canonical(a**2 - 2) == 45
    assert canonical(a) == sp.sqrt(47)


def test_the_coefficients_of_a_number_are_not_reduced() -> None:
    """``as_expr`` of SymPy returns ``1``, the rest of ``T`` modulo ``T - 1``."""
    a = contradictory(T - 1, sp.sqrt(53))

    assert a.as_expr() == 1
    assert canonical(a) == sp.sqrt(53)


def test_a_number_inside_a_number_is_read_by_its_root() -> None:
    inner = contradictory(T**2 - 2, sp.sqrt(59))
    outer = contradictory(T**2 - 3, inner)

    assert canonical(outer**2) == 59


def test_a_number_with_coefficients_has_their_value() -> None:
    """The control, with numbers that SymPy made itself."""
    a = sp.AlgebraicNumber(sp.sqrt(61), [3, 0, 2, -1])

    assert canonical(a) == 185 * sp.sqrt(61) - 1
    assert agree(sp.AlgebraicNumber(sp.cbrt(3), [1, 5]), sp.cbrt(3) + 5)


def test_distinct_numbers_stay_distinct() -> None:
    """The negative control. Without it the check above finds everything equal."""
    assert not agree(sp.sqrt(2), sp.sqrt(3))
    assert not agree(sp.sqrt(2) + sp.sqrt(3), sp.sqrt(5 + 2 * sp.sqrt(6)) + 1)
    assert not agree(sp.sqrt(23) * sp.I, -sp.sqrt(23) * sp.I)


def test_a_number_of_higher_degree_has_no_one_normal_form() -> None:
    """The boundary, recorded so that a green run is not read as more.

    Ramanujan's identity: the two sides are one number of degree three. Their
    difference is zero, and the minimal polynomial of the difference proves
    it, so ``agree`` finds them equal since work package 7.3 of milestone
    0.10. Before, it found them unequal. The normal form writes a number in
    degree one or two only, so the two sides keep two normal forms, and two
    collisions at them compare unequal. A file cannot hold such a number.
    """
    assert agree(sp.cbrt(2) ** 3, sp.Integer(2))

    nested = sp.cbrt(sp.cbrt(2) - 1)
    denested = (
        sp.cbrt(sp.Rational(1, 9))
        - sp.cbrt(sp.Rational(2, 9))
        + sp.cbrt(sp.Rational(4, 9))
    )

    assert abs(complex(nested - denested)) < 1e-30
    assert agree(nested, denested)
    assert canonical(nested) != canonical(denested)


# --------------------------------------------------------------------------
# A number of a quadratic field, work package 7.3 of milestone 0.10
# --------------------------------------------------------------------------

ROOT = sp.sqrt(2)


def spread(value: sp.Expr, radicands: tuple[int, ...]) -> sp.Expr:
    """Return ``value`` written as a quotient with a sum of square roots below.

    The numerator is expanded, so ``value`` is not visible in the spelling.
    An audit of ``0.10.0rc3`` found ``sqrt(2)`` over the five radicands
    ``2, 3, 5, 6, 10`` kept as written, since ``radsimp`` stops at four terms.
    """
    below = sp.Add(*(sp.sqrt(d) for d in radicands))
    return sp.expand(value * below) / below


FIVE = (2, 3, 5, 6, 10)
SEVEN = (2, 3, 5, 6, 7, 10, 11)
NINE = (-2, -1, 2, 3, 5, 6, 7, 10, 11)

P, Q, R = 65537, 65539, 65543
"""Three primes. SymPy keeps ``sqrt(P**2 * Q)``, of 15 digits, as it is."""


QUADRATIC_SPELLINGS = [
    (1 / (1 + ROOT), ROOT - 1),
    (3 / (2 - ROOT), 3 + 3 * ROOT / 2),
    ((1 + ROOT) ** -2, 3 - 2 * ROOT),
    (1 / (1 + sp.sqrt(-23)), sp.Rational(1, 24) - sp.sqrt(-23) / 24),
    (sp.cbrt(7 + 5 * ROOT), 1 + ROOT),
    (sp.cbrt(7 + 5 * ROOT) - ROOT, sp.Integer(1)),
    (-(sp.Integer(-1) ** sp.Rational(1, 3)), -sp.Rational(1, 2) - sp.sqrt(-3) / 2),
    (T * sp.cbrt(7 + 5 * ROOT) - T * ROOT, T),
    (1 / (T + ROOT), (T - ROOT) / (T**2 - 2)),
    ((T**2 - 2) / (T + ROOT), T - ROOT),
    ((ROOT * T + 2) / (T + ROOT), ROOT),
    (spread(ROOT, FIVE), ROOT),
    (spread(3 + 5 * ROOT, SEVEN), 3 + 5 * ROOT),
    (spread(sp.sqrt(-2), NINE), sp.sqrt(-2)),
    (spread(sp.Rational(1, 3) + sp.sqrt(-23), NINE), sp.Rational(1, 3) + sp.sqrt(-23)),
    (spread(T + ROOT, FIVE), T + ROOT),
    (spread(ROOT, (6, 10, 15)), ROOT),
    (kept(P**2 * Q), P * sp.sqrt(Q)),
    (sp.I * kept(P**2 * Q), P * sp.sqrt(-Q)),
    (T * kept(P**2 * Q) + 1, P * T * sp.sqrt(Q) + 1),
    (sp.sqrt(P * Q) / sp.sqrt(P * R), sp.sqrt(Q * R) / R),
    (sp.sqrt(P * Q) * (1 + sp.sqrt(P)), sp.sqrt(P * Q) + P * sp.sqrt(Q)),
    (
        sp.sqrt(P * Q) / (T + sp.sqrt(P)),
        (T * sp.sqrt(P * Q) - P * sp.sqrt(Q)) / (T**2 - P),
    ),
    (1 / (T + kept(P**2 * Q)), (T - P * sp.sqrt(Q)) / (T**2 - P**2 * Q)),
]
"""Pairs of one value: a spelling, and the form ``a + b sqrt(d)``.

The form is the one the readers give, written by hand. ``-(-1)**(1/3)`` is the
case where SymPy returns the minimal polynomial ``z**3 - 1``, which is not
irreducible.
"""


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize(("spelling", "form"), QUADRATIC_SPELLINGS)
def test_a_number_of_a_quadratic_field_has_one_normal_form(
    spelling: sp.Expr, form: sp.Expr
) -> None:
    """FMT-12 asks this, and ``Collision`` compares in this form."""
    assert canonical(spelling) == canonical(form)
    assert canonical(canonical(spelling)) == canonical(spelling)


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize(("spelling", "form"), QUADRATIC_SPELLINGS)
def test_the_normal_form_keeps_the_value(spelling: sp.Expr, form: sp.Expr) -> None:
    """The negative control: a normal form that took the other root of a
    quadratic, or another number, would differ from the spelling here."""
    value = {T: sp.Rational(3, 7)}

    assert abs(complex((canonical(spelling) - spelling).subs(value))) < 1e-30
    assert abs(complex((form - spelling).subs(value))) < 1e-30


def test_the_base_of_the_radicands_is_coprime() -> None:
    """``6``, ``10`` and ``15`` share factors, and the sign changes come from
    ``2``, ``3`` and ``5``. A sign change of ``sqrt(6)`` alone is no
    automorphism, since ``sqrt(6) * sqrt(10) = 2 * sqrt(15)``."""
    assert sorted(_coprime_base([6, 10, 15])) == [2, 3, 5]
    assert sorted(_coprime_base([12, 18])) == [2, 3]
    assert _coprime_base([]) == []


def test_a_square_in_a_radicand_changes_no_sign() -> None:
    """SymPy keeps ``sqrt(p*q) * sqrt(p)`` as ``sqrt(p**2 * q)`` for large
    primes, and its value is ``p*sqrt(q)``. The base of the two radicands is
    ``p**2`` and ``q``. Changing the sign of ``sqrt(p**2 * q)`` by ``p**2``
    alone is no automorphism, and it would make the image of ``below`` zero.
    So the only sign change is the one by ``q``, which changes both roots."""
    p, q = sp.nextprime(10**20), sp.nextprime(10**30)
    below = sp.sqrt(p * q) * sp.sqrt(p) + p * sp.sqrt(q)
    (flip,) = _automorphisms(below)

    assert sorted(_coprime_base([q, p * p * q])) == [q, p * p]
    assert below.xreplace(flip(below)) == -below
    assert canonical(1 / below) == sp.sqrt(q) / (2 * p * q)


def test_a_sign_change_that_changes_nothing_is_skipped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The radicands of the audit of ``0.10.0rc4``: four roots, 15 sign
    changes, and three that change the denominator they meet.

    Each of the others squared the denominator. The result was right, so only
    the integers on the way show the defect. The audit has the same sum below
    ``sqrt(2)`` times itself, where 14 sign changes are left.
    """
    below = sp.Add(
        *(sp.sqrt(n) for n in (12010601746, 29910276561, 82313703095, 271975240327))
    )
    seen: list[sp.Expr] = []
    expand = sp.expand

    def recorded(expression: sp.Expr) -> sp.Expr:
        seen.append(expand(expression))
        return seen[-1]

    monkeypatch.setattr(sp, "expand", recorded)
    result = _cleared(1 / below)
    monkeypatch.undo()

    integers = [int(value) for value in seen if value.is_Integer]
    assert len(_automorphisms(below)) == 15
    assert len(seen) == 2 * 3
    assert [abs(n).bit_length() < 200 for n in integers] == [True]
    assert sp.expand(result * below) == 1


def test_a_sign_change_after_one_that_is_skipped_still_counts() -> None:
    """The loop may skip and may not end there. Of the three sign changes of
    this denominator the first and the last change it, and the second does
    not change what the first has left."""
    below = sp.sqrt(6) + sp.sqrt(7) + sp.sqrt(14)
    result = _cleared(1 / below)

    assert not sp.fraction(result)[1].atoms(sp.Pow)
    assert sp.expand(result * below) == 1


@pytest.mark.parametrize(
    "value",
    [sp.cbrt(2), sp.sqrt(2 + ROOT), sp.pi, sp.sqrt(T), 1 / (1 + sp.sqrt(T))],
    ids=["cube root of 2", "degree four", "pi", "root of T", "root of T below"],
)
def test_what_is_not_in_a_quadratic_field_keeps_its_spelling(value: sp.Expr) -> None:
    """A number of higher degree, a transcendental number and a root of a
    symbol stay as they are. A file cannot hold any of them."""
    assert canonical(value) == sp.cancel(sp.together(value))


# --------------------------------------------------------------------------
# A square factor of a radicand, work package 9.1 of milestone 0.10
# --------------------------------------------------------------------------

LARGE_P, LARGE_R = sp.nextprime(10**20), sp.nextprime(10**21)
"""Two primes of 21 and 22 digits, so ``LARGE_P**2`` is past the limit."""


@pytest.mark.usefixtures("sympy_forgets")
def test_sympy_keeps_a_square_factor_until_it_has_factored_the_radicand() -> None:
    """SymPy remembers factorizations, and ``sqrtdenest`` stopped at a root
    made before one: it builds the root again and gets a product.

    ``dumps`` factors a radicand, so a second collision at the same root could
    stop with an ``AttributeError``. The last lines are the control: SymPy has
    the behavior this test is about.
    """
    p, q = P, Q
    root = kept(p**2 * q)
    assert sp.sqrt(p**2 * q) == root

    sp.factorint(p**2 * q)
    clear_cache()
    assert canonical(root) == p * sp.sqrt(q)
    assert canonical(1 + root) == 1 + p * sp.sqrt(q)

    clear_cache()
    assert sp.sqrt(p**2 * q) == p * sp.sqrt(q) != root
    with pytest.raises(AttributeError):
        sp.sqrtdenest(root)


@pytest.mark.usefixtures("sympy_forgets")
def test_a_second_radicand_shows_a_square_factor_of_any_length() -> None:
    """Greatest common divisors find it, and nothing is factored.

    In the second case neither radicand is within the limit, and what they
    share is not a prime but the factor under both roots.
    """
    root, other = kept(LARGE_P**2 * Q), kept(LARGE_R**2 * Q)

    assert square_factors([root, sp.sqrt(Q)]) == {root: LARGE_P * sp.sqrt(Q)}
    assert square_factors([root, other]) == {
        root: LARGE_P * sp.sqrt(Q),
        other: LARGE_R * sp.sqrt(Q),
    }


@pytest.mark.usefixtures("sympy_forgets")
def test_a_long_radicand_is_not_factored() -> None:
    """The boundary. Alone, the root shows no square factor, and with a root
    that shares nothing it shows none either."""
    root = kept(LARGE_P**2 * Q)

    assert LARGE_P**2 * Q > 10**RADICAND_DIGITS
    assert square_factors([root]) == {}
    assert square_factors([root, sp.sqrt(R)]) == {}
    assert canonical(root) == root


@pytest.mark.usefixtures("sympy_forgets")
def test_an_odd_power_under_a_root_keeps_one_factor() -> None:
    """``P**3 * Q`` beside ``P * R``: the base has ``P``, ``Q`` and ``R``, and
    the exponent three gives one ``P`` outside and one inside."""
    root = kept(P**3 * Q)

    assert square_factors([root, sp.sqrt(P * R)]) == {root: P * sp.sqrt(P * Q)}
    assert square_factors([sp.sqrt(P * R), sp.sqrt(P * Q)]) == {}


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize("p", [P, LARGE_P], ids=["15 digits", "45 digits"])
def test_the_comparison_sees_through_a_square_factor(p: int) -> None:
    """COL-3 and COL-4 rest on ``agree``. Two spellings agree at any length,
    since their difference holds both, and two numbers do not."""
    root = kept(p**2 * Q)

    assert agree(root, p * sp.sqrt(Q))
    assert not agree(root, -p * sp.sqrt(Q))
    assert not agree(root, (p + 1) * sp.sqrt(Q))


# --------------------------------------------------------------------------
# An expression that SymPy has not evaluated, work package 10.2 of milestone
# 0.10
# --------------------------------------------------------------------------

HELD_SUM = sp.Add(-20, -3, evaluate=False)

UNEVALUATED = [
    pytest.param(kept(-23), sp.sqrt(23) * sp.I, id="-23"),
    pytest.param(kept(-2), sp.sqrt(2) * sp.I, id="-2"),
    pytest.param(kept(-1), sp.I, id="-1"),
    pytest.param(kept(0), sp.S.Zero, id="0"),
    pytest.param(kept(1), sp.S.One, id="1"),
    pytest.param(kept(-(P**2) * Q), P * sp.sqrt(Q) * sp.I, id="a square factor"),
    pytest.param(
        sp.Pow(HELD_SUM, sp.S.Half, evaluate=False), sp.sqrt(23) * sp.I, id="a sum"
    ),
    pytest.param(1 / (1 + kept(-1)), (1 - sp.I) / 2, id="in a denominator"),
    pytest.param(sp.cos(kept(1)), sp.cos(1), id="in a function"),
]


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize(("held", "value"), UNEVALUATED)
def test_an_unevaluated_root_has_the_normal_form_of_its_value(
    held: sp.Expr, value: sp.Expr
) -> None:
    """The last line is the control: ``sqrtdenest`` stops at each of them, so
    the test is about the step that runs before it."""
    assert canonical(held) == canonical(value)
    with pytest.raises(AttributeError):
        sp.sqrtdenest(held)


@pytest.mark.parametrize("radicand", [2, 8, 9])
def test_an_unevaluated_root_of_an_integer_above_one(radicand: int) -> None:
    """These never stopped the normal form, and their values stay."""
    assert canonical(kept(radicand)) == sp.sqrt(radicand)


def test_rebuilding_leaves_an_argument_that_is_no_expression() -> None:
    """The limits of an integral are a tuple. The integrand is built again."""
    t = sp.Symbol("t")
    held = sp.Integral(sp.Mul(kept(-1), t, evaluate=False), (t, 0, 1))

    assert _rebuilt(held) == sp.Integral(sp.I * t, (t, 0, 1)) != held


# --------------------------------------------------------------------------
# The proof that two values differ, work package 10.3 of milestone 0.10
# --------------------------------------------------------------------------

u = sp.Symbol("u")
odd = sp.Symbol("n", odd=True)
negative = sp.Symbol("m", negative=True)
two, too = sp.symbols("a b", even=True, prime=True)
nought = sp.Symbol("z", zero=True)
composite = sp.Symbol("c", composite=True)
imaginary = sp.Symbol("j", imaginary=True)
transcendental = sp.Symbol("s", transcendental=True)
bit, bat = sp.symbols(
    "d e", integer=True, nonnegative=True, prime=False, composite=False
)
f, g = sp.Function("f"), sp.Function("g")
ONE = sp.sin(1) ** 2 + sp.cos(1) ** 2
SMALL = sp.Rational(1, 10**400)

DIFFERENT = {
    "a small rational": (SMALL, 0),
    "a surd beside an integer": (sp.sqrt(10**800 + 1), 10**400),
    "a parameter": (T, 1),
    "beside one": (ONE + sp.Rational(1, 10**200), 1),
    "pi": (sp.pi, 3),
    "e": (sp.E, 3),
    "exp": (sp.exp(sp.I), 1),
    "log": (sp.log(2), 1),
    "tan": (sp.tan(1), 1),
    "tanh": (sp.tanh(1), 1),
    "cube root": (sp.cbrt(2), sp.cbrt(3)),
    "negative cube root": (sp.cbrt(1 - sp.sqrt(2)), -1),
    "negative power": (ONE**-2, 2),
    "real root": (sp.CRootOf(x**5 - x - 1, 0), 1),
    "complex root": (sp.CRootOf(x**5 - x - 1, 1), 0),
    "root of a parameter": (sp.sqrt(T), 0),
    "function of a parameter": (sp.sin(T), 0),
    "two parameters": (sp.exp(T), sp.exp(u)),
    "negative parameter": (sp.exp(negative), 1),
    "odd parameter": (sp.sin(sp.pi * odd / 2), 0),
    "a parameter that is zero, beside one": (nought, 1),
    "a parameter that is two": (two, 3),
    "a parameter that is zero or one": (bit, 0),
    "two that are zero or one": (1 - bit - bat, 0),
    "an imaginary parameter": (sp.exp(imaginary), 2),
    "an irrational parameter": (sp.Symbol("i", irrational=True) * T, 0),
    "a transcendental parameter": (transcendental * T, T),
    "20 positive parameters": (sum(sp.symbols("p:20", positive=True)), 0),
    "undefined functions": (f(T), g(T)),
    "undefined function": (f(T), f(u)),
}

NOT_SHOWN = {
    "sin and cos": (ONE, 1),
    "log": (sp.log(6), sp.log(2) + sp.log(3)),
    "exp": (sp.exp(sp.I), sp.cos(1) + sp.I * sp.sin(1)),
    "tan": (sp.tan(1), sp.sin(1) / sp.cos(1)),
    "cosh": (sp.cosh(1) ** 2 - sp.sinh(1) ** 2, 1),
    "roots": (
        sp.CRootOf(x**5 - x - 1, 0),
        2 * sp.CRootOf(32 * x**5 - 2 * x - 1, 0),
    ),
    "beside the cut": (sp.log(-1 + sp.I * (ONE - 1)), sp.I * sp.pi),
    "erf at zero": (sp.erf(ONE - 1), 0),
    "sign at zero": (sp.sign(ONE - 1), 0),
    "function of a parameter": (sp.sin(T) ** 2 + sp.cos(T) ** 2, 1),
    "two parameters": (sp.exp(T + u), sp.exp(T) * sp.exp(u)),
    "odd parameter": (sp.cos(sp.pi * odd / 2), 0),
    "equal parameters": (f(two), f(too)),
    "functions of parameters without a known value": (
        f(sp.Symbol("k", transcendental=True, imaginary=True)),
        f(sp.Symbol("l", transcendental=True, imaginary=True)),
    ),
    "two parameters that are two": (two, too),
    "a parameter that is zero": (nought, -nought),
    "a multiple of it": (T * nought, 0),
    "a surd times a difference": (sp.sqrt(3) * (two - 2), 0),
    "a function that is zero": (sp.Function("h", zero=True)(T), 0),
    "a parameter that is infinite": (sp.Symbol("w", infinite=True), 0),
    "undefined function of a number": (f(ONE), f(1)),
}


@pytest.mark.parametrize(("left", "right"), DIFFERENT.values(), ids=DIFFERENT)
def test_two_values_are_shown_to_differ(left: sp.Expr, right: sp.Expr) -> None:
    """The control of the next test."""
    assert differ(left, right)
    assert differ(right, left)
    assert not differ(left, left)


@pytest.mark.parametrize(("left", "right"), NOT_SHOWN.values(), ids=NOT_SHOWN)
def test_two_spellings_of_one_value_do_not_differ(
    left: sp.Expr, right: sp.Expr
) -> None:
    """Each pair is one value. ``agree`` finds some of them equal and not the
    others, and COL-4 took that as a proof that the others differ."""
    assert not differ(left, right)
    assert not differ(right, left)


def test_a_value_that_differs_can_stay_undecided() -> None:
    """The boundary COL-4 states, and not a defect: these are not zero."""
    assert not differ(sp.erf(1), 0)
    assert not differ(ONE + SMALL, 1)
    assert not differ(sp.Symbol("j", transcendental=True, imaginary=True), 0)
    assert not differ((composite - 4) * (composite - 9), 0)
    assert not differ(sp.cbrt(-ONE), -1)


def _context(precision: int) -> MPIntervalContext:
    context = MPIntervalContext()
    context.prec = precision
    return context


def test_the_logarithm_is_not_taken_across_its_cut() -> None:
    """``mpmath`` returns the bounds of the second one in the wrong order. On
    the negative axis and beside it there is an answer."""
    context = _context(64)
    small = context.mpf([0, 1]) / 2**40
    across = [(-1, small), (-1, -small), (small, small), (small - small, 0)]

    for real, imag in across:
        with pytest.raises(ArithmeticError):
            _logarithm(context.mpc(real, imag), context)
    assert _logarithm(context.mpc(-1, 0), context).imag.a > 3
    assert _logarithm(context.mpc(-1, small - 1), context).imag.b < 0


def test_a_rectangle_holds_the_number() -> None:
    """At 80 bits the interval of ``mpmath`` for this argument does not hold
    it, by about one unit in the last place."""
    context = _context(80)
    held = _enclosure(sp.log(sp.Rational(3, 2) + sp.I), context).imag
    exact = _enclosure(sp.log(sp.Rational(3, 2) + sp.I), _context(300)).imag

    lower, upper = (sp.Rational(*_ratio(bound)) for bound in (held.a, held.b))
    inside = [sp.Rational(*_ratio(bound)) for bound in (exact.a, exact.b)]
    assert all(lower < value < upper for value in inside)


def test_the_rectangle_of_every_part_is_bounded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A rectangle for a root that ends at zero stands in here. Its inverse has
    no lower bound, and the exponential function of that is bounded."""
    root = sp.CRootOf(x**5 - x - 1, 0)

    def held(upper: int) -> None:
        monkeypatch.setattr(
            "kellermap.canonical._root_enclosure",
            lambda number, context: context.mpc(context.mpf([-2, upper]), 0),
        )

    held(-1)
    assert _enclosure(sp.exp(1 / root), _context(64)).real.b < 1
    held(0)
    with pytest.raises(ArithmeticError):
        _enclosure(sp.exp(1 / root), _context(64))


def _ratio(point: object) -> tuple[int, int]:
    """Return a point interval as a quotient of two integers."""
    from mpmath.libmp import to_rational

    p, q = to_rational(point._mpi_[0])  # type: ignore[attr-defined]
    return int(p), int(q)
