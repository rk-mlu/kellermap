import itertools
import math
import random

import pytest
import sympy as sp
from sympy.combinatorics import Permutation
from sympy.polys.agca.extensions import FiniteExtension

from kellermap import (
    Certificate,
    Collision,
    CompressionStep,
    ElementaryFactor,
    PolynomialMap,
    TranslationStep,
    Transvection,
    examples,
)
from kellermap.bcw import BCWStep, Fresh, HomogenizationStep, UnipotentStep
from kellermap.canonical import agree
from kellermap.errors import InvariantError, VerificationError
from kellermap.lift import SymmetricLiftStep
from kellermap.polynomial_map import determinant_without_division
from kellermap.reduction import LinearStep
from kellermap.variables import IndexedVariableFactory


@pytest.fixture
def F() -> PolynomialMap:
    """A simple linear map with Jacobian determinant -2."""
    x, y = sp.symbols("x y")
    return PolynomialMap(variables=(x, y), components=(x + y, x - y))


# --------------------------------------------------------------------------
# Smoke tests: every public method is called at least once.
# --------------------------------------------------------------------------


def test_dimension(F: PolynomialMap) -> None:
    assert F.dimension == 2


def test_matrix(F: PolynomialMap) -> None:
    x, y = F.variables
    assert F.matrix == sp.Matrix([x + y, x - y])


def test_matrix_is_cached(F: PolynomialMap) -> None:
    """Regression: cached_property needs a __dict__, so no slots=True."""
    assert F.matrix is F.matrix


def test_jacobian(F: PolynomialMap) -> None:
    assert F.jacobian() == sp.Matrix([[1, 1], [1, -1]])


def test_determinant(F: PolynomialMap) -> None:
    assert F.determinant() == -2


def test_degree(F: PolynomialMap) -> None:
    assert F.degree() == 1


def test_compose(F: PolynomialMap) -> None:
    x, y = F.variables
    G = PolynomialMap((x, y), (x * y, x))

    composed = F.compose(G)

    expected = (x * y + x, x * y - x)
    assert all(
        sp.expand(a - b) == 0
        for a, b in zip(composed.components, expected, strict=True)
    )


def test_compose_with_identity(F: PolynomialMap) -> None:
    identity = PolynomialMap(F.variables, F.variables)
    assert F.compose(identity).components == F.components


def test_compose_is_simultaneous(F: PolynomialMap) -> None:
    """Regression: subs(dict) substitutes sequentially, xreplace at once."""
    x, y = F.variables
    swap = PolynomialMap((x, y), (y, x))

    assert F.compose(swap).components == (y + x, y - x)


def test_call_is_simultaneous(F: PolynomialMap) -> None:
    """Regression: the same trap as in compose."""
    x, y = F.variables
    assert F(y, x) == sp.Matrix([y + x, y - x])


def test_extend(F: PolynomialMap) -> None:
    x, y = F.variables
    extended = F.extend(2)

    assert extended.dimension == 4
    assert extended.variables[:2] == (x, y)
    assert extended.components[2:] == extended.variables[2:]


def test_call(F: PolynomialMap) -> None:
    assert F(sp.Integer(1), sp.Integer(2)) == sp.Matrix([3, -1])


def test_call_wrong_arity(F: PolynomialMap) -> None:
    with pytest.raises(ValueError, match="Expected 2 arguments"):
        F(sp.Integer(1))


def test_repr(F: PolynomialMap) -> None:
    assert repr(F).startswith("PolynomialMap(")


def test_frozen(F: PolynomialMap) -> None:
    """frozen=True takes the part that slots=True cannot play here."""
    from dataclasses import FrozenInstanceError

    with pytest.raises(FrozenInstanceError):
        F.variables = ()  # type: ignore[misc]


def test_hashable(F: PolynomialMap) -> None:
    assert len({F, F}) == 1


# --------------------------------------------------------------------------
# Equality and hash
#
# eq=False in the dataclass decorator: __eq__ and __hash__ are written by hand
# and therefore have to be checked on their own. len({F, F}) == 1 tests
# identity only and not equality.
# --------------------------------------------------------------------------


def test_equal_maps_built_separately_compare_equal(F: PolynomialMap) -> None:
    x, y = F.variables
    twin = examples.sum_and_difference()

    assert twin is not F
    assert twin == F


def test_equality_is_polynomial_not_syntactic(F: PolynomialMap) -> None:
    """The normalisation the PolyRing performs can be trusted."""
    x, y = F.variables
    unexpanded = PolynomialMap((x, y), ((x + y) * (x - y) / (x - y), x - y))

    assert unexpanded == F


def test_maps_differing_in_a_component_are_unequal(F: PolynomialMap) -> None:
    x, y = F.variables

    assert PolynomialMap((x, y), (x + y, x + y)) != F


def test_maps_differing_in_the_variables_are_unequal() -> None:
    """The same components, other carrier variables: different maps."""
    x, y, u, v = sp.symbols("x y u v")

    assert PolynomialMap.identity((x, y)) != PolynomialMap.identity((u, v))


def test_variable_order_matters(F: PolynomialMap) -> None:
    """(x, y) and (y, x) generate different rings."""
    x, y = F.variables

    assert PolynomialMap((y, x), (x + y, x - y)) != F


def test_equality_with_a_foreign_type_is_not_implemented(F: PolynomialMap) -> None:
    assert F.__eq__(object()) is NotImplemented
    assert F != object()


def test_equal_maps_share_a_hash(F: PolynomialMap) -> None:
    """The promise __hash__ makes: a == b implies hash(a) == hash(b)."""
    x, y = F.variables
    twin = examples.sum_and_difference()

    assert hash(twin) == hash(F)
    assert len({F, twin}) == 1


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------


def test_length_mismatch() -> None:
    x, y = sp.symbols("x y")
    with pytest.raises(ValueError, match="differ"):
        PolynomialMap((x, y), (x + y,))


def test_duplicate_variables() -> None:
    x = sp.Symbol("x")
    with pytest.raises(ValueError, match="pairwise distinct"):
        PolynomialMap((x, x), (x, x))


def test_variables_must_be_symbols() -> None:
    x, y = sp.symbols("x y")
    with pytest.raises(TypeError, match="SymPy symbols"):
        PolynomialMap((x, x * y), (x, y))


def test_compose_requires_same_variables() -> None:
    x, y, u, v = sp.symbols("x y u v")
    F = PolynomialMap.identity((x, y))
    G = PolynomialMap.identity((u, v))
    with pytest.raises(ValueError, match="different variables"):
        F.compose(G)


# --------------------------------------------------------------------------
# Degree and order relative to the map's own variables
# --------------------------------------------------------------------------


def test_degree_ignores_parameters() -> None:
    """Regression: total_degree without generators counts foreign symbols.

    BCW Section 4 computes over k[T], where T is a scalar and not a variable.
    """
    x, y, T = sp.symbols("x y T")
    F = PolynomialMap((x, y), (T**5 * x**2, y))

    assert F.degree() == 2


def test_degree_ignores_symbolic_coefficients() -> None:
    x, y, a = sp.symbols("x y a")
    F = PolynomialMap((x, y), (a**3 * x, y))

    assert F.degree() == 1


def test_order(F: PolynomialMap) -> None:
    assert F.order() == 1


def test_order_ignores_parameters() -> None:
    x, y, T = sp.symbols("x y T")
    F = PolynomialMap((x, y), (x**3 + T**9 * y**2, x))

    assert F.order() == 1


def test_order_skips_zero_components() -> None:
    x, y = sp.symbols("x y")
    F = PolynomialMap((x, y), (sp.Integer(0), x**2))

    assert F.order() == 2


def test_order_of_zero_map_is_infinite() -> None:
    x, y = sp.symbols("x y")
    F = PolynomialMap((x, y), (sp.Integer(0), sp.Integer(0)))

    assert F.order() == math.inf


def test_displacement(F: PolynomialMap) -> None:
    x, y = F.variables
    assert F.displacement().components == (y, x - 2 * y)


def test_identity_lies_in_every_MA() -> None:
    x, y = sp.symbols("x y")
    identity = PolynomialMap.identity((x, y))

    assert identity.filtration_degree() == math.inf
    assert identity.is_in_MA(17)


# --------------------------------------------------------------------------
# The filtration MA^d of BCW, Proposition (3.1), formula (1)
# --------------------------------------------------------------------------


def test_bcw_G_lies_in_MA1() -> None:
    """G = (X1 - X3*X4, X2, X3, X4) displaces by order 2, so it lies in MA^1."""
    X1, X2, X3, X4 = sp.symbols("X1 X2 X3 X4")
    G = examples.product_shear()

    assert G.filtration_degree() == 1
    assert G.is_in_MA(1)


def test_bcw_H_lies_in_MA1_when_P_and_Q_are_quadratic() -> None:
    """First part of the proof: deg P, deg Q >= 2, so H lies in MA^1."""
    X1, X2, X3, X4 = sp.symbols("X1 X2 X3 X4")
    H = PolynomialMap((X1, X2, X3, X4), (X1, X2, X3 + X1**2, X4 + X2**2))

    assert H.filtration_degree() == 1
    assert H.is_in_MA(1)


def test_bcw_H_lies_only_in_MA0_when_P_is_linear() -> None:
    """The linearisation part: P = X1 has degree 1, so BCW require only EA^0."""
    X1, X2, X3, X4 = sp.symbols("X1 X2 X3 X4")
    H = PolynomialMap((X1, X2, X3, X4), (X1, X2, X3 + X1, X4 + X1 * X2))

    assert H.filtration_degree() == 0
    assert H.is_in_MA(0)
    assert not H.is_in_MA(1)


