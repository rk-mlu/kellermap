"""The symmetric lift as a certificate.

The control is external and is the same file the compression is checked
against: lifting Thompson's compressed twenty has to give a form of 350
monomials, which is the figure Theorem 3 of arXiv:2608.12543v2 reports.

SYM-7 is the one obligation this library states and does not check, so the
determinant appears here twice: once at dimension six, where it is an
independent cross-check in the sense ``AGENTS.md`` gives that phrase, and once
as the reason a source that fails SYM-4 makes the lift fail too.

The small sources here are not Keller maps and say so where it matters.
``transport`` does not need SYM-4, and no small Keller map with a collision is
known.
"""

import importlib.util
import math
import os
import subprocess
import sys
from pathlib import Path

import pytest
import sympy as sp

from kellermap import (
    Collision,
    CompressionStep,
    PolynomialMap,
    Provenance,
    Reduction,
    Step,
    SymmetricLiftStep,
    VerificationError,
    examples,
    over_field,
)
from kellermap.bcw import HomogenizationStep, UnipotentStep
from kellermap.variables import IndexedVariableFactory

ROOT = Path(__file__).resolve().parent.parent

x1, x2, x3 = sp.symbols("x1 x2 x3")

# (x1 + x2^3, x2, x3): homogeneous of degree three and a Keller map, with no
# collision. Everything about verification uses it.
KELLER = over_field(PolynomialMap((x1, x2, x3), (x1 + x2**3, x2, x3)))

# (x1 + x1^2) in one variable: homogeneous of degree two, not a Keller map, and
# ``t + t^2`` folds 0 onto -1, so there is a pair to lift.
FOLD = over_field(PolynomialMap((x1,), (x1 + x1**2,)))
FOLD_COLLISION = Collision(((0,), (-1,)), (0,))


@pytest.fixture(scope="module")
def lifted() -> SymmetricLiftStep:
    return SymmetricLiftStep.build(KELLER)


# --------------------------------------------------------------------------
# Construction
# --------------------------------------------------------------------------


def test_the_step_is_a_step(lifted: SymmetricLiftStep) -> None:
    assert isinstance(lifted, Step)


def test_the_lift_doubles_the_dimension(lifted: SymmetricLiftStep) -> None:
    assert lifted.source.dimension == 3
    assert lifted.target.dimension == 6


def test_the_form_is_homogeneous_of_one_degree_more(
    lifted: SymmetricLiftStep,
) -> None:
    """SYM-6. The displacement is cubic, so ``P`` is quartic."""
    form = sp.Poly(lifted.form, *lifted.variables)

    assert {sum(monomial) for monomial in form.monoms()} == {4}


def test_the_target_is_the_gradient_of_the_form(lifted: SymmetricLiftStep) -> None:
    """SYM-2, recomputed here rather than read off ``verify``.

    A map that equals ``id - grad`` of an exhibited polynomial is a gradient
    map, and this is what a reader checks to see it.
    """
    gradient = tuple(
        sp.expand(variable - sp.diff(lifted.form, variable))
        for variable in lifted.variables
    )

    assert gradient == tuple(sp.expand(c) for c in lifted.target.components)


def test_the_coefficient_domain_gains_i(lifted: SymmetricLiftStep) -> None:
    """SYM-5. Every other step in this library keeps the domain."""
    assert lifted.source.ring.domain == sp.QQ
    assert lifted.target.ring.domain == sp.QQ_I


def test_a_domain_that_already_has_i_is_unchanged() -> None:
    """Adjoining ``i`` twice adjoins it once.

    Over ``QQ_I`` and not over ``ZZ_I``: SYM-4 asks for a field, so the
    Gaussian *integers* are refused like any other ring, and the Gaussian
    rationals are what a caller reaches through ``over_field``.
    """
    source = over_field(PolynomialMap((x1, x2, x3), (x1 + sp.I * x2**3, x2, x3)))

    assert source.ring.domain == sp.QQ_I
    assert SymmetricLiftStep.build(source).target.ring.domain == sp.QQ_I


def test_a_source_over_an_algebraic_number_field_lifts() -> None:
    """SYM-5 over a domain that is not ``QQ``, which an audit of ``0.6.0rc1`` found.

    ``QQ<sqrt(2)>`` with ``i`` adjoined is ``QQ<sqrt(2) + I>``, a third field
    whose elements are algebraic numbers over another minimal polynomial.
    Converting a coefficient between the two with ``convert`` tries to unify
    the representations and raises; going through the expression they agree on
    works. Nothing else in the suite has a source over an algebraic field, so
    nothing else would have found it.
    """
    field = sp.QQ.algebraic_field(sp.sqrt(2))
    ring = sp.ring("y1,y2,y3", field)[0]
    first, second, third = ring.gens
    source = PolynomialMap.from_ring(
        ring,
        (first + field.from_sympy(sp.sqrt(2)) * second**3, second, third),
    )

    step = SymmetricLiftStep.build(source)

    assert step.verify() is None
    assert step.target.determinant() == 1

    # Two ``AlgebraicField`` objects for one field need not compare equal, so
    # what is checked is that the field contains what it has to contain.
    domain = step.target.ring.domain

    assert domain.is_Field
    assert domain.from_sympy(sp.I) == domain.from_sympy(sp.I)
    assert sp.simplify(domain.to_sympy(domain.from_sympy(sp.sqrt(2)))) == sp.sqrt(2)


