"""What the documentation says about the code is looked up here.

Every audit of this milestone has found contradictions in the documentation,
and every time they were repaired one at a time. The reason that does not
suffice: an obligation is rewritten, and the places that mention it stay as
they are. Nobody falls over them, because nothing recomputes them.

The tests here recompute them. They do not check whether a text is good, which
no test can do. They check whether the claims in it still hold: whether a cited
obligation exists, whether a summary such as ``REV-1 to REV-12`` gives the
actual number, whether a signature in the normative sketch matches the one
built, and whether a formula carries the coefficient ``G`` has had since
BCW-11.

They replace no audit. What they replace is the question of whether all the
places were found this time.

Since 0.4.0rc9 every check stands twice: once over the files of the project and
once over a text with the fault deliberately written into it. Without the
second part there is no telling whether a check establishes anything or merely
happens to pass. The first gap the negative controls found was their own:
``FAMILIES`` left a family out.

This module reads itself as well, because it falls under ``CODE``. An example
of the wrong shape may therefore not stand here verbatim, and the negative
controls assemble their texts.
"""

import importlib.util
import inspect
import re
import sys
from pathlib import Path
from types import ModuleType

import pytest

from kellermap.bcw import BCWStep

ROOT = Path(__file__).resolve().parent.parent
CONTRACTS = (ROOT / "docs" / "contracts.md").read_text(encoding="utf-8")

# The open milestone and the long-term goals stand on the roadmap. The plans of
# released milestones moved to their own page in work package 1 of 0.9, and
# the tables the scripts are held against moved with them.
ROADMAP = ROOT / "docs" / "roadmap.md"
MILESTONES = ROOT / "docs" / "milestones.md"

# ``CONTRIBUTING.md`` stands here because it cites obligations. A stale
# identifier in a guide is the same defect as one in ``contracts.md``, and the
# guide is what a newcomer reads.
PROSE = sorted(
    [
        ROOT / "README.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "AGENTS.md",
        *(ROOT / "docs").glob("*.md"),
    ],
    key=lambda path: path.name,
)
CODE = sorted(
    [
        *(ROOT / "src" / "kellermap").rglob("*.py"),
        *(ROOT / "scripts").glob("*.py"),
        *(ROOT / "tests").glob("*.py"),
    ],
    key=lambda path: path.name,
)

# An identifier such as ``BCW-11`` at the start of an obligation: in bold,
# with a dash after it. Withdrawn ones stay on the page and count, because a
# reference to them is not a defect.
DEFINED = re.compile("^\\*\\*([A-Z]{2,4}-\\d+) \u2014", re.MULTILINE)
CITED = re.compile(r"\b([A-Z]{2,4}-\d+)\b")

# A range ``X-1 to X-n`` counts as a summary of the whole family when one of
# the words of ``CLAIMING_WORD`` stands in the same sentence. The words stand
# here and not additionally in a docstring: two lists diverge as soon as
# somebody extends one of them. Up to 0.4.0rc8 there were two, and they had
# diverged: ``state`` stood in the docstring and not in the expression, and
# ``siehe`` and ``obligations of`` the other way round.
#
# The word boundaries are needed and not ornament: without the leading one,
# ``state`` matches inside ``overstated``, and the expression reported the call
# of a negative control below as a stale range.
CLAIMING_WORD = re.compile(
    r"\b(?:see|siehe|under|state[sd]?|cover(?:s|ed)?|obligations? of)\b",
    re.IGNORECASE,
)

# The range itself. ``\s+`` and not one space: the summaries in the docstrings
# are wrapped at 79 columns, and ``LIN-1 to\nLIN-6`` is one sentence.
WHOLE_FAMILY = re.compile(r"\b([A-Z]{2,4})-1\s+(?:to|bis)\s+([A-Z]{2,4})-(\d+)\b")

# End of sentence: a full stop with whitespace after it, or a blank line. The
# stop in ``docs/contracts.md`` is neither. Up to 0.4.0rc8 the search for the
# signal word ran over a window of forty characters containing no full stop,
# and that file name stood inside it: of eleven summaries in the repository the
# check reached two, and all three docstrings of the form
# "See ``docs/contracts.md``, X-1 to X-n" lay outside.
SENTENCE_END = re.compile(r"\.\s|\n\s*\n")

# ``G`` in the shape ``X... |-> X... - A B``, that is with a *product* after
# the minus and no factor before it. A single quantity is the displacement of a
# ``TranslationStep`` and has no coefficient.
UNWEIGHTED_G = re.compile(
    r"X_?\{?\w*\}?\s*(?:\|--?>|->|\\mapsto|\u2192)\s*X_?\{?\w*\}?\s*-\s*"
    r"(?!coefficient\b|lambda\b|\\lambda\b|c\s+X|c\s*\*)"
    r"[A-Za-z]\w*\s*(?:\*|\s)\s*[A-Za-z]\w*"
)

# The families ``contracts.md`` carries. The list stands here and is not
# derived from the page: it is the promise of which families are checked, and a
# derived list could lose a family without anything showing. The step family
# was missing from it from 0.3 to 0.4.0rc8, and because both filters below
# sieve against ``FAMILIES``, every citation of that family went unchecked in
# that time.
FAMILIES = {
    "BCW",
    "CHC",
    "CHK",
    "CLI",
    "CNJ",
    "COL",
    "DSC",
    "DOM",
    "FAC",
    "FMT",
    "HOM",
    "LIN",
    "MAP",
    "RC",
    "RED",
    "REV",
    "SEA",
    "STEP",
    "SYM",
    "TEX",
    "TRA",
    "UNI",
    "UNT",
    "VAN",
    "WID",
}

# The version number stands in three places: in ``pyproject.toml``, in the
# project status of the README, and as the topmost heading of the changelog.
# The first is the binding one. ``tomllib`` does not exist on 3.10, and this
# one line needs no parser.
DECLARED_VERSION = re.compile(r'^version = "(.+)"$', re.MULTILINE)
README_VERSION = re.compile(r"^Current version: \*\*(.+)\*\*$", re.MULTILINE)
NEWEST_RELEASE = re.compile(r"^## (\S+)$", re.MULTILINE)
CITATION_VERSION = re.compile(r"^version: (\S+)$", re.MULTILINE)

# The version DOI stands in two places. Zenodo reserves it before publication,
# so it was written into both before the archive was built and the record can
# cite itself. The README states it as a Markdown link, where the label and the
# target are two copies of one string; the backreference holds those together
# and the test below holds the pair against ``CITATION.cff``.
#
# The concept DOI is a third number and stands in one place. It is not
# reservable: Zenodo assigns it when the record is published, so it entered
# after the release. ``CITATION.cff`` carries a version and therefore keeps the
# version DOI, which is why nothing compares this one against that file.
CITATION_DOI = re.compile(r"^doi: (\S+)$", re.MULTILINE)
README_DOI = re.compile(r"^DOI: \[(\S+)\]\(https://doi\.org/\1\)\.", re.MULTILINE)
README_CONCEPT_DOI = re.compile(
    r"^Concept DOI: \[(\S+)\]\(https://doi\.org/\1\)\.", re.MULTILINE
)

# A live marker such as ``[0.5]`` closing the bold title of an obligation the
# milestone has not implemented yet. ``AGENTS.md`` says it is removed when the
# milestone closes, and until now nothing said whether it had been.
#
# Closing the title, and not merely written somewhere: the page also talks
# about markers, and a sentence saying that 0.4 carried one is history rather
# than a marker. Those are written in backticks and this does not match them.
MILESTONE_MARKER = re.compile(r"(?<!`)\[(\d+)\.(\d+)\]\*\*")


