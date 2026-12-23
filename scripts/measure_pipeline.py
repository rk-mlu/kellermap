"""The four stages of milestone 0.6, on every map this project can start from.

`docs/references.md` compares this project's figures with the published ones
under "What the pipeline reaches". This script is where those figures come
from. It runs the whole chain on four degree-three maps of
`kellermap.examples`, checks every step through the library's own verification
surface, and compares what comes out with what the page says.

It also recomputes what the Schur reduction leaves at each stage, which is
what SYM-7 rests its explanation on, and compares it with ``CARRIERS``, the
table ``docs/milestones.md`` carries under work package 1. And since milestone 0.8
it takes the Laplacian of each lift and compares it with ``LAPLACIANS``, the
first table under "A first measurement" in the 0.8 section of that page.

The three tables here and the three on the pages are held against each other by
``tests/test_documentation.py``, row by row. Until ``0.7.0rc13`` the test asked
only whether each number occurred somewhere in the section, and an audit of
``0.7.0rc12`` changed a carrier from 16 to 17 and watched it stay green,
because 17 occurs elsewhere in that table. The same held for the pipeline
table, which that test had been written for. A row is a label and its values,
so the values are checked against the label.

The row of ``securityqq10`` came with milestone 0.10. Its figures, its carriers
and its Laplacians stand in the section of that milestone and not on the pages
named above. A figure lives in the milestone that produced it, and a released
milestone is not edited. ``ADDED`` names the rows that stand there, and the
tests read that section beside the older ones.

The stages, in order:

- ``LinearStep.normalize`` where the source is not in ``MA^1``,
- ``UnipotentStep``, Section 4's second step, which doubles,
- ``HomogenizationStep``, the third step, which adds one,
- ``CompressionStep``, collision-hull compression,
- ``SymmetricLiftStep``, the gradient form, which doubles again.

What is checked here is the arithmetic. What the numbers are worth against the
published ones is on the page, and the short form is that nothing here claims
minimality and the construction composes published theorems.

Run with::

    python scripts/measure_pipeline.py

The exit status is 0 if every figure agrees with the tables here and 1
otherwise. That the tables agree with the pages is the tests' to say.
"""

from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import sympy as sp

from kellermap import (
    Collision,
    CompressionStep,
    LinearStep,
    PolynomialMap,
    SymmetricLiftStep,
    examples,
    over_field,
)
from kellermap.bcw import HomogenizationStep, UnipotentStep

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _report import describe_the_end, describe_the_run  # noqa: E402


@dataclass(frozen=True)
class Carrier:
    """What ``docs/milestones.md`` states about one stage of one chain.

    The complement is what ``determinant()`` is left with after the Schur
    reduction, and it is the quantity SYM-7 rests its explanation on. It was
    the one column of that table nothing recomputed, and an audit of
    ``0.7.0rc11`` was not needed to find it wrong: smoke-testing another
    script was enough, because the figures had stopped matching the code at
    some point nobody can name. Now it is recomputed.
    """

    stage: str
    dimension: int
    diagonal_ones: int
    carrier: int


@dataclass(frozen=True)
class Row:
    """What the page states for one starting map."""

    name: str
    degree_three: int
    unipotent: int
    homogeneous: int
    homogeneous_monomials: int
    compressed: int
    compressed_monomials: int
    quartic: int
    quartic_monomials: int


TABLE: tuple[Row, ...] = (
    Row("spacerat11", 11, 22, 23, 60, 19, 56, 38, 386),
    Row("alpoege12", 12, 24, 25, 60, 20, 55, 40, 398),
    Row("alpoege13", 13, 26, 27, 73, 22, 68, 44, 506),
    Row("securityqq10", 10, 20, 21, 67, 18, 60, 36, 408),
)

ADDED: dict[str, str] = {"securityqq10": "the section of milestone 0.10"}
"""The rows whose figures stand in the section of a later milestone."""


@dataclass(frozen=True)
class Laplacian:
    """What ``docs/milestones.md`` states about the Laplacian of one lift.

    Under "Version 0.8", in the table of the first measurement. ``Delta(P)``
    and ``Delta^2(P^2)`` are zero for every lift, which the page says in one
    sentence, so only the two counts are held per chain.
    """

    square: int
    once: int


