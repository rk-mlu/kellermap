# AGENTS.md

Working agreements for AI assistance on `kellermap`. They were settled over the
course of milestones 0.2 and 0.3 and are written down here so that a new
session starts where the last one left off.

This file describes how to work, not what the project is. For that, read
`README.md`, then `docs/architecture.md` for the design and its reasons, and
`docs/contracts.md` for what the verification surface must guarantee.

---

## Language

- **Conversation** with the maintainer is in German.
- **Everything in the repository is English**: source docstrings and comments,
  test docstrings and test comments, `docs/`, `README.md`, `CHANGELOG.md`,
  commit messages, release notes.

  Until milestone 0.5 there was one exception, for test docstrings and test
  comments. It is withdrawn. Every audit of milestone 0.4 read the tests, a
  test is the sharpest statement of what an obligation means, and half of them
  could not be read by a reviewer who does not read German.

  `tests/test_language.py` enforces the rule. It carried the remainder of the
  translation in `NOT_YET_TRANSLATED` while the work package ran; that list is
  empty since the package finished, and every file of the repository is under
  the rule. The list stays in place with the test that keeps it honest: a
  module that has been translated and left in it fails the suite.

  The check is a word list and therefore a net with holes. Three German lines
  got through it and were found by reading, so a green run is not a proof.
  `scripts/foreign_words.py` is the second instrument: it reports prose words
  that do not occur in the English part of the repository, and it is read once
  per file rather than used as a gate.
- **Python files are pure ASCII.** This is enforced by 
  `pytest tests/test_ascii.py` since WP 4 of version v0.4.0. Umlauts and
  typographic characters belong in `docs/` and `README.md`, not in `.py` files.
- **Documentation uses plain language.** Short sentences, one statement per
  sentence. No metaphors for technical facts, no rhetorical constructions, no
  sentences carrying two dashes and three subordinate clauses. The text has to
  work for readers who do not have English as a first language.

  Examples of what was removed: "two ways to say the same thing invite them to
  disagree", "the glue of the induction", "the check bites", "buys a carrier",
  "does not survive contact with the certificate". Each was replaced by the
  direct statement.

---

## Delivering changes

- **Deliver every changed file in full**, never a diff or a fragment. The
  maintainer applies files by hand, and a partial file invites a change to be
  filed in the wrong place.
- **Mirror the target paths** in the output directory, so nothing has to be
  sorted.
- **Draft a git commit message for every change.** Always, without being
  asked.

### Commit messages

Subject line in the imperative, body wrapped at 72 columns. The body says why,
not what — the diff already says what. It should record:

- The body of commit stays preferably below 50 lines. The body does not repeat
  what is already stated in a modified file. One paragraph for each major
  change, one line for a new or modified gate. 
- the reason for the change, and the finding or request that prompted it;
- every place where the implementation deviates from the plan or from
  `docs/contracts.md`, with the reason;
- anything deliberately left undone, and where it is recorded;
- the state of the gates: `ruff`, `mypy --strict`, the suite, coverage.

---

## How the work is organised

- A milestone is split into **work packages** with internal version numbers
  `0.(n-1).k` and tags `wp/0.(n-1).k`. None of them is a release, and
  `pyproject.toml` does not move until the milestone is complete.
- **Every work package leaves the repository green.**
- **Separate a restructuring from an extension.** If a change reshapes an
  interface and another changes what it can do, they are two work packages in
  that order. A failure in the second must not be able to have its cause in the
  first.
- **Contracts are written before the implementation.** New obligations go into
  `docs/contracts.md` first, marked `[0.n]`. The marker says that no published
  release has the obligation yet, so it stays through the release candidates,
  which are not published, and is removed in the release commit. An obligation
  added during the candidates carries it too. Whether a marked obligation is
  implemented is said in the milestone paragraph of that page.
- A milestone ends with release candidates and **external audits**. The version
  moves to the final number only after an audit and a green release chain.

### `docs/contracts.md`

- Every obligation has a stable identifier: `COL-3`, `BCW-10`, `RED-2`. The
  exception that fails cites it.
- **Identifiers are never reused.** A withdrawn obligation stays listed as
  withdrawn.
- Amendments are deliberate and visible in the wording. Where the
  implementation forced a change, the page says so.