# --------------------------------------------------------------------------
# A regression test against an example from the literature
# --------------------------------------------------------------------------

# Alpoege's counterexample to the Jacobian conjecture, X post of 20 July 2026.
# The collision is the rational collision Tao recorded.

ALPOEGE_COLLISION = (
    (sp.Integer(0), sp.Integer(0), sp.Rational(-1, 4)),
    (sp.Integer(1), sp.Rational(-3, 2), sp.Rational(13, 2)),
    (sp.Integer(-1), sp.Rational(3, 2), sp.Rational(13, 2)),
)

ALPOEGE_IMAGE = sp.Matrix([sp.Rational(-1, 4), 0, 0])


@pytest.fixture
def alpoege() -> PolynomialMap:
    x, y, z = sp.symbols("x y z")

    return PolynomialMap(
        variables=(x, y, z),
        components=(
            (1 + x * y) ** 3 * z + y**2 * (1 + x * y) * (4 + 3 * x * y),
            y + 3 * x * (1 + x * y) ** 2 * z + 3 * x * y**2 * (4 + 3 * x * y),
            2 * x - 3 * x**2 * y - x**3 * z,
        ),
    )


def test_alpoege_is_a_keller_map(alpoege: PolynomialMap) -> None:
    """The Jacobian determinant is constant and invertible."""
    determinant = alpoege.determinant()

    assert determinant.free_symbols == set()
    assert determinant == -2


def test_alpoege_is_not_injective(alpoege: PolynomialMap) -> None:
    """The substance: three distinct preimages of one point.

    Together with the constant determinant this refutes the Jacobian
    conjecture in dimension 3.
    """
    assert len(set(ALPOEGE_COLLISION)) == 3

    images = [sp.expand(alpoege(*point)) for point in ALPOEGE_COLLISION]

    assert all(image == ALPOEGE_IMAGE for image in images)


def test_alpoege_degree(alpoege: PolynomialMap) -> None:
    assert alpoege.dimension == 3
    assert alpoege.degree() == 7


# --------------------------------------------------------------------------
# PolyRing backend
# --------------------------------------------------------------------------


def test_internal_backend_is_polyring(F: PolynomialMap) -> None:
    from sympy.polys.rings import PolyElement, PolyRing

    assert isinstance(F.ring, PolyRing)
    assert all(isinstance(component, PolyElement) for component in F.to_polynomials())


def test_from_ring_preserves_polynomial_map() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    R, x, y = ring("x,y", QQ)
    F = PolynomialMap.from_ring(R, (x + y, x - y))

    assert F.variables == R.symbols
    assert F.components == (R.symbols[0] + R.symbols[1], R.symbols[0] - R.symbols[1])


def test_from_ring_copies_mutable_polynomials() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    R, x, y = ring("x,y", QQ)
    first = x + y
    F = PolynomialMap.from_ring(R, (first, x - y))

    first[R.zero_monom] = R.domain.one

    assert F.components == (R.symbols[0] + R.symbols[1], R.symbols[0] - R.symbols[1])


def test_to_polynomials_returns_defensive_copies(F: PolynomialMap) -> None:
    polynomials = F.to_polynomials()
    polynomials[0][F.ring.zero_monom] = F.ring.domain.one

    x, y = F.variables
    assert F.components == (x + y, x - y)


def test_non_polynomial_component_is_rejected() -> None:
    x, y = sp.symbols("x y")

    with pytest.raises(ValueError, match="must be polynomials"):
        PolynomialMap((x, y), (sp.sin(x), y))


def test_compose_unifies_compatible_coefficient_domains() -> None:
    x, y, T = sp.symbols("x y T")
    F = examples.parametric_swap()
    G = PolynomialMap((x, y), (x / 2, y))

    assert F.compose(G).components == (T * x / 2 + y, x / 2)


def test_determinant_with_symbolic_coefficient_domain() -> None:
    x, y, T = sp.symbols("x y T")
    F = PolynomialMap((x, y), (T * x + y, x - y))

    assert F.determinant() == -T - 1


def test_extend_avoids_coefficient_domain_symbol_collision() -> None:
    x, y, X3 = sp.symbols("x y X3")
    F = PolynomialMap((x, y), (X3 * x, y))

    extended = F.extend(2)

    assert extended.variables == (x, y, sp.Symbol("X4"), sp.Symbol("X5"))
    assert extended.components[-2:] == extended.variables[-2:]


def test_extend_rejects_negative_size(F: PolynomialMap) -> None:
    with pytest.raises(ValueError, match="non-negative"):
        F.extend(-1)


def test_extend_by_zero_returns_same_object(F: PolynomialMap) -> None:
    assert F.extend(0) is F


# --------------------------------------------------------------------------
# The determinant strategy: unipotent carrier block and Schur complement
# --------------------------------------------------------------------------

X1, X2, X3, X4 = sp.symbols("X1 X2 X3 X4")

# Candidates for the cross-check: with and without a carrier block, with
# rational and with symbolic coefficients.
DETERMINANT_CASES = [
    PolynomialMap((X1, X2), (X1, X2)),
    PolynomialMap((X1, X2), (X1 + X2, X1 - X2)),
    PolynomialMap((X1, X2), (X1**2, X2)),
    PolynomialMap((X1, X2), (X1 * X2 + 1, X1 - X2**2)),
    PolynomialMap((X1, X2), (X1 + X2**2, X2 + X1**2)),
    PolynomialMap((X1, X2), (sp.Symbol("T") * X1 + X2, X1 - X2)),
    examples.product_shear(),
    examples.paired_shear(),
    PolynomialMap((X1, X2, X3), (X1 + X2 * X3, X2 + X3**2, X3)),
]


@pytest.mark.parametrize("F", DETERMINANT_CASES)
def test_determinant_matches_an_expression_valued_computation(
    F: PolynomialMap,
) -> None:
    """A cross-representation test as ``docs/architecture.md`` requires.

    The reference runs entirely over ``Expr``, through SymPy's own
    ``Matrix.jacobian`` and ``Matrix.det``. It therefore depends on no part of
    this project's ``DomainMatrix`` integration or of the choice of strategy.
    """
    reference = sp.Matrix(F.components).jacobian(sp.Matrix(F.variables)).det()

    assert sp.expand(F.determinant() - reference) == 0


@pytest.mark.parametrize("F", DETERMINANT_CASES)
def test_schur_complement_agrees_with_the_full_expansion(
    F: PolynomialMap,
) -> None:
    """Both strategies have to give the same polynomial.

    The reduction and the expansion, not two determinants: `determinant()`
    reduces by the Schur complement first and this expands the whole Jacobian.
    The expansion was `DomainMatrix.det()` until `0.7.0rc12` and is the same
    division-free function now, so what this checks is the reduction. MAP-4
    has its own control against an independent expansion elsewhere in the
    suite.
    """
    reference = F._determinant_of_block(F._jacobian_polynomials)

    assert F.determinant() == reference.as_expr()


def test_elementary_automorphism_is_unipotent_throughout() -> None:
    """The boundary case: the leading block is empty and the determinant
    follows from the structure and not from an expansion."""
    G = examples.product_shear()

    assert G.carrier_indices == (0, 1, 2, 3)
    assert G.determinant() == 1


def test_carrier_requires_a_unit_diagonal_entry() -> None:
    """dF_i/dX_i has to be exactly 1 and not merely constant."""
    F = examples.doubled_shear()

    assert F.carrier_indices == (1,)


def test_carrier_drops_coordinates_on_a_dependency_cycle() -> None:
    """X1 depends on X2 and X2 on X1: the block is not nilpotent.

    The diagonal is 1 twice here, and the detection must not be misled by that,
    otherwise the Neumann series would diverge.
    """
    F = PolynomialMap((X1, X2), (X1 + X2**2, X2 + X1**2))

    assert F.carrier_indices == ()
    assert F.determinant() == 1 - 4 * X1 * X2


def test_carrier_keeps_an_acyclic_chain() -> None:
    """The same diagonal but acyclic: the whole block is usable."""
    F = PolynomialMap((X1, X2), (X1 + X2**2, X2))

    assert F.carrier_indices == (0, 1)
    assert F.determinant() == 1


def test_schur_complement_refuses_a_non_nilpotent_block() -> None:
    """A regression for a real defect.

    A first draft did not check nilpotence but inferred it from the Neumann
    series terminating. With an empty leading block the series terminates at
    once, whatever L looks like, and the empty Schur complement then gave
    determinant 1 for a map of determinant 1 - 4*X1*X2.

    ``carrier_indices`` never hands out such a block, so the case is forced by
    hand here.
    """
    F = PolynomialMap((X1, X2), (X1 + X2**2, X2 + X1**2))

    assert F.carrier_indices == ()
    assert F._schur_complement((0, 1)) is None
    assert F.determinant() == 1 - 4 * X1 * X2


def test_unipotent_block_rejects_a_non_unit_diagonal() -> None:
    """The second half of the precondition: D has to be I + L and not merely
    triangular."""
    F = examples.doubled_shear()

    assert F._is_unipotent_block((1,))
    assert not F._is_unipotent_block((0, 1))
    assert F._schur_complement((0, 1)) is None


# --------------------------------------------------------------------------
# Immutability of the public matrices
# --------------------------------------------------------------------------


def test_matrix_is_immutable(F: PolynomialMap) -> None:
    """A regression for a real defect.

    ``matrix`` is cached. While it was mutable, an assignment from outside
    corrupted every later evaluation: after ``F.matrix[0] = 0``, ``F(1, 2)``
    gave ``[0, -1]`` instead of ``[3, -1]``, although ``components`` was
    untouched.
    """
    with pytest.raises(TypeError):
        F.matrix[0] = sp.Integer(0)  # type: ignore[index]

    assert F(sp.Integer(1), sp.Integer(2)) == sp.Matrix([3, -1])