def test_build_records_the_target_as_constructed(lifted: SymmetricLiftStep) -> None:
    assert lifted.provenance is Provenance.CONSTRUCTED


def test_a_supplied_target_is_recorded_as_supplied(
    lifted: SymmetricLiftStep,
) -> None:
    supplied = SymmetricLiftStep(KELLER, lifted.target, lifted.variables)

    assert supplied.provenance is Provenance.SUPPLIED
    assert supplied != lifted


def test_a_factory_may_name_the_generators() -> None:
    built = SymmetricLiftStep.build(KELLER, factory=IndexedVariableFactory("w"))

    assert built.variables == sp.symbols("w1:7")
    assert built.verify() is None


def test_the_step_makes_no_EA_claim(lifted: SymmetricLiftStep) -> None:  # noqa: N802
    """SYM-11."""
    assert lifted.filtration_level == math.inf


def test_the_number_of_generators_is_twice_the_dimension() -> None:
    with pytest.raises(ValueError, match="doubles the dimension"):
        SymmetricLiftStep(KELLER, KELLER, sp.symbols("w1:6"))


def test_the_generators_must_be_distinct() -> None:
    names = sp.symbols("w1:6") + (sp.Symbol("w1"),)

    with pytest.raises(ValueError, match="must be distinct"):
        SymmetricLiftStep(KELLER, KELLER, names)


def test_a_generator_of_the_source_may_not_name_the_target() -> None:
    with pytest.raises(ValueError, match="already in use"):
        SymmetricLiftStep(KELLER, KELLER, (x1,) + sp.symbols("w1:6"))


def test_the_source_must_be_a_polynomial_map() -> None:
    with pytest.raises(TypeError, match="source must be a PolynomialMap"):
        SymmetricLiftStep("F", KELLER, sp.symbols("w1:7"))  # type: ignore[arg-type]


def test_the_target_must_be_a_polynomial_map() -> None:
    with pytest.raises(TypeError, match="target must be a PolynomialMap"):
        SymmetricLiftStep(KELLER, "F'", sp.symbols("w1:7"))  # type: ignore[arg-type]


def test_a_generator_must_be_a_symbol() -> None:
    with pytest.raises(TypeError, match="must be a SymPy symbol"):
        SymmetricLiftStep(KELLER, KELLER, (7,) + sp.symbols("w1:6"))  # type: ignore[arg-type]


# --------------------------------------------------------------------------
# Verification, and what can fail
# --------------------------------------------------------------------------


def test_a_correct_step_verifies(lifted: SymmetricLiftStep) -> None:
    assert lifted.verify() is None


def test_verification_is_idempotent(lifted: SymmetricLiftStep) -> None:
    """STEP-2."""
    lifted.verify()

    assert lifted.verify() is None


def test_the_determinant_of_the_lift_is_one(lifted: SymmetricLiftStep) -> None:
    """SYM-7, as an independent cross-check and not as a check of the step.

    ``verify`` does not compute this. At dimension six it costs nothing, and at
    forty it did not finish in eight hours, which is why the obligation is a
    consequence rather than a check. Computing it here at a size where it is
    free is what the phrase in ``AGENTS.md`` means.
    """
    assert lifted.target.determinant() == 1


def test_an_inhomogeneous_source_is_refused() -> None:
    """SYM-3, the negative control."""
    source = over_field(PolynomialMap((x1, x2), (x1 + x2**2 + x2**3, x2)))

    with pytest.raises(VerificationError, match=r"\[SYM-3\]") as failure:
        SymmetricLiftStep.build(source)

    assert failure.value.obligation == "SYM-3"
    assert "not homogeneous" in failure.value.message


def test_a_linear_source_is_refused() -> None:
    """SYM-3 again, the lower bound."""
    source = over_field(PolynomialMap((x1, x2), (x1 + x2, x2)))

    with pytest.raises(VerificationError, match=r"\[SYM-3\]") as failure:
        SymmetricLiftStep.build(source)

    assert "below two" in failure.value.message


def test_a_source_over_a_ring_that_is_not_a_field_is_refused() -> None:
    """SYM-4, the half of it a finite field cannot reach.

    ``GF(5)`` is a field, so the test below exercises the characteristic and
    not the field condition. Joined by ``or`` the two were one branch, and a
    mutation that dropped the field half was caught by the wrong test; an audit
    of ``0.6.0rc3`` asked for both halves to be reached separately.
    """
    ring = sp.ring("y1,y2", sp.ZZ)[0]
    first, second = ring.gens
    source = PolynomialMap.from_ring(ring, (first + second**3, second))

    with pytest.raises(VerificationError, match=r"\[SYM-4\]") as failure:
        SymmetricLiftStep.build(source)

    assert "not a field" in failure.value.message
    assert "over_field()" in failure.value.message


