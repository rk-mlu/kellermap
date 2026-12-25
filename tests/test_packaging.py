"""What the source archive ships, and what it does not.

Until 0.4.0rc15 the content of the sdist depended on the state of the working
directory. ``pyproject.toml`` listed what was not to be shipped, and a list of
exclusions cannot be completed against names nobody has chosen yet. An
environment named ``.venv314`` stood in none of the three lists,
``pyproject.toml``, ``.gitignore`` and the Makefile, and ``uv build`` failed
with "Invalid tar file", because a virtual environment contains absolute
symlinks. An external audit built it.

Since then it is a positive list. What is not in it is not shipped.

Two environments are laid down, and the difference between them is the point.
``.venv314`` is the reported name, which ``.gitignore`` has covered as well
since 0.4.0rc15, and the build tool reads ``.gitignore``. A test with that
environment alone could therefore be green without the positive list doing
anything. ``venv314`` without the dot is covered by no ignore list. It alone
decides whether the list in ``pyproject.toml`` holds, and against the old list
of exclusions it demonstrably ships and breaks the build.

The build really runs, and it runs in full. ``uv build --sdist`` alone would
not have shown the reported error: it arises when the archive is unpacked for
the wheel build and not when it is packed.

Two builds together cost a fraction of the suite, so none of this sits behind a
slow marker. A packaging defect should surface on the day it is introduced and
not in the nightly chain.
"""

import io
import shutil
import subprocess
import tarfile
import zipfile
from collections.abc import Iterator
from fnmatch import fnmatch
from pathlib import Path

import pytest

from .test_certificate import CERTIFICATES, SMALL_TEXT, is_certificate
from .test_latex import is_view

ROOT = Path(__file__).resolve().parent.parent

# What the archive is to carry at the top. The build tool produces ``PKG-INFO``
# itself, which is why it does not stand in ``pyproject.toml``.
SHIPPED = {
    "PKG-INFO",
    "src",
    "tests",
    "docs",
    "scripts",
    ".github",
    "AGENTS.md",
    "CHANGELOG.md",
    "CITATION.cff",
    "CONTRIBUTING.md",
    "LICENSE",
    "Makefile",
    "README.md",
    "pyproject.toml",
    "uv.lock",
    ".gitignore",
    ".gitattributes",
    ".python-version",
}

AT_THE_TOP = (
    ".git",
    ".venv*",
    "venv*",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".coverage*",
    "htmlcov",
    "dist",
    "build",
    "build_env",
    "min_env",
    "sdist_env",
    "sdist_tree",
    "sdist_build",
)
"""What the copy of the repository leaves out, at its top only.

Until work package 6.2 of milestone 0.10 these were patterns of
``shutil.ignore_patterns``, which hold at every level. A file ``docs/dist``
was then dropped from the copy before the build, so no test of the archive
could see it, while a build of the tree ships it. Finding 2 of the audit of
``0.10.0rc1``.
"""

EVERYWHERE = ("__pycache__", "*.egg-info")
"""What the copy leaves out at every level. The archive excludes it as well."""


def LEAVE_OUT(directory: str, names: list[str]) -> set[str]:  # noqa: N802
    """The ``ignore`` of ``shutil.copytree`` for a copy of the repository."""
    patterns = EVERYWHERE + (AT_THE_TOP if Path(directory) == ROOT else ())

    return {name for name in names if any(fnmatch(name, p) for p in patterns)}


def test_the_copy_keeps_a_file_named_like_a_build_directory() -> None:
    """The control: below the top, a name of ``AT_THE_TOP`` is copied."""
    assert LEAVE_OUT(str(ROOT / "docs"), ["dist", "build", "notes.md"]) == set()
    assert LEAVE_OUT(str(ROOT), ["dist", "docs", "__pycache__"]) == {
        "dist",
        "__pycache__",
    }