def test_jacobian_is_immutable(F: PolynomialMap) -> None:
    """No defect here but consistency: the public boundary promises immutable
    SymPy objects."""
    with pytest.raises(TypeError):
        F.jacobian()[0, 0] = sp.Integer(0)  # type: ignore[index]


def test_evaluation_returns_an_immutable_matrix(F: PolynomialMap) -> None:
    result = F(sp.Integer(1), sp.Integer(2))

    assert isinstance(result, sp.ImmutableMatrix)
    assert result == sp.Matrix([3, -1])


def test_mutable_copies_remain_available(F: PolynomialMap) -> None:
    """Whoever needs a mutable matrix gets one, as a copy."""
    copy = sp.Matrix(F.matrix)
    copy[0] = sp.Integer(0)

    assert F.matrix[0] != 0


# --------------------------------------------------------------------------
# Uniqueness of the generators
# --------------------------------------------------------------------------


def test_from_ring_rejects_duplicate_generators() -> None:
    """A PolyRing over (x, x) can be built, and the two generators cannot be
    told apart once they become expressions."""
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    x = sp.Symbol("x")
    R, first, second = ring([x, x], QQ)

    with pytest.raises(ValueError, match="pairwise distinct"):
        PolynomialMap.from_ring(R, (first, second))


def test_duplicate_variables_are_detected_by_name() -> None:
    """Different assumptions, one name: the symbols differ and their
    expressions cannot be told apart."""
    plain = sp.Symbol("x")
    positive = sp.Symbol("x", positive=True)

    assert plain != positive

    with pytest.raises(ValueError, match="pairwise distinct"):
        PolynomialMap((plain, positive), (plain, positive))


# --------------------------------------------------------------------------
# Empty input and invalid rings
# --------------------------------------------------------------------------


def test_empty_input_is_rejected() -> None:
    with pytest.raises(ValueError, match="at least one variable"):
        PolynomialMap((), ())


def test_non_expression_components_are_rejected() -> None:
    x, y = sp.symbols("x y")

    with pytest.raises(TypeError, match="SymPy expressions"):
        PolynomialMap((x, y), (x, "y"))  # type: ignore[arg-type]


def test_from_ring_rejects_a_ring_without_generators() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    empty = ring("", QQ)[0]

    with pytest.raises(ValueError, match="at least one variable"):
        PolynomialMap.from_ring(empty, ())


def test_from_ring_rejects_non_symbol_generators() -> None:
    """``PolyRing`` accepts a composite expression as a generator."""
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    x, y = sp.symbols("x y")
    composite = ring([x * y], QQ)[0]

    assert not isinstance(composite.symbols[0], sp.Symbol)

    with pytest.raises(TypeError, match="SymPy symbols"):
        PolynomialMap.from_ring(composite, composite.gens)


def test_from_ring_rejects_a_component_count_mismatch() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    R, a, b = ring("a,b", QQ)

    with pytest.raises(ValueError, match="differ"):
        PolynomialMap.from_ring(R, (a,))


def test_from_ring_rejects_a_component_from_another_ring() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    R, a, b = ring("a,b", QQ)
    S, c, d = ring("c,d", QQ)

    with pytest.raises(ValueError, match="belong to the specified ring"):
        PolynomialMap.from_ring(R, (a, c))


# --------------------------------------------------------------------------
# Nested defensive copies
# --------------------------------------------------------------------------

# Over k[T] the coefficient of a monomial is itself a PolyElement, so a
# mutable dict again. A shallow copy would share that inner level, which is why
# _copy_polynomial descends recursively.


def _nested_coefficient(polynomial: object) -> object:
    """Return the first coefficient that is itself a polynomial."""
    from sympy.polys.rings import PolyElement

    assert isinstance(polynomial, PolyElement)
    for _, coefficient in polynomial.iterterms():
        if isinstance(coefficient, PolyElement) and coefficient != coefficient.ring.one:
            return coefficient
    raise AssertionError("no nested coefficient found")


def test_to_polynomials_copies_nested_coefficients() -> None:
    x, y, T = sp.symbols("x y T")
    F = examples.parametric_swap()

    assert str(F.ring.domain) == "ZZ[T]"

    coefficient = _nested_coefficient(F.to_polynomials()[0])
    coefficient[coefficient.ring.zero_monom] = coefficient.ring.domain.one  # type: ignore[index]

    assert F.components == (T * x + y, x)


def test_from_ring_copies_nested_coefficients() -> None:
    """The same level, the other direction: the input may be changed
    afterwards without affecting the map."""
    from sympy.polys.rings import ring

    T = sp.Symbol("T")
    R, a, b = ring("a,b", sp.polys.domains.QQ[T])
    component = T * a + b

    F = PolynomialMap.from_ring(R, (component, a))

    coefficient = _nested_coefficient(component)
    coefficient[coefficient.ring.zero_monom] = coefficient.ring.domain.one  # type: ignore[index]

    assert F.components[0] == T * sp.Symbol("a") + sp.Symbol("b")


def test_fraction_field_coefficients_are_copied() -> None:
    """Over k(T) a coefficient is a FracElement with a mutable numerator and
    denominator.

    A regression for a real defect: the copy descended into PolyElement only.
    Because the one of the domain is a single shared instance, a mutation there
    hit every term with coefficient one, and the map (x/(T+1) + y, x) became
    (x/(T+1), 0).
    """
    x, y, T = sp.symbols("x y T")
    F = PolynomialMap((x, y), (x / (T + 1) + y, x))

    assert str(F.ring.domain) == "ZZ(T)"

    fractions = [c for _, c in F.to_polynomials()[0].iterterms() if hasattr(c, "numer")]

    assert fractions

    for coefficient in fractions:
        coefficient.numer.clear()
        coefficient.denom.clear()

    assert F.components == (x / (T + 1) + y, x)


def test_maps_over_different_domains_are_unequal() -> None:
    """The same variables and components, a different coefficient domain."""
    from sympy.polys.domains import QQ, ZZ
    from sympy.polys.rings import ring

    a, b = sp.symbols("a b")
    over_zz = ring([a, b], ZZ)[0]
    over_qq = ring([a, b], QQ)[0]

    left = PolynomialMap.from_ring(over_zz, over_zz.gens)
    right = PolynomialMap.from_ring(over_qq, over_qq.gens)

    assert left.components == right.components
    assert left != right


# --------------------------------------------------------------------------
# The ring is not shared
# --------------------------------------------------------------------------

# PolyRing is not a value object: its gens are PolyElement, so mutable dicts,
# and SymPy reads them in from_expr and ring_new. A caller who got hold of the
# internal ring could change what the map computes, without components
# reporting anything about it.


def test_ring_property_does_not_hand_out_the_internal_ring(
    F: PolynomialMap,
) -> None:
    before = F.displacement().components

    F.ring.gens[0].clear()

    assert F.displacement().components == before


def test_to_polynomials_does_not_leak_the_ring_either(F: PolynomialMap) -> None:
    """A PolyElement carries a reference to its ring, so copies taken from the
    internal ring would hand it straight back out."""
    before = F.displacement().components

    F.to_polynomials()[0].ring.gens[0].clear()

    assert F.displacement().components == before


def test_from_ring_does_not_adopt_the_callers_ring() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    R, a, b = ring("a,b", QQ)
    G = PolynomialMap.from_ring(R, (a + b, a))
    before = G.displacement().components

    R.gens[0].clear()

    assert G.displacement().components == before


def test_the_variable_factory_never_sees_the_internal_ring(
    F: PolynomialMap,
) -> None:
    seen: list[object] = []

    def peeking(ring: object, count: int) -> tuple[sp.Symbol, ...]:
        seen.append(ring)
        return (sp.Symbol("u1"),)

    F.extend(1, peeking)
    before = F.displacement().components

    seen[0].gens[0].clear()  # type: ignore[attr-defined]

    assert F.displacement().components == before


def test_the_handed_out_ring_stays_interchangeable(F: PolynomialMap) -> None:
    """The isolation must not make the ring useless.

    The clone is equal by value, so it composes and compares like the internal
    one. Otherwise it would be worthless as an argument to ``from_ring`` or to
    a factory.
    """
    view = F.ring

    assert view == F.ring
    assert PolynomialMap.from_ring(view, F.to_polynomials()) == F


# The clone has to be built through PolyRing and not through PolyRing.clone.
# The latter runs through SymPy's cacheit, and cloning a clone returns the same
# object. An isolation resting on it would have no effect for any map from
# from_ring, that is for every result of compose and extend, and no test that
# checks the expression constructor alone would report it.

CONSTRUCTION_PATHS = ["expressions", "from_ring", "compose", "extend"]


def _build(path: str) -> PolynomialMap:
    x, y = sp.symbols("x y")
    base = PolynomialMap((x, y), (x + y**2, x - y))

    if path == "expressions":
        return base
    if path == "from_ring":
        return PolynomialMap.from_ring(base.ring, base.to_polynomials())
    if path == "compose":
        return base.compose(base)
    return base.extend(2)


@pytest.mark.parametrize("path", CONSTRUCTION_PATHS)
def test_every_construction_path_owns_its_ring(path: str) -> None:
    F = _build(path)

    assert F.ring is not F._ring
    assert F.ring.gens[0] is not F._ring.gens[0]


