"""The driver scripts, as far as they can be checked without a search run.

``scripts/`` holds two kinds of thing. The ``reconstruct_*`` scripts are gates
and run as whole programs; they need nothing here. The ``search_*`` scripts are
long runs with printed progress, and up to 0.4.0rc9 they had no test at all. An
external audit remarked on it and found a hang in the process.

What is checked is what can be decided without a full run: the rounds of the
doubling budget, and that the mutation probe does not touch the repository. The
rest of the scripts run a search or twelve test runs and therefore do not
belong in the fast suite.

The scripts are not a package. They are loaded by path, the way
``scripts/_common.py`` loads the fixed input under ``tests/``.
"""

import ast
import hashlib
import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from kellermap import examples

ROOT = Path(__file__).resolve().parent.parent


def load(name: str) -> ModuleType:
    """Return a module under ``scripts/`` by path.

    The entry in ``sys.modules`` comes before ``exec_module`` and not after.
    While building a class, ``dataclasses`` looks up
    ``sys.modules[__module__]`` to resolve the names of deferred annotations,
    and without the entry it finds ``None``. ``mutation_probe`` has such a
    class and the search drivers do not, so the defect appeared only with the
    second file loaded.
    """
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"{name}_script", path)

    assert spec is not None and spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    return module


@pytest.fixture(scope="module")
def driver() -> ModuleType:
    return load("search_alpoege19")


def test_the_budget_doubles_and_stops_at_the_ceiling(driver: ModuleType) -> None:
    """The round that exceeds the ceiling is no longer run."""
    assert list(driver.rounds(1, 8)) == [1, 2, 4, 8]
    assert list(driver.rounds(3, 10)) == [3, 6]
    assert list(driver.rounds(5, 5)) == [5]


def test_a_first_budget_of_zero_is_refused(driver: ModuleType) -> None:
    """The hang, and why the check stands here and not in the search.

    Zero doubles to zero, so ``while budget <= ceiling`` ran without end and
    without printing a line. Both drivers had the loop written out and both
    hung; an external audit had to stop a run after a second.

    For ``search`` and ``peel`` zero is an admissible budget, since it examines
    nothing and says so, so the check must not go there.
    """
    with pytest.raises(ValueError, match="at least one"):
        list(driver.rounds(0, 100))

    with pytest.raises(ValueError, match="at least one"):
        list(driver.rounds(-1, 100))


def test_a_ceiling_below_the_first_budget_is_refused(driver: ModuleType) -> None:
    """Otherwise the driver reports no chain under a ceiling never tried."""
    with pytest.raises(ValueError, match="must not lie below"):
        list(driver.rounds(100, 10))


def test_the_check_happens_before_the_first_round(driver: ModuleType) -> None:
    """A generator otherwise checks only when somebody asks it.

    That is benign here, because both callers iterate over it at once. The test
    records that it stays so: the error comes at the first ``next`` and not
    after a search run has been made.
    """
    rounds = driver.rounds(0, 100)

    with pytest.raises(ValueError, match="at least one"):
        next(rounds)


# --------------------------------------------------------------------------
# The mutation probe
#
# Up to 0.4.0rc13 it changed the real ``src/`` and put it back with ``rmtree``
# and ``copytree``. After a run reported as successful, an external audit found
# three mutations left in the tree. The tests here check the promise that came
# out of that: the repository is not written to.
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def probe() -> ModuleType:
    return load("mutation_probe")


def source_hashes() -> dict[str, str]:
    """Return a hash per Python file of the repository, path and content."""
    return {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(ROOT.rglob("*.py"))
        if ".venv" not in path.parts and "__pycache__" not in path.parts
    }


def under_the_control(probe: ModuleType, root: Path) -> bool:
    """Return whether the control is applied in ``root``."""
    path = root / probe.CONTROL.path

    return probe.CONTROL.new in path.read_text(encoding="utf-8")


@pytest.mark.probe_set
def test_a_whole_sweep_leaves_the_repository_untouched(probe: ModuleType) -> None:
    """The regression for the finding.

    A whole sweep over every probe, with a stub in place of the test
    suite: what it checks is the copying and the restoring and not the running.
    The same hash over every Python file of the repository before and after.

    The stub reports the control as missed and every probe as caught, so that
    the sweep runs to the end and counts no miss.

    It carries ``probe_set``: it applies every probe of the set, and under a
    probe one of them has no fragment left to apply.
    """
    before = source_hashes()

    missed = probe.sweep(
        probe.PROBES, run=lambda root: (not under_the_control(probe, root), "stub")
    )

    assert missed == 0
    assert source_hashes() == before


def test_the_stated_count_is_the_count_of_the_set(probe: ModuleType) -> None:
    """A number in prose beside the set it describes will drift from it.

    That one did. An audit of ``0.7.0rc10`` counted the set, found sixty
    against a docstring that said sixty-one, and found a third number in
    ``docs/provenance.md``. None of the three was under a gate, so a green
    sweep could not show the disagreement: the sweep runs the probes it has
    and says nothing about the ones a sentence claims.

    One number is written and this holds it. The narrative around it names
    which audits added what, and no longer adds up.
    """
    stated = re.search(r"The set holds (\d+) probes\.", probe.__doc__ or "")

    assert stated is not None, "the docstring no longer states a count"
    assert int(stated.group(1)) == len(probe.PROBES)