LAPLACIANS: dict[str, Laplacian] = {
    "spacerat11": Laplacian(55021, 8999),
    "alpoege12": Laplacian(59131, 11446),
    "alpoege13": Laplacian(97276, 12709),
    "securityqq10": Laplacian(60961, 9334),
}

LIFT_COMPLEMENT_MONOMIALS = 13589
"""The monomials in the complement of the lift of ``spacerat11``.

The one carrier figure stated in prose rather than in the table, so the row
check does not reach it and it is held on its own.
"""

CARRIERS: dict[str, tuple[Carrier, ...]] = {
    "spacerat11": (
        Carrier("UnipotentStep", 22, 20, 16),
        Carrier("HomogenizationStep", 23, 21, 17),
        Carrier("CompressionStep", 19, 17, 13),
        Carrier("SymmetricLiftStep", 38, 28, 10),
    ),
    "alpoege12": (
        Carrier("UnipotentStep", 24, 24, 20),
        Carrier("HomogenizationStep", 25, 25, 21),
        Carrier("CompressionStep", 20, 20, 16),
        Carrier("SymmetricLiftStep", 40, 30, 10),
    ),
    "alpoege13": (
        Carrier("UnipotentStep", 26, 26, 20),
        Carrier("HomogenizationStep", 27, 27, 21),
        Carrier("CompressionStep", 22, 22, 16),
        Carrier("SymmetricLiftStep", 44, 38, 12),
    ),
    "securityqq10": (
        Carrier("UnipotentStep", 20, 16, 14),
        Carrier("HomogenizationStep", 21, 17, 15),
        Carrier("CompressionStep", 18, 14, 12),
        Carrier("SymmetricLiftStep", 36, 25, 9),
    ),
}


def monomials(polynomial_map: PolynomialMap) -> int:
    """Return the number of terms in the displacement."""
    return sum(
        len(component.terms())
        for component in polynomial_map.displacement().to_polynomials()
    )


def where(name: str, page: str) -> str:
    """Return the place that states the figures of one row."""
    return ADDED.get(name, page)


def check(
    label: str, measured: object, claimed: object, page: str = "docs/references.md"
) -> None:
    """Compare one recomputed figure with the value the page states."""
    mark = "ok " if measured == claimed else "BAD"
    print(f"  [{mark}] {label}: {measured} (page says {claimed})")
    if measured != claimed:
        raise SystemExit(f"{label}: measured {measured}, and {page} says {claimed}.")


def laplacian(polynomial: Any) -> Any:
    """Return the Laplacian of a ``PolyElement`` in one pass over its terms.

    The same method as ``kellermap.vanishing.laplacian``, written here before
    that function existed. It runs on the three chains of this script and on no
    other form. On the lift of ``spacerat11`` the slow test of the witness holds
    the library's function to the same 8,999. ``reconstruct_prellberg40.py``
    takes derivatives on Thompson's form, which this script does not build, so
    it is not compared with this copy.
    """
    ring = polynomial.ring
    out: dict[tuple[int, ...], Any] = {}
    for monomial, coefficient in polynomial.items():
        for j, exponent in enumerate(monomial):
            if exponent < 2:
                continue
            lowered = monomial[:j] + (exponent - 2,) + monomial[j + 1 :]
            out[lowered] = out.get(lowered, ring.domain.zero) + coefficient * (
                exponent * (exponent - 1)
            )

    return ring.from_dict({m: c for m, c in out.items() if c})


def check_laplacian(name: str, symmetric: SymmetricLiftStep) -> None:
    """Check the Laplacian figures of one lift against ``docs/milestones.md``."""
    page = where(name, "docs/milestones.md")
    stated = LAPLACIANS[name]
    form = symmetric._form()  # noqa: SLF001
    square = form**2
    once = laplacian(square)

    check("Delta(P) = 0", laplacian(form) == 0, True, page)
    check("monomials in P^2", len(square), stated.square, page)
    check("monomials in Delta(P^2)", len(once), stated.once, page)
    check("Delta^2(P^2) = 0", laplacian(once) == 0, True, page)