@pytest.mark.parametrize("path", CONSTRUCTION_PATHS)
def test_every_construction_path_is_isolated(path: str) -> None:
    F = _build(path)
    before = F.displacement().components

    F.ring.gens[0].clear()
    F.to_polynomials()[0].ring.gens[0].clear()

    assert F.displacement().components == before


def test_clone_ring_is_not_sympys_memoised_clone() -> None:
    """The trap, recorded.

    ``PolyRing.clone`` of a clone gives the clone itself. ``clone_ring`` always
    gives an object of its own with generators of its own.
    """
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    from kellermap.polynomial_map import clone_ring

    R = ring("a,b", QQ)[0]
    memoised = R.clone(symbols=R.symbols)

    assert memoised.clone(symbols=memoised.symbols) is memoised

    fresh = clone_ring(memoised)

    assert fresh is not memoised
    assert fresh == memoised
    assert fresh.gens[0] is not memoised.gens[0]


# --------------------------------------------------------------------------
# The view is not shared, and neither is the domain
# --------------------------------------------------------------------------


def test_the_view_ring_is_not_cached(F: PolynomialMap) -> None:
    """A regression for a real defect.

    ``_view_ring`` was a ``cached_property``. Every caller therefore got the
    same clone, and one that changed it damaged the view for all that followed:
    ``F.ring`` then gave back the same, already broken ring.
    """
    view = F.ring
    view.gens[0].clear()

    assert F.ring is not view
    assert F.ring.gens[0] != 0
    assert F.ring == view


def test_extension_after_a_mutated_view_is_unaffected(F: PolynomialMap) -> None:
    """The factory is given a fresh ring as well."""
    before = F.extend(1).variables

    F.ring.gens[0].clear()

    assert F.extend(1).variables == before


def test_to_polynomials_binds_each_call_to_its_own_ring(F: PolynomialMap) -> None:
    first, second = F.to_polynomials(), F.to_polynomials()

    assert first[0].ring is not second[0].ring
    # Within one call the components share a ring, because otherwise they
    # could not be computed with each other.
    assert first[0].ring is first[1].ring

    first[0].ring.gens[0].clear()

    assert F.to_polynomials()[0].ring.gens[0] != 0


def test_the_coefficient_domain_is_cloned_too() -> None:
    """A regression for the second leak.

    ``clone_ring`` took the domain over unchanged. After
    ``caller_domain.gens[0].clear()`` the supposedly isolated ring turned
    ``T*u`` into ``0``, silently, because ``components`` still agreed.
    """
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    T = sp.Symbol("T")
    R, u, v = ring("u,v", QQ[T])
    caller_domain = R.domain

    G = PolynomialMap.from_ring(R, (T * u + v, u))

    assert caller_domain is not G.ring.domain

    caller_domain.gens[0].clear()

    assert G.ring.from_expr(T * sp.Symbol("u")) == G.to_polynomials()[0].ring.from_expr(
        T * sp.Symbol("u")
    )
    assert G.components == (T * sp.Symbol("u") + sp.Symbol("v"), sp.Symbol("u"))


def test_nested_coefficient_domains_are_cloned_at_every_level() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    X3, S = sp.symbols("X3 S")
    R, u, v = ring("u,v", QQ[X3][S])

    G = PolynomialMap.from_ring(R, (u + v, v))
    view = G.ring

    assert view.domain is not R.domain
    assert view.domain.dom is not R.domain.dom
    assert view.domain == R.domain


def test_handed_out_coefficients_do_not_carry_the_internal_domain() -> None:
    """A PolyElement coefficient carries a ring of its own along."""
    from sympy.polys.domains import QQ
    from sympy.polys.rings import PolyElement, ring

    T = sp.Symbol("T")
    R, u, v = ring("u,v", QQ[T])
    G = PolynomialMap.from_ring(R, (T * u + v, u))

    for _, coefficient in G.to_polynomials()[0].iterterms():
        if isinstance(coefficient, PolyElement):
            assert coefficient.ring is not G._ring.domain.ring


def test_extend_rejects_a_boolean() -> None:
    """bool is a subclass of int.

    ``F.extend(True)`` would otherwise be an extension by exactly one variable,
    almost certainly a typing slip and not what anybody meant.
    """
    x, y = sp.symbols("x y")
    F = examples.shear()

    with pytest.raises(TypeError, match="must be an integer"):
        F.extend(True)  # type: ignore[arg-type]


@pytest.mark.parametrize("number", [2.0, "2", None])
def test_extend_rejects_non_integers(number: object) -> None:
    x, y = sp.symbols("x y")
    F = examples.shear()

    with pytest.raises(TypeError, match="must be an integer"):
        F.extend(number)  # type: ignore[arg-type]


# --------------------------------------------------------------------------
# The expression constructor validates the ring that sring builds
# --------------------------------------------------------------------------


def test_a_coefficient_may_not_shadow_a_coordinate() -> None:
    """A regression for a real defect.

    ``sring`` additionally takes a symbol that is already a generator into the
    coefficient domain when it appears with other assumptions, that is under
    the same name as a different object. The expression constructor did not
    check this and ``from_ring`` did. The map looked valid, printed the same
    character for two things in ``components``, and only ``extend()`` failed.
    """
    x, y = sp.Symbol("x"), sp.Symbol("y")
    parameter = sp.Symbol("x", positive=True)

    with pytest.raises(ValueError, match="coefficient indeterminate"):
        PolynomialMap((x, y), (x + parameter * y, y))


def test_a_genuine_parameter_is_still_accepted() -> None:
    """The control: a parameter with a name of its own stays admissible."""
    x, y, T = sp.symbols("x y T")

    F = examples.parametric_swap()

    assert str(F.ring.domain) == "ZZ[T]"


# --------------------------------------------------------------------------
# The monomial order survives cloning
# --------------------------------------------------------------------------

MONOMIAL_ORDERS = ["lex", "grlex", "grevlex"]


@pytest.mark.parametrize("order", MONOMIAL_ORDERS)
def test_cloning_keeps_the_polynomial_ring_order(order: str) -> None:
    """A regression for a real defect.

    ``clone_domain`` rebuilt the domain without its ``order``. A domain built
    with ``grlex`` came back as ``lex``, so the clone was not equal by value to
    the original, against the promise in ``docs/api.md``.
    """
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    T = sp.Symbol("T")
    domain = QQ.poly_ring(T, order=order)
    R = ring("u,v", domain)[0]

    F = PolynomialMap.from_ring(R, R.gens)

    assert F.ring.domain == domain
    assert F.ring.domain is not domain


@pytest.mark.parametrize("order", MONOMIAL_ORDERS)
def test_cloning_keeps_the_fraction_field_order(order: str) -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    T = sp.Symbol("T")
    domain = QQ.frac_field(T, order=order)
    R = ring("u,v", domain)[0]

    assert PolynomialMap.from_ring(R, R.gens).ring.domain == domain


def test_cloning_keeps_the_order_at_every_nesting_level() -> None:
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    T, S = sp.symbols("T S")
    domain = QQ.poly_ring(T, order="grlex").poly_ring(S, order="grevlex")
    R = ring("u,v", domain)[0]

    view = PolynomialMap.from_ring(R, R.gens).ring.domain

    assert view == domain
    assert view.ring.order == domain.ring.order
    assert view.dom.ring.order == domain.dom.ring.order


def test_maps_over_differently_ordered_domains_are_unequal() -> None:
    """What the lost order did besides: two maps over different domains
    compared as equal."""
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    T = sp.Symbol("T")
    graded = ring("u,v", QQ.poly_ring(T, order="grlex"))[0]
    lexical = ring("u,v", QQ.poly_ring(T))[0]

    assert PolynomialMap.from_ring(graded, graded.gens) != PolynomialMap.from_ring(
        lexical, lexical.gens
    )


def test_older_dense_fraction_fields_are_rejected_too() -> None:
    """The same for ``old_frac_field``, the fraction field twin."""
    from sympy.polys.domains import QQ

    from kellermap.polynomial_map import clone_domain

    T = sp.Symbol("T")

    with pytest.raises(ValueError, match="older dense domains"):
        clone_domain(QQ.old_frac_field(T))


def test_older_dense_domains_are_rejected_with_a_readable_message() -> None:
    """``old_poly_ring`` carries DMP coefficients rather than PolyElement.

    Without this check ``from_ring`` failed with a ``CoercionFailed`` deep
    inside SymPy which said nothing about what to do.
    """
    from sympy.polys.domains import QQ
    from sympy.polys.rings import ring

    T = sp.Symbol("T")
    R = ring("u,v", QQ.old_poly_ring(T))[0]

    with pytest.raises(ValueError, match="older dense domains"):
        PolynomialMap.from_ring(R, R.gens)


# --------------------------------------------------------------------------
# reordered: presentation, not value
# --------------------------------------------------------------------------


@pytest.fixture
def spread() -> PolynomialMap:
    """Three variables, so that a permutation can be more than one swap."""
    x, y, z = sp.symbols("x y z")
    return PolynomialMap((x, y, z), (x + y**2 * z, y + z**3, z))


def test_reordered_permutes_variables_and_components_together(
    spread: PolynomialMap,
) -> None:
    """Coordinate ``i`` carries ``variables[i]`` and the component with it.

    If only the list of variables were reordered, the result would be a
    different map. The test holds both lists against each other.
    """
    x, y, z = spread.variables

    moved = spread.reordered((z, x, y))

    assert moved.variables == (z, x, y)
    assert moved.components == (z, x + y**2 * z, y + z**3)