def test_a_source_over_a_residue_ring_is_refused_without_advice() -> None:
    """SYM-4, the reading the finite field does not reach either.

    ``Z/4Z`` is not a field, so this takes the same branch as ``ZZ`` above and
    has to end differently: ``ZZ`` has ``QQ`` to widen to and ``Z/4Z`` has
    nothing. Until ``0.7.0rc11`` the advice was attached to the branch, so a
    caller here was sent to a field that does not exist. WID-2 asks the domain
    instead.
    """
    ring = sp.ring("y1,y2", sp.GF(4))[0]
    first, second = ring.gens
    source = PolynomialMap.from_ring(ring, (first + second**3, second))

    with pytest.raises(VerificationError, match=r"\[SYM-4\]") as failure:
        SymmetricLiftStep.build(source)

    assert "not a field" in failure.value.message
    assert "over_field" not in failure.value.message


def test_a_source_over_a_finite_field_is_refused() -> None:
    """SYM-4, the boundary the compression had and this step did not.

    Adjoining ``i`` is a statement about a field of characteristic zero, which
    is what Theorem 3 assumes for both of its constructions. Over ``GF(5)``
    ``0.6.0rc2`` reached SymPy's ``unify`` and ended in ``UnificationFailed``:
    a raw error from a library this one wraps is not an answer.
    """
    ring = sp.ring("y1,y2", sp.GF(5))[0]
    first, second = ring.gens
    source = PolynomialMap.from_ring(ring, (first + second**3, second))

    with pytest.raises(VerificationError, match=r"\[SYM-4\]") as failure:
        SymmetricLiftStep.build(source)

    assert "characteristic 5" in failure.value.message

    # No advice to use over_field here: the field of fractions of a finite
    # field is itself, so the suggestion would send a caller in a circle.
    assert "over_field()" not in failure.value.message


def test_a_source_that_is_not_Keller_is_refused() -> None:  # noqa: N802
    """SYM-4, the negative control, and it fails on a constructed step.

    ``build`` cannot make the source Keller and does not try. The lift of this
    one is built and has a determinant that is not constant.
    """
    step = SymmetricLiftStep.build(FOLD)

    assert step.provenance is Provenance.CONSTRUCTED
    assert step.target.determinant() != 1

    with pytest.raises(VerificationError, match=r"\[SYM-4\]") as failure:
        step.verify()

    assert failure.value.obligation == "SYM-4"


def test_a_target_that_is_not_the_lift_fails_the_identity(
    lifted: SymmetricLiftStep,
) -> None:
    """SYM-1, the negative control."""
    components = list(lifted.target.components)
    components[0] = components[0] + sp.Rational(1, 2) * lifted.variables[1] ** 3
    wrong = PolynomialMap(lifted.variables, tuple(components))

    # Over the same domain, so that SYM-5 does not answer first. A perturbation
    # with an integer coefficient narrows the inferred domain to ZZ_I and the
    # step then reports the domain rather than the identity.
    assert wrong.ring.domain == lifted.target.ring.domain

    with pytest.raises(VerificationError, match=r"\[SYM-1\]") as failure:
        SymmetricLiftStep(KELLER, wrong, lifted.variables).verify()

    assert failure.value.obligation == "SYM-1"


def test_a_target_of_the_wrong_dimension_fails() -> None:
    """SYM-5, the half ``verify`` reaches."""
    names = sp.symbols("w1:7")
    wrong = over_field(PolynomialMap(names[:3], names[:3]))

    with pytest.raises(VerificationError, match=r"\[SYM-5\]") as failure:
        SymmetricLiftStep(KELLER, wrong, names).verify()

    assert failure.value.obligation == "SYM-5"


def test_a_target_carrying_other_generators_fails(
    lifted: SymmetricLiftStep,
) -> None:
    """SYM-5 again."""
    others = sp.symbols("w1:7")
    wrong = PolynomialMap(others, others)

    with pytest.raises(VerificationError, match=r"\[SYM-5\]"):
        SymmetricLiftStep(KELLER, wrong, lifted.variables).verify()


def test_a_target_over_the_wrong_domain_fails(lifted: SymmetricLiftStep) -> None:
    """SYM-5, the domain clause, which no other step on the page has.

    The identity would fail on this target too, and it would fail for a reason
    that reads as arithmetic. The domain is checked first so that the message
    names what is wrong.
    """
    names = lifted.variables
    wrong = over_field(PolynomialMap(names, names))

    assert wrong.ring.domain == sp.QQ

    with pytest.raises(VerificationError, match=r"\[SYM-5\]") as failure:
        SymmetricLiftStep(KELLER, wrong, names).verify()

    assert "i adjoined" in failure.value.message


# --------------------------------------------------------------------------
# Transport
# --------------------------------------------------------------------------