def obligations() -> dict[str, set[int]]:
    """Return the numbers of every obligation the contract page defines."""
    found: dict[str, set[int]] = {}
    for identifier in DEFINED.findall(CONTRACTS):
        family, number = identifier.rsplit("-", 1)
        found.setdefault(family, set()).add(int(number))

    return found


DEFINITIONS = obligations()


def unknown_citations(text: str) -> set[str]:
    """Return every obligation ``text`` cites that the contract page lacks."""
    found = set()
    for identifier in CITED.findall(text):
        family, number = identifier.rsplit("-", 1)
        if family in FAMILIES and int(number) not in DEFINITIONS[family]:
            found.add(identifier)

    return found


def overstated_ranges(text: str) -> list[str]:
    """Return every range in ``text`` that claims a family and falls short.

    A sentence at a time, so that an enumeration is covered to its end: one
    ``See`` in front of four ranges makes a claim about all four, and a
    pattern anchored at the signal word reaches only the first.
    """
    found = []
    for sentence in SENTENCE_END.split(text):
        if not CLAIMING_WORD.search(sentence):
            continue
        found += [
            f"{first}-1 to {second}-{high}"
            for first, second, high in WHOLE_FAMILY.findall(sentence)
            if first == second
            and first in FAMILIES
            and int(high) != max(DEFINITIONS[first])
        ]

    return found


def unweighted_formulas(text: str) -> list[str]:
    """Return every occurrence of ``G`` in ``text`` written without a factor."""
    return UNWEIGHTED_G.findall(text)


def class_sketch(name: str) -> str:
    """Return the normative code block for ``name`` from the contract page."""
    sketch = CONTRACTS[CONTRACTS.index(f"class {name}") :]

    return sketch[: sketch.index("```")]


def unmentioned_parameters(sketch: str, parameters: set[str]) -> set[str]:
    """Return the parameters of a constructor that ``sketch`` does not name.

    The second form covers ``filtration_level``, which the sketch carries as
    the field ``level``.
    """
    return {
        parameter
        for parameter in parameters
        if parameter not in sketch
        and parameter.replace("filtration_", "") not in sketch
    }


def only_match(pattern: "re.Pattern[str]", path: Path) -> str:
    """Return the one group ``pattern`` finds in ``path``, or fail saying so."""
    found = pattern.findall(path.read_text(encoding="utf-8"))

    assert found, f"{path.name} does not carry {pattern.pattern}"

    return str(found[0])


def releases(path: Path) -> list[str]:
    """Return every release heading of a changelog, newest first."""
    found = NEWEST_RELEASE.findall(path.read_text(encoding="utf-8"))

    assert found, f"{path.name} carries no release heading"

    return [str(name) for name in found]


def formula(arrow: str, subtracted: str) -> str:
    """Build one line of the form ``X_index <arrow> X_index - <subtracted>``.

    Assembled rather than written out. This module is one of the files the
    scan below reads, so a literal example of the wrong form would make the
    module fail its own check.
    """
    return f"X_index {arrow} X_index - {subtracted}"


# --------------------------------------------------------------------------
# Over the files of the project
# --------------------------------------------------------------------------


def test_no_citation_names_a_family_that_does_not_exist() -> None:
    """A citation to an invented family is unchecked, so it is checked here.

    ``CITED`` is filtered against ``FAMILIES`` before the number is compared.
    A citation with a real prefix and an impossible number is therefore
    reported, and one whose prefix belongs to no family at all is skipped. That
    is the wrong way round: the second is the easier mistake to make, because a
    plausible two-letter prefix invented while writing a docstring reads
    exactly like a real one.

    It was made in work package 9 of milestone 0.6. The module docstring of
    ``kellermap.polynomial_map`` cited a family of nine obligations for
    ``PolynomialMap``, and the page has none for it at all. Nothing but reading
    found it, and this test is why it will not need reading twice.

    The examples are described rather than written here, since a citation in
    this docstring is a citation in this repository.
    """
    # Two tokens in the tree have the shape of a citation and are not one.
    # They are named rather than matched by a rule, because a rule loose
    # enough to admit them would admit an invented family as well.
    not_citations = {"UTF-8", "RFC-3629"}

    for path in PROSE + CODE:
        for citation in CITED.findall(path.read_text(encoding="utf-8")):
            if citation in not_citations:
                continue

            family = citation.rsplit("-", 1)[0]

            assert family in FAMILIES, (
                f"{path.name} cites {citation}, and {family} is not a family "
                "docs/contracts.md defines"
            )


def test_the_page_defines_exactly_the_families_that_are_checked() -> None:
    """Equality and not inclusion.

    Written as inclusion, ``contracts.md`` was allowed to carry a family that
    ``FAMILIES`` does not know, and that was exactly the case: the step family
    stood on the page from 0.3 and in no filter. The test ran green, because
    ``FAMILIES <= set(DEFINITIONS)`` is not violated by a missing family. A new
    family now forces this line to be maintained with it.
    """
    assert FAMILIES == set(DEFINITIONS)
    assert all(numbers for numbers in DEFINITIONS.values())


@pytest.mark.parametrize("path", PROSE + CODE, ids=lambda path: path.name)
def test_every_cited_obligation_exists(path: Path) -> None:
    """A reference to an obligation that does not exist is a defect.

    It arises from renumbering and from inventing from memory, and both have
    happened in this milestone.
    """
    unknown = unknown_citations(path.read_text(encoding="utf-8"))

    assert not unknown, f"{path.name} cites {sorted(unknown)}, which do not exist"


@pytest.mark.parametrize("path", PROSE + CODE, ids=lambda path: path.name)
def test_every_open_ended_range_reaches_the_last_obligation(path: Path) -> None:
    """A range that means to name *all* of them has to reach the last.

    Exactly these summaries go stale when an obligation is added: the sentence
    still looks right and is wrong.

    Not every range means to name all of them. ``verify`` checks the first
    seven of the twelve BCW obligations and no more, and that is a statement
    and not an oversight. What is caught is therefore only the ranges whose
    surroundings present them as complete. The words this is recognised by
    stand in ``CLAIMING_WORD``. Whoever means a selection writes it without
    those words, and whoever does not is caught here.
    """
    stale = overstated_ranges(path.read_text(encoding="utf-8"))

    assert not stale, (
        f"{path.name} presents {stale} as the whole family, which now runs to "
        f"{ {family: max(numbers) for family, numbers in DEFINITIONS.items()} }"
    )


def fenced_blocks(path: Path, heading: str) -> list[list[str]]:
    """Return the fenced blocks that follow ``heading`` in ``path``.

    Trailing comments are dropped from each line, because they explain and do
    not run. The blocks end at the next heading of the same level.
    """
    text = path.read_text(encoding="utf-8")
    after = text[text.index(heading) + len(heading) :]
    level = heading.split(" ")[0]
    section = after.split(f"\n{level} ")[0]

    blocks = []
    parts = section.split("```")
    for index in range(1, len(parts), 2):
        blocks.append(
            [
                line.split("#")[0].strip()
                for line in parts[index].splitlines()
                if line.strip()
            ]
        )

    return blocks


def gate_commands() -> list[str]:
    """Return the commands of the quality gate block in ``AGENTS.md``."""
    return fenced_blocks(ROOT / "AGENTS.md", "## Quality gates")[0]


def makefile_targets() -> set[str]:
    """Return every target the Makefile declares."""
    return {
        line.split(":")[0]
        for line in (ROOT / "Makefile").read_text(encoding="utf-8").splitlines()
        if line and not line[0].isspace() and ":" in line and not line.startswith("#")
    }


