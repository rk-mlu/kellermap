.PHONY: all format lint typecheck test test-slow test-all coverage docs \
        reconstruct measure benchmark check check-full build-test sdist-test dist-complete \
        test-minimum \
        lock-check \
        dist-check release clean

all: check

# --------------------------------------------------------------------------
# Individual steps
# --------------------------------------------------------------------------

format:
	uv run ruff format .
	uv run ruff check . --fix

lint:
	uv run ruff format --check .
	uv run ruff check .

typecheck:
	uv run mypy src
	uv run mypy --strict scripts

# Default run. The slow marker is deselected in pyproject.toml via addopts.
test:
	uv run pytest

# Only the slow tests. AGENTS.md states the rule a test earns the marker under,
# and docs/milestones.md the profile behind the rule. How many carry it is what
# `pytest -m slow --collect-only -q` says. This comment stated a count twice,
# and both times it went stale: it said one until 0.7.0rc8, and seventeen
# from then until 0.9, when eighteen carried the marker.
test-slow:
	uv run pytest -m slow

# Everything, with no marker filter.
test-all:
	uv run pytest -m ""

# fail_under = 100 stands in pyproject.toml, so this target fails as soon as
# one statement stays unchecked. Unreachable defensive branches carry
# `# pragma: no cover` with the reason. The figure measures what is
# measurable.
coverage:
	uv run pytest --cov --cov-report=term-missing --cov-report=html

# Only the executable examples from docs/.
docs:
	uv run pytest docs

# The second computations, independent of the library. They have stood in
# AGENTS.md among the gates since 0.2, but no target called them, so they ran
# only by hand. A check nobody runs is not a check.
#
# Both targets run every script and do not stop at the first that fails. A
# script that does not pass appends its exit code and its name to a record
# under .gate-outcome/, and scripts/gate_outcome.py reads the record at the end.
# The target is green only when every script passed. `Error 3` means that
# some scripts were not checked, because tests/data.py is not in the tree, and
# that nothing failed; `Error 1` means that a script failed. From the source archive that is expected, and
# sdist-test passes the expected sets through EXPECT_RECONSTRUCT and
# EXPECT_MEASURE.
#
# Until milestone 0.8 the first script that failed stopped the target, and
# from the archive three scripts failed in three different ways.
EXPECT_RECONSTRUCT ?=
EXPECT_MEASURE ?=
RECORD = .gate-outcome

reconstruct:
	uv run python scripts/gate_outcome.py reconstruct --start
	uv run python scripts/reconstruct_bcw17.py || echo "$$? reconstruct_bcw17.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_alpoege15.py || echo "$$? reconstruct_alpoege15.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_alpoege19.py || echo "$$? reconstruct_alpoege19.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_alpoege13.py || echo "$$? reconstruct_alpoege13.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_alpoege12.py || echo "$$? reconstruct_alpoege12.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_spacerat11.py || echo "$$? reconstruct_spacerat11.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_securityqq10.py || echo "$$? reconstruct_securityqq10.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_macfarlane13.py || echo "$$? reconstruct_macfarlane13.py" >> $(RECORD)/reconstruct
	uv run python scripts/reconstruct_prellberg40.py || echo "$$? reconstruct_prellberg40.py" >> $(RECORD)/reconstruct
	uv run python scripts/gate_outcome.py reconstruct --expect "$(EXPECT_RECONSTRUCT)"

measure:
	uv run python scripts/gate_outcome.py measure --start
	uv run python scripts/untargeted_space.py || echo "$$? untargeted_space.py" >> $(RECORD)/measure
	uv run python scripts/measure_pipeline.py || echo "$$? measure_pipeline.py" >> $(RECORD)/measure
	uv run python scripts/measure_rank.py || echo "$$? measure_rank.py" >> $(RECORD)/measure
	uv run python scripts/measure_pivot_search.py --budget 10 || echo "$$? measure_pivot_search.py" >> $(RECORD)/measure
	uv run python scripts/gate_outcome.py measure --expect "$(EXPECT_MEASURE)"