def check_carrier(name: str, stage: str, target: PolynomialMap) -> None:
    """Check the carrier of one stage against ``docs/milestones.md``."""
    page = where(name, "docs/milestones.md")
    stated = next(row for row in CARRIERS[name] if row.stage == stage)
    rows = target._jacobian_polynomials  # noqa: SLF001
    ones = sum(
        1 for index in range(target.dimension) if rows[index][index] == target.ring.one
    )
    carried = len(target.carrier_indices)

    check(f"{stage}: dimension", target.dimension, stated.dimension, page)
    check(f"{stage}: diagonal ones", ones, stated.diagonal_ones, page)
    check(f"{stage}: carried", carried, stated.carrier, page)
    check(
        f"{stage}: complement",
        target.dimension - carried,
        stated.dimension - stated.carrier,
        page,
    )


def run(row: Row) -> None:
    """Run the pipeline on one map and check every figure of its row."""
    print(f"\n{row.name}")
    page = where(row.name, "docs/references.md")
    started = time.perf_counter()

    source = over_field(getattr(examples, row.name)())
    collision = getattr(examples, f"{row.name}_collision")()
    check("degree three", source.dimension, row.degree_three, page)

    # Section 4 starts from MA^1. alpoege12 is there already; the others
    # are not, and the normalization moves neither the dimension nor the
    # points.
    if not source.is_in_MA(1):
        normalization = LinearStep.normalize(source)
        normalization.verify()
        source = normalization.target
        collision = normalization.transport(collision)

    unipotent = UnipotentStep.build(source)
    unipotent.verify()
    collision = unipotent.transport(collision)
    check(
        "after the unipotent reduction", unipotent.target.dimension, row.unipotent, page
    )
    check_carrier(row.name, "UnipotentStep", unipotent.target)

    homogenized = HomogenizationStep.build(unipotent.target)
    homogenized.verify()
    collision = homogenized.transport(collision)
    check("cubic homogeneous", homogenized.target.dimension, row.homogeneous, page)
    check(
        "monomials there",
        monomials(homogenized.target),
        row.homogeneous_monomials,
        page,
    )
    check_carrier(row.name, "HomogenizationStep", homogenized.target)

    compression = CompressionStep.build(homogenized.target, collision)
    compression.verify()
    collision = compression.transport(collision)
    check("after compression", compression.target.dimension, row.compressed, page)
    check(
        "monomials there",
        monomials(compression.target),
        row.compressed_monomials,
        page,
    )
    check_carrier(row.name, "CompressionStep", compression.target)

    # The lift carries a pair. Three of the collisions here have three
    # points, so the caller chooses which two: the first two, in the order the
    # chain produced them. The collision of securityqq10 has two.
    pair = Collision(collision.points[:2], collision.image)
    symmetric = SymmetricLiftStep.build(compression.target)
    symmetric.verify()
    moved = symmetric.transport(pair)
    form = sp.Poly(symmetric.form, *symmetric.variables)

    check("the gradient form", symmetric.target.dimension, row.quartic, page)
    check("monomials in P", len(form.terms()), row.quartic_monomials, page)
    check("the degree of P", form.total_degree(), 4, page)
    check("points in the lifted collision", len(moved.points), 2, page)
    check_carrier(row.name, "SymmetricLiftStep", symmetric.target)
    check_laplacian(row.name, symmetric)

    if row.name == "spacerat11":
        complement = symmetric.target._schur_complement(  # noqa: SLF001
            symmetric.target.carrier_indices
        )
        assert complement is not None
        check(
            "monomials in the complement of the lift",
            sum(len(entry.to_dict()) for line in complement for entry in line),
            LIFT_COMPLEMENT_MONOMIALS,
            "docs/milestones.md",
        )

    print(f"  {time.perf_counter() - started:.1f} s")


def main() -> int:
    describe_the_run()
    print(
        "The pipeline of milestone 0.6, against docs/references.md, and what "
        "the\nSchur reduction leaves at each stage, against docs/milestones.md."
    )
    for row in TABLE:
        run(row)

    print(
        "\nEvery figure agrees with the tables in this script. The tests hold "
        "those\nagainst docs/references.md, docs/milestones.md and the section "
        "of\nmilestone 0.10 row by row."
    )
    describe_the_end()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
