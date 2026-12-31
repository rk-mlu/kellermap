"""The two exceptions of ``kellermap.errors`` and what each carries.

Work package 2.2 of milestone 0.9 gave every constructor invariant of a step,
a collision, a reduction and a witness the identifier of the obligation it
enforces. Before it, the refusals were plain ``ValueError`` and only their
messages said what was wrong. A certificate read from a file has to cite an
obligation for every refusal, FMT-10 in ``docs/contracts.md``, and it can do
that only if the constructor says which.

The table below is the control. Each row builds one set of arguments that
breaks one invariant and names the identifier the refusal has to carry. A row
that raised the wrong identifier, or a plain ``ValueError``, fails here. The
rows follow the order in which each constructor checks, so that every row
breaks only the invariant it names.
"""

from __future__ import annotations

import ast
import re
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
import sympy as sp

from kellermap import (
    Certificate,
    Collision,
    CompressionStep,
    DescentStep,
    InvariantError,
    LinearAutomorphism,
    LinearStep,
    PolynomialMap,
    Reduction,
    SymmetricLiftStep,
    TranslationStep,
    Transvection,
    VanishingWitness,
    VerificationError,
)
from kellermap.bcw import BCWStep, HomogenizationStep, UnipotentStep
from kellermap.bcw.step import Carried, Fresh
from kellermap.errors import NOT_WRITTEN, TOO_LONG, shown

x, y, u, v, a, b, c, d = sp.symbols("x y u v a b c d")

SHEAR = PolynomialMap((x, y), (x + y**2, y))
"""A map over ``ZZ`` in two variables, for every constructor that takes one."""

RATIONAL = PolynomialMap((x, y), (x + sp.Rational(1, 2) * y**2, y))
"""The same shape over ``QQ``, for the compression, which needs a field."""

LINE = PolynomialMap((x,), (x,))
"""A map in one variable, which a descent cannot reduce."""

LIFTED = PolynomialMap((a, b, c, d), (a, b, c, d))
"""A target with four generators, twice the dimension of ``SHEAR``."""

STEPS = (
    BCWStep(
        SHEAR,
        PolynomialMap((x, y, u), (x + y**2, y, u)),
        0,
        Fresh(y, u),
        Carried(1),
    ),
)
"""One step that constructs, so that the reduction below has something."""


def _lift() -> SymmetricLiftStep:
    return SymmetricLiftStep(SHEAR, LIFTED, (a, b, c, d))


def _collision() -> Collision:
    return Collision(((1, 0, 0, 0), (0, 1, 0, 0)), (0, 0, 0, 0))