def test_transport_lifts_the_pair_asymmetrically() -> None:
    """SYM-8. One point goes to ``(p, 0)`` and the other to ``(q + rho, i rho)``.

    The step orients the pair itself, so ``p`` here is ``0`` and ``q`` is
    ``-1``: on this source ``h = x1^2``, the matrix at ``q = -1`` is ``-1``,
    and ``rho = -(p - q) = -1``. The second point is therefore ``(-2, -i)``.

    The image moves with the orientation, which is not a defect: a different
    pair of preimages of one map has a different image, and both are
    collisions of the target. The values here changed three times while the
    order was corrected, which is why the test asserts that the result is a
    collision of the target and not only what its coordinates are.
    """
    moved = SymmetricLiftStep.build(FOLD).transport(FOLD_COLLISION)

    assert moved.points == ((0, 0), (-2, -sp.I))
    assert moved.image == (0, 0)
    assert moved.verify(SymmetricLiftStep.build(FOLD).target) is None


def test_the_orientation_does_not_depend_on_the_order_of_the_points() -> None:
    """SYM-8 against COL-6, which is what an audit of ``0.6.0rc1`` found.

    A ``Collision`` compares its points as a set, and the lift treats them
    differently. Taking the order the tuple happens to carry made two equal
    collisions transport to two unequal ones, and both results verified, which
    is the worst shape such a fault can have.
    """
    step = SymmetricLiftStep.build(FOLD)
    forwards = Collision(((0,), (-1,)), (0,))
    backwards = Collision(((-1,), (0,)), (0,))

    assert forwards == backwards
    assert hash(forwards) == hash(backwards)
    assert step.transport(forwards) == step.transport(backwards)


def test_the_lifted_points_differ_in_the_second_block() -> None:
    """SYM-10, and the argument is on the second block and not the first.

    ``p != q`` gives ``rho != 0``, so the blocks ``0`` and ``i rho`` differ,
    where the first blocks might in principle agree.
    """
    moved = SymmetricLiftStep.build(FOLD).transport(FOLD_COLLISION)
    first, second = moved.points

    assert first[1:] != second[1:]


def test_the_orientation_separates_symbols_that_print_alike() -> None:
    """SYM-8 again, on the case ``str`` cannot see.

    ``Symbol("a", positive=True)`` and ``Symbol("a", negative=True)`` are two
    symbols that print as ``a``. Ordering by the printed form gave both points
    the same key, Python's stable sort then kept the order the tuple carried,
    and the fault of ``0.6.0rc1`` came back for exactly those points. ``srepr``
    writes the assumptions out.
    """
    positive = sp.Symbol("a", positive=True)
    negative = sp.Symbol("a", negative=True)

    assert positive != negative
    assert str(positive) == str(negative)
    assert sp.srepr(positive) != sp.srepr(negative)

    points = ((positive,), (negative,))
    step = SymmetricLiftStep.build(FOLD)

    assert step._oriented(points) == step._oriented(points[::-1])


def test_the_rho_equation_is_decided_canonically() -> None:
    """SYM-8, and a valid collision ``0.6.0rc2`` refused.

    Over a rational function field the residual of the defining equation can be
    zero without expanding to zero. ``expand`` then reported a vector that
    satisfies its equation as one that does not, and the step refused a
    collision that holds.
    """
    variable = sp.Symbol("x")
    first, second = sp.symbols("a b")
    source = PolynomialMap((variable,), (variable - variable**2 / (first + second),))
    collision = Collision(((first,), (second,)), tuple(source(first)))

    moved = SymmetricLiftStep.build(source).transport(collision)

    assert len(moved.points) == 2


def test_the_orientation_is_a_function_of_equality_without_the_cache() -> None:
    """SYM-8, in a fresh process with SymPy's cache off.

    The two orders tried before this one both looked structural and were not.
    ``str`` is not injective, so equal keys let a stable sort keep whatever
    arrived. ``srepr`` is injective on representations and not a function of
    equality: ``Symbol("a", finite=True, positive=True)`` and
    ``Symbol("a", positive=True, finite=True)`` are one symbol written two
    ways, and a third symbol sorts between them, so one set of points got two
    orientations.

    SymPy's cache hides it, because a second ``Symbol`` call with the same
    arguments returns the first object. This test therefore starts a process
    with ``SYMPY_USE_CACHE=no``, which is how an audit of ``0.6.0rc3`` found
    it and the only way the suite can see it: with the cache on, the fault is
    invisible and every test here passes.

    What the subprocess checks is the whole claim and not a part of it: the two
    collisions are equal and hash alike, their transports are equal and hash
    alike, and both verify.
    """
    program = (
        "import sys; sys.path.insert(0, '.');"
        "import sympy as sp;"
        "from kellermap import Collision, PolynomialMap, SymmetricLiftStep,"
        " over_field;"
        "x = sp.Symbol('x1');"
        "F = over_field(PolynomialMap((x,), (x + x**2,)));"
        "step = SymmetricLiftStep.build(F);"
        "p1 = sp.Symbol('a', finite=True, positive=True);"
        "p2 = sp.Symbol('a', positive=True, finite=True);"
        "q = sp.Symbol('a', negative=True);"
        "one = step._oriented(((p1,), (q,)));"
        "other = step._oriented(((p2,), (q,)));"
        "print(sp.srepr(p1) != sp.srepr(p2), p1 == p2, one == other)"
    )
    environment = dict(os.environ, SYMPY_USE_CACHE="no")
    result = subprocess.run(
        [sys.executable, "-c", program],
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
        env=environment,
    )

    # The first two say the process really is without the cache and really has
    # two representations of one symbol; without them a green third value would
    # mean nothing.
    assert result.stdout.split() == ["True", "True", "True"], result.stdout