# The benchmark runner of milestone 0.8. Not a gate and not in the release
# chain: it runs every item, which takes minutes, and writes a record with the
# machine and the date under .benchmarks/, which git ignores. Times are not
# kept in the repository. Compare two records with
# `python scripts/benchmark.py --compare OLD NEW`. The counts of the cheap
# items are a gate of the suite, against scripts/benchmark_counts.json.
BENCHMARKS = .benchmarks

benchmark:
	mkdir -p $(BENCHMARKS)
	uv run python scripts/benchmark.py --output $(BENCHMARKS)/$$(date +%Y-%m-%d-%H%M)-$$(hostname).json

# --------------------------------------------------------------------------
# Collected targets
# --------------------------------------------------------------------------

# For the working loop and the pull request job: seconds.
check: lint typecheck test

# Before a release and for the nightly job. Includes the slow tests, so that
# the exact Keller proof does not stay unchecked indefinitely.
check-full: lint typecheck test-all

# --------------------------------------------------------------------------
# Build and test in an isolated environment
# --------------------------------------------------------------------------

# The gates check against released versions. An audit of 0.10.0rc14 ran them
# with a newer uv. It installed the wheel of a release candidate and took a
# release candidate of SymPy with it, whose different output failed 14 tests.
# An option of each install and not UV_PRERELEASE for the whole file, since
# `uv lock --check` compares that setting with the one in uv.lock.
STABLE = --prerelease disallow