CASES: list[tuple[str, str, Callable[[], object]]] = [
    # BCWStep, in the order of its constructor.
    ("index", "BCW-4", lambda: BCWStep(SHEAR, SHEAR, 2, Carried(1), Carried(1))),
    (
        "level",
        "BCW-6",
        lambda: BCWStep(SHEAR, SHEAR, 0, Carried(1), Carried(1), filtration_level=2),
    ),
    (
        "carried range",
        "BCW-10",
        lambda: BCWStep(SHEAR, SHEAR, 0, Carried(2), Carried(1)),
    ),
    (
        "carried target",
        "BCW-10",
        lambda: BCWStep(SHEAR, SHEAR, 0, Carried(0), Carried(1)),
    ),
    ("carried negative", "BCW-10", lambda: Carried(-1)),
    (
        "coefficient zero",
        "BCW-11",
        lambda: BCWStep(SHEAR, SHEAR, 0, Carried(1), Carried(1), coefficient=0),
    ),
    (
        "coefficient outside",
        "BCW-11",
        lambda: BCWStep(SHEAR, SHEAR, 0, Carried(1), Carried(1), coefficient=x),
    ),
    (
        "fresh reserved",
        "BCW-2",
        lambda: BCWStep(SHEAR, SHEAR, 0, Fresh(y, x), Carried(1)),
    ),
    (
        "factor not polynomial",
        "BCW-3",
        lambda: BCWStep(SHEAR, SHEAR, 0, Fresh(1 / y, u), Carried(1)),
    ),
    (
        "one variable, two values",
        "BCW-12",
        lambda: BCWStep(SHEAR, SHEAR, 0, Fresh(y, u), Fresh(y**2, u)),
    ),
    # Collision.
    ("one point", "COL-4", lambda: Collision(((0, 0),), (0, 0))),
    ("lengths", "COL-1", lambda: Collision(((0, 0), (1,)), (0, 0))),
    ("no coordinate", "COL-1", lambda: Collision(((), ()), ())),
    ("equal points", "COL-4", lambda: Collision(((1, 0), (1, 0)), (0, 0))),
    ("a float", "COL-8", lambda: Collision(((sp.Float(1), 0), (1, 0)), (0, 0))),
    ("an infinity", "COL-8", lambda: Collision(((sp.oo, 0), (1, 0)), (0, 0))),
    # LinearStep and TranslationStep.
    (
        "linear dimension",
        "LIN-1",
        lambda: LinearStep(SHEAR, LINE, LinearAutomorphism()),
    ),
    ("translation dimension", "TRA-1", lambda: TranslationStep(SHEAR, LINE, (0, 0))),
    ("shift length", "TRA-1", lambda: TranslationStep(SHEAR, SHEAR, (0,))),
    ("shift outside", "TRA-2", lambda: TranslationStep(SHEAR, SHEAR, (x, 0))),
    # Reduction.
    ("no step", "RED-1", lambda: Reduction(())),
    # UnipotentStep and HomogenizationStep.
    ("unipotent count", "UNI-5", lambda: UnipotentStep(SHEAR, SHEAR, (u,))),
    ("unipotent repeated", "UNI-5", lambda: UnipotentStep(SHEAR, SHEAR, (u, u))),
    ("unipotent reserved", "UNI-5", lambda: UnipotentStep(SHEAR, SHEAR, (x, u))),
    ("homogenization reserved", "HOM-4", lambda: HomogenizationStep(SHEAR, SHEAR, x)),
    # CompressionStep, in the order of its constructor.
    (
        "basis against names",
        "CHC-5",
        lambda: CompressionStep(RATIONAL, RATIONAL, ((1, 0),), (u, v)),
    ),
    ("empty basis", "CHC-2", lambda: CompressionStep(RATIONAL, RATIONAL, (), ())),
    ("row length", "CHC-2", lambda: CompressionStep(RATIONAL, RATIONAL, ((1,),), (u,))),
    (
        "too many rows",
        "CHC-5",
        lambda: CompressionStep(
            RATIONAL, RATIONAL, ((1, 0), (0, 1), (1, 1)), (u, v, a)
        ),
    ),
    ("not a field", "CHC-2", lambda: CompressionStep(SHEAR, SHEAR, ((1, 0),), (u,))),
    (
        "entry outside",
        "CHC-2",
        lambda: CompressionStep(RATIONAL, RATIONAL, ((x, 0),), (u,)),
    ),
    (
        "dependent",
        "CHC-2",
        lambda: CompressionStep(RATIONAL, RATIONAL, ((1, 0), (2, 0)), (u, v)),
    ),
    (
        "compression reserved",
        "CHC-5",
        lambda: CompressionStep(RATIONAL, RATIONAL, ((1, 0),), (x,)),
    ),
    (
        "compression repeated",
        "CHC-5",
        lambda: CompressionStep(RATIONAL, RATIONAL, ((1, 0), (0, 1)), (u, u)),
    ),
    # SymmetricLiftStep.
    ("lift count", "SYM-5", lambda: SymmetricLiftStep(SHEAR, LIFTED, (a, b))),
    ("lift repeated", "SYM-5", lambda: SymmetricLiftStep(SHEAR, LIFTED, (a, a, c, d))),
    ("lift reserved", "SYM-5", lambda: SymmetricLiftStep(SHEAR, LIFTED, (x, b, c, d))),
    # DescentStep.
    ("descent index", "DSC-1", lambda: DescentStep(SHEAR, 2)),
    ("descent from one variable", "DSC-2", lambda: DescentStep(LINE, 0)),
    # VanishingWitness.
    ("depth", "VAN-3", lambda: VanishingWitness(_lift(), _collision(), depth=0)),
]