@pytest.mark.probe_set
def test_every_fragment_still_matches_the_code_it_aims_at(probe: ModuleType) -> None:
    """A probe whose fragment has gone checks nothing any more.

    ``apply`` stops the run in that case, and because the sweep above applies
    every one of the probes, it is at the same time the freshness check
    of the whole set. This test says it once more on its own, so that a failure
    is readable.

    It carries ``probe_set``: under a probe one fragment is gone by design.
    The control is checked too, and its edit has to remove its fragment as
    every probe does, or it would not fail this test the way a probe does.
    """
    for entry in (probe.CONTROL, *probe.PROBES):
        text = (ROOT / entry.path).read_text(encoding="utf-8")

        assert entry.old in text, f"{entry.obligation}: {entry.what}"

    assert probe.CONTROL.old not in probe.CONTROL.new


# The runner reads the probe set, and the tests above read it from the tree.
# Under a probe the tree is broken by design, so those tests fail under every
# probe. Until work package 4.1 of milestone 0.9 the runner did not leave them
# out, and every probe was reported as caught. The tests below are the repair:
# the runner leaves out exactly those tests, its control is missed where it has
# to be, and a run stops when the control is caught.

PROBE_SET_TESTS = {
    "test_a_whole_sweep_leaves_the_repository_untouched",
    "test_every_fragment_still_matches_the_code_it_aims_at",
    "test_a_run_stops_when_the_control_is_caught",
}
"""The tests that read the probe set from the tree, and that the runner leaves out.

The first two were found by applying a probe that changes nothing and running
the whole fast suite: they failed, and nothing else did. The third was written
in the same work package and fails under the control, whose fragment it needs.
The control found it on its first run.
"""


COST_TESTS = {"test_the_reference_counts_still_hold"}
"""The tests that compare how much work is done, and that the runner leaves out.

A probe that removes a check saves work. Until work package 16.3 of milestone
0.10 the count then moved, and the probe was reported as caught although nothing
tested the promise.
"""


def marked(path: Path, marker: str) -> set[str]:
    """Return the names of the functions in ``path`` that carry ``marker``."""
    tree = ast.parse(path.read_text(encoding="utf-8"))

    return {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        and any(ast.unparse(d) == f"pytest.mark.{marker}" for d in node.decorator_list)
    }


@pytest.mark.parametrize(
    ("marker", "names"), [("probe_set", PROBE_SET_TESTS), ("cost", COST_TESTS)]
)
def test_only_the_tests_named_here_are_left_out(marker: str, names: set[str]) -> None:
    """A marker on any other test would take a control out of every probe run."""
    found = {
        (path.name, name)
        for path in sorted((ROOT / "tests").glob("*.py"))
        for name in marked(path, marker)
    }

    assert found == {("test_scripts.py", name) for name in names}


def test_the_marker_search_finds_a_marked_test(tmp_path: Path) -> None:
    """The control of the search above."""
    path = tmp_path / "test_module.py"
    path.write_text(
        "import pytest\n\n@pytest.mark.probe_set\ndef test_one():\n    pass\n",
        encoding="utf-8",
    )

    assert marked(path, "probe_set") == {"test_one"}
    assert marked(path, "cost") == set()


def test_the_runner_runs_the_default_suite_without_the_two_kinds(
    probe: ModuleType,
) -> None:
    """``SUITE`` is the default of ``pyproject.toml`` plus two exclusions.

    The runner passes ``-m`` itself, which replaces the default. A runner that
    lost ``not slow`` would run for hours, and one that lost ``not probe_set``
    would report every probe as caught again. One that lost ``not cost`` would
    report a probe as caught because it saves work.
    """
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    default = re.search(r"-m '([^']*)'", text)

    assert default is not None
    assert probe.SUITE == f"{default.group(1)} and not probe_set and not cost"


def project(root: Path) -> None:
    """Lay down a project of two tests: one about the code, one about the set."""
    (root / "src").mkdir()
    (root / "tests").mkdir()
    (root / "pyproject.toml").write_text(
        "[tool.pytest.ini_options]\n"
        "addopts = \"-m 'not slow'\"\n"
        'pythonpath = ["src"]\n'
        'markers = ["slow: slow", "probe_set: reads the set", "cost: counts"]\n',
        encoding="utf-8",
    )
    (root / "src" / "thing.py").write_text("# a remark\nVALUE = 1\n", encoding="utf-8")
    (root / "tests" / "test_thing.py").write_text(
        "import thing\n\n\ndef test_value():\n    assert thing.VALUE == 1\n",
        encoding="utf-8",
    )
    (root / "tests" / "test_set.py").write_text(
        "from pathlib import Path\n\nimport pytest\n\n\n"
        "@pytest.mark.probe_set\n"
        "def test_fragments():\n"
        '    path = Path(__file__).parent.parent / "src" / "thing.py"\n'
        "    text = path.read_text()\n"
        '    assert "# a remark" in text and "VALUE = 1" in text\n',
        encoding="utf-8",
    )