def test_reordering_changes_no_value(spread: PolynomialMap) -> None:
    """Degree, order, filtration degree and determinant survive.

    The Jacobian matrix is permuted equally in rows and columns, so its
    determinant does not change.
    """
    x, y, z = spread.variables

    moved = spread.reordered((y, z, x))

    assert moved.degree() == spread.degree()
    assert moved.order() == spread.order()
    assert moved.filtration_degree() == spread.filtration_degree()
    assert moved.determinant() == spread.determinant()


def test_the_round_trip_returns_the_original(spread: PolynomialMap) -> None:
    x, y, z = spread.variables

    assert spread.reordered((z, y, x)).reordered((x, y, z)) == spread


def test_the_identity_order_is_the_map_itself(spread: PolynomialMap) -> None:
    """No cost for the most common case, and no new identity."""
    assert spread.reordered(spread.variables) is spread


def test_the_reordered_map_is_not_equal_to_the_original(
    spread: PolynomialMap,
) -> None:
    """That is exactly why the method exists.

    Equality compares the variables as an ordered tuple. Two presentations of
    one map are therefore unequal until one of them is rewritten.
    """
    x, y, z = spread.variables

    assert spread.reordered((y, x, z)) != spread


def test_reordering_carries_the_carriers_along() -> None:
    """Carrier indices are positions and move with the permutation."""
    x, y, z = sp.symbols("x y z")
    mixed = PolynomialMap((x, y, z), (x**2, y + z**3, z))

    assert mixed.carrier_indices == (1, 2)
    assert mixed.reordered((z, x, y)).carrier_indices == (0, 2)


def test_a_composite_domain_survives_the_reordering() -> None:
    """The coefficients are polynomials themselves and are carried along."""
    x, y = sp.symbols("x y")
    T = sp.Symbol("T")
    parametric = examples.parametric_shear()

    moved = parametric.reordered((y, x))

    assert moved.ring.domain == parametric.ring.domain
    assert moved.components == (y, T * y**2 + x)


def test_the_reordered_map_shares_no_ring_with_the_original(
    spread: PolynomialMap,
) -> None:
    """As everywhere else: the new ring is a clone and not a shared object."""
    moved = spread.reordered(
        (spread.variables[1], spread.variables[0], spread.variables[2])
    )

    assert moved.ring is not spread.ring
    assert moved.ring.gens[0] is not spread.ring.gens[1]


@pytest.mark.parametrize(
    "wrong",
    [
        (),
        ("x", "y", "z"),
    ],
)
def test_a_non_permutation_is_refused(spread: PolynomialMap, wrong: tuple) -> None:
    with pytest.raises(ValueError, match="not a permutation"):
        spread.reordered(wrong)


def test_a_repeated_variable_is_refused(spread: PolynomialMap) -> None:
    """The same length, the same set, and one variable missing."""
    x, y, _ = spread.variables

    with pytest.raises(ValueError, match="not a permutation"):
        spread.reordered((x, y, x))


def test_a_foreign_variable_is_refused(spread: PolynomialMap) -> None:
    x, y, _ = spread.variables

    with pytest.raises(ValueError, match="not a permutation"):
        spread.reordered((x, y, sp.Symbol("w")))


# --------------------------------------------------------------------------
# identity: an object that should not be written out twice
# --------------------------------------------------------------------------


def test_the_identity_is_the_identity() -> None:
    x, y, z = sp.symbols("x y z")

    built = PolynomialMap.identity((x, y, z))

    assert built == PolynomialMap((x, y, z), (x, y, z))
    assert built.components == (x, y, z)
    assert built.determinant() == 1
    assert built.degree() == 1


def test_the_identity_takes_any_iterable() -> None:
    """As ``PolynomialMap`` itself: a generator is read once."""
    x, y = sp.symbols("x y")

    assert PolynomialMap.identity(v for v in (x, y)) == PolynomialMap.identity((x, y))


def test_the_identity_composes_to_nothing() -> None:
    x, y = sp.symbols("x y")
    other = examples.quadratic_shear()

    assert other.compose(PolynomialMap.identity((x, y))) == other
    assert PolynomialMap.identity((x, y)).compose(other) == other


def test_the_identity_refuses_what_the_constructor_refuses() -> None:
    """No second checking path: the constructor decides."""
    with pytest.raises(ValueError):
        PolynomialMap.identity(())


def leibniz(block: list[list[object]], zero: object, one: object) -> object:
    """Return the determinant by its definition, for use as a control.

    Every permutation and its sign, which is the definition and not an
    algorithm anybody should run: `n!` terms. It exists here because MAP-4
    needs an expansion that shares nothing with the one it states, and the
    definition shares less than any other.
    """
    size = len(block)
    total = zero
    for permutation in itertools.permutations(range(size)):
        term = one
        for row, column in enumerate(permutation):
            term = term * block[row][column]
        if Permutation(list(permutation)).signature() == 1:
            total = total + term
        else:
            total = total - term

    return total


def test_MAP4_the_determinant_agrees_with_the_definition() -> None:  # noqa: N802
    """The control MAP-4 asks for, over a ring with zero divisors.

    Random blocks over `Z/4Z`, constant and with polynomial entries, against
    the Leibniz expansion. This is what the route in use has to be held
    against: `DomainMatrix.det()` passed a comparison with itself for as long
    as it was the only implementation in the repository.
    """
    ring = sp.ring("x,y,z", sp.GF(4))[0]
    generator = random.Random(20260919)
    checked = 0

    for _ in range(120):
        block = [[ring(generator.randrange(4)) for _ in range(3)] for _ in range(3)]
        assert determinant_without_division(block, ring.zero, ring.one) == leibniz(
            block, ring.zero, ring.one
        )
        checked += 1

    for _ in range(40):
        block = [
            [
                ring(generator.randrange(4)) * factor
                for factor in generator.sample([*ring.gens, ring.one], 3)
            ]
            for _ in range(3)
        ]
        assert determinant_without_division(block, ring.zero, ring.one) == leibniz(
            block, ring.zero, ring.one
        )
        checked += 1

    assert checked == 160


def test_MAP4_the_witness_of_the_rc11_audit() -> None:  # noqa: N802
    """The smallest block the replaced route answered wrongly.

    Expanding along the first row gives `-2`, which is `2` in `Z/4Z`.
    `DomainMatrix.det()` answered `0`, without raising and without any sign
    that it had divided by a zero divisor. The map built from it has that
    determinant too, through the Schur complement and the expansion after it.
    """
    ring = sp.ring("x,y,z", sp.GF(4))[0]
    first, second, third = ring.gens
    block = [[ring(e) for e in row] for row in ([0, 0, 1], [0, 1, 0], [2, 0, 0])]

    assert determinant_without_division(block, ring.zero, ring.one) == ring(2)
    assert (
        PolynomialMap.from_ring(ring, (third, second, ring(2) * first)).determinant()
        == 2
    )


def test_MAP4_a_step_over_a_residue_ring_verifies() -> None:  # noqa: N802
    """The blocker an audit of `0.7.0rc11` found, end to end.

    `factorize` and `normalize` both accepted this source and `verify()`
    raised `NotInvertible` from inside LIN-3. It reached LIN-6 as well, on a
    determinant of the linear part that `0.7.0rc11` took the same way; both
    sites ask one function now.
    """
    ring = sp.ring("x,y,z", sp.GF(4))[0]
    first, second, third = ring.gens
    source = PolynomialMap.from_ring(
        ring,
        (
            ring(3) * second + third,
            ring(2) * first + third,
            ring(3) * first + ring(3) * second + ring(3) * third,
        ),
    )

    assert source.determinant() == 1

    step = LinearStep.normalize(source)

    assert step.verify() is None


@pytest.mark.parametrize("modulus", [4, 6, 8, 9, 10, 12])
def test_MAP4_no_determinant_raises_over_a_residue_ring(modulus: int) -> None:  # noqa: N802
    """Nothing escapes, over every modulus the library measures.

    The old route raised `NotInvertible` or `ExactQuotientFailed` on 454 of
    2000 random three-by-three blocks over `Z/4Z` and on 1182 of 2000
    four-by-four. A raw exception from a dependency is not a refusal this
    library made, so there is nothing to catch and nothing to name.
    """
    ring = sp.ring("x,y,z,w", sp.GF(modulus))[0]
    generator = random.Random(modulus)

    for size in (3, 4):
        for _ in range(40):
            block = [
                [ring(generator.randrange(modulus)) for _ in range(size)]
                for _ in range(size)
            ]
            determinant_without_division(block, ring.zero, ring.one)


# --------------------------------------------------------------------------
# MAP-5: a coefficient and its expression are the same element
# --------------------------------------------------------------------------

p, q, s = sp.symbols("p q s")


def tower(inner: sp.Symbol, middle: sp.Symbol, outer: sp.Symbol) -> object:
    """``QQ[inner][middle][outer]``. SymPy compares neighbouring levels only."""
    return sp.QQ[inner][middle][outer]


def root_of_two(name: sp.Symbol, base: object = sp.QQ) -> object:
    """``base[name]/(name**2 - 2)``, whose elements are written with ``name``."""
    return FiniteExtension(sp.Poly(name**2 - 2, name, domain=base))