@pytest.mark.parametrize(
    ("obligation", "build"),
    [(obligation, build) for _, obligation, build in CASES],
    ids=[name for name, _, _ in CASES],
)
def test_a_refused_construction_names_its_obligation(
    obligation: str, build: Callable[[], object]
) -> None:
    """The refusal is an ``InvariantError`` with the identifier of the row."""
    with pytest.raises(InvariantError) as refusal:
        build()

    assert refusal.value.obligation == obligation
    assert f"[{obligation}]" in str(refusal.value)


def test_the_arguments_of_the_table_construct_when_nothing_is_broken() -> None:
    """The fixtures of the table are valid by themselves.

    Without this, a row could pass because a fixture broke an invariant that
    happens to carry the same identifier, and not because of the change the
    row makes.
    """
    assert Reduction(STEPS).source == SHEAR
    assert VanishingWitness(_lift(), _collision()).depth == 2
    assert CompressionStep(RATIONAL, RATIONAL, ((1, 0),), (u,)).variables == (u,)


def test_an_invariant_error_is_a_value_error() -> None:
    """Code that caught a ``ValueError`` from a constructor still catches it."""
    with pytest.raises(ValueError, match=r"\[COL-4\] Points 0 and 1 are equal"):
        Collision(((1, 0), (1, 0)), (0, 0))


def test_an_invariant_error_carries_its_parts() -> None:
    refusal = InvariantError("BCW-10", "a slot names the target component")

    assert refusal.obligation == "BCW-10"
    assert refusal.message == "a slot names the target component"
    assert str(refusal) == "[BCW-10] a slot names the target component"


# --------------------------------------------------------------------------
# The location of a VerificationError
# --------------------------------------------------------------------------


def test_a_failure_without_a_place_has_no_location() -> None:
    failure = VerificationError("COL-3", "something failed")

    assert failure.location is None
    assert str(failure) == "[COL-3] something failed"


def test_a_step_gives_its_location() -> None:
    failure = VerificationError("BCW-1", "something failed", step=4)

    assert failure.location == "step 4"
    assert str(failure) == "[BCW-1] in step 4 something failed"


def test_a_location_can_name_a_place_that_is_not_a_step() -> None:
    """The places a file has and a reduction does not."""
    failure = VerificationError("FMT-6", "a float was read", location="map 0")

    assert failure.step is None
    assert failure.location == "map 0"
    assert "in map 0" in str(failure)


def test_located_at_sets_both_the_step_and_the_location() -> None:
    located = VerificationError("COL-3", "something failed").located_at(2)

    assert (located.step, located.location) == (2, "step 2")


# --------------------------------------------------------------------------
# STEP-1: a value too long to write, since work package 7.2 of milestone 0.10
# --------------------------------------------------------------------------