def probe_run(probe: ModuleType, entry: Any, root: Path) -> bool:
    """Apply ``entry`` in ``root``, run the runner's suite, and put it back."""
    original = probe.apply(entry, root)
    try:
        caught, _ = probe.run_suite(root, launcher=(sys.executable, "-m"))
    finally:
        probe.restore(entry, root, original)

    return bool(caught)


def test_the_runner_reports_a_miss_where_there_is_one(
    probe: ModuleType,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The negative control of the runner, which it did not have.

    In a project of its own, with the runner's own command: a probe that a test
    sees is caught, and a probe that only the test of the set sees is missed.
    With the expression the runner had before, the second is caught as well,
    which is the defect.
    """
    project(tmp_path)
    seen = probe.Probe("X-1", "a value", "src/thing.py", "VALUE = 1", "VALUE = 2")
    unseen = probe.Probe("X-2", "a remark", "src/thing.py", "# a remark", "# other")

    assert probe_run(probe, seen, tmp_path)
    assert not probe_run(probe, unseen, tmp_path)

    monkeypatch.setattr(probe, "SUITE", "not slow")

    assert probe_run(probe, unseen, tmp_path)


def test_a_collection_error_is_reported_as_the_summary(
    probe: ModuleType, tmp_path: Path
) -> None:
    """A probe that breaks an import ends the run with an error and no count.

    The first sweep of the repaired runner printed "no summary" for such a
    probe: the line it read said "1 error" and named neither passed nor failed
    tests. The probe was caught all the same, and the line now says how.
    """
    project(tmp_path)
    broken = probe.Probe("X-3", "an import", "src/thing.py", "VALUE = 1", "VALUE =")
    original = probe.apply(broken, tmp_path)
    try:
        caught, summary = probe.run_suite(tmp_path, launcher=(sys.executable, "-m"))
    finally:
        probe.restore(broken, tmp_path, original)

    assert caught
    assert "error" in summary


@pytest.mark.probe_set
def test_a_run_stops_when_the_control_is_caught(probe: ModuleType) -> None:
    """With a suite that fails under every probe, no probe is reported.

    It carries ``probe_set``: it applies the control, and under the control
    there is no fragment left to apply.
    """
    with pytest.raises(SystemExit, match="The control was caught"):
        probe.sweep(probe.PROBES[:1], run=lambda root: (True, "stub"))


def test_a_fragment_that_is_gone_stops_the_run(probe: ModuleType, tmp_path) -> None:  # type: ignore[no-untyped-def]
    """And reports which probe has to be brought up to date."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "thing.py").write_text("kept = 1\n", encoding="utf-8")
    gone = probe.Probe("COL-1", "a promise", "src/thing.py", "absent", "broken")

    with pytest.raises(SystemExit, match="not in src/thing.py any more"):
        probe.apply(gone, tmp_path)


def test_a_fragment_is_written_back_exactly(probe: ModuleType, tmp_path) -> None:  # type: ignore[no-untyped-def]
    """The one file is put back, and no directory is removed."""
    (tmp_path / "src").mkdir()
    path = tmp_path / "src" / "thing.py"
    path.write_text("kept = 1\nchecked = True\n", encoding="utf-8")
    entry = probe.Probe("COL-1", "a promise", "src/thing.py", "checked = True", "pass")

    original = probe.apply(entry, tmp_path)

    assert path.read_text(encoding="utf-8") == "kept = 1\npass\n"

    probe.restore(entry, tmp_path, original)

    assert path.read_text(encoding="utf-8") == "kept = 1\nchecked = True\n"


def test_no_selector_selects_everything(probe: ModuleType) -> None:
    """The command without arguments stays the whole sweep it was."""
    assert probe.select(probe.PROBES, []) == probe.PROBES


def test_a_family_a_clause_and_a_path_each_select(probe: ModuleType) -> None:
    """The three ways a change is described are the three ways to select.

    A family is a prefix and a clause is not: ``SYM`` has to reach more than
    ``SYM-8``, or selecting by family would be selecting by accident.
    """
    family = probe.select(probe.PROBES, ["SYM"])
    clause = probe.select(probe.PROBES, ["SYM-8"])
    path = probe.select(probe.PROBES, ["lift.py"])

    assert clause and set(clause) < set(family)
    assert {entry.obligation for entry in clause} == {"SYM-8"}
    assert set(family) <= set(path)
    assert all(entry.path.endswith("lift.py") for entry in path)


def test_a_selection_keeps_the_order_of_the_set(probe: ModuleType) -> None:
    """And does not repeat a probe two selectors both name.

    ``SYM`` and ``SYM-8`` overlap, and a run listing four probes twice would
    report eight results for four controls.
    """
    both = probe.select(probe.PROBES, ["SYM-8", "SYM"])

    assert both == tuple(entry for entry in probe.PROBES if entry in set(both))
    assert len(both) == len(set(both))


def test_a_selector_that_names_nothing_stops_the_run(probe: ModuleType) -> None:
    """The control for the selection, and the reason it is not a warning.

    An empty selection would print "0 of 0 promises have no control", which is
    what a clean whole sweep prints. A typo would then read as a pass, so it
    is an exit and not a line of output.
    """
    with pytest.raises(SystemExit, match="No probe matches 'SYM8'"):
        probe.select(probe.PROBES, ["SYM8"])


def test_listing_runs_nothing(
    probe: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """``--list`` answers which probes a selector reaches without paying for them.

    Nothing stubs ``sweep`` here. If ``--list`` ran the probes, this test would
    take minutes rather than milliseconds, which is a failure a reader can see.
    """
    assert probe.main(["--list", "SYM-8"]) == 0

    printed = capsys.readouterr().out.splitlines()

    assert printed
    assert all(line.startswith("SYM-8") for line in printed)
    assert "promises have no control" not in "\n".join(printed)


def test_the_working_copy_carries_what_the_suite_reads(
    probe: ModuleType,
    tmp_path,  # type: ignore[no-untyped-def]
) -> None:
    """The suite reads more than ``src/``.

    ``test_documentation.py`` reads ``docs/`` and ``README.md``,
    ``test_readme.py`` runs the blocks of the README, and the fixed input lies
    under ``tests/``. If one of them is missing from the copy, every probe
    reports ``CAUGHT`` for the wrong reason.
    """
    copy = probe.working_copy(tmp_path)

    for needed in ("src", "tests", "docs", "scripts", "README.md", "pyproject.toml"):
        assert (copy / needed).exists(), needed

    assert not (copy / ".venv").exists()
    assert copy.resolve() != ROOT.resolve()


# --------------------------------------------------------------------------
# The code fingerprint
#
# It is the control of work packages 1 and 2 of 0.5: a translation may touch
# no instruction. A tool that establishes a promise needs evidence of its own
# that it fires.
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def fingerprints() -> ModuleType:
    return load("code_fingerprint")


def written(directory: Path, body: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "sample.py"
    path.write_text(body, encoding="utf-8")

    return path


def test_a_changed_docstring_leaves_the_fingerprint_alone(
    fingerprints: ModuleType,
    tmp_path: Path,
) -> None:
    """The case the work package produces."""
    first = written(
        tmp_path / "a",
        '"""Ein deutscher Docstring."""\n\n\ndef f(x: int) -> int:\n'
        '    """Gibt x zurueck."""\n    return x\n',
    )
    second = written(
        tmp_path / "b",
        '"""An English docstring."""\n\n\ndef f(x: int) -> int:\n'
        '    """Return x."""\n    return x\n',
    )

    assert fingerprints.fingerprint(first) == fingerprints.fingerprint(second)


def test_a_changed_comment_leaves_the_fingerprint_alone(
    fingerprints: ModuleType,
    tmp_path: Path,
) -> None:
    """Comments are not in the syntax tree and drop out by themselves."""
    first = written(tmp_path / "a", "# Ein Kommentar.\nvalue = 1\n")
    second = written(tmp_path / "b", "# A comment.\nvalue = 1\n")

    assert fingerprints.fingerprint(first) == fingerprints.fingerprint(second)


def test_a_changed_instruction_changes_the_fingerprint(
    fingerprints: ModuleType,
    tmp_path: Path,
) -> None:
    """The negative control. Without it a tool would be conceivable that
    always gives the same value and clears every translation.
    """
    first = written(tmp_path / "a", "def f(x: int) -> bool:\n    return x > 0\n")
    second = written(tmp_path / "b", "def f(x: int) -> bool:\n    return x >= 0\n")

    assert fingerprints.fingerprint(first) != fingerprints.fingerprint(second)


def test_a_string_that_is_not_a_docstring_is_kept(
    fingerprints: ModuleType,
    tmp_path: Path,
) -> None:
    """Only the first statement of a body is dropped.

    An error message is a value the code uses. Removing it would mean passing
    over a changed message rather than ignoring it.
    """
    first = written(tmp_path / "a", 'def f() -> None:\n    raise ValueError("one")\n')
    second = written(tmp_path / "b", 'def f() -> None:\n    raise ValueError("two")\n')

    assert fingerprints.fingerprint(first) != fingerprints.fingerprint(second)


def test_a_body_of_only_a_docstring_stays_valid(
    fingerprints: ModuleType,
    tmp_path: Path,
) -> None:
    """An empty body would no longer be valid Python."""
    only = written(tmp_path / "a", 'def f() -> None:\n    """Nur ein Docstring."""\n')
    passed = written(tmp_path / "b", "def f() -> None:\n    pass\n")

    assert fingerprints.fingerprint(only) == fingerprints.fingerprint(passed)


def test_the_report_names_what_changed(fingerprints: ModuleType) -> None:
    """A report that gives the number only is no help in searching."""
    before = {"a.py": "1", "b.py": "2", "c.py": "3"}
    after = {"a.py": "1", "b.py": "9", "d.py": "4"}

    assert fingerprints.differences(before, after) == [
        "changed  b.py",
        "removed  c.py",
        "added    d.py",
    ]

    assert not fingerprints.differences(before, before)


def test_the_repository_is_covered(fingerprints: ModuleType) -> None:
    """``src``, ``tests`` and ``scripts``, and nothing from ``__pycache__``."""
    covered = {str(path.relative_to(ROOT)) for path in fingerprints.sources()}

    assert "src/kellermap/peeling.py" in covered
    assert "tests/test_scripts.py" in covered
    assert "scripts/code_fingerprint.py" in covered
    assert not [name for name in covered if "__pycache__" in name]


# --------------------------------------------------------------------------
# The vocabulary instrument
#
# It reports prose words that do not occur in the English part of the
# repository. It is not a gate: over the translated modules it reports about a
# hundred words, all of them English. What it is good for is a list a reader
# scans once per module, and it is what found twenty-eight German lines that
# the word list of tests/test_language.py missed.
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def foreign() -> ModuleType:
    return load("foreign_words")


@pytest.fixture(scope="module")
def whole_corpus(foreign: ModuleType) -> frozenset[str]:
    """Return the vocabulary of every English source, with nothing left out.

    Each call of ``english`` reads the whole tree. The tests below compare
    against this set five times, and it is the same set each time, so it is
    read once. The profile of milestone 0.9 found the corpus tests a seventh of
    the fast suite.
    """
    return frozenset(foreign.english(set()))


def test_the_default_file_set_is_the_remainder(foreign: ModuleType) -> None:
    """The path that was never tried, and therefore never ran.

    Called without arguments the script examines the modules that
    ``tests/test_language.py`` still lists. That branch held a nested
    ``__import__`` call which raised ``AttributeError`` on every invocation.
    Nothing caught it, because every run during development passed a file name.

    The remainder is empty since work package 2 finished, so what is checked
    here is that the branch runs and reads the list, not what the list holds.
    An empty remainder is the expected state and not a reason to delete the
    test: the list is the record for the next language that gets one.
    """
    listed = foreign.remainder()

    assert all(path.parent.name == "tests" for path in listed)
    assert all(path.exists() for path in listed)


def test_the_script_runs_without_arguments(
    foreign: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """``main`` itself, and not only the function it calls.

    The defect was in ``main``, so a test of ``remainder`` alone would have
    passed while the script kept raising. It is driven here the way the
    maintainer drove it.
    """
    monkeypatch.setattr(foreign.sys, "argv", ["foreign_words.py"])

    assert foreign.main() == 0

    printed = capsys.readouterr().out
    listed = {path.name for path in foreign.remainder()}

    if not listed:
        assert "Nothing to examine" in printed

        return

    assert all(f"{name}:" in printed for name in listed)


def test_the_script_reports_on_a_named_module(
    foreign: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The other entry point, which is the one that stays useful.

    With the remainder empty, the test above no longer exercises a report. This
    one names a module and requires the report to appear, so that the reporting
    path keeps a test of its own.
    """
    monkeypatch.setattr(
        foreign.sys, "argv", ["foreign_words.py", "tests/test_peeling.py"]
    )

    assert foreign.main() == 0
    assert "test_peeling.py:" in capsys.readouterr().out


@pytest.mark.parametrize(
    "name",
    [
        "tests/test_peeling.py",
        "src/kellermap/peeling.py",
        "scripts/mutation_probe.py",
        "docs/contracts.md",
    ],
)
def test_the_file_under_review_is_not_its_own_corpus(
    foreign: ModuleType,
    whole_corpus: frozenset[str],
    name: str,
) -> None:
    """Two defects, and the second was hidden by a test that covered one case.

    The first version compared a relative path with an absolute one, so every
    file under review entered the vocabulary it was measured against and the
    report came back empty. The second resolved the paths and then dropped the
    file from the test modules alone, so a file under ``src/`` or ``scripts/``
    was still in its own corpus. The maintainer measured all three directories;
    the test written for the first defect used a test module and passed.

    Parametrised over the directories for that reason. One case is not the
    rule.
    """
    relative = Path(name)
    absolute = ROOT / name
    known = foreign.english({relative})

    assert known == foreign.english({absolute})

    # Taking the file out of the corpus has to remove words, otherwise the line
    # above compares two equal defects.
    assert known < whole_corpus

    # The report on an examined file is therefore not empty.
    words = {word.lower() for word in foreign.WORD.findall(foreign.prose(absolute))}

    assert words - known


def test_the_corpus_holds_every_english_source(
    foreign: ModuleType, whole_corpus: frozenset[str]
) -> None:
    """The module says which files it reads, and it left one out.

    ``CONTRIBUTING.md`` is named in the description and was not in the list.
    """
    contributing = {
        word.lower()
        for word in foreign.WORD.findall(foreign.prose(ROOT / "CONTRIBUTING.md"))
    }

    assert contributing <= whole_corpus


def test_prose_excludes_code_and_quoted_code(foreign: ModuleType) -> None:
    """Identifiers are not words, whichever language they look like."""
    text = foreign.prose(ROOT / "src" / "kellermap" / "guards.py")

    assert "bound" in text
    assert "raise TypeError" not in text
    assert not foreign.QUOTED_CODE.search(text)


# --------------------------------------------------------------------------
# The cost measurement
#
# Not a gate. It answers a question, like the mutation probe, and nothing in
# it is a promise. What is checked is that it runs and that the law it reports
# is the one the roadmap states.
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def cost() -> ModuleType:
    return load("search_cost")


def test_the_term_law_holds_exactly_where_both_factors_are_monomials(
    cost: ModuleType,
) -> None:
    """The finding of work package 10, and the boundary work package 11 crossed.

    Terms grow by exactly ``2 + 2m`` when both factors are monomials: the step
    removes the monomial it acts on, puts three in its place, and each fresh
    coordinate brings a component of two terms. That is why term growth
    measured nothing on its own for the narrow enumerator.

    A factor with several terms puts more than three in place and breaks it,
    which is what the widened offer buys. The law is stated here as the
    condition it holds under rather than deleted, because it is what said that
    the gap was coverage and not order.
    """
    from kellermap import LinearStep, examples, over_field, reduce_to_degree3

    normalized = LinearStep.normalize(over_field(examples.alpoege())).target
    chain = reduce_to_degree3(normalized, budget=2000).reduction

    assert chain is not None

    monomial_steps = 0
    for step in chain.steps:
        grew = cost.terms(step.target) - cost.terms(step.source)
        if max(cost.factor_terms(step)) > 1:
            continue
        monomial_steps += 1

        assert grew == 2 + 2 * step.m, step

    assert monomial_steps, "no step has monomial factors; this test says nothing"


def test_the_untargeted_search_now_uses_multi_term_factors(
    cost: ModuleType,
) -> None:
    """What work packages 11 and 11.1 were for, as a number.

    Work package 10 found that the high-yield steps of the chains computed by
    hand all use a factor with several terms and that the narrow enumerator
    offered none, so no order over what it offered could reach them. UNT-6
    widened the offer and UNT-10 ordered it, and the chain the search finds now
    uses such factors.
    """
    from kellermap import LinearStep, examples, over_field, reduce_to_degree3

    normalized = LinearStep.normalize(over_field(examples.alpoege())).target
    chain = reduce_to_degree3(normalized, budget=2000).reduction

    assert chain is not None

    several = [step for step in chain.steps if max(cost.factor_terms(step)) > 1]

    assert several
    assert len(chain.steps) == 7


def test_the_cost_script_runs(
    cost: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """It is a report, so what is checked is that it produces one."""
    monkeypatch.setattr(cost.sys, "argv", ["search_cost.py"])

    assert cost.main() == 0

    printed = capsys.readouterr().out

    assert "bcw17, by hand" in printed
    assert "found without a target" in printed


# --------------------------------------------------------------------------
# What a script reports about itself: scripts/_report.py and
# scripts/gate_outcome.py, milestone 0.8.
# --------------------------------------------------------------------------

MEASUREMENTS = sorted(
    {path.name for path in (ROOT / "scripts").glob("measure_*.py")}
    | {"untargeted_space.py", "benchmark.py"}
)
"""Every script that measures: the ``measure_*`` scripts, what ``make
measure`` runs, and the benchmark runner. ``test_documentation.py`` holds the
second of these against the Makefile; here the list is written out, so that a
new measurement that is not called ``measure_*`` has to be added by hand."""

NEEDS_DATA = ("reconstruct_alpoege19", "reconstruct_macfarlane13", "untargeted_space")
"""The scripts that read ``tests/data.py``, which the source archive lacks."""


@pytest.fixture(scope="module")
def report() -> ModuleType:
    return load("_report")


@pytest.fixture(scope="module")
def outcome() -> ModuleType:
    return load("gate_outcome")


def main_calls(source: str, name: str) -> bool:
    """Return whether the function ``main`` in ``source`` calls ``name``."""
    import ast

    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef) and node.name == "main":
            return any(
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id == name
                for call in ast.walk(node)
            )

    return False


@pytest.mark.parametrize("script", MEASUREMENTS)
def test_every_measurement_prints_its_machine_and_date(script: str) -> None:
    """A figure without its machine and its date cannot be dated afterwards.

    Checked on the source and not by a run, since running the measurements is
    what ``make measure`` does. What the header prints is checked below.
    """
    source = (ROOT / "scripts" / script).read_text(encoding="utf-8")

    assert main_calls(source, "describe_the_run"), f"{script} prints no header"
    assert main_calls(source, "describe_the_end"), f"{script} prints no end"


def test_a_measurement_without_the_header_is_found() -> None:
    """The negative control: a ``main`` that calls something else."""
    source = "def main():\n    describe()\n\ndef describe_the_run():\n    pass\n"

    assert not main_calls(source, "describe_the_run")
    assert main_calls("def main():\n    describe_the_run()\n", "describe_the_run")


def test_the_header_names_the_machine_the_date_and_the_versions(
    report: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    import platform

    report.describe_the_run("budget 1 s")
    printed = capsys.readouterr().out

    assert platform.node() in printed
    assert "UTC" in printed
    assert "Python" in printed and "SymPy" in printed and "kellermap" in printed
    assert "Asked    budget 1 s" in printed
    assert f"Tree     {report.tree()}" in printed


def test_the_header_names_the_state_of_the_tree(
    report: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """In a repository the tag and the commits since it; elsewhere, a sentence.

    The negative control is a directory that is not a repository, which is
    what an unpacked source archive is, and a machine without ``git``.
    """
    in_place = report.tree()
    assert in_place and "\n" not in in_place

    monkeypatch.setattr(report, "ROOT", tmp_path)
    assert report.tree() == "not a git tree"

    inside = ROOT / "tests"
    monkeypatch.setattr(report, "ROOT", inside)
    assert report.tree() == "not a git tree", "a subdirectory is not its own tree"

    def no_git(*arguments: object, **keywords: object) -> None:
        raise FileNotFoundError("git")

    monkeypatch.setattr(report.subprocess, "run", no_git)
    assert report.tree() == "not a git tree"
    assert report.facts()["tree"] == "not a git tree"


@pytest.mark.parametrize("script", NEEDS_DATA)
def test_a_script_without_its_data_reports_not_checked(
    script: str,
    report: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """One sentence and exit code 3, before anything is computed.

    From the source archive these three failed in three different ways until
    milestone 0.8: exit code 2 with a sentence, a traceback, and a ``pytest``
    skip raised outside ``pytest``.
    """
    module = load(script)
    shared = sys.modules["_report"]
    monkeypatch.setattr(shared, "DATA", tmp_path / "data.py")
    monkeypatch.setattr(shared, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", [f"{script}.py"])

    with pytest.raises(SystemExit) as stopped:
        module.main()

    assert stopped.value.code == report.NOT_CHECKED
    assert "Not checked: data.py is not in this tree." in capsys.readouterr().out


def test_the_scripts_share_one_copy_of_the_helper(report: ModuleType) -> None:
    """``require_data`` reads the module the scripts import, not a second one.

    The test above patches ``sys.modules["_report"]``. Were the scripts to load
    their own copy, the patch would not reach them and the test would stop in
    the data instead.
    """
    load("reconstruct_macfarlane13")

    assert sys.modules["_report"].NOT_CHECKED == report.NOT_CHECKED == 3


@pytest.mark.parametrize(
    ("entries", "expected", "code"),
    [
        ([], set(), 0),
        ([(3, "a.py")], set(), 3),
        ([(1, "a.py")], set(), 1),
        ([(3, "a.py"), (2, "b.py")], set(), 1),
        ([(3, "a.py")], {"a.py"}, 0),
        ([(3, "a.py")], {"a.py", "b.py"}, 1),
        ([], {"a.py"}, 1),
        ([(3, "a.py"), (1, "b.py")], {"a.py"}, 1),
    ],
    ids=[
        "all passed",
        "not checked",
        "failed",
        "a failure outweighs not checked",
        "exactly the expected set",
        "fewer than expected",
        "none although some were expected",
        "a failure beside the expected set",
    ],
)
def test_the_outcome_of_a_target(
    outcome: ModuleType,
    entries: list[tuple[int, str]],
    expected: set[str],
    code: int,
) -> None:
    """Green only when everything ran, or exactly the expected set did not."""
    assert outcome.outcome(entries, expected)[0] == code


def test_a_record_is_opened_read_and_refused_when_missing(
    outcome: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(outcome, "RECORDS", tmp_path / "records")

    with pytest.raises(SystemExit, match="not a clean run"):
        outcome.main(["measure"])

    assert outcome.main(["measure", "--start"]) == 0

    (tmp_path / "records" / "measure").write_text(
        "3 untargeted_space.py\n", encoding="utf-8"
    )

    assert outcome.main(["measure"]) == 3
    assert outcome.main(["measure", "--expect", "untargeted_space.py"]) == 0
    assert "not checked, as expected here" in capsys.readouterr().out

    assert outcome.main(["measure", "--start"]) == 0
    assert outcome.main(["measure"]) == 0


# --------------------------------------------------------------------------
# The benchmark runner, scripts/benchmark.py, milestone 0.8.
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def benchmark() -> ModuleType:
    return load("benchmark")


@pytest.mark.cost
def test_the_reference_counts_still_hold(benchmark: ModuleType) -> None:
    """The counts of the cheap items, each in a fresh interpreter.

    This is what makes a cost regression visible without a time: twice the
    calls of ``clone_ring`` on the walk from Alpoege's map fails here on any
    machine. A change meant to alter a count rewrites the reference with
    ``python scripts/benchmark.py --reference``, and the diff shows it.

    Through ``compare``, the function ``--compare`` calls, so that this gate
    and the command line apply one rule.
    """
    import json

    reference = json.loads(benchmark.REFERENCE.read_text(encoding="utf-8"))
    taken = benchmark.record("reference")

    assert sorted(taken["items"]) == sorted(reference["items"])
    assert benchmark.compare(reference, taken) == 0


def test_the_reference_holds_exactly_the_reference_items(benchmark: ModuleType) -> None:
    import json

    reference = json.loads(benchmark.REFERENCE.read_text(encoding="utf-8"))
    marked = {item.name for item in benchmark.ITEMS if item.reference}

    assert set(reference["items"]) == marked
    assert "seconds" not in str(reference) and "header" not in reference


def test_a_changed_count_is_reported(benchmark: ModuleType) -> None:
    """The negative control: one count higher, one missing, one new."""
    old = {"walk": {"clone_ring": 10, "examined": 7}, "only old": {"a": 1}}
    new = {"walk": {"clone_ring": 11, "steps": 7}, "only new": {"b": 2}}

    assert benchmark.differences(old, new) == [
        "walk: clone_ring was 10, is 11",
        "walk: examined was 7, is absent",
        "walk: steps was absent, is 7",
    ]
    assert benchmark.differences(old, old) == []


def record_with(machine: str | None, seconds: float, count: int) -> dict[str, Any]:
    entry: dict[str, Any] = {"counts": {"n": count}, "seconds": seconds}
    header = None if machine is None else {"machine": machine}
    return {"header": header, "items": {"walk": entry}}


def test_times_are_compared_only_on_one_machine(
    benchmark: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """Times are reported and never fail; counts fail."""
    assert benchmark.compare(record_with("a", 1.0, 3), record_with("a", 9.0, 3)) == 0
    assert "1.00 s ->     9.00 s" in capsys.readouterr().out

    assert benchmark.compare(record_with("a", 1.0, 3), record_with("b", 1.0, 3)) == 0
    assert "different machines" in capsys.readouterr().out

    assert benchmark.compare(record_with(None, 0.0, 3), record_with("a", 1.0, 3)) == 0
    assert "has none" in capsys.readouterr().out

    assert benchmark.compare(record_with("a", 1.0, 3), record_with("a", 1.0, 4)) == 1
    assert "1 counts changed" in capsys.readouterr().out


def test_counting_counts_and_puts_everything_back(benchmark: ModuleType) -> None:
    """Every patched reference is restored, so a run leaves the library as it was."""
    import kellermap.context
    import kellermap.polynomial_map
    from kellermap.bcw import BCWStep

    original = kellermap.polynomial_map.clone_ring
    build = BCWStep.__dict__["build"]
    ring = examples.alpoege().ring

    with benchmark.counting() as calls:
        kellermap.polynomial_map.clone_ring(ring)
        kellermap.context.clone_ring(ring)

    assert calls["clone_ring"] == 2
    assert kellermap.polynomial_map.clone_ring is original
    assert kellermap.context.clone_ring is original
    assert BCWStep.__dict__["build"] is build


def test_records_with_no_item_in_common_do_not_agree(
    benchmark: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """Nothing compared is not agreement. The finding of the audit of rc1."""
    old = {"items": {"walk": {"counts": {"n": 1}}}}

    assert benchmark.compare(old, {"items": {}}) == 1
    assert "no count was compared" in capsys.readouterr().out
    assert benchmark.compare(old, {"items": {"other": {"counts": {"n": 100}}}}) == 1
    assert "no count was compared" in capsys.readouterr().out


def test_a_partial_comparison_names_what_it_left_out(
    benchmark: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """The reference against a record of every item: allowed, and said."""
    reference = {"items": {"walk": {"counts": {"n": 1}}}}
    full = {
        "header": {"machine": "a"},
        "items": {
            "walk": {"counts": {"n": 1}, "seconds": 1.0},
            "chain": {"counts": {"m": 2}, "seconds": 2.0},
        },
    }

    assert benchmark.compare(reference, full) == 0
    printed = capsys.readouterr().out
    assert "compared: walk" in printed
    assert "only in the new record: chain" in printed
    assert "counts agree" in printed


def test_the_header_of_a_record_is_taken_before_the_items(
    benchmark: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``started`` is the start. The other finding of the audit of rc1."""
    order: list[str] = []

    def facts() -> dict[str, str]:
        order.append("facts")
        return {"started": "start"}

    def run(name: str) -> dict[str, Any]:
        order.append(name)
        return {"counts": {}, "seconds": 0.0}

    monkeypatch.setattr(benchmark, "facts", facts)
    monkeypatch.setattr(benchmark, "run_isolated", run)
    monkeypatch.setattr(benchmark, "now", lambda: "end")

    taken = benchmark.record("reference")
    names = [item.name for item in benchmark.ITEMS if item.reference]

    assert order == ["facts", *names]
    assert taken["header"] == {"started": "start", "finished": "end"}


def test_common_items_without_counts_do_not_agree(
    benchmark: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """A common name is not a compared count. The finding of the audit of rc2.

    Both records carry ``walk`` and neither has a count in it, alone and beside
    an item with counts that only one record carries.
    """
    empty = {"items": {"walk": {"counts": {}}}}

    assert benchmark.compare(empty, empty) == 1
    assert "no count in either record for walk" in capsys.readouterr().out

    beside = {"items": {"walk": {"counts": {}}, "chain": {"counts": {"n": 5}}}}

    assert benchmark.compare(empty, beside) == 1
    assert "nothing was compared there" in capsys.readouterr().out


def test_one_empty_common_item_fails_beside_a_compared_one(
    benchmark: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """Stricter than the audit asked: ``walk`` would be listed as compared."""
    old = {"items": {"walk": {"counts": {}}, "chain": {"counts": {"n": 5}}}}

    assert benchmark.compare(old, old) == 1
    assert "for walk," in capsys.readouterr().out


def test_a_count_of_zero_is_a_count(
    benchmark: ModuleType, capsys: pytest.CaptureFixture[str]
) -> None:
    """The permitted shape beside the two controls above."""
    zero = {"items": {"walk": {"counts": {"descent": 0}}}}

    assert benchmark.compare(zero, zero) == 0
    printed = capsys.readouterr().out
    assert "compared: walk (1 count)" in printed
    assert "counts agree" in printed

    gone = {"items": {"walk": {"counts": {}}}}

    assert benchmark.compare(zero, gone) == 1
    assert "descent was 0, is absent" in capsys.readouterr().out