REFUSED_DOMAINS = {
    "a residue class with the name of the variable": root_of_two(p),
    "a residue class with another name": root_of_two(q),
    "a residue class below a parameter": root_of_two(q)[s],
    "a residue class below a fraction field": root_of_two(q).frac_field(s),
    "the field with four elements": FiniteExtension(sp.Poly(q**2 + q + 1, modulus=2)),
    "an alias with the name of the variable": sp.QQ.cyclotomic_field(5, alias="p"),
    "an alias of a sum": sp.QQ.algebraic_field(
        sp.AlgebraicNumber(sp.sqrt(2), alias="p"), sp.sqrt(3)
    ),
    "an alias with the name of a parameter": sp.QQ.cyclotomic_field(5, alias="q")[q],
    "an expression that holds the variable": sp.QQ.frac_field(p**2),
    "an expression that holds it, polynomials": sp.QQ[p**2],
    "two dependent expressions": sp.QQ.frac_field(q, q**2),
    "a number": sp.QQ[sp.pi],
    "a number that is algebraic": sp.QQ.frac_field(sp.sqrt(2)),
    "an expression one level down": sp.QQ[q**2][s],
    "one symbol at two levels": tower(q, s, q),
    "two symbols of one name": sp.QQ[q, sp.Symbol("q", real=True)],
    "parameters over EX": sp.EX[q],
    "a fraction field over EX": sp.EX.frac_field(q),
}


@pytest.mark.parametrize("name", REFUSED_DOMAINS)
def test_MAP5_refuses_a_domain_whose_parameters_can_coincide(name: str) -> None:  # noqa: N802
    ring, generator = sp.ring((p,), REFUSED_DOMAINS[name])

    with pytest.raises(InvariantError, match=r"\[MAP-5\]"):
        PolynomialMap.from_ring(ring, (generator,))


@pytest.mark.parametrize(
    "domain",
    [
        sp.QQ[q],
        sp.QQ.frac_field(q, s),
        tower(q, s, sp.Symbol("w")),
        sp.QQ.algebraic_field(sp.sqrt(2))[q],
        sp.QQ.cyclotomic_field(5, alias="s")[q],
        sp.ZZ,
        sp.ZZ_I,
        sp.QQ_I,
        sp.GF(4),
        sp.RR,
        sp.CC,
        sp.EXRAW,
        sp.EX,
        sp.GF(5)[q],
    ],
    ids=str,
)
def test_MAP5_takes_a_domain_with_distinct_symbols(domain: object) -> None:  # noqa: N802
    """The control."""
    ring, generator = sp.ring((p,), domain)

    assert PolynomialMap.from_ring(ring, (generator,)).degree() == 1


def test_a_name_shared_by_a_generator_and_a_parameter_cites_MAP5() -> None:  # noqa: N802
    ring, generator = sp.ring((p,), sp.QQ[p][s])

    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* indeterminate"):
        PolynomialMap.from_ring(ring, (generator,))


@pytest.mark.parametrize(
    "constant", [sp.pi, sp.E, sp.sin(q), sp.exp(q), 1 / sp.pi, sp.Function("f")(q)]
)
def test_the_expression_constructor_uses_EX_where_a_parameter_is_no_symbol(  # noqa: N802
    constant: sp.Expr,
) -> None:
    """SymPy would choose ``ZZ[pi]``. The points ``sqrt(2)`` and ``-sqrt(2)``
    do not lie there, and they are a collision."""
    F = PolynomialMap((p,), (p**2 + constant,))

    assert F.ring.domain == sp.EX
    assert F.components == (p**2 + constant,)
    if not constant.free_symbols:
        for root in (sp.Integer(1), sp.sqrt(2)):
            image = Collision.at(F, ((root,), (-root,))).image
            assert agree(image[0], root**2 + constant)


def test_the_expression_constructor_keeps_a_domain_with_symbols() -> None:
    """The control of the case above."""
    assert PolynomialMap((p,), (p**2 + q**2,)).ring.domain == sp.ZZ[q]
    assert PolynomialMap((p,), (p / q,)).ring.domain == sp.ZZ.frac_field(q)


@pytest.mark.parametrize("value", [sp.oo, sp.zoo, sp.nan])
def test_MAP5_refuses_a_coefficient_that_lies_in_no_domain(value: sp.Expr) -> None:  # noqa: N802
    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* CoercionFailed") as held:
        PolynomialMap((p,), (value * p,))
    assert held.value.__cause__ is not None


def test_MAP5_refuses_a_coefficient_over_EX_that_holds_the_variable() -> None:  # noqa: N802
    """The degree in the ring is 1, and the expression is quadratic."""
    ring, generator = sp.ring((p,), sp.EX)

    with pytest.raises(InvariantError, match=r"\[MAP-5\] A coefficient holds \['p'\]"):
        PolynomialMap.from_ring(ring, (generator + sp.EX(p**2),))
    F = PolynomialMap.from_ring(ring, (generator + sp.EX(q**2),))
    assert F.components == (p + q**2,)


@pytest.mark.parametrize("constant", [sp.sin(q), sp.sqrt(2) * q])
def test_an_extension_over_EX_does_not_take_a_name_of_a_coefficient(  # noqa: N802
    constant: sp.Expr,
) -> None:
    """The ring does not show the names, so the result is refused. Another
    prefix is the way out."""
    x1, x2 = sp.symbols("x1 x2")
    F = PolynomialMap((x1,), (x1 + constant.subs(q, x2),))

    with pytest.raises(InvariantError, match=r"\[MAP-5\] .*\['x2'\]"):
        F.extend(1)
    assert F.extend(1, IndexedVariableFactory("y")).variables == (x1, sp.Symbol("y1"))


def test_the_data_of_a_step_over_EX_may_not_hold_a_variable() -> None:  # noqa: N802
    """``EX`` takes every expression for a coefficient. Each refusal has a
    control with a constant in its place."""
    root = sp.sqrt(2)
    F = PolynomialMap((p, q), (p + root * p**2 * q**2, q))
    ring = F.ring
    u, v = sp.symbols("u v")

    with pytest.raises(InvariantError, match=r"\[TRA-2\]"):
        TranslationStep.build(F, (p**2, 0))
    assert TranslationStep.build(F, (s * root, 0)).shift == (s * root, 0)

    with pytest.raises(InvariantError, match=r"\[BCW-3\]"):
        BCWStep.build(F, 0, Fresh(1 / q, u), Fresh(q, v))
    with pytest.raises(InvariantError, match=r"\[BCW-11\]"):
        BCWStep.build(F, 0, Fresh(p**2, u), Fresh(q**2, v), coefficient=p)
    BCWStep.build(F, 0, Fresh(p**2, u), Fresh(q**2, v), coefficient=root).verify()

    with pytest.raises(ValueError, match="polynomial over the specified ring"):
        ElementaryFactor(ring, 0, 1 / q)
    with pytest.raises(InvariantError, match=r"\[MAP-5\]"):
        ElementaryFactor(ring, 0, ring.ground_new(sp.EX(1 / q)))
    assert ElementaryFactor(ring, 0, root * q).index == 0

    with pytest.raises(ValueError, match="does not lie in the coefficient domain"):
        Transvection(ring, 0, 1, p)
    assert Transvection(ring, 0, 1, root).index == 0


def test_a_basis_vector_over_EX_may_not_hold_a_variable() -> None:  # noqa: N802
    G = PolynomialMap((p, q), (p - sp.sqrt(2) * p**3, q))
    collision = Collision.at(G, ((0, 0), (2 ** sp.Rational(-1, 4), 0)))
    step = CompressionStep.build(G, collision)
    names = step.target.variables

    with pytest.raises(InvariantError, match=r"\[CHC-2\] .* holds a coordinate"):
        CompressionStep(G, step.target, ((p, sp.S.Zero),), names)
    assert CompressionStep(G, step.target, step.basis, names).basis == step.basis


def test_an_invertible_map_has_no_collision_that_verifies() -> None:
    """The case of the audit over ``QQ(q, q**2)``, with independent symbols in
    the place of the two parameters. The inverse is checked on both sides."""
    domain = sp.QQ.frac_field(q, s)
    first, second = domain.gens
    factor = second - first**2
    ring, generator = sp.ring((p,), domain)
    F = PolynomialMap.from_ring(ring, (generator * factor,))
    G = PolynomialMap.from_ring(ring, (generator / factor,))

    assert F.compose(G) == G.compose(F) == PolynomialMap.from_ring(ring, (generator,))
    assert F.determinant() == s - q**2
    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Certificate(F, ((0, Collision(((0,), (1,)), (0,))),)).verify()


def test_a_translation_by_a_root_has_no_collision() -> None:
    """The case of the audit over ``FiniteExtension``, over the field that
    takes its place. There ``sqrt(2)`` and ``-sqrt(2)`` have two images, and
    the square has one."""
    root = sp.sqrt(2)
    field = sp.QQ.algebraic_field(root)
    ring, generator = sp.ring((p,), field)
    F = PolynomialMap.from_ring(ring, (generator - ring.ground_new(field.unit),))
    square = PolynomialMap.from_ring(ring, (generator**2,))

    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Collision.at(F, ((root,), (-root,)))
    assert Collision.at(square, ((root,), (-root,))).image == (2,)


RATIONAL_FIELDS = {
    "the first cyclotomic field": sp.QQ.cyclotomic_field(1),
    "the second cyclotomic field": sp.QQ.cyclotomic_field(2),
    "the field of a fraction": sp.QQ.algebraic_field(sp.Rational(3, 2)),
}


@pytest.mark.parametrize("name", RATIONAL_FIELDS)
def test_the_generator_of_a_field_of_degree_one_is_not_reduced(name: str) -> None:
    """The case of the audit. SymPy reads the generator as zero. So an
    invertible map was the zero map, with the points ``sqrt(2)`` and ``-sqrt(2)``
    for a collision. The product with the one of the field is the control."""
    field = RATIONAL_FIELDS[name]
    ring, generator = sp.ring((p,), field)
    assert field.to_sympy(field.unit) == 0

    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* is not reduced"):
        PolynomialMap.from_ring(ring, (ring.term_new((1,), field.unit),))
    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* is not reduced"):
        ElementaryFactor(
            sp.ring((p, q), field)[0],
            0,
            sp.ring((p, q), field)[0].term_new((0, 1), field.unit),
        )

    F = PolynomialMap.from_ring(ring, (generator * (field.unit * field.one),))
    assert F.components == (field.ext.as_expr() * p,)
    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Collision.at(F, ((sp.sqrt(2),), (-sp.sqrt(2),)))