SAFE = frozenset(
    {
        "2 * source.dimension",
        "F.dimension",
        "FILTRATION_DEGREE",
        "FILTRATION_LEVEL",
        "automorphism.ring.symbols",
        "description",
        "deviating",
        "error",
        "failure",
        "failure.message",
        "failure.obligation",
        "first",
        "index",
        "len(collected)",
        "len(collision.points)",
        "len(entries)",
        "len(fresh)",
        "len(names)",
        "len(row)",
        "len(rows)",
        "len(self._basis)",
        "len(self.maps)",
        "len(value)",
        "m",
        "name",
        "named",
        "number",
        "over",
        "position",
        "ring.gens[slot.index]",
        "second",
        "self._index",
        "self._source.dimension",
        "self._source.ring.symbols",
        "self._target.dimension",
        "self._variable",
        "self.depth",
        "self.dimension",
        "self.m",
        "side",
        "slot.index",
        "sorted(clashes)",
        "sorted(dimensions)",
        "sorted(names)",
        "sorted(taken)",
        "source.dimension",
        "target.dimension",
        "tuple((str(v) for v in source.variables))",
        "variable",
        "variable.name",
        "variables",
        "widening_advice(domain)",
    }
)
"""What a message may write without ``shown``.

Names, positions and sizes, the identifier of an obligation, and the message of
a failure, which is a text already. None of them is a value a polynomial
computes. Everything else goes through ``shown``. A domain was in this list
until work package 15.2 of milestone 0.10. The text of a domain holds the prime
of a finite field and the generator of an algebraic one, and both can be too
long to write.
"""

PACKAGE = Path(__file__).resolve().parent.parent / "src" / "kellermap"


def unshown(source: str) -> list[str]:
    """Return what a message of ``source`` writes without ``shown``.

    A message is a formatted string in a call of ``VerificationError`` or
    ``InvariantError``. The refusals of ``loads`` are not among them: they
    write values of the file, which FMT-6 limits.
    """
    found = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        if getattr(node.func, "id", None) not in (
            "VerificationError",
            "InvariantError",
        ):
            continue
        for part in ast.walk(node):
            if not isinstance(part, ast.FormattedValue):
                continue
            value = part.value
            if (
                isinstance(value, ast.Call)
                and getattr(value.func, "id", None) == "shown"
            ):
                continue
            if ast.unparse(value) not in SAFE:
                found.append(ast.unparse(value))

    return found


@pytest.mark.parametrize(
    "path",
    sorted(PACKAGE.rglob("*.py")),
    ids=lambda path: str(path.relative_to(PACKAGE)),
)
def test_every_computed_value_in_a_message_is_shown(path: Path) -> None:
    """STEP-1. An audit of ``0.10.0rc2`` found one such message at COL-3."""
    assert unshown(path.read_text(encoding="utf-8")) == []


def unshown_domains(source: str) -> list[str]:
    """Return where any formatted text of ``source`` writes a domain directly.

    Every message counts here, also of a ``ValueError`` and of a refusal of
    ``dumps``, and a value passed to ``format`` as ``domain``.
    """
    written = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FormattedValue):
            written.append(node.value)
        elif isinstance(node, ast.keyword) and node.arg == "domain":
            written.append(node.value)

    return [
        text
        for text in map(ast.unparse, written)
        if re.search(r"(^|\.)domain$|characteristic|widened", text)
        and not text.startswith("shown(")
    ]


@pytest.mark.parametrize(
    "path",
    sorted(PACKAGE.rglob("*.py")),
    ids=lambda path: str(path.relative_to(PACKAGE)),
)
def test_every_domain_in_a_text_is_shown(path: Path) -> None:
    """STEP-1. An audit of ``0.10.0rc10`` found it at COL-7 and COL-8."""
    assert unshown_domains(path.read_text(encoding="utf-8")) == []


def test_a_text_that_writes_a_domain_is_found() -> None:
    """The control of the test above."""
    source = 'f"over {ring.domain}, {domain.characteristic()}"; m.format(domain=domain)'

    assert sorted(unshown_domains(source)) == [
        "domain",
        "domain.characteristic()",
        "ring.domain",
    ]
    assert unshown_domains('f"{shown(ring.domain)}"') == []


def too_long_a_field() -> object:
    """An algebraic field whose generator has more digits than Python writes."""
    if not getattr(sys, "get_int_max_str_digits", lambda: 0)():
        pytest.skip("this process sets no limit on the conversion of integers")

    field = sp.QQ.algebraic_field(sp.sqrt(2) + 10 ** sys.get_int_max_str_digits())
    with pytest.raises(ValueError, match="Exceeds the limit"):
        str(field)

    return field