- Each type states **which of its obligations can fail on supplied data** and
  which are self-checks of the library's own arithmetic. A review should weigh
  them differently.

### Where a statement lives

A statement kept in two places is maintained in two places, and this project
has seen such copies diverge several times. The last case was the claim that
three methods reach a published figure: it stood in the changelog, in two
places of the roadmap and in two docstrings. So each kind of statement has one
home.

- **A figure, a measurement and the reason for a decision** live in the
  milestone that produced them: `docs/roadmap.md` while it is open,
  `docs/milestones.md` after its release. A figure about the literature lives
  in `docs/references.md`. Where a script recomputes a figure, a test holds
  that one place against the script. Other pages point to it and do not repeat
  the number.
- **`CHANGELOG.md`** says what changed for a user, one entry per release. It
  names the result and points to where the figures and the reasons stand. It
  carries no figure that a table in `docs/` holds.
  `tests/test_documentation.py` checks that for the large figures of every
  entry from 0.9 on. During the
  release candidates it has one section per candidate, as before. The entry is
  written in the release commit and not changed afterwards.
- **`README.md`** says what the library is and does now. Its section on the
  milestone is a short description with pointers, without figures.
- **A released milestone** in `docs/milestones.md` is not edited. A correction
  goes to `docs/errata.md`, which names the section it corrects. In the release
  commit the section of the milestone moves from the roadmap to that page, and
  its "Where the milestone stands" becomes a pointer to the changelog entry.

These rules hold from milestone 0.9 on. Entries and sections written before
stay as they were released; changing them now would rewrite a record.

---

## Quality gates

Everything below has to pass before a change is delivered:

```
ruff format --check .
ruff check .
mypy src                                  # strict
mypy --strict scripts
pytest                                    # fast suite
pytest -m ""                              # including the slow markers
pytest --cov                              # fail_under = 100
python scripts/reconstruct_bcw17.py
python scripts/reconstruct_alpoege15.py
python scripts/reconstruct_alpoege19.py
python scripts/reconstruct_alpoege13.py
python scripts/reconstruct_alpoege12.py
python scripts/reconstruct_spacerat11.py
python scripts/reconstruct_securityqq10.py
python scripts/reconstruct_macfarlane13.py
python scripts/reconstruct_prellberg40.py
python scripts/untargeted_space.py
python scripts/measure_pipeline.py
python scripts/measure_rank.py
python scripts/measure_pivot_search.py
```

`make check` runs the first five, `make check-full` adds the slow markers,
`make reconstruct` runs the nine reconstructions, and `make measure` the
figures behind the untargeted family, behind the pipeline of 0.6, behind the
rank of 0.10, and behind the bound FAC-2 states. The last takes a budget and the target passes it a
small one; run it with a larger one when the pivot search changes. Before a
tag, `make release` adds `lock-check`, `coverage`, `build-test`, `sdist-test`,
`dist-complete`, `dist-check` and `test-minimum`.

`build-test` and `sdist-test` are two gates and not one. The first installs the
wheel and runs the tests of the working tree; the second unpacks the source
archive, installs it, and runs the suite the archive ships from the archive.
Only the second sees what a user who runs the shipped tests sees, and an audit
of `0.6.0rc1` found a test there that had been failing since 0.5.

`make reconstruct` and `make measure` run every script and do not stop at the
first that fails. They end with a summary from `scripts/gate_outcome.py`, and
their exit code is 0 only when every script passed. A script whose data is not
in the tree reports "not checked" and exits with 3. When nothing failed, the
summary then exits with 3 as well, and `make` stops with `Error 3`; a failure
gives `Error 1`. In both cases `make` itself exits with 2. The source archive lacks
`tests/data.py`, so from the archive three scripts are not checked.
`sdist-test` runs both targets there and requires exactly those three.

`make benchmark` is neither a gate nor in the release chain. It runs every
item of `scripts/benchmark.py`, in minutes, and writes a record with the
machine and the date under `.benchmarks/`, which git ignores. Two records are
compared with `python scripts/benchmark.py --compare OLD NEW`, which fails on a
changed count and only reports times, and those only when both records come
from one machine. The counts of the cheap items are a gate of the suite,
against `scripts/benchmark_counts.json`. A change that is meant to alter one
rewrites that file with `--reference`, and its commit message says why the
count moved.

