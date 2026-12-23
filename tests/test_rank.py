"""The rank of the cubic part, work package 5 of milestone 0.10.

``scripts/measure_rank.py`` computes ``r``, builds the cubic homogeneous map of
``n + r + 1`` variables and checks it. ``make measure`` runs it on the maps of
``kellermap.examples``. These tests do three things the script does not:

- they hold ``r`` of the three maps in ``tests/data.py`` in the fast suite,
  and are skipped without that file;
- they hold the table of the section of milestone 0.10 against the script, row
  by row, and its column "after compression" against the places where those
  figures were measured;
- they show that the checks of the script can fail;
- they check, on the cheapest row, the identity behind the result of the
  audit of ``0.10.0rc1`` that the two compressions are linearly conjugate.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest
import sympy as sp

from kellermap import Collision, LinearStep, PolynomialMap, examples, over_field
from kellermap.bcw import HomogenizationStep, UnipotentStep

ROOT = Path(__file__).resolve().parent.parent

HEADER = (
    "| map | `n` | `r` | `n + r + 1` | after compression | `n + r + 1`, compressed |"
)


def load(name: str) -> ModuleType:
    """Load one script by path, once."""
    if name in sys.modules:
        return sys.modules[name]
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)

    return module


@pytest.fixture(scope="module")
def script() -> ModuleType:
    return load("measure_rank")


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


def rank_table(section: str) -> dict[str, list[str]]:
    """Return the rows of the rank table, by map, as their cells."""
    lines = section[section.index(HEADER) :].splitlines()[2:]
    rows = {}
    for line in lines:
        if not line.startswith("| `"):
            break
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        rows[cells[0].strip("`")] = cells[1:]

    return rows


def compressed_elsewhere(name: str, script: ModuleType) -> str:
    """Return the dimension after the pipeline's compression, from its home.

    The pipeline of 0.6 was not run on ``macfarlane13`` and ``alpoege19``.
    For those two the home is ``scripts/measure_rank.py``, whose ``--hull``
    computes the hull of the map in ``2n + 1`` variables, WP 6.1.1.
    """
    pipeline = load("measure_pipeline")
    for row in pipeline.TABLE:
        if row.name == name:
            return str(row.compressed)

    if name == "debondt12":
        section = section_of_milestone_ten()
        line = next(
            line
            for line in section.splitlines()
            if line.startswith("| `debondt12`, 12 |")
        )
        return line.split("|")[4].split(",")[0].strip()

    if name in ("alpoege15", "bcw17"):
        page = (ROOT / "docs" / "milestones.md").read_text(encoding="utf-8")
        part = page[page.index("## Two more rows through the four stages") :]
        line = next(
            line for line in part.splitlines() if line.startswith(f"| `{name}` |")
        )
        return line.split("|")[5].strip()

    (row,) = [row for row in script.DATA if row.name == name]
    return str(row.compressed)


def disagreements(section: str, script: ModuleType) -> list[str]:
    """Return every cell of the rank table that its source does not confirm."""
    rows = rank_table(section)
    stated = script.EXAMPLES + script.DATA
    found = []
    if sorted(rows) != sorted(row.name for row in stated):
        found.append(f"rows {sorted(rows)}")
    for row in stated:
        cells = rows.get(row.name)
        expected = [
            str(row.n),
            str(row.r),
            str(row.n + row.r + 1),
            compressed_elsewhere(row.name, script),
            str(row.compressed),
        ]
        if cells != expected:
            found.append(f"{row.name}: {cells} against {expected}")

    return found


HULLS = "| map | dimensions of the steps of both hulls |"


def hull_disagreements(section: str, script: ModuleType) -> list[str]:
    """Return every row of the table of hulls that the script does not state."""
    lines = section[section.index(HULLS) :].splitlines()[2:]
    rows = {}
    for line in lines:
        if not line.startswith("| `"):
            break
        name, cell = (cell.strip() for cell in line.strip("|").split("|"))
        rows[name.strip("`")] = cell

    stated = {
        row.name: ", ".join(str(d) for d in row.hull)
        for row in script.EXAMPLES + script.DATA
    }
    return [
        f"{name}: {rows.get(name)} against {stated.get(name)}"
        for name in sorted(set(rows) | set(stated))
        if rows.get(name) != stated.get(name)
    ]


def test_the_table_of_hulls_agrees_with_the_script(script: ModuleType) -> None:
    """Every row of the table of WP 6.1.1, against the sequences of the script."""
    assert hull_disagreements(section_of_milestone_ten(), script) == []


def test_a_changed_hull_in_the_table_is_found(script: ModuleType) -> None:
    """The negative control: one step changed in one row."""
    section = section_of_milestone_ten()
    old = "| `macfarlane13` | 2, 4, 11, 20, 20 |"
    assert old in section

    changed = section.replace(old, "| `macfarlane13` | 2, 4, 12, 20, 20 |")
    assert hull_disagreements(changed, script) != []


def test_the_table_agrees_with_the_script_and_the_pipeline(script: ModuleType) -> None:
    """Every cell, against the script or against where the pipeline measured it."""
    assert disagreements(section_of_milestone_ten(), script) == []


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("| `debondt12` | 12 | 5 | 18 |", "| `debondt12` | 12 | 6 | 18 |"),
        ("| `bcw17` | 17 | 8 | 26 | 23 |", "| `bcw17` | 17 | 8 | 26 | 24 |"),
        (
            "| `alpoege19` | 19 | 7 | 27 | 27 | 27 |",
            "| `alpoege19` | 19 | 7 | 27 | 26 | 27 |",
        ),
    ],
)
def test_a_changed_cell_is_found(script: ModuleType, old: str, new: str) -> None:
    """The negative control: one cell changed, in each kind of column."""
    section = section_of_milestone_ten()
    assert old in section

    assert disagreements(section.replace(old, new), script) != []


@pytest.mark.parametrize(
    "name",
    ["securityqq10", "spacerat11", "alpoege12", "alpoege13", "alpoege15", "bcw17"],
)
def test_the_rank_of_an_example_is_the_stated_one(
    script: ModuleType, name: str
) -> None:
    """``n`` and ``r`` of the maps ``make measure`` runs, cheaply."""
    (row,) = [row for row in script.EXAMPLES if row.name == name]
    source, _ = script.source_of(name)

    assert (source.dimension, script.cubic_matrix(source).rank()) == (row.n, row.r)


@pytest.mark.parametrize("name", ["debondt12", "macfarlane13", "alpoege19"])
def test_the_rank_of_a_map_in_tests_data_is_the_stated_one(
    script: ModuleType, name: str
) -> None:
    """The three rows ``make measure`` does not run, in the fast suite."""
    pytest.importorskip(
        "tests.data", reason="tests/data.py is excluded from the source archive"
    )
    (row,) = [row for row in script.DATA if row.name == name]
    source, _ = script.source_of(name)

    assert (source.dimension, script.cubic_matrix(source).rank()) == (row.n, row.r)


def test_the_construction_holds_on_the_ten_dimensional_map(script: ModuleType) -> None:
    """Every check of the script, on its cheapest row."""
    (row,) = [row for row in script.EXAMPLES if row.name == "securityqq10"]

    assert script.run(row, compress=False)


def test_a_wrong_rank_is_reported(script: ModuleType) -> None:
    """The negative control of the test above: a row that states ``r = 6``."""
    wrong = script.Rank("securityqq10", 10, 6, (2, 4, 11, 18, 18))

    assert not script.run(wrong, compress=False)


def test_the_conjugation_is_needed(script: ModuleType) -> None:
    """After the normalization, eight components of ``securityqq10`` are cubic.

    The rank is seven, so the construction without ``P`` would give
    ``n + c + 1 = 19`` and not 18. This is why step 3 of the argument exists.
    """
    source = over_field(examples.securityqq10())
    normalized = LinearStep.normalize(source).target
    conjugated, _ = script.conjugate(normalized, ())

    assert script.carrying(normalized) == 8
    assert script.carrying(conjugated) == 7
    assert script.cubic_matrix(normalized).rank() == 7


def bad_checks(capsys: pytest.CaptureFixture[str]) -> list[str]:
    """Return the labels of the checks the script printed as failed."""
    return [
        line.split("] ", 1)[1].split(": ", 1)[0]
        for line in capsys.readouterr().out.splitlines()
        if line.strip().startswith("[BAD]")
    ]


def test_a_wrong_image_is_reported(
    script: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """``s^3`` added to the first component of ``G``, from the audit.

    The displacement stays homogeneous, the determinant stays one, and the
    lifted points still share one image. The comparison with
    ``(F'(p), 0, ..., 0, 1)`` sees the change, and so does the identity
    ``L(J(v)) = J(G(v))`` of WP 6.1.1.
    """
    original = script.construct

    def shifted(
        source: PolynomialMap, points: tuple[tuple[object, ...], ...]
    ) -> tuple[PolynomialMap, tuple[tuple[object, ...], ...]]:
        built, lifted = original(source, points)
        components = list(built.components)
        components[0] += built.variables[-1] ** 3
        return PolynomialMap(built.variables, tuple(components)), lifted

    monkeypatch.setattr(script, "construct", shifted)
    (row,) = [row for row in script.EXAMPLES if row.name == "securityqq10"]

    assert not script.run(row, compress=False)
    assert bad_checks(capsys) == [
        "each image is (F'(p), 0, ..., 0, 1)",
        "L(J(v)) = J(G(v))",
    ]


def test_a_single_point_is_reported(
    script: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A source with one point is no collision, from the audit.

    ``alpoege12`` is in ``MA^1`` already, so no normalization would refuse
    the point first.
    """
    source, points = script.source_of("alpoege12")
    assert over_field(source).is_in_MA(1)
    monkeypatch.setattr(script, "source_of", lambda name: (source, points[:1]))
    (row,) = [row for row in script.EXAMPLES if row.name == "alpoege12"]

    assert not script.run(row, compress=False)
    assert bad_checks(capsys) == ["at least two points"]


def test_two_points_without_one_image_are_reported(
    script: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The check of the source sees two points that do not collide.

    The script stops there, since everything after it needs a collision.
    """
    source, points = script.source_of("alpoege12")
    moved = (points[0], tuple(c + 1 for c in points[1]))
    monkeypatch.setattr(script, "source_of", lambda name: (source, moved))
    (row,) = [row for row in script.EXAMPLES if row.name == "alpoege12"]

    assert not script.run(row, compress=False)
    assert bad_checks(capsys) == ["images of the source"]


def test_the_construction_needs_the_keller_hypothesis(script: ModuleType) -> None:
    """The counterexample of the audit: ``x - x^3`` is in ``MA^1``, not Keller.

    The construction carries the collision ``F(0) = F(1)``, and the
    determinant of the result is ``1 - 3 s^2 x^2``. Step 6 of the argument
    is where the hypothesis is used.
    """
    x = sp.Symbol("x")
    source = over_field(PolynomialMap((x,), (x - x**3,)))
    built, lifted = script.construct(source, ((sp.Integer(0),), (sp.Integer(1),)))
    _, y, s = built.variables

    assert source.is_in_MA(1)
    assert built.components == (x - s**2 * y, y - x**3, s)
    assert len({script.evaluate(built, p) for p in lifted}) == 1
    assert sp.expand(built.determinant() - (1 - 3 * s**2 * x**2)) == 0


def test_the_two_constructions_are_intertwined(script: ModuleType) -> None:
    """``L(J(v)) = J(G(v))`` on ``securityqq10``, against a second computation.

    ``run`` checks the identity with ``script.embedding``. This test builds
    ``J`` again from the images of the unit vectors under ``conjugate``, so
    that a mistake in ``transform`` shared by both would still have to agree
    with ``P`` as ``conjugate`` applies it. The proof in the roadmap does not
    rest on this test. It checks that the coordinates there are the ones the
    code uses.
    """
    source, points = script.source_of("securityqq10")
    source = over_field(source)
    normalization = LinearStep.normalize(source)
    collision = normalization.transport(Collision.at(source, points))
    source = normalization.target
    n = source.dimension
    standard = tuple(tuple(row) for row in sp.eye(n).tolist())
    conjugated, moved = script.conjugate(source, (*collision.points, *standard))
    p = sp.Matrix(moved[-n:]).T
    built, lifted = script.construct(conjugated, moved[:-n])
    rows = [
        i
        for i, c in enumerate(conjugated.components)
        if script.cubic_terms(c, conjugated.variables) != 0
    ]
    j = sp.diag(p.inv(), -p.inv() * sp.eye(n)[:, rows], sp.eye(1))

    unipotent = UnipotentStep.build(source)
    homogenization = HomogenizationStep.build(unipotent.target)
    bcw = homogenization.target
    transported = homogenization.transport(unipotent.transport(collision))

    assert j == script.embedding(source)
    assert j.rank() == built.dimension == bcw.dimension - n + len(rows)
    assert script.intertwines(bcw, built, j)
    assert set(transported.points) == {tuple(j * sp.Matrix(q)) for q in lifted}


def test_a_wrong_embedding_is_reported(
    script: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The negative control: ``J`` without the sign of ``y``.

    The identity fails, and so does the transport of the points, since the
    lifted points carry ``-K(p)`` where ``L`` carries ``K(p)``.
    """
    original = script.embedding

    def unsigned(source: PolynomialMap) -> sp.Matrix:
        j = original(source)
        n = source.dimension
        j[n:-1, n:-1] = -j[n:-1, n:-1]
        return j

    monkeypatch.setattr(script, "embedding", unsigned)
    (row,) = [row for row in script.EXAMPLES if row.name == "securityqq10"]

    assert not script.run(row, compress=False)
    assert bad_checks(capsys) == [
        "L(J(v)) = J(G(v))",
        "J sends the lifted points to those of L",
    ]


def test_both_hulls_pass_the_stated_dimensions(script: ModuleType) -> None:
    """``--hull`` on the cheapest row: the hulls of ``G`` and of ``L``."""
    (row,) = [row for row in script.EXAMPLES if row.name == "securityqq10"]

    assert script.run(row, compress=False, hull=True)


def test_a_wrong_hull_is_reported(
    script: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """The negative control: one step of the sequence changed."""
    wrong = script.Rank("securityqq10", 10, 7, (2, 4, 12, 18, 18))

    assert not script.run(wrong, compress=False, hull=True)
    assert bad_checks(capsys) == ["hull of G", "hull of L"]