def fake_environment(root: Path, name: str) -> None:
    """Lay down what makes a virtual environment break a tar file.

    Not a real environment. An absolute symlink to a path that exists is the
    whole of it, plus the ``.gitignore`` that ``uv venv`` leaves behind, which
    is the second thing that leaked. Building one for real would tie this test
    to an interpreter being installed on the machine that runs it.
    """
    (root / name / "bin").mkdir(parents=True)
    (root / name / "pyvenv.cfg").write_text("home = /usr/bin\n", encoding="utf-8")
    (root / name / ".gitignore").write_text("*\n", encoding="utf-8")
    (root / name / "bin" / "python").symlink_to("/usr/bin/python3.14")


def build(uv: str, copy: Path) -> subprocess.CompletedProcess[str]:
    """Run a full build in ``copy``: the archive, and the wheel built from it."""
    return subprocess.run(  # noqa: S603
        [uv, "build"],
        cwd=copy,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture(scope="module")
def uv() -> str:
    found = shutil.which("uv")

    if found is None:  # pragma: no cover - present in every project setup
        pytest.skip("uv is not on PATH; this gate needs the builder")

    return found


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A copy of the repository with two stray environments beside it."""
    copy = tmp_path_factory.mktemp("packaging") / "project"
    shutil.copytree(ROOT, copy, ignore=LEAVE_OUT)
    fake_environment(copy, ".venv314")
    fake_environment(copy, "venv314")

    return copy


@pytest.fixture(scope="module")
def archive(uv: str, project: Path) -> Iterator[tarfile.TarFile]:
    finished = build(uv, project)

    assert finished.returncode == 0, finished.stderr

    built = sorted((project / "dist").glob("*.tar.gz"))

    assert len(built) == 1, built

    with tarfile.open(built[0]) as opened:
        yield opened


def entries(archive: tarfile.TarFile) -> list[str]:
    """Return every path in the archive, with the version directory stripped."""
    return [name.split("/", 1)[1] for name in archive.getnames() if "/" in name]


def test_a_stray_environment_does_not_break_the_build(
    archive: tarfile.TarFile,
) -> None:
    """The reported error.

    That the fixture delivered an archive at all is the statement. The test
    stands here so that a failure is called by its name.
    """
    assert archive.getnames()


def test_nothing_from_an_environment_ships(archive: tarfile.TarFile) -> None:
    """And not a single file out of either of them.

    The first attempt repaired the build and shipped ``.venv314/.gitignore``
    all the same: without a leading slash a pattern of the positive list holds
    at every level, and ``uv venv`` places such a file in every environment.
    What is checked is therefore the content and not the return value.
    """
    inside = [name for name in entries(archive) if "venv" in name]

    assert not inside, inside


def test_the_archive_carries_exactly_what_is_promised(
    archive: tarfile.TarFile,
) -> None:
    """The negative control for the positive list.

    A positive list can also fail by shipping too little, and an archive
    without content contains no environment either. The test above alone would
    be satisfied by that.
    """
    top = {name.split("/", 1)[0] for name in entries(archive)}

    assert top == SHIPPED


def test_the_sources_and_the_fixed_data_are_where_they_belong(
    archive: tarfile.TarFile,
) -> None:
    """Samples in depth, in both directions."""
    inside = set(entries(archive))

    assert "src/kellermap/__init__.py" in inside
    assert "src/kellermap/py.typed" in inside
    assert "src/kellermap_check/__init__.py" in inside
    assert "src/kellermap_check/py.typed" in inside
    assert "tests/test_packaging.py" in inside
    assert "docs/contracts.md" in inside

    # Mathematics from another source, licence not establishable; see
    # pyproject.toml.
    assert "tests/data.py" not in inside

    assert not [name for name in inside if "__pycache__" in name]


def test_the_wheel_carries_the_library_and_the_checker(
    archive: tarfile.TarFile, project: Path
) -> None:
    """CHK-2: the checker is installed with the library, as a package of its own.

    The wheel is the one the fixture built from the archive. Only the two
    packages and the metadata stand at its top.
    """
    wheels = sorted((project / "dist").glob("*.whl"))

    assert len(wheels) == 1, wheels

    with zipfile.ZipFile(wheels[0]) as opened:
        names = opened.namelist()
    top = {
        name.split("/", 1)[0]
        for name in names
        if not name.split("/")[0].endswith(".dist-info")
    }

    assert top == {"kellermap", "kellermap_check"}
    assert "kellermap_check/__main__.py" in names
    assert "kellermap_check/py.typed" in names
    assert not [name for name in names if name.startswith("tests/")]


def archive_problems(archive: tarfile.TarFile) -> list[str]:
    """Return what the licence rule refuses among the members of a source archive.

    ``docs/contracts.md`` under "Files and the licence rule", for the file and
    for the view. Every regular member is read, whatever its name. A
    certificate file has to be on the list and carry the bytes of the file in
    the tree, which ``tests/test_certificate.py`` holds to what ``dumps``
    writes. A view may not ship at all. A listed file that is missing is a
    problem as well, so an archive without content does not pass.
    """
    problems = []
    found = set()
    for member in archive.getmembers():
        if not member.isfile() or "/" not in member.name:
            continue
        name = member.name.split("/", 1)[1]
        extracted = archive.extractfile(member)
        assert extracted is not None
        data = extracted.read()
        if is_view(data):
            problems.append(f"{name} is a view")
        if not is_certificate(data):
            continue
        found.add(name)
        if name not in CERTIFICATES:
            problems.append(f"{name} is not on the list")
        elif data != (ROOT / name).read_bytes():
            problems.append(f"{name} differs from the file in the tree")
    problems.extend(f"{name} is missing" for name in sorted(set(CERTIFICATES) - found))

    return problems


def test_the_archive_holds_only_the_listed_certificate_files(
    archive: tarfile.TarFile,
) -> None:
    """Finding 2 of the audit of ``0.10.0rc1``: what is shipped is searched."""
    assert archive_problems(archive) == []


def test_the_search_of_an_archive_finds_what_the_rule_refuses(
    tmp_path: Path,
) -> None:
    """The control: an unlisted file named ``dist``, CRLF, a view, a gap.

    The archive is written here. It holds a file ``docs/dist`` with a
    certificate, the first listed file with CRLF line ends, a view under an
    unremarkable name, and none of the other listed files.
    """
    from kellermap import to_latex

    first = sorted(CERTIFICATES)[0]
    members = {
        "docs/dist": SMALL_TEXT.encode("ascii"),
        first: (ROOT / first).read_bytes().replace(b"\n", b"\r\n"),
        "docs/notes.txt": to_latex(SMALL_TEXT).encode("ascii"),
    }
    path = tmp_path / "kellermap-0.tar.gz"
    with tarfile.open(path, "w:gz") as written:
        for name, data in members.items():
            info = tarfile.TarInfo(f"kellermap-0/{name}")
            info.size = len(data)
            written.addfile(info, io.BytesIO(data))

    with tarfile.open(path) as opened:
        problems = archive_problems(opened)

    assert problems == [
        "docs/dist is not on the list",
        f"{first} differs from the file in the tree",
        "docs/notes.txt is a view",
        *(f"{name} is missing" for name in sorted(CERTIFICATES)[1:]),
    ]


def test_the_wheel_holds_no_certificate_file_and_no_view(
    archive: tarfile.TarFile, project: Path
) -> None:
    """The wheel ships the two packages, and neither carries a file or a view."""
    (wheel,) = sorted((project / "dist").glob("*.whl"))

    with zipfile.ZipFile(wheel) as opened:
        found = [
            name
            for name in opened.namelist()
            if is_certificate(opened.read(name)) or is_view(opened.read(name))
        ]

    assert found == []


# Two sentences of the MIT notice of ``examples.securityqq10``. The licence of
# its source asks for the notice to go with the values, and the maintainer
# asked for it in the wheel as well as in the archive.
MIT_NOTICE = (
    "Copyright (c) 2026 Open Challenge List contributors",
    "The above copyright notice and this permission notice shall be included",
)


def test_the_mit_notice_ships_with_the_map(
    archive: tarfile.TarFile, project: Path
) -> None:
    """The notice stands beside every copy of the values, in both artefacts.

    The module holds the map and ships in both. The reconstruction script holds
    a second copy of the components and ships in the source archive.
    """
    (wheel,) = sorted((project / "dist").glob("*.whl"))
    with zipfile.ZipFile(wheel) as opened:
        in_wheel = opened.read("kellermap/examples.py").decode("utf-8")

    in_archive = []
    for path in ("/src/kellermap/examples.py", "/scripts/reconstruct_securityqq10.py"):
        (member,) = [name for name in archive.getnames() if name.endswith(path)]
        extracted = archive.extractfile(member)
        assert extracted is not None
        in_archive.append(extracted.read().decode("utf-8"))

    for text in (in_wheel, *in_archive):
        flat = " ".join(text.split())
        assert [sentence for sentence in MIT_NOTICE if sentence not in flat] == []


def test_the_wheel_installs_the_program(
    archive: tarfile.TarFile, project: Path
) -> None:
    """CLI-4: the entry point of ``kellermap`` is in the metadata of the wheel."""
    (wheel,) = sorted((project / "dist").glob("*.whl"))

    with zipfile.ZipFile(wheel) as opened:
        names = opened.namelist()
        (entry_points,) = [name for name in names if name.endswith("/entry_points.txt")]
        text = opened.read(entry_points).decode("utf-8")

    assert "[console_scripts]\nkellermap = kellermap.cli:main" in text
    assert "kellermap/__main__.py" in names


def test_an_exclusion_list_lets_an_unforeseen_name_through(
    uv: str,
    tmp_path: Path,
) -> None:
    """Why it is a positive list and not a longer list of exclusions.

    The build runs here against the list that stood in ``pyproject.toml`` up to
    0.4.0rc15. ``venv314`` is in none of its lines and in no ignore list, it
    ships, and unpacking the archive for the wheel build fails on the absolute
    symlink inside it. Exactly the error the audit reported, only under a name
    that a longer list of exclusions would not have foreseen either.

    Without this test the suite says nothing about whether the positive list
    achieves anything: ``.gitignore``, which the build tool reads, now catches
    the reported name by itself.

    The cause is read from the archive, which is packed here on its own, and
    the full build is then required to fail. Until work package 6.6 of
    milestone 0.10 the test looked for ``venv314`` in the message of the
    failed build. uv 0.13.15 names the absolute symlink and the virtual
    environment, but not the directory, and the test failed there although
    the build failed as it should. Finding 7 of the audit of ``0.10.0rc1``.
    """
    copy = tmp_path / "project"
    shutil.copytree(ROOT, copy, ignore=LEAVE_OUT)
    fake_environment(copy, "venv314")

    text = (copy / "pyproject.toml").read_text(encoding="utf-8")
    head = text.index("[tool.hatch.build.targets.sdist]")
    (copy / "pyproject.toml").write_text(
        text[:head] + "[tool.hatch.build.targets.sdist]\n"
        'exclude = [\n    "**/__pycache__",\n    "dist",\n    ".venv",\n'
        '    "build_env",\n    "min_env",\n    "tests/data.py",\n]\n',
        encoding="utf-8",
    )

    packed = subprocess.run(  # noqa: S603
        [uv, "build", "--sdist", "--out-dir", str(tmp_path / "sdist")],
        cwd=copy,
        capture_output=True,
        text=True,
        check=False,
    )
    assert packed.returncode == 0, packed.stderr
    (path,) = (tmp_path / "sdist").glob("*.tar.gz")
    with tarfile.open(path) as archive:
        shipped = [name for name in archive.getnames() if "/venv314/" in name]

    assert shipped
    assert build(uv, copy).returncode != 0