This list is not the authority. The Makefile is, and two tests in
`tests/test_documentation.py` hold the two against each other: every command
named here has to be one a target runs, and every `scripts/reconstruct_*.py`
in the tree has to be named here. The list stood at two of the three
reconstructions for a whole milestone before those tests existed.

### Who runs which

The suite has outgrown the assistant's machine. The division below is by order
of magnitude and not by a stopwatch, for the reason in "Timings are not
figures" further down.

Every delivery, and the assistant's: the two `ruff` checks and both `mypy`
runs, `pytest --cov`, `make reconstruct`, `make measure`, and `uv build` with
`twine check`. Of those the coverage run dominates and everything else together
is a small fraction of it.

The maintainer's: `pytest -m ""` and a whole sweep of
`scripts/mutation_probe.py`. Each of those two costs more than all of the
assistant's gates together.

`pytest` and `pytest --cov` are not both run. The second is a superset of the
first and costs a multiple of it, so running both spends the larger of the two
again to learn what it already said.

The coverage run grew past what the assistant's tool budget allows at
`0.7.0rc6`. `docs/milestones.md` carries the profile that followed under "What
the fast suite costs": one test was a third of the suite and is marked slow,
and the page says of every other candidate why it stays. The rule that came out
of it -- a test earns the marker when the fast suite would otherwise lose more
than it keeps, and a marked test has to be worth running in `pytest -m ""`
rather than parked there -- is the one to apply the next time a marker is
wanted.

Since milestone 0.8 the coverage run also passes the assistant's limit per
command, and a run started in the background is ended with the command that
started it, without a report. The assistant therefore runs it in three parts.
The test modules of `tests/` are taken in alphabetical order and cut into
thirds. The first third runs with `--cov --cov-fail-under=0`, the second with
`--cov --cov-append --cov-fail-under=0`, and the last third with `docs/` and
`--cov --cov-append` and the threshold. That is the same measurement over the
same tests, taken in pieces, and the commit message says that it was split.
Two halves were enough during 0.8. When 0.9 opened, the second of them used
more than half the limit, and the run time on the assistant's machine varies
by more than half between runs of the same tree.

`pytest -m ""` moves because the slow markers are most of it: three tests were
the bulk of it before `0.7.0rc6` and a fourth was added there. The assistant
runs the fast suite through `--cov` and says so; a claim about the slow markers
that was not run does not go into a commit message.

**A whole sweep of `scripts/mutation_probe.py` is the maintainer's.** It
re-runs the fast suite once per probe, so its cost grows with the probe set and
with the suite at once, and it is past what the assistant's tool budget
reliably allows. A sweep cut off in the middle reports nothing about the probes
after the cut. Milestone 0.6 has the case: a sweep was reaped after twenty-two
of forty-one and the remaining nineteen had to be run again separately.

What the assistant runs instead, when a change adds probes, is the new probes
alone, each in a copy of the tree, against the test files that hold their
controls. A probe caught there is caught by the sweep, which runs those files
too. A probe missed there may still be caught elsewhere, so a miss is reported
and not concluded from. The commit message names which test files were used.

### Timings are not figures

A runtime is not the kind of number this repository documents. Every other
figure here is a property of the mathematics or of the code and is reproducible
anywhere; a runtime is a property of one machine on one day, and the maintainer
works across two machines. Such a number cannot be checked by the reader who
finds it, goes stale without anything failing, and gets repeated onto other
pages where it goes stale again.

So: say which gate dominates, who runs it, and why it is divided that way.

Precisely what is and is not allowed, because the first wording of this rule
was read two ways and an audit of `0.7.0rc8` found the page breaking it under
the wider reading. Two things are allowed and everything else is not.

A rough order of magnitude, where it carries an argument about who runs
something: "about twenty minutes" for `make release`, "about one minute" for a
marked test. Such a figure survives a change of machine, because the argument
it serves does not turn on the number.

A figure that is itself the subject of the sentence, where the measurement is
the point rather than an aside: why one test earns the slow marker, or whether
a strategy is worth its complexity. Those say when they were taken, and the
profile they come from lives under "What the fast suite costs", dated and
naming the machine: in `docs/roadmap.md` for the open milestone, and in
`docs/milestones.md` once it is released.