def test_a_refusal_over_a_field_too_long_to_write_names_its_obligation() -> None:
    """STEP-1. Before work package 15.2 each of them raised the error of
    Python on the length of an integer, which names no obligation."""
    field = too_long_a_field()
    t, u, v = sp.symbols("t u v")
    ring, first, second = sp.ring((x, y), field)
    F = PolynomialMap.from_ring(ring, (first + second**3, second))
    over, third, fourth = sp.ring((x, y), field[t])
    G = PolynomialMap.from_ring(over, (third, fourth))

    def cited(obligation: str, call: Callable[[], object]) -> None:
        with pytest.raises((InvariantError, VerificationError)) as held:
            call()
        assert held.value.obligation == obligation
        assert TOO_LONG in str(held.value)

    cited("FMT-5", lambda: Certificate(F, ()).dumps())
    cited("FMT-5", lambda: Certificate(G, ()).dumps())
    cited("TRA-2", lambda: TranslationStep.build(F, (x, 0)))
    cited("BCW-3", lambda: BCWStep.build(F, 0, Fresh(1 / y, u), Fresh(y, v)))
    cited("SYM-4", lambda: SymmetricLiftStep.build(G))
    with pytest.raises(ValueError, match="does not lie in the coefficient domain") as h:
        Transvection(ring, 0, 1, sp.sqrt(3))
    assert TOO_LONG in str(h.value)


def test_COL7_is_named_over_a_prime_field_too_large_to_write() -> None:  # noqa: N802
    if not hasattr(sys, "set_int_max_str_digits"):
        pytest.skip("this version of Python sets no limit")
    ring, first = sp.ring((x,), sp.GF(2**2281 - 1))
    F = PolynomialMap.from_ring(ring, (first,))
    before = sys.get_int_max_str_digits()

    sys.set_int_max_str_digits(640)
    try:
        with pytest.raises(VerificationError) as held:
            Collision(((0,), (1,)), (0,)).verify(F)
    finally:
        sys.set_int_max_str_digits(before)

    assert held.value.obligation == "COL-7"
    assert str(held.value).count(TOO_LONG) == 2


@pytest.mark.parametrize("constant", [sp.pi, sp.sin(sp.Symbol("t")), sp.sqrt(2)])
def test_dumps_refuses_a_map_no_file_can_hold_under_FMT5(constant: sp.Expr) -> None:  # noqa: N802
    """It raised an ``AttributeError`` for ``pi`` until ``0.10.0rc10``."""
    F = PolynomialMap((x,), (x**2 + constant,))

    with pytest.raises(VerificationError, match=r"\[FMT-5\] in map 0 .* EX "):
        Certificate(F, ()).dumps()


def test_a_message_that_writes_a_determinant_is_found() -> None:
    """The control of the test above."""
    source = (
        'raise VerificationError("LIN-3", f"{shown(expected)} is not {determinant}")'
    )

    assert unshown(source) == ["determinant"]


def test_shown_writes_what_python_can_write() -> None:
    assert shown(sp.Integer(10) ** 4) == "10000"
    assert shown("x", repr) == "'x'"


def test_shown_writes_a_note_for_a_value_sympy_cannot_write() -> None:
    """SymPy computes the terms of a sum to write them in order."""
    one = sp.sin(1) ** 2 + sp.cos(1) ** 2
    value = sp.log(1 / sp.log(one)) + sp.Symbol("t")

    with pytest.raises(ZeroDivisionError):
        str(value)
    assert shown(value) == NOT_WRITTEN


def test_shown_writes_a_note_for_a_value_python_cannot_write() -> None:
    """At the default limit of the process."""
    if not getattr(sys, "get_int_max_str_digits", lambda: 0)():
        pytest.skip("this process sets no limit on the conversion of integers")
    too_long = 10 ** sys.get_int_max_str_digits()

    assert shown(too_long) == TOO_LONG
    assert shown(sp.Integer(too_long)) == TOO_LONG