def test_two_equal_collisions_transport_alike_without_the_cache() -> None:
    """The same, through the public surface and on a real collision.

    ``t + t^2`` folds ``a`` onto ``-1 - a``, so the two points below collide
    for any ``a``. The test above works on ``_oriented``; this one shows that
    the fault it prevents is reachable from ``transport``, and checks the
    outgoing collisions verify, since two unequal results that both verify is
    the shape this whole line of findings has.
    """
    program = (
        "import sys; sys.path.insert(0, '.');"
        "import sympy as sp;"
        "from kellermap import Collision, PolynomialMap, SymmetricLiftStep,"
        " over_field;"
        "x = sp.Symbol('x1');"
        "F = over_field(PolynomialMap((x,), (x + x**2,)));"
        "step = SymmetricLiftStep.build(F);"
        "p1 = sp.Symbol('a', finite=True, positive=True);"
        "p2 = sp.Symbol('a', positive=True, finite=True);"
        "one = Collision(((p1,), (-1 - p1,)), tuple(F(p1)));"
        "other = Collision(((p2,), (-1 - p2,)), tuple(F(p2)));"
        "a = step.transport(one); b = step.transport(other);"
        "print(one == other, hash(one) == hash(other),"
        " a == b, hash(a) == hash(b),"
        " a.verify(step.target) is None, b.verify(step.target) is None)"
    )
    environment = dict(os.environ, SYMPY_USE_CACHE="no")
    result = subprocess.run(
        [sys.executable, "-c", program],
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
        env=environment,
    )

    assert result.stdout.split() == ["True"] * 6, result.stdout


def test_two_classes_of_one_name_do_not_flip_the_orientation() -> None:
    """SYM-8, and the tie ``Basic.compare`` leaves.

    ``Function`` is public API and builds a fresh class per call, so
    ``Function("f", real=True)(t)`` and ``Function("f", positive=True)(t)`` are
    unequal expressions of two classes with one name. ``compare`` separates
    classes by name, so it returns zero both ways; ``srepr`` prints both as
    ``Function('f')(Symbol('t'))``; ``default_sort_key`` ties as well. An audit
    of ``0.6.0rc4`` found that none of the three decides here.

    The order asks ``==`` first and falls back to the class -- module,
    qualified name, declared assumptions -- which is what separates these two.
    """
    argument = sp.Symbol("t")
    real = sp.Function("f", real=True)(argument)
    positive = sp.Function("f", positive=True)(argument)

    assert real != positive
    assert real.compare(positive) == positive.compare(real) == 0
    assert sp.srepr(real) == sp.srepr(positive)
    assert sp.default_sort_key(real) == sp.default_sort_key(positive)

    source = over_field(PolynomialMap((x1,), (x1 - x1**2 / (real + positive),)))
    image = tuple(source(real))
    forwards = Collision(((real,), (positive,)), image)
    backwards = Collision(((positive,), (real,)), image)

    assert forwards == backwards
    assert hash(forwards) == hash(backwards)

    step = SymmetricLiftStep.build(source)
    one = step.transport(forwards)
    other = step.transport(backwards)

    assert one == other
    assert hash(one) == hash(other)
    assert one.verify(step.target) is None
    assert other.verify(step.target) is None


def test_two_classes_of_one_name_and_one_arity_rule_do_not_refuse() -> None:
    """SYM-8, and the tie the class metadata of ``0.6.0rc5`` did not break.

    ``Function`` takes ``nargs`` beside the assumptions, and it is not an
    assumption: ``Function("g", nargs=1)`` and ``Function("g", nargs=(1, 2))``
    are two classes with one name, one module and one set of declared
    assumptions. ``compare`` returns zero both ways, as for the pair above,
    and the three components ``0.6.0rc5`` ranked by tied as well, so a
    collision that holds was refused. An audit of ``0.6.0rc5`` found it.

    ``rank`` reads ``_kwargs`` now, which is what SymPy's own
    ``UndefinedFunction.__eq__`` compares, so two classes that differ in it
    are two classes to SymPy too. That decides this pair. It does not make
    the order total, and the test below keeps the refusal for the case where
    the metadata does tie.
    """
    argument = sp.Symbol("t")
    one_argument = sp.Function("g", nargs=1)(argument)
    one_or_two = sp.Function("g", nargs=(1, 2))(argument)

    assert type(one_argument) is not type(one_or_two)
    assert one_argument != one_or_two
    assert one_argument.compare(one_or_two) == one_or_two.compare(one_argument) == 0
    assert type(one_argument).__module__ == type(one_or_two).__module__
    assert type(one_argument).__qualname__ == type(one_or_two).__qualname__
    assert (
        type(one_argument).default_assumptions == type(one_or_two).default_assumptions
    )

    # x - x^2 / (u + v) sends both u and v to uv / (u + v), so the collision
    # is a real one and not a pair asserted to collide.
    source = over_field(
        PolynomialMap((x1,), (x1 - x1**2 / (one_argument + one_or_two),))
    )
    image = tuple(source(one_argument))
    forwards = Collision(((one_argument,), (one_or_two,)), image)
    backwards = Collision(((one_or_two,), (one_argument,)), image)

    assert forwards == backwards
    assert hash(forwards) == hash(backwards)
    assert forwards.verify(source) is None

    step = SymmetricLiftStep.build(source)
    first = step.transport(forwards)
    second = step.transport(backwards)

    assert first == second
    assert hash(first) == hash(second)
    assert first.verify(step.target) is None
    assert second.verify(step.target) is None