Not allowed: a runtime mentioned in passing, a figure precise enough to go
stale where nothing turns on its precision, and any sum derived from a column
of them. That is the shape the rule was written for -- a number copied from
page to page, going stale on each, with no argument depending on it.

The rule was written at `0.7.0rc7`. What prompted it: `AGENTS.md` had summed a
column of gate timings to "about 135 seconds" and kept that sum after one entry
of the column had grown, so the stated total was off by most of a run.
`CONTRIBUTING.md` had copied the same number and a second one beside it. An
audit of `0.7.0rc6` added the column up and found the disagreement. Correcting
the arithmetic would have produced a figure that is stale on the next machine,
which is why the numbers are gone instead.

The assistant runs a **selection**, and runs it whenever a change adds or
alters an obligation, a check, or a negative control:

```
python scripts/mutation_probe.py SYM-8      # the clause the change touches
python scripts/mutation_probe.py SYM        # the family
python scripts/mutation_probe.py lift.py    # everything on the file
python scripts/mutation_probe.py --list SYM # what that would run
```

A selection is not a smaller sweep. Each probe still runs the whole fast
suite, so a CAUGHT means what it does in a sweep; what a selection cannot say is
that the *set* has no gap, which is what a whole sweep is for.

The whole fast suite here leaves out the tests marked `probe_set`, which read
the set from the tree and fail under every probe. Until milestone 0.9 they
were not left out, and every probe was reported as caught; `docs/errata.md`
records it. Every run, sweep or selection, now starts with a control that has
to be missed, and stops if it is caught. So a selection costs one suite run
more than its probes, and a selection with a miss in it costs two at least.
The test marked `cost` is left out as well. It compares counts of work, and a
probe that removes a check changes them. The commit
message names the selection that was run and leaves the sweep to the
maintainer.

A selector that names nothing is an error and not an empty run, because an
empty run prints the same sentence a clean one does.

The commit message says what was run. Where a gate was left to the maintainer,
it is named as such rather than omitted, so that a green list is a list of
things somebody actually ran.

**`make release` is the maintainer's.** It takes about twenty minutes, which is
past what the assistant's tool budget reliably allows, and a chain cut off in
the middle reports nothing about the gates after the cut. The assistant runs
the parts it can name individually -- `ruff`, both `mypy` runs, `pytest --cov`,
`make reconstruct`, `make measure`, and a selection from
`scripts/mutation_probe.py` where a change touches an obligation -- and says
which of the release-only gates it did not run.

`pytest -m ""` is not one of them. `make release` depends on `check-full`,
which is `lint typecheck test-all`, and `test-all` is `pytest -m ""`. Naming it
beside `make release` as a second thing left to the maintainer says that a gate
is unrun when it is about to run, which is the opposite of what this list is
for. The assistant names `pytest -m slow` when it runs that part itself, and
`make release` alone otherwise.

**An exploratory computation that runs longer than ten minutes is the
maintainer's.** Not because the assistant's machine is slower -- the two are
within a fifth of each other on the same determinant -- but because the
assistant's is cut off by a tool-usage limit rather than by a decision, and a
run that ends that way produces no figure at all. Milestone 0.6 has the case:
two runs of about fifteen and about twelve minutes were reaped by the
environment and could not be reported as anything, and the maintainer then
stopped the same computation after eight hours, which is what SYM-7 rests on.

The assistant writes the measurement as a script that takes a budget, prints
the cheap figures first so that a run which never reaches the expensive one
still reports something, and prints either the time or the budget it exceeded.
It goes into the delivery beside the change that needs it.

**Every measurement prints its machine and its date.** It calls
`describe_the_run` from `scripts/_report.py` first and `describe_the_end`
last. The header gives the local time with its offset from UTC, the machine,
its processors and memory, and the versions of Python, SymPy and kellermap. A
figure a script prints can then be dated from its own output, which is what the
rule above asks of a runtime that is the subject of a sentence.
`tests/test_scripts.py` holds every measuring script in `scripts/` to it. A
script in `experiments/` is not under that test and follows the same rule. It
also finds the repository from `__file__`, since it is started from anywhere.

