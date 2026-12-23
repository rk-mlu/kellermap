"""The rank of the cubic part, and the map of ``n + r + 1`` variables it gives.

Work package 5 of milestone 0.10. Let ``F = X + F_(2) + F_(3)`` be a Keller
map of degree three in ``MA^1``. ``r`` is the rank of the matrix of the
coefficients of ``F_(3)``, one row per component and one column per cubic
monomial. The section of milestone 0.10 states the argument that a cubic
homogeneous map of the form ``X + H`` in ``n + r + 1`` variables exists, with
the collision carried along. The argument needs the Keller hypothesis: for
``x - x^3``, which is in ``MA^1`` and not Keller, the map built has a
determinant that is not constant. This script computes ``r`` and builds that
map, on every map of degree three that a chain of this project starts from:

- normalize with ``LinearStep.normalize`` where the map is not in ``MA^1``;
- conjugate with a matrix ``P`` that leaves cubic terms in ``r`` components;
- apply the construction of Theorem 2.2 of arXiv:2610.24889v1 at ``d = 3``.

Together the last two steps are what van Rijn calls rank-compressed
homogenization and applies to his twelve-variable map. ``docs/references.md``
says where it was published.

For each map it first checks that the source has a collision: at least two
distinct points with one image. Without one it checks nothing else. Then it
checks that the result has ``n + r + 1`` variables, that its displacement is
homogeneous of degree three, that its Jacobian determinant is one, that the
points stay distinct, and that each lifted point has the image
``(F'(p), 0, ..., 0, 1)``, where ``F'`` and ``p`` are the map and the point
after the conjugation. The determinant is the library's and is exact.

Work package 6.1.1 added the collision hull, after the audit of
``0.10.0rc1`` proved that the two compressions of the section give linearly
conjugate maps. The script checks the identity ``L(J(v)) = J(G(v))`` that the
proof rests on, where ``L`` is the map after ``UnipotentStep`` and
``HomogenizationStep``, and that ``J`` sends the lifted points to the points
those steps transport. With ``--hull`` it computes the dimensions of the
steps of the hull of ``G`` and of ``L`` with ``collision_hull``, and both have
to be the stated sequence.

Run with::

    python scripts/measure_rank.py               # the maps of kellermap.examples
    python scripts/measure_rank.py --data        # and the three in tests/data.py
    python scripts/measure_rank.py --hull        # and the hulls of both routes
    python scripts/measure_rank.py --compress    # and compress each result

``make measure`` runs the first. ``--data`` needs ``tests/data.py`` and reports
"not checked" without it. ``--hull`` and ``--compress`` take minutes, so
neither is a gate. ``--compress`` runs ``CompressionStep`` on each map built.

The exit status is 0 if every figure agrees with the tables here and every
check holds, and 1 otherwise. That the tables agree with the section of the
milestone is the tests' to say.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import sympy as sp

from kellermap import (
    Collision,
    CompressionStep,
    LinearStep,
    PolynomialMap,
    collision_hull,
    examples,
    over_field,
)
from kellermap.bcw import HomogenizationStep, UnipotentStep

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _report import describe_the_end, describe_the_run, require_data  # noqa: E402


@dataclass(frozen=True)
class Rank:
    """What the section of milestone 0.10 states for one map."""

    name: str
    n: int
    r: int
    hull: tuple[int, ...]
    """The dimensions ``collision_hull`` passes, on either route."""

    @property
    def compressed(self) -> int:
        """The dimension after ``CompressionStep``, the last of the hull."""
        return self.hull[-1]


EXAMPLES: tuple[Rank, ...] = (
    Rank("securityqq10", 10, 7, (2, 4, 11, 18, 18)),
    Rank("spacerat11", 11, 7, (3, 10, 19, 19)),
    Rank("alpoege12", 12, 7, (3, 9, 19, 20, 20)),
    Rank("alpoege13", 13, 8, (3, 9, 20, 22, 22)),
    Rank("alpoege15", 15, 8, (3, 9, 19, 22, 23, 23)),
    Rank("bcw17", 17, 8, (3, 9, 19, 22, 23, 23)),
)
"""The maps of ``kellermap.examples`` that a chain of this project starts from."""

DATA: tuple[Rank, ...] = (
    Rank("debondt12", 12, 5, (2, 5, 16, 18, 18)),
    Rank("macfarlane13", 13, 6, (2, 4, 11, 20, 20)),
    Rank("alpoege19", 19, 7, (3, 10, 22, 27, 27)),
)
"""The maps in ``tests/data.py``, which the source archive lacks."""


def cubic_matrix(polynomial_map: PolynomialMap) -> sp.Matrix:
    """Return the coefficients of the cubic part, one row per component."""
    variables = polynomial_map.variables
    polynomials = [sp.Poly(c, *variables) for c in polynomial_map.components]
    monomials = sorted({m for p in polynomials for m in p.monoms() if sum(m) == 3})

    return sp.Matrix([[p.coeff_monomial(m) for m in monomials] for p in polynomials])


def carrying(polynomial_map: PolynomialMap) -> int:
    """Return the number of components that carry a cubic term."""
    matrix = cubic_matrix(polynomial_map)

    return sum(1 for i in range(matrix.rows) if any(matrix.row(i)))


def cubic_terms(component: sp.Expr, variables: tuple[sp.Symbol, ...]) -> sp.Expr:
    """Return the homogeneous part of degree three of one component."""
    poly = sp.Poly(component, *variables)

    return sp.Add(
        *(
            coefficient * sp.Mul(*(v**e for v, e in zip(variables, m, strict=True)))
            for m, coefficient in poly.terms()
            if sum(m) == 3
        )
    )


def transform(source: PolynomialMap) -> sp.Matrix:
    """Return ``P``, which brings ``C`` to its reduced row echelon form."""
    matrix = cubic_matrix(source)
    reduced = sp.Matrix.hstack(matrix, sp.eye(source.dimension)).rref()[0]

    return reduced[:, matrix.cols :]


def conjugate(
    source: PolynomialMap, points: tuple[tuple[Any, ...], ...]
) -> tuple[PolynomialMap, tuple[tuple[Any, ...], ...]]:
    """Return ``P F(P^-1 X)`` with cubic terms in ``r`` components, and ``P p``.

    ``P`` is the invertible matrix that brings the coefficient matrix ``C`` of
    the cubic part to its reduced row echelon form. The last ``n - r`` rows of
    ``P C`` are then zero.
    """
    p = transform(source)
    variables = source.variables
    inverse = dict(zip(variables, list(p.inv() * sp.Matrix(variables)), strict=True))
    components = p * sp.Matrix([c.xreplace(inverse) for c in source.components])
    target = PolynomialMap(variables, tuple(sp.expand(c) for c in components))
    moved = tuple(tuple(p * sp.Matrix(point)) for point in points)

    return target, moved


def construct(
    source: PolynomialMap, points: tuple[tuple[Any, ...], ...]
) -> tuple[PolynomialMap, tuple[tuple[Any, ...], ...]]:
    """Return the map of Theorem 2.2 at ``d = 3`` and the points it carries.

    Each component ``x_i + Q_i + K_i`` with a cubic part ``K_i`` gets a new
    variable ``y``. It becomes ``x_i + s Q_i - s^2 y``, and ``y + K_i`` is
    appended. A component without a cubic part becomes ``x_i + s Q_i``. The
    last component is ``s``. A point ``p`` goes to ``(p, -K(p), 1)``, and its
    image is ``(F(p), 0, 1)``.
    """
    variables = source.variables
    cubic = [cubic_terms(c, variables) for c in source.components]
    rows = [i for i, k in enumerate(cubic) if k != 0]
    fresh = sp.symbols(f"y1:{len(rows) + 1}")
    s = sp.Symbol("s")

    components: list[sp.Expr] = []
    for i, component in enumerate(source.components):
        quadratic = sp.expand(component - variables[i] - cubic[i])
        built = variables[i] + s * quadratic
        if i in rows:
            built -= fresh[rows.index(i)] * s**2
        components.append(sp.expand(built))
    components.extend(sp.expand(fresh[k] + cubic[i]) for k, i in enumerate(rows))
    components.append(s)

    target = PolynomialMap((*variables, *fresh, s), tuple(components))
    lifted = tuple(
        (
            *point,
            *(
                -cubic[i].xreplace(dict(zip(variables, point, strict=True)))
                for i in rows
            ),
            sp.Integer(1),
        )
        for point in points
    )

    return target, lifted


def embedding(source: PolynomialMap) -> sp.Matrix:
    """Return ``J(z, y, s) = (P^-1 z, -P^-1 E y, s)`` as a matrix.

    ``E`` places ``y_k`` in the row of the ``k``-th component of ``F'`` with a
    cubic part. ``source`` is the map before the conjugation.
    """
    p = transform(source)
    conjugated, _ = conjugate(source, ())
    rows = [
        i
        for i, c in enumerate(conjugated.components)
        if cubic_terms(c, conjugated.variables) != 0
    ]
    e = sp.eye(source.dimension)[:, rows]

    return sp.Matrix(sp.diag(p.inv(), -p.inv() * e, sp.eye(1)))


def intertwines(bcw: PolynomialMap, built: PolynomialMap, j: sp.Matrix) -> bool:
    """Return whether ``L(J(v)) = J(G(v))`` holds as an identity."""
    image = dict(zip(bcw.variables, j * sp.Matrix(built.variables), strict=True))
    difference = sp.Matrix(bcw.components).xreplace(image) - j * sp.Matrix(
        built.components
    )

    return all(sp.expand(entry) == 0 for entry in difference)


def evaluate(polynomial_map: PolynomialMap, point: tuple[Any, ...]) -> tuple[Any, ...]:
    """Return the image of one point, exactly."""
    values = dict(zip(polynomial_map.variables, point, strict=True))

    return tuple(sp.expand(c.xreplace(values)) for c in polynomial_map.components)


def check(label: str, measured: object, claimed: object) -> bool:
    """Print one comparison and return whether it holds."""
    held = measured == claimed
    print(f"  [{'ok ' if held else 'BAD'}] {label}: {measured} (stated {claimed})")

    return held


def _load_data() -> Any:
    """Load ``tests/data.py`` by path, as ``scripts/untargeted_space.py`` does."""
    path = ROOT / "tests" / "data.py"
    spec = importlib.util.spec_from_file_location("rank_data", path)
    if spec is None or spec.loader is None:  # pragma: no cover - the path exists
        raise SystemExit(f"{path} cannot be loaded.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    return module


def source_of(name: str) -> tuple[PolynomialMap, tuple[tuple[Any, ...], ...]]:
    """Return one starting map and the points of its collision."""
    if name in {row.name for row in EXAMPLES}:
        collision = getattr(examples, f"{name}_collision")()
        return getattr(examples, name)(), tuple(collision.points)

    data = _load_data()
    if name == "debondt12":
        return (
            PolynomialMap(data.DEBONDT_VARIABLES, data.DEBONDT_COMPONENTS),
            tuple(data.DEBONDT_POINTS),
        )
    if name == "macfarlane13":
        return (
            PolynomialMap(data.MACFARLANE_VARIABLES, data.MACFARLANE_COMPONENTS),
            tuple(data.MACFARLANE_POINTS),
        )
    return PolynomialMap(data.VARIABLES, data.COMPONENTS), tuple(data.PUBLISHED_POINTS)


def run(row: Rank, compress: bool, hull: bool = False) -> bool:
    """Compute one row and check every figure and every property."""
    print(f"\n{row.name}")
    source, points = source_of(row.name)
    source = over_field(source)

    passed = [check("n", source.dimension, row.n)]
    passed.append(check("at least two points", len(points) >= 2, True))
    passed.append(check("distinct points", len(set(points)), len(points)))
    passed.append(
        check("images of the source", len({evaluate(source, p) for p in points}), 1)
    )
    if not all(passed):
        print("  The source has no collision, so nothing else is checked.")
        return False
    rank = cubic_matrix(source).rank()
    passed.append(check("r", rank, row.r))

    if not source.is_in_MA(1):
        normalization = LinearStep.normalize(source)
        points = tuple(normalization.transport(Collision.at(source, points)).points)
        source = normalization.target
        passed.append(
            check("r after the normalization", cubic_matrix(source).rank(), row.r)
        )
    normalized, published = source, points

    conjugated, points = conjugate(source, points)
    passed.append(
        check("components with a cubic term after P", carrying(conjugated), row.r)
    )
    passed.append(check("in MA^1 after P", conjugated.is_in_MA(1), True))

    built, lifted = construct(conjugated, points)
    passed.append(check("n + r + 1", built.dimension, row.n + row.r + 1))
    displacement = [
        sp.Poly(sp.expand(c - x), *built.variables)
        for c, x in zip(built.components, built.variables, strict=True)
    ]
    passed.append(
        check(
            "displacement homogeneous of degree three",
            all(
                d.is_zero or (d.is_homogeneous and d.total_degree() == 3)
                for d in displacement
            ),
            True,
        )
    )
    padding = (sp.Integer(0),) * row.r + (sp.Integer(1),)
    passed.append(check("points", len(set(lifted)), len(points)))
    passed.append(
        check(
            "each image is (F'(p), 0, ..., 0, 1)",
            all(
                evaluate(built, high) == evaluate(conjugated, low) + padding
                for low, high in zip(points, lifted, strict=True)
            ),
            True,
        )
    )
    passed.append(check("images", len({evaluate(built, p) for p in lifted}), 1))
    passed.append(check("Jacobian determinant", built.determinant(), 1))

    unipotent = UnipotentStep.build(normalized)
    homogenization = HomogenizationStep.build(unipotent.target)
    bcw = homogenization.target
    transported = homogenization.transport(
        unipotent.transport(Collision.at(normalized, published))
    )
    j = embedding(normalized)
    passed.append(check("J injective", j.rank(), built.dimension))
    passed.append(check("L(J(v)) = J(G(v))", intertwines(bcw, built, j), True))
    passed.append(
        check(
            "J sends the lifted points to those of L",
            {tuple(j * sp.Matrix(q)) for q in lifted} == set(transported.points),
            True,
        )
    )

    target = over_field(built)
    if hull:
        _, dimensions = collision_hull(target, Collision.at(target, lifted))
        passed.append(check("hull of G", dimensions, row.hull))
        _, dimensions = collision_hull(bcw, transported)
        passed.append(check("hull of L", dimensions, row.hull))

    if compress:
        step = CompressionStep.build(target, Collision.at(target, lifted))
        step.verify()
        passed.append(check("after compression", step.target.dimension, row.compressed))

    return all(passed)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--data", action="store_true", help="add the maps of tests/data.py"
    )
    parser.add_argument(
        "--hull", action="store_true", help="compute the hulls of both routes"
    )
    parser.add_argument(
        "--compress", action="store_true", help="compress each map built"
    )
    arguments = parser.parse_args(argv)

    describe_the_run(
        f"data={arguments.data}, hull={arguments.hull}, compress={arguments.compress}"
    )
    rows = EXAMPLES
    if arguments.data:
        require_data("Three of the maps are somebody else's and are not distributed.")
        rows = EXAMPLES + DATA

    results = [run(row, arguments.compress, arguments.hull) for row in rows]

    print()
    print("| map | n | r | n + r + 1 | hull |")
    for row in rows:
        hull = ", ".join(str(d) for d in row.hull)
        print(f"| {row.name} | {row.n} | {row.r} | {row.n + row.r + 1} | {hull} |")
    print(
        f"\n{sum(results)} of {len(results)} maps agree with the tables in this "
        "script. The tests hold those against the section of milestone 0.10."
    )
    describe_the_end()

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