def test_the_order_moves_on_when_a_coordinate_agrees() -> None:
    """SYM-8 on points that share a coordinate.

    The comparison walks the coordinates and skips the ones that are equal.
    Nothing else in this file has two points agreeing anywhere, so without this
    the skip was never taken, and a comparison that stopped at the first
    coordinate instead of moving on would have gone unnoticed.
    """
    source = over_field(PolynomialMap((x1, x2), (x1, x2 + x2**2)))
    step = SymmetricLiftStep.build(source)
    points = ((7, 0), (7, -1))

    oriented = step._oriented(points)

    assert oriented == step._oriented(points[::-1])
    assert oriented[0][0] == oriented[1][0] == 7
    assert oriented[0][1] != oriented[1][1]


def test_an_order_the_step_cannot_decide_is_refused() -> None:
    """SYM-8, the last resort, and the reason it is a refusal.

    Two expressions that are unequal, compare as equal and have one class
    cannot be ordered by anything this step knows. Taking the order the tuple
    carried is what three audits in a row have found; a refusal is an answer
    where two verifying results are not.

    The pair is built and not found, and the docstring here said the case
    does not arise from SymPy's public API at all. It does: the test below
    reaches the same tie through ``Function(..., nargs=...)``, an audit of
    ``0.6.0rc5`` found it, and ``rank`` reads the construction keywords since.
    What is adversarial is only this pair. The two classes are made by hand
    and given the same name, module, assumptions and -- by not being built
    through ``Function`` at all -- the same absent construction keywords.

    The refusal is therefore not a branch that only a hand-made class can
    reach. It is what SYM-8 does whenever the four components tie, and no
    claim is made that four are enough for every class SymPy has.
    """
    argument = sp.Symbol("t")

    first = type("f", (sp.Function,), {})
    second = type("f", (sp.Function,), {})
    second.__module__ = first.__module__
    second.__qualname__ = first.__qualname__

    left, right = first(argument), second(argument)

    assert left != right
    assert left.compare(right) == 0
    assert type(left).__qualname__ == type(right).__qualname__
    assert type(left).default_assumptions == type(right).default_assumptions

    step = SymmetricLiftStep.build(FOLD)

    with pytest.raises(VerificationError, match=r"\[SYM-8\]") as failure:
        step._oriented(((left,), (right,)))

    assert "cannot be put in an order" in failure.value.message

    # The message said "have the same class" until an audit of ``0.6.0rc5``
    # produced two points whose classes differ and whose metadata does not.
    assert "same ordering metadata" in failure.value.message
    assert "same class" not in failure.value.message


def test_transport_refuses_more_than_two_points() -> None:
    """SYM-9, the negative control, and it is reached in practice.

    Every collision this milestone produces has three points, so a caller has
    to narrow one before lifting it.
    """
    source = over_field(PolynomialMap((x1, x2), (x1 + x1**2, x2 + x2**2)))
    step = SymmetricLiftStep.build(source)
    three = Collision(((0, 0), (-1, 0), (0, -1)), (0, 0))

    with pytest.raises(VerificationError, match=r"\[SYM-9\]") as failure:
        step.transport(three)

    assert failure.value.obligation == "SYM-9"
    assert "narrow the collision" in failure.value.message


def test_narrowing_the_collision_is_what_a_caller_does() -> None:
    """The other half of the previous test: two of the three lift."""
    source = over_field(PolynomialMap((x1, x2), (x1 + x1**2, x2 + x2**2)))
    step = SymmetricLiftStep.build(source)
    pair = Collision(((0, 0), (-1, 0)), (0, 0))

    assert len(step.transport(pair).points) == 2


def test_a_singular_matrix_is_reported_and_not_raised_through() -> None:
    """SYM-8. ``I + J h(q)^T`` can only be singular for a source that is not Keller.

    ``transport`` does not require SYM-4, so it has to say what happened rather
    than let a solver fail. Here ``h = (x1 x2, 0)`` and the matrix at
    ``(1, -1)`` has a zero row.
    """
    source = over_field(PolynomialMap((x1, x2), (x1 + x1 * x2, x2)))
    step = SymmetricLiftStep.build(source)

    with pytest.raises(VerificationError, match=r"\[SYM-8\]") as failure:
        step.transport(Collision(((0, -1), (1, -1)), (0, -1)))

    assert "singular" in failure.value.message