- **Coverage is 100 per cent and enforced.** A branch that cannot be reached,
  because an obligation checked earlier rules it out, gets
  `# pragma: no cover` with the reason written beside it. Never write a test
  that forces an object into a state it cannot reach.
- **Every example in `docs/api.md` is a doctest** and is executed by the suite.
  Adding a public feature means adding an example.
- **Every Python block in `README.md` is executed** by `tests/test_readme.py`,
  each in its own namespace, and the values it claims are checked.
- Verify claims by running them before writing them down. If a check turns out
  to have been the wrong check, say so plainly rather than quietly replacing
  it.

---

## What a certificate is for

These are the ideas the verification surface rests on. Changes that touch it
should keep them intact.

- **A certificate certifies correctness, not progress.** Nothing requires a
  step to lower the degree. Whether a step is a good step is a question for the
  search.
- **Verification raises and names the obligation.** A boolean would collapse
  several distinct obligations into one bit.
- **Exhibit, do not assert.** Keep the factorization rather than the product.
  "Invertible" is a claim; "here are the generators and their inverses" is
  something a reader can check.
- **Derive rather than store twice.** `G` and `H` come from the factor slots.
  Storing both a factorization and the automorphisms built from it would allow
  the two to disagree.
- **Provenance is recorded and not settable.** `SUPPLIED` means the target was
  not produced by this library in this run, and nothing about who computed it.
  `build()` is the only route to `CONSTRUCTED`. It is an integrity marker
  against mislabelling by accident, not a security boundary.
- **Do not recompute global invariants** that follow from the local
  certificates. Where a test does so anyway, it is an independent cross-check
  and says so.
- **Every check needs a negative control.** A test that shows the check fails
  when the data is wrong. Without one, there is no way to tell whether a check
  verifies anything or merely happens to pass.
- **Two independent implementations beat one.** `scripts/` carries plain SymPy
  computations of the same reductions, without the library.
- **Defer honestly.** A case that is not implemented raises
  `NotImplementedError` naming the work package, rather than computing
  something plausible and wrong.

---

## Claims, sources and data

- **Cite the paper precisely.** `Chapter II, Proposition (1.1), p. 303` is the
  linear normalization; `Section 4` is the proof of the Reduction Theorem. The
  two were confused once and it took a source check to notice.
- **Mark extensions as extensions.** Reusing a carrier is not in
  Bass–Connell–Wright. Where the library goes beyond the paper, the
  documentation says so.
- **Claim no minimality and no priority.** Before a number leaves the
  repository, check the literature again, and say what a comparison does and
  does not establish.
- **Record the provenance of fixed test data**, and distinguish two things that
  are easy to confuse: data external to the *library*, and data external to the
  *project*. Both make a check able to fail; only the second makes the
  agreement evidence about someone else's mathematics.
- **Do not vendor third-party data** whose licence cannot be established. If
  the values are already held in the repository in its own idiom, a second copy
  in the source's format adds only a closed-loop check.
- If an attachment is clearly not meant for this project — personal data, for
  instance — do not process it, and say so.
- **A new way of distributing the repository is checked against the licence
  rule before it is used.** The rule is about every place a value can land and
  not about one file. It has now failed twice at a new channel: the source
  archive shipped `scripts/reconstruct_macfarlane13.py` with a transcription of
  an unlicensed map inside it, and the Zenodo GitHub integration would have
  published `tests/data.py`, which the archive excludes and version control
  does not. `docs/deposit.md` records the check for the channel that came
  third. The certificate files of milestone 0.9 are the fourth, and
  `docs/contracts.md` records their check under "Files and the licence rule".

---

## Judgement

- **Flag every deviation** from the plan or the contract, with the reason,
  rather than following the plan into something worse.
- **Push back on an inconsistent instruction.** A plan that asks for a supplied
  target and for `CONSTRUCTED` provenance is asking for two incompatible
  things; say which one gives way and why.
- **Correct yourself in the open.** If a test or an argument was wrong, the
  correction goes into the answer and into the commit message.
- Prefer the smaller change. Several findings in the audits were narrower than
  they first appeared, and saying so is more useful than fixing more than is
  broken.