def makefile_recipes() -> list[str]:
    """Return every command the Makefile runs, without the ``uv run`` prefix."""
    return [
        line.strip().removeprefix("uv run ")
        for line in (ROOT / "Makefile").read_text(encoding="utf-8").splitlines()
        if line.startswith("\t")
    ]


def test_every_gate_of_the_agreements_is_a_command_the_makefile_runs() -> None:
    """Otherwise the list is a wish and the Makefile is the truth.

    A command in the block that no target runs is a gate nobody can fail. The
    comparison ignores the ``uv run`` prefix, which the Makefile carries and
    the prose does not.
    """
    recipes = makefile_recipes()
    unknown = [
        command
        for command in gate_commands()
        if not any(recipe.startswith(command) for recipe in recipes)
    ]

    assert not unknown, f"AGENTS.md names commands no target runs: {unknown}"


def test_the_gates_of_the_contributing_guide_exist() -> None:
    """The same for the guide, which said something the Makefile does not do.

    It stated that ``make check`` runs coverage and that ``make check-full``
    covers it as well. Coverage is a target of its own. The prose is corrected;
    what is checked here is narrower and mechanical: every target it names has
    to exist, and every command in its second block has to be one a target
    runs. A wrong sentence about what a target contains is not caught by this,
    and a reader has to keep noticing those.
    """
    blocks = fenced_blocks(
        ROOT / "CONTRIBUTING.md", "## Before you open a pull request"
    )
    targets = makefile_targets()
    recipes = makefile_recipes()

    named = [line.removeprefix("make ").strip() for line in blocks[0]]
    unknown_targets = [target for target in named if target not in targets]

    assert not unknown_targets, (
        f"CONTRIBUTING.md names no such target: {unknown_targets}"
    )

    unknown_commands = [
        command
        for command in blocks[1]
        if not any(recipe.startswith(command) for recipe in recipes)
    ]

    assert not unknown_commands, (
        f"CONTRIBUTING.md names commands no target runs: {unknown_commands}"
    )


BOOKKEEPING = "python scripts/gate_outcome.py"
"""The first and the last line of both measuring targets.

It opens and reads the record of which scripts did not pass, and it checks
nothing itself. A reader who follows the lists runs the scripts one by one and
sees each outcome directly, so the lists do not name it.
"""


def installs_without(option: str, recipes: list[str]) -> list[str]:
    """Return the commands that install packages and do not carry ``option``."""
    return [
        recipe
        for recipe in recipes
        if "uv pip install " in recipe and f"uv pip install {option} " not in recipe
    ]


def test_every_gate_installs_released_versions_only() -> None:
    """``uv`` can take a release candidate of SymPy beside one of this package.

    An audit of ``0.10.0rc14`` had that with a newer ``uv``, and 14 tests failed
    on the output of a SymPy that was not released.
    """
    recipes = makefile_recipes()
    text = (ROOT / "Makefile").read_text(encoding="utf-8")

    assert "\nSTABLE = --prerelease disallow\n" in text
    assert sum("uv pip install " in recipe for recipe in recipes) == 4
    assert not installs_without("$(STABLE)", recipes)
    assert installs_without("$(STABLE)", ["uv pip install dist/*.whl"])


def target_body(target: str) -> list[str]:
    """Return the lines of one Makefile target, without the ``uv run`` prefix."""
    lines = (ROOT / "Makefile").read_text(encoding="utf-8").splitlines()
    start = next(index for index, line in enumerate(lines) if line == f"{target}:")
    body = []
    for line in lines[start + 1 :]:
        if not line.startswith("\t"):
            break
        body.append(line.strip().removeprefix("uv run "))

    return body


def target_recipes(target: str) -> list[str]:
    """Return the scripts one Makefile target runs.

    The bookkeeping lines are left out, and so is what a line does after its
    script: ``|| echo ...`` records the outcome and is not a command of its own.
    """
    return [
        line.split(" || ")[0]
        for line in target_body(target)
        if not line.startswith(BOOKKEEPING)
    ]


def unrecorded(body: list[str], target: str) -> list[str]:
    """Return the scripts of a target body whose outcome is not recorded."""
    missing = []
    for line in body[1:-1]:
        script = line.split(" || ")[0].split()[1]
        suffix = f' || echo "$$? {Path(script).name}" >> $(RECORD)/{target}'
        if not line.endswith(suffix):
            missing.append(script)
    if not body or body[0] != f"{BOOKKEEPING} {target} --start":
        missing.append("the opening of the record")
    if not body or not body[-1].startswith(f"{BOOKKEEPING} {target} --expect "):
        missing.append("the reading of the record")

    return missing


@pytest.mark.parametrize("target", ["reconstruct", "measure"])
def test_every_script_of_a_measuring_target_is_recorded(target: str) -> None:
    """A script whose outcome is not recorded would be green whatever it did.

    Each script line ends in ``|| echo "$$? name" >> record``. Without the
    suffix a failing script stops the target before the summary, and a script
    that is not checked is not counted. The target opens the record first and
    reads it last.
    """
    missing = unrecorded(target_body(target), target)

    assert not missing, f"make {target} does not record {missing}"


def test_a_script_without_its_record_is_reported() -> None:
    """The negative control: one line without the suffix, one with it."""
    recorded = ' || echo "$$? reconstruct_bcw17.py" >> $(RECORD)/reconstruct'
    body = [
        f"{BOOKKEEPING} reconstruct --start",
        "python scripts/reconstruct_bcw17.py" + recorded,
        "python scripts/reconstruct_alpoege15.py",
        f'{BOOKKEEPING} reconstruct --expect ""',
    ]

    assert unrecorded(body, "reconstruct") == ["scripts/reconstruct_alpoege15.py"]


def test_a_record_that_is_not_opened_is_reported() -> None:
    """The negative control for the first and the last line."""
    recorded = ' || echo "$$? reconstruct_bcw17.py" >> $(RECORD)/reconstruct'
    body = ["python scripts/reconstruct_bcw17.py" + recorded]

    assert unrecorded(body, "reconstruct") == [
        "the opening of the record",
        "the reading of the record",
    ]


@pytest.mark.parametrize("guide", ["AGENTS.md", "CONTRIBUTING.md"])
@pytest.mark.parametrize("target", ["reconstruct", "measure"])
def test_every_command_of_a_measuring_target_is_named(guide: str, target: str) -> None:
    """The direction the other gate tests do not check.

    Those require every command a list names to be one some target runs, so a
    list can lose an entry and stay green. `CONTRIBUTING.md` did: from
    `0.7.0rc11` it did not name `measure_pivot_search.py`, which `make measure`
    runs, and said beneath the list that it was exactly what the target runs.
    An audit of `0.7.0rc12` counted the scripts. A target's arguments are not
    part of the comparison, since the lists name the commands and the Makefile
    passes the budgets.
    """
    if guide == "AGENTS.md":
        listed = gate_commands()
    else:
        listed = fenced_blocks(
            ROOT / "CONTRIBUTING.md", "## Before you open a pull request"
        )[1]
    missing = [
        recipe
        for recipe in target_recipes(target)
        if not any(recipe.startswith(command) for command in listed)
    ]

    assert not missing, f"{guide} does not name what make {target} runs: {missing}"


def test_every_reconstruction_script_is_named_in_the_agreements() -> None:
    """The list went stale exactly here, and quietly.

    ``scripts/reconstruct_alpoege19.py`` has been a gate since 0.4 and
    ``make reconstruct`` has run it since 0.4.0rc9. ``AGENTS.md`` named two of
    the three, and nothing said so.
    """
    listed = " ".join(gate_commands())
    missing = [
        path.name
        for path in sorted((ROOT / "scripts").glob("reconstruct_*.py"))
        if path.name not in listed
    ]

    assert not missing, f"AGENTS.md does not name {missing}"