# What is checked is the package and not the working tree. The virtual
# environment does not see src/, so `import kellermap` in the tests resolves to
# the installed wheel.
#
# The cleanup below concerns the two environments this target creates itself
# and no longer the content of the archive. Since 0.4.0rc15 that content
# depends on the positive list in pyproject.toml and not on the state of the
# directory: a virtual environment that happens to lie beside the project is
# not shipped, whatever it is called. Before that it was, and one named
# .venv314 broke `uv build`.
build-test:
	@echo "--> Removing old builds..."
	rm -rf dist build_env min_env sdist_env sdist_tree sdist_build
	@echo "--> Building wheel and sdist..."
	uv build
	@echo "--> Creating a fresh venv (build_env)..."
	# The checked lower bound from requires-python: the oldest supported
	# version breaks more often than the newest. The CI covers the newest.
	uv venv --python 3.10 build_env
	@echo "--> Installing the wheel and pytest..."
	VIRTUAL_ENV=build_env uv pip install $(STABLE) dist/*.whl pytest
	@echo "--> Checking the PEP 561 marker in the installed package..."
	build_env/bin/python -c "import kellermap, pathlib, sys; sys.exit(None if (pathlib.Path(kellermap.__file__).parent / 'py.typed').exists() else 'py.typed is missing from the wheel: kellermap would be untyped for type checkers downstream')"
	@echo "--> Running the test suite against the installed package..."
	build_env/bin/python -m pytest -q
	@echo "Success: wheel built, installed and checked."

# The suite the source archive ships, run from the unpacked archive against
# the installed package. build-test installs the wheel and then runs the tests
# of the working tree, so what the archive contains was never executed as a
# whole: an audit of 0.6.0rc1 found a test that imports tests/data.py, which
# the archive deliberately excludes, and it failed for everyone who ran the
# suite the way this target does.
sdist-test:
	@echo "--> Removing the unpacked tree and its venv..."
	rm -rf sdist_env sdist_tree
	@echo "--> Building the source archive, without touching dist/..."
	# Into its own directory. Building into dist/ meant `rm -rf dist` first,
	# which deleted the wheel build-test had just checked: after a green
	# `make release` the only artefact left was the archive, and dist-check
	# had seen nothing else. An audit of 0.6.0rc2 found it.
	rm -rf sdist_build
	uv build --sdist --out-dir sdist_build
	@echo "--> Unpacking it..."
	mkdir sdist_tree
	tar -xzf sdist_build/*.tar.gz -C sdist_tree --strip-components=1
	@echo "--> Creating a fresh venv (sdist_env)..."
	uv venv --python 3.10 sdist_env
	@echo "--> Installing the unpacked archive and pytest..."
	VIRTUAL_ENV=sdist_env uv pip install $(STABLE) ./sdist_tree pytest
	@echo "--> Running the suite the archive ships, from the archive..."
	cd sdist_tree && ../sdist_env/bin/python -m pytest -q
	@echo "--> Running the reconstructions and measurements the archive ships..."
	# The archive does not carry tests/data.py, so exactly these scripts report
	# that they are not checked. Any other set fails, in either direction.
	cd sdist_tree && $(MAKE) --no-print-directory reconstruct measure \
		EXPECT_RECONSTRUCT="reconstruct_alpoege19.py reconstruct_macfarlane13.py" \
		EXPECT_MEASURE="untargeted_space.py"
	rm -rf sdist_build
	@echo "Success: the shipped suite and scripts pass against the shipped package."

# Resolution to the smallest permitted versions rather than to the newest.
# Without this target the lower bound in pyproject.toml stays an assertion:
# development happens against current packages, and a bound that is too low is
# noticed first by a user. sympy>=1.13 stood there unnoticed for four
# releases.
test-minimum:
	@echo "--> Creating a venv on the oldest supported Python version..."
	rm -rf min_env
	uv venv --python 3.10 min_env
	@echo "--> Installing the smallest permitted dependencies..."
	# Deliberately without --locked: the lockfile pins the resolved versions
	# and not the smallest ones. It is being bypassed here on purpose.
	VIRTUAL_ENV=min_env uv pip install $(STABLE) --resolution lowest-direct -e .
	# pytest in a second step and without the rule. What is checked are the
	# lower bounds this package declares and not those of the test runner. On
	# the same line pytest would be a direct dependency, and
	# --resolution lowest-direct would pull pytest 2.0.0 from 2011, which no
	# longer builds with current setuptools.
	@echo "--> Installing the test runner (normal resolution)..."
	VIRTUAL_ENV=min_env uv pip install $(STABLE) pytest
	@echo "--> Showing the resolved versions..."
	min_env/bin/python -c "import sympy; print(f'    sympy {sympy.__version__}')"
	@echo "--> Running the test suite..."
	min_env/bin/python -m pytest -q
	@echo "Success: the declared lower bound holds."

# Checks the artefacts that would actually be uploaded. twine reads the
# metadata the way PyPI reads it. An incomplete README or an unreadable
# description would otherwise be noticed only at upload, where the version
# number is already taken.
# What `make release` is meant to leave behind: one wheel and one archive, both
# checked. Named as a gate because two targets build into `dist/` and the
# second used to remove what the first had made.
dist-complete:
	@echo "--> Checking that dist/ holds exactly one wheel and one archive..."
	@test "$$(ls dist/*.whl 2>/dev/null | wc -l)" = "1" || \
		{ echo "dist/ does not hold exactly one wheel"; exit 1; }
	@test "$$(ls dist/*.tar.gz 2>/dev/null | wc -l)" = "1" || \
		{ echo "dist/ does not hold exactly one source archive"; exit 1; }
	@echo "Success: both artefacts are there."

dist-check:
	@echo "--> Checking the built artefacts..."
	uv run --with twine twine check dist/*

# Checks whether uv.lock matches pyproject.toml, without changing it. A stale
# lockfile would otherwise be noticed only in the CI, where `uv sync --locked`
# fails.
lock-check:
	uv lock --check

# All release gates before a tag.
release: lock-check check-full coverage reconstruct measure build-test sdist-test \
        dist-complete dist-check test-minimum

# --------------------------------------------------------------------------

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf htmlcov
	rm -f .coverage
	rm -rf dist build_env min_env sdist_env sdist_tree sdist_build
	rm -rf .gate-outcome