@pytest.mark.parametrize("place", ["the coefficient", "a numerator", "a denominator"])
@pytest.mark.parametrize("kind", ["not reduced", "another algebraic field"])
def test_an_algebraic_coefficient_is_read_at_every_level(place: str, kind: str) -> None:
    """With the reduced element of the same field as the control."""
    field = sp.QQ.algebraic_field(sp.sqrt(5))
    others = {
        "not reduced": field([1, 0, 0]),
        "another algebraic field": sp.QQ.algebraic_field(sp.sqrt(7)).unit,
    }

    def build(value: object) -> PolynomialMap:
        if place == "the coefficient":
            domain = field[q][s]
            inner = field[q].ring.term_new((1,), value)
            entry = domain.ring.term_new((1,), inner)
        else:
            domain = field.frac_field(q)
            held = domain.field.ring.term_new((1,), value)
            one = domain.field.ring.one
            pair = (held, one) if place == "a numerator" else (one, held)
            entry = domain.field.raw_new(*pair)
        ring, _ = sp.ring((p,), domain)
        return PolynomialMap.from_ring(ring, (ring.term_new((1,), entry),))

    with pytest.raises(InvariantError, match=rf"\[MAP-5\] .*{kind}"):
        build(others[kind])
    assert build(field.unit).degree() == 1


@pytest.mark.parametrize(
    ("polynomial", "root"),
    [
        (q**2 - 2, sp.Integer(1)),
        (q**2 - 2, sp.sqrt(3)),
        (q**2 - 1, sp.Integer(1)),
        (q**2 - 2, sp.pi),
        (q**2 - 2, s),
    ],
    ids=["another root", "another degree two", "reducible", "pi", "a symbol"],
)
def test_the_polynomial_of_a_field_belongs_to_its_generator(
    polynomial: sp.Expr, root: sp.Expr
) -> None:
    """SymPy does not compare the two. In the first field ``T - 1`` is a unit
    and its expression is zero, which gave a collision of an invertible map."""
    field = sp.QQ.algebraic_field((sp.Poly(polynomial, q), root))
    ring, generator = sp.ring((p,), field)

    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* minimal polynomial"):
        PolynomialMap.from_ring(ring, (generator,))


@pytest.mark.parametrize("place", ["alone", "in a sum", "in a product"])
@pytest.mark.parametrize("root", [0, 1, -3, sp.I, sp.sqrt(71)])
def test_a_number_does_not_bring_its_own_proof(root: sp.Expr, place: str) -> None:
    """The case of the audit. SymPy takes the polynomial in the number for the
    minimal polynomial, so the field was compared with itself. The control is the
    number that SymPy makes from the root of this polynomial."""

    def field(number: sp.Expr) -> object:
        forms = {"alone": number, "in a sum": number + 1, "in a product": 2 * number}
        return sp.QQ.algebraic_field(forms[place])

    wrong = field(sp.AlgebraicNumber((sp.Poly(q**2 - 2, q), sp.sympify(root))))
    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* minimal polynomial"):
        PolynomialMap.from_ring(sp.ring((p,), wrong)[0], sp.ring((p,), wrong)[1:])

    right = field(sp.AlgebraicNumber(sp.sqrt(2)))
    F = PolynomialMap.from_ring(sp.ring((p,), right)[0], sp.ring((p,), right)[1:])
    assert F.components == (p,)


def test_the_right_polynomial_of_a_field_does_not_cover_a_number_inside() -> None:
    """SymPy reads the polynomial of ``b`` when it writes the square of the
    generator. So the expression was ``7`` with two roots, and not ``75``."""
    b = sp.AlgebraicNumber((sp.Poly(q**2 - 5, q), sp.sqrt(73)))
    generator = sp.AlgebraicNumber(sp.sqrt(2)) + b
    polynomial = sp.minimal_polynomial(sp.sqrt(2) + sp.sqrt(73), q, polys=True)
    field = sp.QQ.algebraic_field((polynomial, generator))
    square = field.to_sympy(field.unit**2).subs(b, sp.sqrt(73))
    assert not agree(square, (sp.sqrt(2) + sp.sqrt(73)) ** 2)

    ring, generators = sp.ring((p,), field)[0], sp.ring((p,), field)[1:]
    with pytest.raises(InvariantError, match=r"\[MAP-5\] .* minimal polynomial"):
        PolynomialMap.from_ring(ring, generators)


def test_a_wrong_number_does_not_change_a_right_field() -> None:
    """SymPy finds two numbers with one root equal, whatever they hold, and its
    cache returns one for the other. ``F`` is invertible, and ``1`` is no zero of
    it. The second number made the normal form of ``sqrt(79) - 1`` zero."""
    field = sp.QQ.algebraic_field(sp.AlgebraicNumber(sp.sqrt(79)))
    ring, generator = sp.ring((p,), field)
    entry = field.unit - field.one

    wrong = sp.AlgebraicNumber((sp.Poly(q - 1, q), sp.sqrt(79)))
    for expression in (wrong - 1, -1 + wrong):
        sp.expand(expression)
        sp.cancel(expression)

    F = PolynomialMap.from_ring(ring, (generator * entry,))
    G = PolynomialMap.from_ring(ring, (generator * entry**-1,))
    assert F.compose(G) == G.compose(F) == PolynomialMap.from_ring(ring, (generator,))
    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        Collision.at(F, ((0,), (1,)))


@pytest.mark.parametrize(
    "field",
    [
        *RATIONAL_FIELDS.values(),
        sp.QQ.cyclotomic_field(5),
        sp.QQ.cyclotomic_field(12, alias="w"),
        sp.QQ.algebraic_field(sp.sqrt(2), sp.sqrt(3)),
        sp.QQ.algebraic_field(sp.AlgebraicNumber(sp.sqrt(2), [2, 0])),
        sp.QQ.algebraic_field(sp.AlgebraicNumber(sp.sqrt(5)) + 1),
        sp.QQ.algebraic_field(sp.AlgebraicNumber(sp.cbrt(3)), sp.sqrt(3)),
        sp.QQ.algebraic_field(sp.cbrt(2)),
        sp.QQ.algebraic_field(sp.GoldenRatio),
        sp.QQ.alg_field_from_poly(sp.Poly(q**5 - q - 1, q)),
    ],
    ids=str,
)
def test_an_algebraic_field_of_sympy_is_taken(field: object) -> None:
    """The control. The square of the generator has the value of its expression."""
    ring, generator = sp.ring((p,), field)
    unit = field.unit * field.one
    F = PolynomialMap.from_ring(ring, (generator * unit**2,))

    root = field.ext.as_expr()
    assert abs(sp.N(F.determinant() - root**2, 30)) < sp.Rational(1, 10**20)
    assert F.degree() == 1


u, v = sp.symbols("u v")
root_u = sp.sqrt(2) * u
"""A coefficient over ``EX`` with the name of a new variable."""


@pytest.mark.parametrize("name", ["u", "v"])
def test_a_new_variable_over_EX_is_not_in_a_coefficient_of_the_source(  # noqa: N802
    name: str,
) -> None:
    """For each of the five steps that bring variables. The map holds ``u``,
    and with the variable ``v`` nothing is refused."""
    new = sp.Symbol(name)
    others = sp.symbols("w1:4")
    F = PolynomialMap((p, q), (p + sp.sin(u) * q**3, q))
    assert F.ring.domain == sp.EX
    line = PolynomialMap((others[0],), (others[0],))
    builds = {
        "BCW-2": lambda: BCWStep(F, F, 0, Fresh(p, new), Fresh(q, others[0])),
        "UNI-5": lambda: UnipotentStep(F, F, (others[0], new)),
        "HOM-4": lambda: HomogenizationStep(F, F, new),
        "CHC-5": lambda: CompressionStep(F, line, ((1, 0),), (new,)),
        "SYM-5": lambda: SymmetricLiftStep(F, F, (*others, new)),
    }

    for obligation, build in builds.items():
        if name == "v":
            build()
            continue
        with pytest.raises(InvariantError, match=rf"\[{obligation}\] .*u.* in use"):
            build()


def test_a_new_variable_over_EX_is_not_in_the_data_of_a_step() -> None:  # noqa: N802
    """``u`` is refused in each place, and ``s`` is a constant there."""
    F = PolynomialMap((p, q), (p + sp.pi * p**2 * q**2, q))
    left, right = Fresh(p**2, u), Fresh(q**2, v)
    target = BCWStep.build(F, 0, left, right, coefficient=sp.pi).target

    with pytest.raises(InvariantError, match=r"\[BCW-3\] P holds"):
        BCWStep(F, target, 0, Fresh(u * p**2, u), right, coefficient=sp.pi)
    with pytest.raises(InvariantError, match=r"\[BCW-3\] Q holds"):
        BCWStep(F, target, 0, left, Fresh(sp.sin(u) * q**2, v), coefficient=sp.pi)
    with pytest.raises(InvariantError, match=r"\[BCW-11\] .* fresh variable"):
        BCWStep(F, target, 0, left, right, coefficient=root_u)
    BCWStep.build(F, 0, Fresh(s * p**2, u), right, coefficient=s).verify()

    G = PolynomialMap((p, q), (p + sp.pi * q**3, q))
    ring, generator = sp.ring((u,), sp.EX)
    line = PolynomialMap.from_ring(ring, (generator,))
    alias = sp.AlgebraicNumber(sp.sqrt(2), alias="u")
    for entry in (u, sp.sin(u), sp.Symbol("u", real=True), alias):
        with pytest.raises(InvariantError, match=r"\[CHC-5\] .*'u'.* basis"):
            CompressionStep(G, line, ((entry, 0),), (u,))
    CompressionStep(G, line, ((s, 0),), (u,)).verify()