def test_transport_verifies_the_incoming_collision() -> None:
    """STEP-3."""
    step = SymmetricLiftStep.build(FOLD)

    with pytest.raises(VerificationError, match=r"\[COL-3\]"):
        step.transport(Collision(((0,), (1,)), (0,)))


# --------------------------------------------------------------------------
# Value semantics
# --------------------------------------------------------------------------


def test_two_equal_steps_compare_equal_and_hash_alike() -> None:
    """STEP-5."""
    one = SymmetricLiftStep.build(KELLER)
    other = SymmetricLiftStep.build(KELLER)

    assert one == other
    assert hash(one) == hash(other)


def test_a_step_does_not_compare_to_another_type(lifted: SymmetricLiftStep) -> None:
    assert lifted != KELLER


def test_the_representation_names_the_dimensions(lifted: SymmetricLiftStep) -> None:
    text = repr(lifted)

    assert "3->6" in text
    assert "constructed" in text


# --------------------------------------------------------------------------
# The control
# --------------------------------------------------------------------------


def test_the_lift_of_thompsons_twenty_has_the_published_form(
    thompson_lift: SymmetricLiftStep,
) -> None:
    """350 monomials, which is Theorem 3's figure and not this project's.

    The compression reaches the published twenty-dimensional map, and the lift
    of it has to reach the published quartic. The count is what the ancillary
    file reports and what ``scripts/reconstruct_prellberg40.py`` recomputes.
    The two steps are built once per session in ``tests/conftest.py``.
    """
    step = thompson_lift

    assert step.verify() is None
    assert step.target.dimension == 40
    assert len(sp.Poly(step.form, *step.variables).terms()) == 350


# --------------------------------------------------------------------------
# The chain the milestone is about
# --------------------------------------------------------------------------


@pytest.mark.slow
def test_spacerat11_reaches_a_quartic_form_in_thirty_eight_variables() -> None:
    """11 to 22 to 23 to 19 to 38, every step verified.

    The end of the pipeline milestone 0.6 was cut for. Two of the three points
    are carried the whole way; the third is dropped at the lift, where SYM-9
    requires a pair.
    """
    from kellermap import LinearStep

    normalization = LinearStep.normalize(over_field(examples.spacerat11()))
    unipotent = UnipotentStep.build(normalization.target)
    homogenized = HomogenizationStep.build(unipotent.target)
    carried = homogenized.transport(
        unipotent.transport(normalization.transport(examples.spacerat11_collision()))
    )
    compression = CompressionStep.build(homogenized.target, carried)
    compressed = compression.transport(carried)
    lift = SymmetricLiftStep.build(compression.target)

    chain = Reduction((normalization, unipotent, homogenized, compression))

    assert chain.verify() is None
    assert chain.target.dimension == 19
    assert lift.verify() is None
    assert lift.target.dimension == 38

    pair = Collision(compressed.points[:2], compressed.image)
    moved = lift.transport(pair)

    assert len(moved.points) == 2
    assert sp.Poly(lift.form, *lift.variables).total_degree() == 4


# --------------------------------------------------------------------------
# Two more rows through the four stages
# --------------------------------------------------------------------------

FOUR_STAGES = "## Two more rows through the four stages"


def four_stage_section() -> str:
    """Return the section of milestone 0.9 that holds the five rows.

    It stands on the roadmap while 0.9 is open and moves to
    ``docs/milestones.md`` with the release, so both pages are read.
    """
    for name in ("roadmap.md", "milestones.md"):
        page = (ROOT / "docs" / name).read_text(encoding="utf-8")
        if FOUR_STAGES in page:
            section = page[page.index(FOUR_STAGES) :]
            return section[: section.index("\n## ", 1)]

    raise AssertionError(f"neither page carries {FOUR_STAGES!r}")


def four_stage_rows(section: str | None = None) -> dict[str, tuple[int, ...]]:
    """Return the table of that section, as five dimensions per map."""
    rows = {}
    text = four_stage_section() if section is None else section
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == 6 and cells[0].startswith("`"):
            rows[cells[0].strip("`")] = tuple(int(cell) for cell in cells[1:])

    return rows


def pipeline_dimensions(row: object) -> tuple[int, ...]:
    """Return the five dimensions of a row of ``scripts/measure_pipeline.py``."""
    return tuple(
        getattr(row, field)
        for field in (
            "degree_three",
            "unipotent",
            "homogeneous",
            "compressed",
            "quartic",
        )
    )