def test_the_class_sketch_matches_the_constructor() -> None:
    """The normative sketch in ``contracts.md`` against the signature built.

    The field ``coefficient`` was missing there for two release candidates
    after BCW-11 introduced it.
    """
    built = set(inspect.signature(BCWStep.build).parameters) - {"cls", "source"}
    missing = unmentioned_parameters(class_sketch("BCWStep"), built)

    assert not missing, f"the class sketch does not mention {sorted(missing)}"


@pytest.mark.parametrize("path", PROSE + CODE, ids=lambda path: path.name)
def test_no_formula_writes_G_without_its_coefficient(path: Path) -> None:
    """``G`` has scaled the removed product since BCW-11.

    After the change the unweighted formula still stood in four places, and
    three audits found it one after another.
    """
    unweighted = unweighted_formulas(path.read_text(encoding="utf-8"))

    assert not unweighted, f"{path.name} writes G unweighted: {unweighted[:3]}"


def outlived_markers(declared: str, page: str) -> list[str]:
    """Return the milestone markers of ``page`` that ``declared`` has released.

    A marker names a milestone that has no published release. A release
    candidate is not published, so ``0.9.0rc2`` releases nothing of ``[0.9]``
    and ``0.9.0`` releases all of it. The candidate is read as below its
    release, which is the convention agreed when milestone 0.9 opened.
    """
    number, _, candidate = declared.partition("rc")
    major, minor, patch = (int(part) for part in number.split("."))
    released = (major, minor, patch) if not candidate else (major, minor, patch - 1)

    return sorted(
        {
            f"[{marked_major}.{marked_minor}]"
            for marked_major, marked_minor in MILESTONE_MARKER.findall(page)
            if (int(marked_major), int(marked_minor), 0) <= released
        }
    )


def test_no_milestone_marker_outlives_its_milestone() -> None:
    """``AGENTS.md`` says the marker goes with the release of its milestone.

    It said so and nothing checked it. Once ``pyproject.toml`` moves to
    ``0.9.0``, every ``[0.9]`` on this page fails here, which is what makes the
    removal a step somebody has to take rather than one somebody has to
    remember.

    Until milestone 0.9 the marker went at the first release candidate,
    because this test read ``0.8.0rc1`` as ``0.8.0``. An obligation added
    during the candidates then had no marker it could carry. The marker now
    stays until the release, and the controls below hold both sides of that.
    """
    declared = only_match(DECLARED_VERSION, ROOT / "pyproject.toml")
    outlived = outlived_markers(declared, CONTRACTS)

    assert not outlived, f"the page still carries {outlived} at version {declared}"


MARKED = "**LIN-7 \u2014 A marked obligation. [0.9]**"


@pytest.mark.parametrize("declared", ["0.8.0", "0.9.0rc1", "0.9.0rc2"])
def test_a_marker_survives_until_its_release(declared: str) -> None:
    """Every release candidate of 0.9 and everything before it keeps ``[0.9]``."""
    assert outlived_markers(declared, MARKED) == []


@pytest.mark.parametrize("declared", ["0.9.0", "0.9.1", "0.10.0rc1", "1.0.0"])
def test_a_marker_after_its_release_is_found(declared: str) -> None:
    """The release itself, and anything after it, finds ``[0.9]``."""
    assert outlived_markers(declared, MARKED) == ["[0.9]"]


def test_the_contents_and_the_page_are_in_the_same_order() -> None:
    """A section can be inserted in the middle of another one and look fine.

    Two were. `Evaluating and factorizing` and `Conjugation by a diagonal`
    went in between SEA-5 and SEA-6, so SEA-6 to SEA-14 stood under the
    conjugation heading while the contents listed the two sections after the
    untargeted search. Nothing failed: the anchors resolve, every obligation
    is defined exactly once, and the page reads correctly from the top of any
    one section. An audit of `0.7.0rc10` found it by reading.

    The contents entry and the heading are the same string, so this is an
    equality and not a containment. `Contents` heads the list itself and is
    the one heading the list does not carry.
    """
    text = (ROOT / "docs" / "contracts.md").read_text(encoding="utf-8")
    listed = [
        title for title, _ in re.findall(r"^- \[([^\]]+)\]\(#([^)]+)\)$", text, re.M)
    ]
    written = [
        heading
        for heading in re.findall(r"^## (.+)$", text, re.M)
        if heading != "Contents"
    ]

    assert listed == written


def test_every_marker_closes_the_title_of_an_obligation() -> None:
    """A marker on nothing is a marker that will never be removed.

    Removing them at the end of a milestone is a walk down the list of
    obligations, so every one of them has to sit in an obligation's title. A
    marker in running prose would be missed by that walk and outlive the
    milestone in silence.
    """
    stray = [
        paragraph.splitlines()[0][:70]
        for paragraph in CONTRACTS.split("\n\n")
        if MILESTONE_MARKER.search(paragraph)
        and not DEFINED.match(paragraph.replace("\n", " "))
    ]

    assert not stray, f"a milestone marker stands outside an obligation: {stray}"