def identity_plus(domain: object, entry: object, order: str = "lex") -> PolynomialMap:
    """Return ``entry * p + 1`` over ``domain``."""
    ring, generator = sp.ring((p,), domain, order=order)
    return PolynomialMap.from_ring(ring, (generator * entry + 1,))


FIVE = sp.GF(5)


@pytest.mark.parametrize(
    "domain", [FIVE, FIVE[q], FIVE.frac_field(q), FIVE[q][s]], ids=str
)
def test_MAP6_a_composition_keeps_the_characteristic(domain: object) -> None:  # noqa: N802
    """The case of the audit, with two monomial orders for the first domain. The
    composition was a map over ``ZZ`` with another derivative."""
    ring, generator = sp.ring((p,), FIVE)
    power = PolynomialMap.from_ring(ring, (generator**5,))
    shift = identity_plus(domain, domain.one, "grlex")

    for result in (power.compose(shift), shift.compose(power)):
        assert result.ring.domain == domain
        assert result.components == (p**5 + 1,)
        assert result.determinant() == 0
    assert power.compose(shift)(1) == power(*shift(1)) == sp.Matrix([2])


def test_MAP6_the_order_is_the_one_of_the_left_map() -> None:  # noqa: N802
    left, right = (identity_plus(sp.QQ, 1, order) for order in ("grlex", "lex"))

    assert left.compose(right).ring.order == left.ring.order
    assert right.compose(left).ring.order == right.ring.order != left.ring.order


ROOT_2 = sp.QQ.algebraic_field(sp.sqrt(2))
ROOT_3 = sp.QQ.algebraic_field(sp.sqrt(3))


@pytest.mark.parametrize(
    ("left", "right", "common"),
    [
        (sp.ZZ, FIVE, FIVE),
        (sp.ZZ[q], FIVE, FIVE[q]),
        (FIVE[s], sp.ZZ[q], FIVE[s, q]),
        (sp.ZZ, sp.QQ, sp.QQ),
        (sp.ZZ.frac_field(q), sp.QQ[s], sp.QQ.frac_field(q)[s]),
        (sp.ZZ[q][s], sp.ZZ[q], sp.ZZ[q][s]),
        (sp.ZZ[q][s], sp.QQ[q], sp.QQ[s, q]),
        (sp.ZZ[q].frac_field(s), sp.ZZ.frac_field(q), sp.ZZ[q].frac_field(s)),
        (sp.ZZ[q], sp.ZZ.frac_field(q), sp.ZZ.frac_field(q)),
        (sp.QQ.frac_field(q)[s], sp.ZZ[q], sp.QQ.frac_field(q)[s]),
        (sp.QQ.frac_field(q)[s], sp.ZZ.frac_field(s), sp.QQ.frac_field(s, q)),
        (sp.ZZ.frac_field(q)[s], sp.QQ[q], sp.QQ.frac_field(q)[s]),
        (sp.QQ.frac_field(q)[s], sp.QQ.frac_field(q), sp.QQ.frac_field(q)[s]),
        (sp.QQ.frac_field(q)[s], sp.QQ.frac_field(s), sp.QQ.frac_field(s, q)),
        (sp.QQ[q], sp.QQ.frac_field(s), sp.QQ.frac_field(s)[q]),
        (sp.QQ[q].frac_field(s), sp.QQ[q, s], sp.QQ[q].frac_field(s)),
        (sp.ZZ_I, sp.QQ[q], sp.QQ_I[q]),
        (ROOT_2, ROOT_3, sp.QQ.algebraic_field(sp.sqrt(2), sp.sqrt(3))),
        (ROOT_2, sp.ZZ[q], ROOT_2[q]),
        (sp.QQ, sp.RR, sp.RR),
        (sp.EX, sp.QQ.frac_field(q), sp.EX),
        (sp.ZZ, sp.EX, sp.EX),
    ],
    ids=str,
)
def test_MAP6_the_common_domain(  # noqa: N802
    left: object, right: object, common: object
) -> None:
    """Each map has a coefficient that needs its own domain, a quotient where there
    is one. The result has the value of the expressions, in both orders."""

    def element(domain: object) -> object:
        if domain.is_FractionField:
            return 1 / domain.gens[0]
        if domain.is_Composite:
            return domain.gens[0] + element(domain.dom)
        return domain.unit if domain.is_AlgebraicField else domain(3)

    F, G = identity_plus(left, element(left)), identity_plus(right, element(right))

    assert F.compose(G).ring.domain == common
    for outer, inner in ((F, G), (G, F)):
        result = outer.compose(inner)
        put_in = outer.components[0].subs(p, inner.components[0])
        if result.ring.domain.characteristic() == 5:
            assert sp.Poly(result.components[0] - put_in, p, q, s, modulus=5).is_zero
        else:
            assert agree(result.components[0], put_in)


@pytest.mark.parametrize("base", [sp.ZZ, sp.QQ, FIVE], ids=str)
@pytest.mark.parametrize("other", [sp.ZZ, sp.ZZ[s], sp.ZZ[q], "inner"], ids=str)
def test_MAP6_a_composition_makes_no_parameter_a_unit(  # noqa: N802
    base: object, other: object
) -> None:
    """The case of the audit. ``s p`` has an inverse over ``QQ(q, s)`` and none over
    ``QQ(q)[s]``, so the identity must not move it there."""
    inner = base.frac_field(q)
    domain = inner[s]
    ring, generator = sp.ring((p,), domain)
    scale = PolynomialMap.from_ring(ring, (generator * domain.from_sympy(s),))
    line, variable = sp.ring((p,), inner if other == "inner" else other)
    identity = PolynomialMap.from_ring(line, (variable,))

    for result in (scale.compose(identity), identity.compose(scale)):
        assert result == scale
        assert result.ring.domain == domain
        with pytest.raises(ValueError, match="not invertible|no inverse|unit"):
            LinearStep.normalize(result)


@pytest.mark.parametrize("base", [sp.ZZ, sp.QQ, FIVE], ids=str)
def test_MAP6_moves_a_quotient_to_a_quotient(base: object) -> None:  # noqa: N802
    """The numerator and the denominator have both parameters. SymPy does not read
    such a quotient from its expression in every domain with two levels."""
    source = base[q].frac_field(s)
    entry = source.exquo(source.from_sympy(q * s + 1), source.from_sympy(q + s))
    ring, generator = sp.ring((p,), source)
    F = PolynomialMap.from_ring(ring, (generator * ring.ground_new(entry),))

    for other in (base.frac_field(s, q), base.frac_field(q)):
        line, variable = sp.ring((p,), other)
        result = F.compose(PolynomialMap.from_ring(line, (variable,)))
        domain, (component,) = result.ring.domain, result.to_polynomials()
        divisor, product = (domain.from_sympy(value) for value in (q + s, q * s + 1))
        assert component.LC * divisor == product


@pytest.mark.parametrize(
    "value", [sp.pi, sp.sin(q), sp.exp(q), sp.Abs(q), sp.Function("f")(q)], ids=str
)
def test_MAP6_the_identity_changes_no_map_over_ex(value: sp.Expr) -> None:  # noqa: N802
    """The old way took ``pi`` for a parameter, and MAP-5 refused that."""
    F = PolynomialMap((p,), (value * p + 1,))
    identity = PolynomialMap.identity((p,))

    assert F.compose(identity) == identity.compose(F) == F


@pytest.mark.parametrize(
    ("left", "right"),
    [
        (FIVE, sp.GF(7)),
        (FIVE, sp.QQ),
        (FIVE[q], sp.EX),
        (FIVE, sp.ZZ.frac_field(q)),
        (sp.RR, sp.QQ.cyclotomic_field(5)),
        (sp.RR[q], sp.QQ.cyclotomic_field(5)),
    ],
    ids=str,
)
def test_MAP6_two_domains_without_a_common_one(left: object, right: object) -> None:  # noqa: N802
    """The last two have a common base for SymPy, and the coefficient, which is
    not real, does not fit into it."""
    entry = right.unit if right.is_AlgebraicField else right.one
    F, G = identity_plus(left, left.one), identity_plus(right, entry)

    for first, second in ((F, G), (G, F)):
        with pytest.raises(ValueError, match="No domain is known"):
            first.compose(second)


def test_MAP6_a_number_is_moved_by_its_root() -> None:  # noqa: N802
    """A wrong number with the root of a right one, as in the test of COL-3. SymPy
    finds the two equal, and the coefficient became another one on the way."""
    field = sp.QQ.algebraic_field(sp.AlgebraicNumber(sp.sqrt(83)))
    F = identity_plus(field, field.unit - field.one)
    wrong = sp.AlgebraicNumber((sp.Poly(q - 1, q), sp.sqrt(83)))
    for expression in (wrong - 1, -1 + wrong):
        sp.expand(expression)

    for other in (sp.QQ[q], ROOT_2, sp.EX):
        result = F.compose(identity_plus(other, other.one))
        assert agree(result.components[0], (sp.sqrt(83) - 1) * (p + 1) + 1)