def test_the_first_three_rows_are_those_of_the_pipeline_script() -> None:
    """The rows the section takes from ``scripts/measure_pipeline.py``.

    Held against the script's table, which the references page is held
    against in turn, so that the section repeats them under a test. The rows
    the script added later, in ``ADDED``, are not in this section.
    """
    path = ROOT / "scripts" / "measure_pipeline.py"
    spec = importlib.util.spec_from_file_location("pipeline_rows", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    rows = four_stage_rows()
    taken = [row for row in module.TABLE if row.name not in module.ADDED]
    assert len(taken) == 3
    for row in taken:
        assert rows[row.name] == pipeline_dimensions(row)

    # The negative control: one cell changed to a value the table holds
    # elsewhere, which a search for the number would not see.
    changed = four_stage_section().replace(
        "| `spacerat11` | 11 | 22 | 23 | 19 | 38 |",
        "| `spacerat11` | 11 | 22 | 23 | 20 | 38 |",
    )
    first = module.TABLE[0]

    assert four_stage_rows(changed)[first.name] != pipeline_dimensions(first)


@pytest.mark.slow
@pytest.mark.parametrize("name", ["alpoege15", "bcw17"])
def test_the_two_new_rows_reach_their_lift(name: str) -> None:
    """The two rows of milestone 0.9, every step verified, against the page.

    About half a minute each, most of it in the compression, which is why the
    rows are a slow test and not lines of ``scripts/measure_pipeline.py``. The
    witness is verified as well, since the section says that it verifies.
    """
    from kellermap import LinearStep, VanishingWitness

    source = over_field(getattr(examples, name)())
    collision = getattr(examples, f"{name}_collision")()
    dimensions = [source.dimension]

    steps: list[Step] = []
    if not source.is_in_MA(1):
        normalization = LinearStep.normalize(source)
        steps.append(normalization)
        source, collision = normalization.target, normalization.transport(collision)

    for stage in (UnipotentStep, HomogenizationStep):
        step = stage.build(source)
        steps.append(step)
        source, collision = step.target, step.transport(collision)
        dimensions.append(source.dimension)

    compression = CompressionStep.build(source, collision)
    steps.append(compression)
    collision = compression.transport(collision)
    dimensions.append(compression.target.dimension)

    lift = SymmetricLiftStep.build(compression.target)
    dimensions.append(lift.target.dimension)

    assert Reduction(steps).verify() is None
    assert lift.verify() is None

    pair = Collision(collision.points[:2], collision.image)
    witness = VanishingWitness(lift, lift.transport(pair))

    assert witness.verify() is None
    assert tuple(dimensions) == four_stage_rows()[name]
    assert (
        f"a form of {len(sp.Poly(lift.form, *lift.variables).terms())} monomials"
        in " ".join(four_stage_section().split())
    )


# --------------------------------------------------------------------------
# De Bondt's twelve through the four stages
# --------------------------------------------------------------------------


def section_of_milestone_ten() -> str:
    """Return the section of milestone 0.10, from whichever page holds it."""
    title = "# Version 0.10\n"
    for name in ("roadmap.md", "milestones.md"):
        page = (ROOT / "docs" / name).read_text(encoding="utf-8")
        if title in page:
            section = page[page.index(title) :]
            end = section.find("\n# ", 1)
            return section if end < 0 else section[:end]

    raise AssertionError(f"neither page carries {title.strip()!r}")


def displacement_terms(polynomial_map: PolynomialMap) -> int:
    """Return the terms of the displacement, as ``measure_pipeline.py`` counts."""
    return sum(
        len(component.terms())
        for component in polynomial_map.displacement().to_polynomials()
    )


def test_de_bondts_twelve_reaches_the_row_the_roadmap_states() -> None:
    """The second row of the first table of milestone 0.10, recomputed.

    The map is in ``tests/data.py`` and not in ``scripts/measure_pipeline.py``,
    because that script ships in the source archive and the map does not. Every
    step is verified, and the collision arrives at the lift.
    """
    pytest.importorskip(
        "tests.data",
        reason="tests/data.py is excluded from the source archive",
    )
    from tests.data import DEBONDT_COMPONENTS, DEBONDT_POINTS, DEBONDT_VARIABLES

    source = over_field(PolynomialMap(DEBONDT_VARIABLES, DEBONDT_COMPONENTS))
    collision = Collision.at(source, DEBONDT_POINTS)

    unipotent = UnipotentStep.build(source)
    homogenized = HomogenizationStep.build(unipotent.target)
    collision = homogenized.transport(unipotent.transport(collision))
    compression = CompressionStep.build(homogenized.target, collision)
    collision = compression.transport(collision)
    lift = SymmetricLiftStep.build(compression.target)

    assert Reduction([unipotent, homogenized, compression]).verify() is None
    assert lift.verify() is None
    assert lift.transport(collision).verify(lift.target) is None

    row = (
        f"| `debondt12`, {source.dimension} | {unipotent.target.dimension} "
        f"| {homogenized.target.dimension}, "
        f"{displacement_terms(homogenized.target)} monomials "
        f"| {compression.target.dimension}, "
        f"{displacement_terms(compression.target)} "
        f"| {lift.target.dimension}, "
        f"`P` of {len(sp.Poly(lift.form, *lift.variables).terms())} |"
    )
    section = section_of_milestone_ten()

    assert row in section

    # The negative control: one cell changed to a value the table holds in
    # the row above, which a search for the number would not see.
    assert row not in section.replace("| 18, 45 |", "| 18, 60 |")