def test_the_untargeted_figures_appear_on_the_contract_page() -> None:
    """The measurement script and the page hold the same numbers.

    ``scripts/untargeted_space.py`` recomputes the figures the UNT obligations
    rest on and asserts them against a copy it holds. That guards the
    measurement and not the prose: editing a number on the page and not in the
    script would leave both green.

    This closes it from the other side. Every number the script checks has to
    occur in the section, so the two copies cannot drift apart in silence.
    """
    path = ROOT / "scripts" / "untargeted_space.py"
    spec = importlib.util.spec_from_file_location("figures_probe", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    section = CONTRACTS[CONTRACTS.index("## The untargeted search") :]
    section = section[: section.index("\n## ")]
    # Not inside an identifier. ``SEA-14`` carries ``14``, and a plain word
    # boundary matched it, so this passed while the figure it looked for had
    # been edited away.
    missing = [
        figure
        for figure in module.FIGURES
        if not re.search(rf"(?<![\w-]){figure}\b", section)
    ]

    assert not missing, f"the page does not state {missing}"


@pytest.mark.parametrize("path", PROSE, ids=lambda path: path.name)
def test_no_wrapped_line_begins_a_numbered_list_by_accident(path: Path) -> None:
    """A sentence wrapped so that a number lands at the start of a line.

    Markdown then reads ``1. This is`` as the first item of an ordered list and
    breaks the paragraph around it. It happened in the sentence "the two
    derived reductions are over QQ with determinant 1. This is a third
    combination", where the wrap put ``1.`` in the first column of a bullet's
    continuation.

    Nothing else catches it. The text is correct, the line is inside the width
    limit, and only a rendered page shows the fault.

    The rule is not that the numbers count up, which was the first attempt and
    which this file's own lists refuted: a wrapped ``1.`` is a perfectly good
    first item, and a real item may follow an indented paragraph rather than
    another item. The rule is that a list starts after a blank line. An item
    that follows prose directly is a wrapped sentence unless a numbered item is
    already open above it.
    """
    numbered = re.compile(r"^ *\d+\. ")
    previous = ""
    inside = False

    for number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        if numbered.match(line):
            assert not previous.strip() or inside, (
                f"{path.name}:{number} reads as a list item and follows prose "
                "directly; a wrapped sentence looks like this"
            )
            inside = True
        elif line.strip() and not line.startswith(" "):
            inside = False

        previous = line


def load_pipeline() -> ModuleType:
    """Import ``scripts/measure_pipeline.py`` for the tests that read its tables."""
    path = ROOT / "scripts" / "measure_pipeline.py"
    spec = importlib.util.spec_from_file_location("pipeline_tables", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    return module


def pipeline_rows(module: ModuleType) -> list[str]:
    """Return the rows the references page has to carry, as the page writes them."""
    return [
        f"| `{row.name}`, {row.degree_three} | {row.unipotent} "
        f"| {row.homogeneous}, {row.homogeneous_monomials} monomials "
        f"| {row.compressed}, {row.compressed_monomials} "
        f"| {row.quartic}, `P` of {row.quartic_monomials} |"
        for row in module.TABLE
    ]


def carrier_rows(module: ModuleType) -> list[str]:
    """Return the rows the carrier table has to carry, as the page writes them."""
    return [
        f"| `{name}`, `{row.stage}` | {row.dimension} | {row.diagonal_ones} "
        f"| {row.carrier} | {row.dimension - row.carrier} |"
        for name, rows in module.CARRIERS.items()
        for row in rows
    ]


def references_section() -> str:
    """Return the section of the references page the pipeline table stands in."""
    page = (ROOT / "docs" / "references.md").read_text(encoding="utf-8")
    section = page[page.index("## What the pipeline reaches") :]

    return section[: section.index("\n## ", 1)]


def milestone_section(version: str) -> str:
    """Return the section of one milestone, from whichever page holds it.

    It stands on the roadmap while the milestone is open and moves to
    ``docs/milestones.md`` with its release, so both pages are read.
    """
    title = f"# Version {version}\n"
    for page in (ROADMAP, MILESTONES):
        text = page.read_text(encoding="utf-8")
        if title in text:
            section = text[text.index(title) :]
            end = section.find("\n# ", 1)
            return section if end < 0 else section[:end]

    raise AssertionError(f"neither page carries {title.strip()!r}")


def home(module: ModuleType, name: str, older: str) -> str:
    """Return the text that has to carry the figures of one row.

    A row the script names in ``ADDED`` came with a later milestone, and its
    figures stand in that milestone's section. Every other row stands where it
    always stood.
    """
    return milestone_section("0.10") if name in module.ADDED else older


def carrier_section() -> str:
    """Return the work package 1 section of milestone 0.6, without emphasis.

    The table sets the complement of each lift in bold, which is emphasis on
    the page and not part of the figure, so it is taken off before comparing.
    """
    page = MILESTONES.read_text(encoding="utf-8")
    section = page[page.index("### WP 1, and what it found") :]

    return section[: section.index("\n## ")].replace("**", "")


def test_the_pipeline_table_agrees_with_the_measurement_script() -> None:
    """The table on the references page, row by row rather than number by number.

    The test this replaces asked whether every number the script checks
    occurred somewhere in the section. Changing the compressed dimension of
    `spacerat11` from 19 to 20 left it green, because 20 is the compressed
    dimension of `alpoege12` in the next row. The same weakness was found for
    UNT-10 and fixed there with a row check, before the carrier test below was
    written with the weak one; an audit of `0.7.0rc12` found it in that test,
    and this is the table the weak test had been copied from.
    """
    module = load_pipeline()
    section = references_section()
    missing = [
        row
        for row, stated in zip(pipeline_rows(module), module.TABLE, strict=True)
        if row not in home(module, stated.name, section)
    ]

    assert not missing, f"the pages do not carry {missing}"


def test_the_carrier_table_agrees_with_the_measurement_script() -> None:
    """Every cell of the carrier table against the chain it belongs to.

    The complement is what `determinant()` is left with, and SYM-7 rests on
    it. It drifted once without anything noticing, was corrected at
    `0.7.0rc12` with a test that could not see a wrong cell, and an audit of
    that release candidate changed 16 to 17 in one row to show it.
    """
    module = load_pipeline()
    section = carrier_section()
    names = [name for name, rows in module.CARRIERS.items() for _ in rows]
    missing = [
        row
        for row, name in zip(carrier_rows(module), names, strict=True)
        if row not in home(module, name, section)
    ]

    assert not missing, f"the carrier tables do not carry {missing}"


def test_the_complement_of_the_lift_is_stated_beside_the_table() -> None:
    """The one carrier figure that stands in prose, where a row check misses it."""
    figure = load_pipeline().LIFT_COMPLEMENT_MONOMIALS

    assert re.search(rf"(?<![\w-]){figure}\b", carrier_section())


def laplacian_rows(pipeline: ModuleType, reconstruction: ModuleType) -> list[str]:
    """Return the rows of the Laplacian table, as the roadmap writes them.

    The first row comes from the reconstruction, which does not use the
    library, and the others from the pipeline script, which does.
    """

    def spaced(number: int) -> str:
        return f"{number:,}".replace(",", " ")

    rows = [
        f"| `prellberg40` | 40 | {reconstruction.MONOMIALS} "
        f"| {spaced(reconstruction.SQUARE_MONOMIALS)} "
        f"| {spaced(reconstruction.LAPLACIAN_MONOMIALS)} |"
    ]
    for row in pipeline.TABLE:
        stated = pipeline.LAPLACIANS[row.name]
        rows.append(
            f"| `{row.name}` | {row.quartic} | {row.quartic_monomials} "
            f"| {spaced(stated.square)} | {spaced(stated.once)} |"
        )

    return rows


def laplacian_section() -> str:
    """Return the section of milestone 0.8 that holds the Laplacian table."""
    page = MILESTONES.read_text(encoding="utf-8")
    section = page[page.index("# Version 0.8") :]
    section = section[section.index("## A first measurement") :]

    return section[: section.index("\n## ")]


def load_reconstruction() -> ModuleType:
    """Import ``scripts/reconstruct_prellberg40.py`` for its constants."""
    path = ROOT / "scripts" / "reconstruct_prellberg40.py"
    spec = importlib.util.spec_from_file_location("prellberg_constants", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    return module


def test_the_laplacian_table_agrees_with_the_two_scripts() -> None:
    """Every row of the table milestone 0.8 measured, against its script.

    Row by row, for the reason the pipeline test gives above: 40 is the
    dimension of two of the four forms, so a number found anywhere in the
    section proves nothing about the row it belongs to.
    """
    module = load_pipeline()
    section = laplacian_section()
    rows = laplacian_rows(module, load_reconstruction())
    names = ["prellberg40", *(row.name for row in module.TABLE)]
    missing = [
        row
        for row, name in zip(rows, names, strict=True)
        if row not in home(module, name, section)
    ]

    assert not missing, f"the pages do not carry {missing}"


def test_a_changed_laplacian_row_is_found() -> None:
    """The negative control: the same section with one count changed."""
    module = load_pipeline()
    section = laplacian_section().replace("| 8 999 |", "| 8 998 |")
    names = ["prellberg40", *(row.name for row in module.TABLE)]
    rows = [
        row
        for row, name in zip(
            laplacian_rows(module, load_reconstruction()), names, strict=True
        )
        if name not in module.ADDED
    ]

    assert [row for row in rows if row not in section] == [rows[1]]


def test_the_pivot_search_table_agrees_with_the_measurement_script() -> None:
    """The residue-ring rows of FAC-2's measurement, against the script.

    The same shape as the two tables above, found while fixing them: this
    script closed with "Every part agrees with docs/roadmap.md" and compared
    nothing with that page. The counts are the orders of `GL_2(Z/nZ)`, so the
    script now checks what it enumerates against them and this checks them
    against the table, with the refusals at zero, which is what the table
    claims.
    """
    path = ROOT / "scripts" / "measure_pivot_search.py"
    spec = importlib.util.spec_from_file_location("pivot_tables", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    page = MILESTONES.read_text(encoding="utf-8")
    section = page[page.index("## What the pivot search reaches") :]
    section = section[: section.index("\n## ", 1)]
    expected = [
        f"| invertible `2x2` over `Z/{modulus}` | {count} | 0 |"
        for modulus, count in module.INVERTIBLE.items()
    ]
    expected.append(f"| all six | {sum(module.INVERTIBLE.values())} | 0 |")
    missing = [row for row in expected if row not in section]

    assert not missing, f"the pivot-search table does not carry {missing}"


@pytest.mark.parametrize(
    ("rows", "section", "old", "new"),
    [
        (
            "carrier",
            "carrier",
            "| `spacerat11`, `UnipotentStep` | 22 | 20 | 16 | 6 |",
            "| `spacerat11`, `UnipotentStep` | 22 | 20 | 17 | 6 |",
        ),
        (
            "pipeline",
            "references",
            "| `spacerat11`, 11 | 22 | 23, 60 monomials | 19, 56 |",
            "| `spacerat11`, 11 | 22 | 23, 60 monomials | 20, 56 |",
        ),
    ],
)
def test_a_wrong_cell_is_caught(rows: str, section: str, old: str, new: str) -> None:
    """The negative control, with the two mutations that went through before.

    Each one changes a single cell to a value that occurs elsewhere in the
    same table, which is the case a search for the number cannot see.
    """
    module = load_pipeline()
    expected = carrier_rows(module) if rows == "carrier" else pipeline_rows(module)
    text = carrier_section() if section == "carrier" else references_section()

    assert old in text
    mutated = text.replace(old, new)

    assert [row for row in expected if row not in mutated]


@pytest.mark.parametrize(
    ("table", "old", "new"),
    [
        (
            "pipeline",
            "| `securityqq10`, 10 | 20 | 21, 67 monomials | 18, 60 |",
            "| `securityqq10`, 10 | 20 | 21, 67 monomials | 20, 60 |",
        ),
        (
            "carrier",
            "| `securityqq10`, `UnipotentStep` | 20 | 16 | 14 | 6 |",
            "| `securityqq10`, `UnipotentStep` | 20 | 16 | 15 | 6 |",
        ),
        (
            "laplacian",
            "| `securityqq10` | 36 | 408 | 60 961 | 9 334 |",
            "| `securityqq10` | 36 | 408 | 60 961 | 9 333 |",
        ),
    ],
)
def test_a_wrong_cell_of_an_added_row_is_caught(table: str, old: str, new: str) -> None:
    """The negative control for the rows that stand in a later milestone.

    One cell of each table in the section of milestone 0.10 is changed. The
    row has to go missing from that section, and the older section must not
    make up for it.
    """
    module = load_pipeline()
    if table == "pipeline":
        expected, older = pipeline_rows(module), references_section()
    elif table == "carrier":
        expected, older = carrier_rows(module), carrier_section()
    else:
        expected = laplacian_rows(module, load_reconstruction())
        older = laplacian_section()

    (row,) = [row for row in expected if row.startswith(old)]
    section = milestone_section("0.10")

    assert row in section
    assert row not in section.replace(old, new)
    assert row not in older


def test_the_order_table_agrees_with_the_measurement_script() -> None:
    """The table of UNT-10, row by row rather than number by number.

    ``test_the_untargeted_figures_appear_on_the_contract_page`` requires every
    number the script checks to occur in the section, and that is too weak
    here: changing 14 to 15 in one row left it green, because 15 occurs
    elsewhere. A row is a label and a pair, so the pair is checked against the
    label.
    """
    path = ROOT / "scripts" / "untargeted_space.py"
    spec = importlib.util.spec_from_file_location("orders_probe", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    section = CONTRACTS[CONTRACTS.index("**UNT-10") :]
    section = section[: section.index("**UNT-11")]
    missing = [
        label
        for label, (steps, dimension) in module.ALPOEGE_ORDERS.items()
        if f"| {label} | {steps}, {dimension} " not in section
    ]

    assert not missing, f"the table does not carry the rows for {missing}"


def test_the_four_places_that_carry_the_version_agree() -> None:
    """``pyproject.toml``, the README status, the top heading, ``CITATION.cff``.

    Four copies of one number, maintained by hand, and up to 0.4.0rc8 nothing
    compared them. ``pyproject.toml`` is the binding one and the others have to
    follow it.

    The citation file joined them when the Zenodo deposit was prepared. It
    could have been written without a version, which is valid CFF, and that
    would have been one number less to keep in step; a citation that does not
    say which version it is worth is worth less, so it carries one and this
    test carries it too.
    """
    declared = only_match(DECLARED_VERSION, ROOT / "pyproject.toml")

    assert only_match(README_VERSION, ROOT / "README.md") == declared
    assert only_match(NEWEST_RELEASE, ROOT / "CHANGELOG.md") == declared
    assert only_match(CITATION_VERSION, ROOT / "CITATION.cff") == declared


def test_the_two_places_that_carry_the_doi_agree() -> None:
    """``CITATION.cff`` and the project status of the README.

    ``docs/deposit.md`` expected this to be a fifth number joining the four
    above, written after the deposit. Zenodo reserves a DOI before
    publication, so it was written before the archive was built instead, and
    the archive carries the DOI of the record it goes into.

    It is not a fifth number in that test. A version and a DOI do not have to
    agree with each other, only with themselves, and comparing them in one
    place would say they do.

    This is the version DOI. The concept DOI resolves to the newest version
    and is checked below; it is a different number and has to stay one.
    """
    reserved = only_match(CITATION_DOI, ROOT / "CITATION.cff")

    assert only_match(README_DOI, ROOT / "README.md") == reserved


def test_the_concept_doi_is_not_the_version_doi() -> None:
    """Two DOIs on one page, and the wrong one is easy to paste twice.

    Zenodo assigns the concept DOI at publication, so it could not be written
    beside the version DOI before the release and had to be added afterwards,
    from a browser, by hand. The two differ in one digit.

    Nothing here can say that the number resolves to this project. What it can
    say is that two entries claiming to be different numbers are two numbers,
    and that each Markdown link agrees with its own label.
    """
    version = only_match(README_DOI, ROOT / "README.md")
    concept = only_match(README_CONCEPT_DOI, ROOT / "README.md")

    assert concept != version


def test_no_release_appears_twice_in_the_changelog() -> None:
    """Comparing the version does not suffice when it stands there twice.

    In 0.4.0rc9 the heading ``## 0.4.0rc9`` stood on the page twice: a first
    section with the findings made internally and a second that merged them
    with the audit findings. The comparison above stayed green, because it
    takes the first heading it finds. An external audit saw it.
    """
    headings = releases(ROOT / "CHANGELOG.md")

    assert headings[0] == only_match(DECLARED_VERSION, ROOT / "pyproject.toml")
    assert len(headings) == len(set(headings)), (
        f"these releases appear more than once: "
        f"{sorted({name for name in headings if headings.count(name) > 1})}"
    )


# --------------------------------------------------------------------------
# The negative controls
#
# Each checks that the check above it fires when the fault is there, and that
# it leaves the permitted shape alone. A check without a negative control can
# be empty without anybody noticing.
# --------------------------------------------------------------------------


@pytest.mark.parametrize("family", sorted(FAMILIES))
def test_an_invented_obligation_is_caught_in_every_family(family: str) -> None:
    """In every one of them, and not only in those that came to mind.

    An invented number of the step family went through this gate up to
    0.4.0rc8, because the family did not stand in ``FAMILIES``. Parametrising
    over the families makes leaving a single one out impossible.
    """
    invented = f"{family}-99"

    assert 99 not in DEFINITIONS[family]
    assert unknown_citations(f"See {invented} for the rest.") == {invented}


@pytest.mark.parametrize("family", sorted(FAMILIES))
def test_a_real_obligation_is_not_caught(family: str) -> None:
    """Otherwise the check would find everything and establish nothing."""
    real = f"{family}-{min(DEFINITIONS[family])}"

    assert not unknown_citations(f"See {real} for the rest.")


def test_an_identifier_outside_the_families_is_not_examined() -> None:
    """An obligation looks different from an encoding or a standard."""
    assert not unknown_citations("Encoded as UTF-8, and see RFC-3629.")


@pytest.mark.parametrize("family", sorted(FAMILIES))
def test_a_range_that_stops_short_is_caught(family: str) -> None:
    """The case an addition of obligations produces."""
    last = max(DEFINITIONS[family])
    short = f"See {family}-1 to {family}-{last - 1}."

    assert overstated_ranges(short) == [f"{family}-1 to {family}-{last - 1}"]
    assert not overstated_ranges(f"See {family}-1 to {family}-{last}.")


def test_a_range_without_a_claiming_word_is_left_alone() -> None:
    """A selection is allowed and is to stay allowed.

    ``verify`` checks seven of the twelve BCW obligations, and a sentence about
    that is a statement and not a stale range.
    """
    last = max(DEFINITIONS["BCW"])

    assert not overstated_ranges(f"Check BCW-1 to BCW-{last - 5} and no more.")


def test_the_claiming_words_of_both_languages_are_recognised() -> None:
    """The expression carries both, and both occur in the repository."""
    short = max(DEFINITIONS["REV"]) - 1

    for phrasing in (
        f"See REV-1 to REV-{short}",
        f"Siehe REV-1 bis REV-{short}",
        f"under REV-1 to REV-{short}",
        f"It states REV-1 to REV-{short}",
        f"which covers REV-1 to REV-{short}",
        f"the obligations of REV-1 to REV-{short}",
    ):
        assert overstated_ranges(phrasing), phrasing


def test_a_file_name_between_the_word_and_the_range_does_not_hide_it() -> None:
    """The sentence the summaries of the source files stand in.

    ``docs/contracts.md`` carries two full stops, and a window without full
    stops ended before them. Three docstrings went unchecked that way.
    """
    short = max(DEFINITIONS["REV"]) - 1
    sentence = f"See ``docs/contracts.md``, REV-1 to REV-{short}, for the rest."

    assert overstated_ranges(sentence) == [f"REV-1 to REV-{short}"]


def test_an_enumeration_is_covered_to_its_end() -> None:
    """One signal word before four ranges says something about all four.

    ``reduction.py`` carries exactly one such enumeration. An expression
    anchored at the signal word reaches the first range of it.
    """
    last = max(DEFINITIONS["RED"])
    sentence = (
        f"See the obligations, STEP-1 to STEP-{max(DEFINITIONS['STEP'])}, "
        f"LIN-1 to LIN-{max(DEFINITIONS['LIN'])} and RED-1 to RED-{last - 1}."
    )

    assert overstated_ranges(sentence) == [f"RED-1 to RED-{last - 1}"]


def test_a_range_wrapped_across_a_line_is_still_one_range() -> None:
    """The docstrings are wrapped at 79 columns, in the middle of a range."""
    short = max(DEFINITIONS["LIN"]) - 1

    assert overstated_ranges(f"See LIN-1 to\n    LIN-{short}.") == [
        f"LIN-1 to LIN-{short}"
    ]


def test_a_claiming_word_in_another_sentence_does_not_reach_over() -> None:
    """Otherwise a single ``see`` colours a whole file."""
    short = max(DEFINITIONS["SEA"]) - 1

    assert not overstated_ranges(f"See the page. Here SEA-1 to SEA-{short} is meant.")


def test_a_claiming_word_inside_another_word_does_not_count() -> None:
    """The word boundary in the expression, with the case that forced it.

    ``overstated`` contains ``state``. Without the leading word boundary the
    expression reported the call of a negative control as a finding, and the
    module fell over its own check.
    """
    short = max(DEFINITIONS["REV"]) - 1

    assert not overstated_ranges(f"overstated_ranges REV-1 to REV-{short}")
    assert not overstated_ranges(f"understood REV-1 to REV-{short}")


def test_an_unweighted_G_is_caught() -> None:  # noqa: N802
    """The shape three audits found one after another."""
    assert unweighted_formulas(formula("|-->", "A * B"))
    assert unweighted_formulas(formula("->", "P Q"))
    assert unweighted_formulas(formula("\u2192", "P*Q"))


def test_a_weighted_G_is_not_caught() -> None:  # noqa: N802
    """The two ways of writing it that the repository uses."""
    assert not unweighted_formulas(formula("|-->", "coefficient * A * B"))
    assert not unweighted_formulas(formula("|->", "c X_u X_v"))


def test_a_translation_is_not_a_G() -> None:  # noqa: N802
    """A single quantity after the minus is the displacement.

    ``TranslationStep`` displaces by a constant, and that carries no
    coefficient. If the expression found it, TRA-1 could no longer be written
    down.
    """
    assert not unweighted_formulas(formula("|->", "c_index"))
    assert not unweighted_formulas(formula("|->", "shift"))


def test_a_missing_field_in_the_class_sketch_is_caught() -> None:
    """The case from the end of 0.4: BCW-11 came and the sketch lacked the field."""
    assert unmentioned_parameters("class BCWStep: source target", {"coefficient"})
    assert not unmentioned_parameters("class BCWStep: coefficient", {"coefficient"})


def test_the_sketch_carries_the_filtration_level_as_level() -> None:
    """The second spelling is a promise and not a lucky hit."""
    assert not unmentioned_parameters("level: int", {"filtration_level"})
    assert unmentioned_parameters("level: int", {"coefficient"})


def test_each_version_pattern_reads_its_own_file_and_not_another() -> None:
    """The three expressions must not find the same line.

    If ``README_VERSION`` found nothing and the comparison still gave a result,
    the check above would be empty.
    """
    assert DECLARED_VERSION.findall('version = "9.9.9"\nother = "1"') == ["9.9.9"]
    assert not DECLARED_VERSION.findall('python_version = "3.10"')
    assert README_VERSION.findall("Current version: **9.9.9**") == ["9.9.9"]
    assert NEWEST_RELEASE.findall("## 9.9.9\n\n## 9.9.8") == ["9.9.9", "9.9.8"]


def test_a_changelog_with_one_release_twice_is_caught(tmp_path: Path) -> None:
    """The control for the check that would have found the case of 0.4.0rc9."""
    doubled = tmp_path / "CHANGELOG.md"
    doubled.write_text("## 9.9.9\n\nfirst\n\n## 9.9.9\n\nsecond\n", encoding="utf-8")
    single = tmp_path / "single.md"
    single.write_text("## 9.9.9\n\n## 9.9.8\n", encoding="utf-8")

    names = releases(doubled)

    assert names == ["9.9.9", "9.9.9"]
    assert len(names) != len(set(names))

    other = releases(single)

    assert other == ["9.9.9", "9.9.8"]
    assert len(other) == len(set(other))


def test_a_changelog_without_a_release_heading_fails_loudly(tmp_path: Path) -> None:
    """Otherwise both checks above run against an empty list."""
    empty = tmp_path / "CHANGELOG.md"
    empty.write_text("# Changelog\n\nNotable changes per release.\n", encoding="utf-8")

    with pytest.raises(AssertionError, match="no release heading"):
        releases(empty)


def test_a_version_pattern_that_finds_nothing_fails_loudly(tmp_path: Path) -> None:
    """And not silently, because the comparison would then run against an
    empty list."""
    empty = tmp_path / "pyproject.toml"
    empty.write_text("[project]\n", encoding="utf-8")

    with pytest.raises(AssertionError):
        only_match(DECLARED_VERSION, empty)


def test_a_doi_whose_link_and_label_disagree_is_not_read(tmp_path: Path) -> None:
    """The control for the backreference in ``README_DOI``.

    A Markdown link states the DOI twice, and a README edited by hand can end
    up with one new and one old. Without the backreference the pattern would
    read the label, the comparison with ``CITATION.cff`` would pass, and the
    link would still resolve to the wrong record.
    """
    readme = tmp_path / "README.md"
    readme.write_text(
        "DOI: [10.5281/zenodo.22299353](https://doi.org/10.5281/zenodo.1).\n",
        encoding="utf-8",
    )

    with pytest.raises(AssertionError):
        only_match(README_DOI, readme)


def repeated_titles(text: str) -> list[str]:
    """Return every top-level heading that occurs more than once in ``text``.

    Lines inside fenced blocks are skipped, since a ``#`` there is a comment.
    """
    seen: dict[str, int] = {}
    fenced = False
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("# "):
            seen[line] = seen.get(line, 0) + 1

    return [title for title, count in seen.items() if count > 1]


def test_every_milestone_of_the_roadmap_appears_once() -> None:
    """A repeated section is a copy, and a copy is invisible to every other test.

    Work package 1 of milestone 0.8 delivered a roadmap in which about 1 800
    lines stood twice: a replacement had found the end of the section it was
    replacing in an earlier milestone. Every table in both copies was correct,
    so every gate passed, and the maintainer found it by reading.

    Since work package 1 of 0.9 the milestones stand on two pages. A milestone
    copied to the second page and left on the first is the same defect, so the
    two pages are read as one.
    """
    page = MILESTONES.read_text(encoding="utf-8") + ROADMAP.read_text(encoding="utf-8")

    assert not repeated_titles(page), (
        f"repeated across the two pages: {repeated_titles(page)}"
    )


def milestones_on(page: Path) -> list[tuple[int, int]]:
    """Return the versions of the milestone sections of ``page``, in order."""
    versions = []
    for line in page.read_text(encoding="utf-8").splitlines():
        if line.startswith("# Version "):
            major, minor = line.split()[2].split(".")
            versions.append((int(major), int(minor)))

    return versions


def open_milestone(declared: str) -> tuple[int, int]:
    """Return the milestone a declared version is working towards.

    ``0.8.0`` is released, so the work after it is 0.9. ``0.9.0rc2`` is not,
    so the work is still 0.9.
    """
    number, _, candidate = declared.partition("rc")
    major, minor, _ = (int(part) for part in number.split("."))

    return (major, minor) if candidate else (major, minor + 1)


def test_every_milestone_stands_on_the_page_its_state_asks_for() -> None:
    """Released milestones on one page, the open one on the other, none lost.

    The repetition test above cannot see a milestone that went missing, and a
    move between two pages is where one could. A milestone moves in its release
    commit: once ``pyproject.toml`` carries ``0.9.0``, the section of 0.9 has to
    stand on ``docs/milestones.md``.
    """
    declared = only_match(DECLARED_VERSION, ROOT / "pyproject.toml")
    current = open_milestone(declared)

    assert milestones_on(MILESTONES) == [(0, minor) for minor in range(1, current[1])]
    assert all(version >= current for version in milestones_on(ROADMAP))


@pytest.mark.parametrize(
    ("declared", "expected"),
    [("0.8.0", (0, 9)), ("0.9.0rc1", (0, 9)), ("0.9.0rc3", (0, 9)), ("0.9.0", (0, 10))],
)
def test_the_open_milestone_follows_the_declared_version(
    declared: str, expected: tuple[int, int]
) -> None:
    """A candidate works towards its own release, and a release towards the next."""
    assert open_milestone(declared) == expected


def test_a_repeated_milestone_is_found() -> None:
    """The negative control: a page with one section twice, and a fenced ``#``."""
    page = "\n".join(
        [
            "# Version 0.7",
            "text",
            "```",
            "# a comment in a block",
            "# a comment in a block",
            "```",
            "# Version 0.8",
            "# Version 0.7",
        ]
    )

    assert repeated_titles(page) == ["# Version 0.7"]


# ----------------------------------------------------------------------
# One home for a figure
# ----------------------------------------------------------------------

# A figure of three or more digits, written plainly or in groups of three
# separated by a space, as this repository writes 8 630. A version number, an
# arXiv identifier and the digits of a DOI touch a dot and are not figures. A
# page of a paper, written ``p. 303``, is a citation, and a percentage is the
# coverage threshold more often than a measurement. Four-digit years are left
# out as well, since a date in a table and a date in the changelog are not a
# copy of a measurement.
LARGE_FIGURE = re.compile(
    r"(?<![\d.])(?<!p\. )(?:\d{1,3}(?: \d{3})+|\d{3,})(?![\d.])(?! per cent|%)"
)
YEAR = re.compile(r"(?:19|20)\d\d")
RELEASE_HEADING = re.compile(r"^## (\d+)\.(\d+)\.\S*$", re.MULTILINE)


def large_figures(text: str) -> set[str]:
    """Return the figures of ``text`` that are large enough to be checked."""
    return {
        figure for figure in LARGE_FIGURE.findall(text) if not YEAR.fullmatch(figure)
    }


def table_figures() -> set[str]:
    """Return the large figures that a table in ``docs/`` holds."""
    figures: set[str] = set()
    for path in sorted((ROOT / "docs").glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("|"):
                figures |= large_figures(line)

    return figures


def figures_repeated_in_changelog(
    changelog: str, tables: set[str], since: tuple[int, int]
) -> dict[str, list[str]]:
    """Return, per entry from ``since`` on, the table figures the entry repeats."""
    headings = list(RELEASE_HEADING.finditer(changelog))
    repeated: dict[str, list[str]] = {}
    for index, heading in enumerate(headings):
        if (int(heading[1]), int(heading[2])) < since:
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else None
        found = sorted(large_figures(changelog[heading.end() : end]) & tables)
        if found:
            repeated[heading[0][3:]] = found

    return repeated


def test_the_changelog_repeats_no_figure_a_table_holds() -> None:
    """``AGENTS.md``, "Where a statement lives": a figure has one home.

    The rule holds for every figure. This test holds the large ones, which are
    the ones a reader copies and the ones that went stale before. Entries before
    0.9 were written under the old practice and stay as they were released.
    """
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    assert figures_repeated_in_changelog(changelog, table_figures(), (0, 9)) == {}


def test_a_figure_repeated_in_the_changelog_is_found() -> None:
    """The negative control, on the real entry of 0.8, which predates the rule.

    That entry repeats the count of the Laplacian table. Read as if the rule
    had held then, it has to be reported.
    """
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    repeated = figures_repeated_in_changelog(changelog, table_figures(), (0, 8))

    assert "8 630" in repeated["0.8.0"]


def test_a_version_an_identifier_and_a_year_are_not_figures() -> None:
    """The cases the pattern leaves out on purpose, and one it must keep."""
    text = (
        "0.9.0, arXiv:2608.12543v3, 10.5281/zenodo.23295965, 2026, p. 303, "
        "100 per cent, 100%, 3 369 739 and 440"
    )

    assert large_figures(text) == {"3 369 739", "440"}
