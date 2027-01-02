# Errata

What this project reported wrongly, and what is true instead.

Split out of `docs/references.md` in work package 9 of milestone 0.6. That page
had accumulated a dozen paragraphs of the form "this said X until Y", which are
worth keeping and were making the page hard to read as a statement of what is
known. They are here, and `docs/references.md` states the current position
without the history.

What is *not* here is the reason a present sentence is worded as it is, even
where that reason came out of a correction. The eight hours behind SYM-7, the
timezone caveat on the announcement's timestamp, and the difference between
what `peel` divides and what the enumerator splits all stay where they are. A
page of rules without their reasons invites the next reader to question the
rule instead of finding the reason.

Each entry says what was written, what is true, how it was found, and where the
corrected statement lives now. They are in the order the errors were made.

---

## Proposition (1.1) and Section 4 were swapped

**Said, in 0.1 and 0.2:** the citation table gave Section 4 for the linear
normalization and Chapter II, Proposition (1.1) for the Reduction Theorem.

**True:** the other way round. Proposition (1.1), p. 303, is the linear
normalization; Section 4 is the proof of the Reduction Theorem.

**Found** by a source check in 0.2, which is why `AGENTS.md` now says to cite
the paper precisely and names this pair as the reason.

## `bcw17` was called somebody else's mathematics

**Said, before 0.4:** that for the seventeen-dimensional map "the other side is
someone else's mathematics", so the agreement of the library with it was
evidence about an external result.

**True:** the components are the maintainer's own hand computation, checked
against `scripts/reconstruct_bcw17.py`. They are external to the *library* and
not external to the *project*, which is the distinction `AGENTS.md` asks for
and the sentence collapsed.

**Consequence:** before 0.4 exactly two things in this repository were somebody
else's mathematics, Alpöge's three-dimensional map and the nineteen-dimensional
one. `docs/provenance.md` says which are which now.

## The `w`-numbering was read as a chronology

**Said, before 0.4:** that the `w`-numbering of the published nineteen-
dimensional map is not the order of introduction, on the evidence that the
component of `w2` mentions `w9` and `w13`.

**True:** the component of `w2` is the residue of a later step and not an
introduced value, so it says nothing about when `w2` arrived. With the
introduced value in its place, every dependency points to a smaller index.

**Where:** `tests/data.py` holds the values and `tests/test_alpoege19.py`
records both readings. The paragraph that made the claim is left standing in
`docs/milestones.md`, withdrawn rather than deleted.

## One table row for three pages

**Said, until `0.4.0rc9`:** p. 304 for the filtration as well as for `EA_n(k)`
and the stable extension.

**True:** the filtration is on p. 303. Page 304 begins with the decomposition
of `GA_n(k)` and then defines the elementary automorphisms, and `MA_n(k)`
itself is p. 302.

**Found** by an audit reading the scan. The three are separate rows now, since
one row for three pages is how they were confused. It is the second time a
citation in that table had to be corrected against the source.

## Gao's licence was said to be undeterminable, and then to ask too little

Two errors about one map, one after the other.

**Said, first:** that the licence of arXiv:2608.00222v1 could not be
established.

**True:** the arXiv listing states CC BY 4.0. The sentence was written from a
habit formed on the nineteen-dimensional map, whose licence genuinely cannot be
established, and not from looking at the listing.

**Said, then:** that CC BY 4.0 asks for attribution and nothing more.

**True:** it asks for three things — attribution, a link to the licence, and an
indication of whether changes were made.

**Found:** both by an external audit, the first against the listing and the
second against the licence deed. All three are now given for every third-party
map, in `docs/provenance.md` and in the docstrings, and `docs/references.md`
states the terms without the history.

## The status line of `contracts.md` stood at `0.4.0` through a release

**Said, until milestone 0.6 opened:** "Status as of `0.4.0`".

**True:** the page had carried the UNT and DOM obligations of 0.5 through the
`0.5.0` release. The `[0.5]` markers were removed when the milestone closed and
the status line above them was not moved with them.

**Found** by reading while opening 0.6. Nothing checks the two against each
other and this correction did not add such a check.

## The last stage was said to double the dimension

**Said, in `references.md` and in the 0.5 section of `roadmap.md`:** that the
last of BCW's three stages roughly doubles the count.

**True:** the stage that doubles is the second, p. 306, where
`G(T) o E(T)^[n] o H(T)` is a map in `2n` variables. The third, p. 307, costs
one variable. Together `2n + 1`, and Long's 39 and 79 are that arithmetic
exactly.

**Found** while cutting milestone 0.6 into work packages, where which stage
costs what decides the packages. The total was right, so no comparison that had
been drawn was wrong. The entry under "Known limits" in the `0.5.0` section of
`CHANGELOG.md` carries the old wording and is left standing, because that
section records what was true at a release.

## Nothing was copied from that file, said the paragraph above the copy

**Said, until milestone 0.6:** that nothing from `anc/check_quartic_40.py` of
arXiv:2608.12543v1 is copied into this repository and that the figures were
recomputed from the manuscript. The next paragraph said that the map, the
restriction, the collision and `rho` are transcribed from it into
`scripts/reconstruct_prellberg40.py`.

**True:** the second. The transcription was made when that script was written
and the sentence above it was not withdrawn.

**Found** by reading while preparing work package 4. Two statements about one
fact will disagree eventually, and these did.

## Thompson's map was said to be unavailable after it had arrived

**Said:** that this project had not yet held Thompson's map, so the
intertwining identity in Prellberg's ancillary file could not be checked here.

**True** when it was written, and false from work package 4 of 0.6, which put
the map into `kellermap.examples`. The identity is still not recomputed, and
now for a reason rather than for want of the data.

**Found** by reading while preparing work package 7, five packages later.

## Fourteen years, where the gap is forty-four

**Said, in `contracts.md`:** that the compression is "fourteen years later than
the last thing in" `kellermap.bcw`.

**True:** that subpackage holds one paper, Bass, Connell and Wright of 1982,
and the compression is of 2026. Forty-four years.

**Found** by the maintainer asking where the number came from. It came from
nowhere: it was written for the rhythm of a sentence and never subtracted. The
page now gives the two years instead of the difference, since a derived number
can be derived wrongly twice and two dates can be checked against the
bibliography.

## Two days after the announcement, on the day of the announcement

**Said, as a section heading and in four other places:** that eleven variables
at degree three were reached two days after Alpöge's announcement.

**True:** the same day. The entry at the top of `references.md` dates the
announcement 20 July 2026 and the gist is dated 20 July 2026. Neither date
moved; the subtraction was never done.

**Found** immediately after the entry above, by checking the other date
arithmetic on the same page. Both errors have the same shape: a figure that
decorated a sentence rather than carrying it, and was therefore never checked.
`AGENTS.md` is about numbers leaving the repository and does not exempt the
ones that feel like prose.

## Three claims in the header of `kellermap.examples`

**Said:** that everything in the module except `alpoege` was written for this
project's own tests; that the tree holds 119 distinct `PolynomialMap`
constructions, 25 of them repeated, sorted into thirteen Keller maps and six
that are not; and that the coefficient domains are "mostly `ZZ`, and `ZZ[T]`
where a parameter appears".

**True:** the module has four kinds of provenance and two published
counterexamples and two published reductions among them; the count was measured
in work package 8 of 0.5 against a smaller module and stood in the present
tense; and six of the twenty maps are over `QQ`.

**Found** by the maintainer reading the header. None of the three is reachable
by a test, and the module had grown four times since the header was written.
The figures were removed rather than re-measured, and work package 9 of 0.6
reads every docstring in the tree for the same reason.

## Nineteen and thirty-eight were said to be below everything published

**Said, in work package 8 of milestone 0.6:** that at the cubic homogeneous
stage this project reaches 19 where the published figures are 24 and 20, that
at the quartic gradient form it reaches 38 where they are 40 and 48, and that
"the literature was searched again before this section was written and nothing
smaller was found at either stage". The section also claimed the composition
itself as the contribution, on the ground that nobody had put those five pieces
in a row.

**True:** both numbers were already published. A commit of 30 July 2026 in
`royvanrijn/jacobian-research` derives a twelve-variable degree-three map from
Macfarlane's `F13` and states three upper bounds together — 12 at degree three,
19 cubic homogeneous, 38 for the quartic gradient form — by a different route,
a month before this project reached them.

**Found** by the maintainer, a week after the section was written.

**How the search missed it.** The queries asked for the numbers and for the
names of the constructions, and the record is a Markdown file in a GitHub
repository that those queries do not reach. That is the second time: the
eleven-variable map was in a gist and was missed the same way, and the entry
above says a check made for a number one has just reached will not find a
smaller one. This adds a second lesson to that one. A search engine is not a
literature search when the literature is in repositories, and this project has
now been corrected twice by a person who looked where the searching did not.

**Where the corrected statement lives:** `docs/references.md`, under "Against
the published figures". What it says now is that two routes reached 19 and 38
independently, which is evidence about the numbers and not about either route,
and that nothing here is first.

## Macfarlane's map was in the source archive after all

**Said, in `docs/provenance.md` and in the comment beside the exclusion list of
`pyproject.toml`:** that neither of the two maps whose licence could not be
established is in the distribution, and that Macfarlane's values "stay in
`tests/data.py`".

**True:** they were also transcribed into
`scripts/reconstruct_macfarlane13.py`, and the archive ships `/scripts`. So the
values were distributed, which is what `AGENTS.md` forbids and what the
exclusion of `tests/data.py` was put in place to prevent.

**Found** by reading the reconstruction scripts in work package 9 of milestone
0.6, while measuring something else.

**Corrected** by the pattern that already existed for the other map:
`reconstruct_alpoege19.py` reads the nineteen-dimensional map from
`tests/data.py` rather than holding it, since work package 8 of 0.5, and the
thirteen-variable one is read the same way now. The archive was rebuilt and
checked: the script it ships holds no components.

The shape is one this repository has met before, and the docstring of that very
script names it — a correction made in two places out of three. The rule about
not distributing unlicensed data was applied to one map, written into the
packaging comment, written into the provenance page, and not applied to the
second map that needed it.

## Seven findings of the audit of `0.6.0rc1`

An external audit ran the release chain, the mutation probe, sixty BCW
pipelines, forty lifts and eighty compressions, and found nothing wrong with
the BCW formulas. It found seven other things, and they fall into two groups.

**Three were faults in the code.**

`SymmetricLiftStep.transport` treated its two points asymmetrically, and
`Collision` compares its points as a *set* under COL-6. So two equal
collisions, with equal hashes, transported to two unequal ones — and both
results verified, which is the worst shape such a fault can have. The step
orients the pair itself now. Reproduced on the thirty-eight-variable pipeline
and not only on a small example.

`collision_hull` and `CompressionStep` did field arithmetic over any domain.
The elimination divides by a pivot and the polarization by `d!`. Over `ZZ` that
produced Python floats and judged independent vectors dependent; over `ZZ[T]`
it raised whatever the domain raised; a basis value outside the domain escaped
as `CoercionFailed` where CHC-2 promises `ValueError`. Both now require a field
of characteristic zero, which is the setting Theorem 3 of arXiv:2608.12543v1
works in. CHC-8 also cited DOM-1 for characteristic zero, which DOM-1 does not
say.

`SymmetricLiftStep.build` failed over an algebraic number field. Adjoining `i`
to `QQ<sqrt(2)>` gives `QQ<sqrt(2) + I>`, whose elements are algebraic numbers
over another minimal polynomial, and converting a coefficient with `convert`
tries to unify the two representations. Going through the expression they agree
on works. Nothing else in the suite had a source over such a field.

**Two were faults in what a value means.**

`CompressionStep` stored its basis entries as they arrived, so over a fraction
field `(T^2 - 1)/(T - 1)` and `T + 1` gave two steps that verify alike,
describe one restriction and compare unequal. STEP-5 asks for comparison by
mathematical content. The entries go through the coefficient domain now.

The source archive shipped a test suite that failed. `tests/data.py` is
excluded from the archive on purpose, and one test imported it unconditionally
where its neighbours use `pytest.importorskip`. `make release` did not see it,
because `build-test` installs the wheel and then runs the tests of the *working
tree*. A new gate, `make sdist-test`, unpacks the archive, installs it and runs
the suite the archive ships. The fault predates this milestone.

**Two were claims stated too widely.**

`README.md` and `CHANGELOG.md` called milestone 0.6 "the rest of the Reduction
Theorem". Theorem 2.1(b) asks in addition for a normal form linear in each
original variable, which Proposition (3.1) delivers in a second half this
library does not implement. The pages say "the second and third stages" now and
name the refinement they leave out.

`docs/provenance.md` ended by saying nothing else in the repository is somebody
else's, and did not list `examples.spacerat11`. Its own docstring carries the
attribution, the licence link and the statement of changes, so this was an
inventory gap and not a licence fault. Three documents also counted six step
types where there are seven, and several sentences of the form "every other
step" had been made false by the two step types added after them.

That last cleanup was reported as finished and was not. The audit of
`0.6.0rc2` found three more places: `kellermap.linear`, which I had *rewritten*
in the same pass and given the wrong count again; `kellermap.bcw.unipotent` and
`kellermap.bcw.homogenization`, whose claims about "every other step" I had
narrowed to "in this package" without checking that the package had gained two
more step types. A count corrected by hand in six places out of nine is the
same defect as a rule applied in two places out of three.

**What the audit says about the controls.** The mutation probe caught 34 of 34
and the coverage is 100 per cent, and neither contradicts the findings: the
domains, the interaction between `transport` and equality, and the installed
archive all lie outside what those controls examine. Two of the three code
faults are about a *value* rather than a *branch*, and a branch-based control
cannot see them.

## Alpöge's map was missing from the list of third-party material

**Said, in `docs/provenance.md` from milestone 0.6 to `0.8.0rc3`:** a list of
the third-party material in the repository, closed by the sentence that nothing
else in it is somebody else's. The list did not name Alpöge's map. **Said also,
in the docstring of `examples.alpoege`:** that `docs/references.md` records the
licensed presentation the values were checked against. That page named the
announcement and no licensed presentation.

**True:** the map and its three collision points are somebody else's. Every
chain in the repository starts from them, they are in the distribution as
`examples.alpoege` and `alpoege_collision`, and seven reconstruction scripts
and several tests hold their own copy. The announcement on X carries no
licence. Section 3 of arXiv:2608.05392v1, licensed CC BY 4.0, prints the same
map in the same coordinates and component order in equation (1), and the same
three points in Proposition 3.1. Section 3.4 of arXiv:2608.00222v1, also
CC BY 4.0, writes the map out as well.

**Found** while the release of `0.8.0` was prepared. The maintainer asked for
the closing paragraph of the list to be removed, because it told the history of
the gap the audit of `0.6.0rc1` found. Removing it showed that its first
sentence was false for a second reason.

**Now:** the list names Alpöge's map first, with the announcement, the licensed
presentation and what was compared. `docs/references.md` names the licensed
presentation under "The counterexample", which is what the docstring said it
did. The closing sentence is gone: a claim that a list is complete is a claim
nothing checks.

**Worth keeping:** the oldest piece of third-party material was the one
missing. It was in the repository before the list existed, so no work package
that brought material in had a reason to add it.

## Five findings of the audit of `0.6.0rc2`

**`make release` deleted the wheel it had just checked.** `sdist-test` began
with `rm -rf dist` and rebuilt only the archive, so after a green release the
only artefact left was the archive and `dist-check` had seen nothing else. The
archive is built into its own directory now, and `make dist-complete` requires
exactly one wheel and one archive before `dist-check` runs.

**`SYM-8` refused a collision that holds.** The residual of `rho`'s defining
equation was compared with `expand`, which does not decide equality for
rational functions: over `QQ(a, b)` a residual that is zero did not expand to
zero. `canonical.agree` decides it now, and so do the two comparisons beside
it -- the determinant of the matrix and of the source, where `1.0` over `RR`
is not `1` to `!=`.

**The orientation by `str` was not total.** `Symbol("a", positive=True)` and
`Symbol("a", negative=True)` print alike, so both sort keys were equal and a
stable sort kept the order the tuple carried: the fault of `0.6.0rc1` returned
for exactly those points, hidden by the `rho` fault above. The key is `srepr`
now, which writes the assumptions out.

**The symmetric lift had no domain boundary.** The compression got one in
`0.6.0rc2` and the lift did not, so a source over `GF(5)` reached `unify` and
ended in SymPy's `UnificationFailed`. SYM-4 now asks for the same field of
characteristic zero, which is the setting Theorem 3 states for both.

**CHC-2 and the code disagreed about an error type.** The page called it a
constructor invariant raising `ValueError` and the new field check raised
`VerificationError`. The constructor raises `ValueError` like every other
invariant of that type; `collision_hull`, which is a function that verifies its
arguments, raises `VerificationError` citing CHC-8.

Two of the five were introduced by the fixes for the previous audit, which is
worth recording as its own observation: a repair made under time pressure is
where the next fault goes in, and the second audit found more faults in the
first audit's repairs than in the code they repaired.

## Four findings of the audit of `0.6.0rc3`

**The orientation by `srepr` was not a function of equality.** The fix for the
previous audit replaced `str`, which is not injective, with `srepr`, which is
injective on *representations*: `Symbol("a", finite=True, positive=True)` and
`Symbol("a", positive=True, finite=True)` are one symbol written two ways, and
a third symbol sorts between them, so one set of points got two orientations
again. SymPy's cache hides this by reusing symbols, and every test in the suite
passed with `SYMPY_USE_CACHE=no` as well, so no control could have seen it. The
order was `Basic.compare` after that, and two regression tests run in a fresh
process with the cache off. The entry below says what `Basic.compare` does not
do; this paragraph claimed it returns zero exactly for equal expressions, and
that is the claim the next audit refuted.

That is the third orientation and the third audit to find it, which is worth
saying plainly: `str` was wrong because printing loses information, `srepr` was
wrong because it keeps information that equality does not. Both looked
structural. The property needed was never "distinguishes different things" but
"agrees on equal things", and only the third attempt was chosen for it.

**The two halves of the lift's domain check were one branch.** Joined by `or`,
the test over `GF(5)` reached the characteristic alone, and a mutation dropping
the field half was caught by the wrong test. They are two branches with two
messages now, and two probes.

**The advice to use `over_field` was wrong for a finite field**, whose field of
fractions is itself. The compression had separated the two messages; the lift
had not.

**Three texts.** SYM-4 and the docstring of `lift._field` cited CHC-4 for the
compression's domain boundary, which is CHC-2 and CHC-8; CHC-4 is about the
source being a Keller map. `AGENTS.md` listed the release gates without
`dist-complete`, which the previous release candidate had added. And a sentence
in `CHANGELOG.md` had lost its verb.

## The fourth order, and what the first three had in common

An audit of `0.6.0rc4` found that `Basic.compare` is not a function of equality
either. SymPy's public `Function` API builds a fresh class per call, so
`Function("f", real=True)(t)` and `Function("f", positive=True)(t)` are unequal
expressions of two classes with one name; `compare` separates classes by name
and returns zero both ways. Their `srepr` is the same string, and
`default_sort_key` ties on them as well, so none of the three orderings tried
so far decides here. Two equal collisions transported to two unequal results
and both verified, which is the shape all four findings have had.

The interesting part is not the fourth ordering. It is that the first three
were all wrong in one way, and the way was not visible while looking for a
better ordering.

Each was used *instead of* an equality test rather than *after* one. That put
two requirements on one key: agree on everything equal, and separate everything
unequal. `str` failed the second, `srepr` failed the first, `compare` failed
the second again. Each fix addressed the requirement the previous version had
failed and was chosen without noticing the other, which is why three audits in
a row found the same fault at the same place.

The comparison asks `left == right` first now. Everything after that sees only
values already known to differ, so the one thing required of a key there is
that it decides. The tie-break is the class -- module, qualified name, declared
assumptions -- and if even that ties, the step refuses under SYM-8 rather than
taking the order the tuple carried.

That refusal is the other half of the lesson. The three previous versions all
had a silent fallback, and a silent fallback is what turns a tie into two
verifying answers. `tests/test_lift.py` builds the undecidable pair by hand,
since SymPy's public API does not produce one, so the last resort has a control
rather than a pragma.

Two smaller things came with it. A test asserted `hash(one) == hash(b and
other)`, where `b` is truthy and the expression is `hash(other)`: the intended
claim was checked, by accident. And a line in `contracts.md` had grown past the
width the rest of the page keeps.

## The fifth order, and a page that had stopped describing it

**Said, in `0.6.0rc5`:** under SYM-8, that the order of the two lifted points
"has to be total on *expressions*", and that the implementation uses `srepr`.
The section listing what supplied data can fail named SYM-8 only as a
self-check of the library's own arithmetic. The refusal message said the two
points "have the same class", and a docstring in `tests/test_lift.py` said the
undecidable pair cannot arise from SymPy's public API.

**True:** none of the four. `srepr` was replaced in `0.6.0rc3` and by
`Basic.compare` with class metadata behind it in `0.6.0rc4`, so the sentence
had been two versions stale. Totality was never established for any of the
five orders, and cannot be read off SymPy's public API. SYM-8 can refuse a
collision that holds, which is exactly what supplied data failing an
obligation means. In the case found, the two classes differ and only the
metadata the step reads agrees. And the pair does arise from the public API:

    u = Function("g", nargs=1)(t)
    v = Function("g", nargs=(1, 2))(t)

`nargs` is not an assumption, so `default_assumptions` agrees; the name and
the module agree; `compare` returns zero both ways. `F(x) = x - x^2/(u + v)`
sends both to `uv/(u + v)`, so the collision holds, verifies, and was refused.

**Found** by an audit of `0.6.0rc5`, which built the map and both orders of
the collision and reported that they refuse identically.

**Now:** `rank` reads `_kwargs` as a fourth component, which is what SymPy's
own `UndefinedFunction.__eq__` compares and `__hash__` hashes, so two classes
that differ in it are two classes to SymPy too. SYM-8 states the refusal as an
outcome, states no totality, and appears in the list of what supplied data can
fail. The message names the four components it read.

This is the fifth order and the first correction that does not replace one. It
could not have been: since `0.6.0rc4` the last resort is a refusal, so a rank
that fails to decide gives no answer instead of two, and any later component
can only turn refusals into answers. The four orders before that each replaced
the previous one because each could still produce a wrong result. That is the
difference between refining a key and repairing one, and it is the reason this
entry is short where the one above it is long.

What it does not do is make the order total. `tests/test_lift.py` keeps the
hand-built pair as the control for the tie that remains, with its docstring
corrected: the tie is not adversarial, only that particular pair is.

## Theorem 2.1(b) was stated for the original variables only

**Said, from 0.6 until work package 2 of 0.7:** that part (b) of the Reduction
Theorem asks for a normal form linear in each *original* variable and quadratic
only in `T`. `README.md`, `CHANGELOG.md`, `docs/references.md` and
`docs/roadmap.md` all carried that reading, and the entry above repeats it.

**True:** it asks for a form linear in every variable except `T`. The
distinction is not a nuance. The unipotent reduction doubles the dimension and
the refinement itself buys coordinates, so a form that is multi-affine in the
variables the source began with and quadratic in a coordinate bought on the way
would satisfy the weaker reading and not the theorem.

**Found** by the maintainer, on the delivery of work package 2 of 0.7, against
the source.

**Now:** the four pages state the condition over every variable except `T`, and
say that the bought coordinates fall under it. Nothing measured has to be
redone. The count in `experiments/measure_multi_affine.py` exempted the
parameter and nothing else from the first run, so the figures under UNT-12 --
67, 73 and 79 -- were made against the correct reading while the prose around
them stated the weaker one. HOM-12 was worded over the fresh generator rather
than over the original variables for the same reason and is unchanged.

`CHANGELOG.md` keeps its wording in the `0.6.0` entry, which records what was
said at that release.

## The roadmap for 0.7 planned a step milestone 0.6 had built

**Said, in `docs/roadmap.md` from the plan for 0.7 until work package 2.1
closed:** that WP 3 would add the de Bondt-van den Essen step, *the one link of
the published chain this repository has never had*.

**True:** that link was `SymmetricLiftStep`, delivered in work package 6 of
milestone 0.6 under SYM-1 to SYM-12. The de Bondt-van den Essen step and the
symmetric lift are the same construction, and `docs/references.md` says so in
the entry for arXiv:2608.12543v1: part 3 of its Theorem 3 writes the gradient
form out, and that form is what `kellermap.lift` computes.

**Found** by the maintainer, asking whether WP 3 was connected to that paper. It
is, and the connection is that the paper is why the step exists here.

**How it survived.** The note was written while the step was genuinely absent.
Reading the paper closed the gap, milestone 0.6 implemented it three packages
later, and the roadmap for 0.7 was written from the older note rather than from
the tree. The tell was inside the note: it settled the domain question by
observing that the symmetric lift already requires `Q(i)`, which distinguishes
the step from the lift while naming the property the two share.

**Now:** WP 3 stays listed as withdrawn, with its wording and the reason, and
the packages behind it keep their numbers. Nothing that was built is affected;
what was wrong was a plan to build it again.

## The widened offer was assigned to a milestone that does not contain it

**Said, in three places of `docs/roadmap.md` under work package 6:** that
widening the untargeted offer -- the anchor, the grouping, the divisor degree
that work package 4 measured -- was 0.8's, and the first thing 0.8 should
settle.

**True:** milestone 0.8 is the last link of the chain, `Delta^m(P^m)`, and a
benchmark runner. Nothing about the offer was ever in it. The three levers were
not assigned to any milestone, and saying they belonged to the next one made a
plan out of a preference.

**Found** by the maintainer, who read the section and asked why, since it does
not say so.

**Now:** the levers are WP 7 of milestone 0.7, added to the packages of the
milestone whose own work package 4 produced them. The three sentences are
corrected.

The near miss worth naming: the open-question section of 0.7 does park a search
question for later -- whether a search may go up in dimension -- and it names
WP 4 as the measurement that would justify it. That is a different question.
WP 7 widens what a step may be at one map; going up changes which maps a search
will stand on. Reading one as the other is how the misassignment survived three
paragraphs.

## A bought coordinate was said not to be able to carry a sum

**Said, in `docs/roadmap.md` under work package 7, for one commit:** that no
`BCWStep` buys a coordinate carrying a sum, because Proposition (3.1) buys one
that carries one factor, and that the published eleven-variable map is
therefore not the output of a chain.

**True:** a `Fresh` slot takes an arbitrary polynomial. That is why UNT-6
exists at all -- the grouped splits offer a divisor against a sum of cofactors
-- and a step whose bought coordinate carries `-x^2 + x z_2 z_3` builds and
verifies. The conclusion drawn from it was wrong too: `peel` found a six-step
chain to that map, and component three of the map is a single step of
Proposition (3.1) written out, which the page now shows.

**Found** by the maintainer, asking for a worked example of what rewriting to
degree three means. Writing the example out is what showed the claim was false.

**Now:** the paragraph says what is actually different about the two
presentations, which is whether the abbreviations are chosen one at a time
against a residue or all at once against the original map, and it carries the
worked example.

The lesson is narrow and worth keeping: the claim was about a shape the library
does support, and one call would have settled it. It was made from the shape of
the published components rather than from the type of a slot.

## Two sections of the references page disagreed about the nineteen

**Said, in "What the pipeline of milestone 0.6 makes of it":** that the
nineteen cubic homogeneous variables the pipeline reaches are one below the
smallest figure the page records, Macfarlane's 20, and that the literature had
been checked again and nothing smaller found.

**Said, in "Against the published figures" on the same page:** that 19 and 38
are van Rijn's figures as well as this project's, by a different route and a
month earlier, and that what was new here is neither number.

**True:** the second. The first was wrong when it was written, and nothing
published since made it so.

**Found** by the maintainer, on a delivery that had just rewritten the first
sentence and attributed its falsity to version 2 of arXiv:2608.12543. That
version was read, the sentence was compared against it, and the other section
of the same page was not.

**Now:** the paragraph says the nineteen equals the smallest figure the page
records and is not below it, and names the section that had it right. The
entry for version 2 no longer presents van Rijn's two numbers as something it
adds; what it adds is the published treatment, the hull sequence, the
route-specific minimality of Proposition 8, and a monomial count this page had
no way to compare against before.

**Worth keeping:** a page long enough to contradict itself will, and the check
that catches it is reading it against itself rather than against a source. Both
sections were checked against the literature. Only one was checked against the
other.

## Three pages disagreed about how many mutation probes there are

**Said, in `scripts/mutation_probe.py`:** a running total, built one audit's
addition at a time, ending at sixty-one.

**Said, in `CHANGELOG.md` for `0.7.0rc10`:** that all 61 probe identifiers had
been read against the clauses they name.

**Said, in `docs/provenance.md`:** forty-five, which had been right at
`0.7.0rc1` and was carried forward unchanged through five release candidates.

**True:** sixty. None of the three numbers was under a gate, and the probe
sweep cannot find the disagreement: it runs the probes the set holds and says
nothing about a sentence that claims another number.

**Found** by an audit of `0.7.0rc10`, which counted the set.

**Now:** the script states one number in one sentence and
`tests/test_scripts.py` holds it against `PROBES`. The running total is gone.
Which of its increments was wrong cannot be settled from this repository,
since each is a claim about a tree that is now a tag, and the entry does not
pretend otherwise. The provenance page no longer names a count and points at
the script instead. The `0.7.0rc10` entry of the changelog keeps its wrong
number, because that entry is a record of what was claimed at that tag.

**Worth keeping:** a number that is maintained by addition is maintained by
nobody. Every place that repeated it was written in good faith from the place
before it, and the error travelled the same way. The fix that matters is not
the corrected number but the test, which is why the count is now written once
and in a shape a regular expression can find.

## The carrier figures of work package 1 are not the ones the code selects

**Said, in `docs/roadmap.md` under WP 1 of milestone 0.7, and in SYM-7:** that
`determinant()` leaves a four-by-four determinant at every BCW-reduced stage of
`spacerat11`, that the lift has 29 coordinates with a diagonal entry of one and
a carrier of 9, and that the complement is 29 by 29 with 10364 monomials.

**Measured on `0.7.0rc11`, through the chain `scripts/measure_pipeline.py`
runs:**

| stage | n | diagonal ones | carrier | complement |
| --- | ---: | ---: | ---: | ---: |
| `UnipotentStep` | 22 | 20 | 16 | 6 |
| `HomogenizationStep` | 23 | 21 | 17 | 6 |
| `CompressionStep` | 19 | 17 | 13 | 6 |
| `SymmetricLiftStep` | 38 | 28 | 10 | 28 |

The complement of the lift holds 13589 monomials. `alpoege12` still leaves four
after the unipotent step and `alpoege13` leaves six, so the four-by-four is not
a property of a BCW-reduced map either.

**Found** while smoke-testing `scripts/measure_lift_determinant.py`, which
prints the shape of the complement before it spends anything on the
determinant.

**Not established:** when the figures stopped matching, or which change moved
them. Every one of them is a claim about a tree that is now a tag, and this
entry does not guess.

**Why nothing caught it:** none of the carrier figures is under a gate.
`make measure` checks the dimensions and the monomial counts of the chain, and
those still agree with `docs/references.md` to the last digit. The carrier is
the one quantity in that table nothing recomputes, and it is the quantity SYM-7
rests its explanation on.

**Now:** re-measured and corrected on both pages, for all three chains rather
than the one the table carried, and recomputed by
`scripts/measure_pipeline.py`, which already walked those chains for the
figures it checks against `docs/references.md`. `make measure` runs it, so a
carrier that moves again fails a gate on the day it moves.

The four-by-four the pages were written around is withdrawn: it is four for
`alpoege12` and six for the other two. What survives is the sentence it was
supporting, that the complement stays small and flat while the dimension
doubles, which is what SYM-7 needs and does not need one number to say.

Two figures in that section were not re-measured and say so where they stand:
they belong to an acyclicity rule that was tried in work package 1 and is not
in the code, so there is nothing to recompute them against.

**Worth keeping:** a measurement that explains something is load-bearing, and a
load-bearing figure with no gate under it is the same object as an ungated
count. The repair is the same one the probe count got: put it where something
recomputes it.

## The deposit page turned a first-time step into a standing one

**Said, in `docs/deposit.md` under "After the deposit":** that the version DOI
is already in the repository, so what is left is the concept DOI, which Zenodo
assigns when the record is published, and that it goes into `README.md`.

**True of `0.6.0` and of no deposit after it.** A concept DOI is assigned once,
when the first record of a piece of software is published, and it resolves to
whatever the newest version is. It is not per version and not reservable. At
`0.7.0` it was already on the page, unchanged, and the instruction would have
sent the maintainer looking for a number that was there.

**Found** by the maintainer, reading the page for the `0.7.0` deposit, against
an assistant that had repeated the instruction in the same conversation
without noticing it.

**Now:** the page says the concept DOI does not change and names what does
have to be right instead, which is a choice in the form: the deposit has to be
made as a new version of the existing record. A new upload opens a second
concept, and the concept DOI in `README.md` would go on resolving to the
previous version with nothing here saying so. What is left after the deposit
is to open the concept DOI and see which version it reaches.

**Worth keeping:** a procedure written down while doing it the first time
records the first time. Everything that was one-off in it reads as standing
until somebody does it a second time, and this page had no second time between
`0.6.0` and now. The gates cannot see this class at all -- there is nothing to
recompute and no page to hold it against, only the next person to follow it.

## The roadmap stated the Vanishing Conjecture backwards

**Said, in `docs/roadmap.md` under "Version 0.8", from the close of 0.6 to the
opening of 0.8, and in the README under "Next, 0.8":** that for a quartic `P`
with nilpotent Hessian the conjecture says `Delta^m(P^m) = 0` for all large
`m`, that a counterexample is a `P` where this fails, and that the work was to
compute `Delta^m(P^m)` for the smallest `m` that decides it.

**True:** `Delta^m(P^m) = 0` for every `m >= 1` is the hypothesis, and it is
equivalent to the nilpotent Hessian (Zhao, Theorem 4.3). The conclusion is
about the other sequence: `Delta^m(P^(m+1)) = 0` for all large `m`. For a
Hessian-nilpotent `P` the first sequence vanishes by the theorem, so computing
it could never have shown a counterexample. For the second, the small values
decide nothing, and Theorem 3, part 4, of arXiv:2608.12543 gets the conclusion
from the collision and not from a computation. This paragraph went on to say
that no finite `m` decides anything; that is too strong, and the entry
"The pages said that no finite computation could decide the conclusion" below
corrects it.

The same section cited version 1 of that paper for the term count of
`Delta(P^2)`, which was then at version 2 and is now at version 3.

**Found** when milestone 0.8 opened, by reading Section 1 and the proof of
Theorem 3 of arXiv:2608.12543v2 against the roadmap, and then Zhao's paper
itself, which the project had not read before.

**Now:** `docs/milestones.md` under "What the conjecture says" states the
hypothesis and the conclusion with the numbered results they come from, and
"What a finite computation can and cannot show" says what each finite check is
worth. `README.md` says what 0.8 is for without restating the conjecture.

**Worth keeping:** the sentence named no theorem, and the project did not hold
Zhao's paper, so nothing could be checked against it. A statement of somebody
else's theorem is a citation, and it needs the number like any other.

## The pages said that no finite computation could decide the conclusion

**Said, from `0.8.0rc1`, in `src/kellermap/vanishing.py`, `docs/contracts.md`
under VAN-5 and in its milestone paragraph, `docs/api.md`, `docs/roadmap.md`
under "Version 0.8", `CHANGELOG.md`, and the entry above:** that no finite `m`,
or no finite computation, decides whether `Delta^m(P^(m+1))` vanishes
eventually, and that VAN-5 therefore cannot be finished.

**True:** small values decide nothing, but one value beyond a known bound
does. The formal inverse of `z - grad(P)` is `z + grad(Q)`, where `Q` is a sum
of the `Delta^m(P^(m+1))` up to constants (Zhao, Theorem 3.4). The term of
index `m` has degree `2m + 4`, so its gradient has degree `2m + 3`, and terms
of different index cannot cancel. A polynomial inverse of a cubic map has
degree at most `3^(n-1)` (Bass, Connell and Wright, Chapter I,
Corollary (1.4), p. 292). So a non-zero value at one `m` above
`(3^(n-1) - 3) / 2` refutes eventual vanishing. That is the argument of Zhao's
proof of Proposition 7.4, which these pages cited for the bound and not for
its consequence. At thirty-eight variables the bound has eighteen digits, so
the computation is out of reach, and deriving VAN-5 from the lift and the
collision remains the right choice. Only the reason given for it was wrong.

**Then, in `0.8.0rc2`:** the correction overreached in its turn. In four
places it called the first integer above the bound the first index that could
decide the question. The argument shows that the bound is sufficient. It does
not show that no smaller index could decide it, so that is a claim of
minimality nobody made. The module docstring also called the index bound a
bound on the degree of the inverse; the degree bound is `3^(n-1)`, and the
index bound is derived from it.

**Found** by the audit of `0.8.0rc1`, and the overreach of its correction by
the audit of `0.8.0rc2`.

**Now:** each of those places says that small values do not decide eventual
vanishing, and that a value at any index above the bound would but is out of
reach. `docs/contracts.md` under VAN-5 says once that the bound is sufficient
and is not shown to be the least.

**Worth keeping:** "cannot in principle" and "cannot in practice" are two
claims, and the second needs the figure that makes it true. The figure was on
the page, one sentence away from the stronger claim. And a correction is a
claim of its own: "the first index that could" replaced "no index can" with a
second statement that the argument did not give either.

## A third computation of the published figure was counted that does not exist

**Said, from `0.8.0rc1`, in `CHANGELOG.md`, in two places of `docs/roadmap.md`
under "Version 0.8", and in the docstrings of the Laplacian in
`scripts/measure_pipeline.py` and `scripts/reconstruct_prellberg40.py`:** that
three methods reach the 8 630 monomials of `Delta(P^2)` that the paper states
for the forty-variable form, and that the pipeline script and the
reconstruction agree on that form.

**True:** two methods reach it. `kellermap.vanishing.laplacian` is held to it
by `tests/test_vanishing.py`, and `scripts/reconstruct_prellberg40.py` reaches
it by derivatives, without the library. `scripts/measure_pipeline.py` carries a
copy of the one-pass method, but it runs that copy on the three chains of the
pipeline and never on Thompson's form. So it is not compared with the
reconstruction on any form. What it is compared with is the library's
function, on the lift of `spacerat11`, where the slow test of the witness
reaches the same 8 999.

**Found** after the audit of `0.8.0rc3`, while the entry for the release was
drafted, by asking which form each of the named scripts computes.

**Now:** each of those places names the two methods, and the copy in the
pipeline script says what it is compared with.

**Worth keeping:** a count of independent checks is a figure like any other.
Each check the sentence named existed, which is why it read as true; one of
them ran on a different object.

## The controls of the checker were promised for every change

**Said, in work package 2 of milestone 0.9, in CHK-8 of `docs/contracts.md`:**
that a file the checker accepts, changed in one coefficient, one slot or one
point, is refused, and that the refusal cites the obligation the change breaks.

**True:** that holds for a change chosen to break an obligation, and not for
every change of that kind. A file with one map and no step stays valid when a
coefficient of the map changes. A changed point can give another collision of
the same map.

**Found** by an external audit of work package 2, before anything was
implemented.

**Now:** CHK-8 asks for negative controls whose change and broken obligation
are stated in advance, and adds positive controls, changes that keep a file
valid and have to be accepted.

**Worth keeping:** the next sentence of the same paragraph said that each
control names its obligation in advance. That was the intended meaning, and
the first sentence said more than it.

## The probe runner reported every probe as caught

**Said, in this page under "Seven findings of the audit of `0.6.0rc1`":** that
the mutation probe caught 34 of 34. **Said, in `docs/contracts.md` under
"Evaluating and factorizing", of an audit of `0.7.0rc9`:** that the full sweep
still catches every mutation. **Said, in `AGENTS.md`:** that under a selection a
`CAUGHT` means what it always meant. The commit message of work package 3 of
milestone 0.9 reported its nine probes as caught.

**True:** a run of `scripts/mutation_probe.py` could not report a miss for a
probe of its set. Two tests of `tests/test_scripts.py` read the fragments of
the set from the tree. Under a probe one fragment is replaced, so both tests
failed under every probe, and the suite failed with them. Every probe was
reported as `CAUGHT`, whatever the other tests did. A selection ran the same
suite and had the same defect. The counts of probes were right. These runs did
not show that a test of its promise catches each probe. Two probes of work
package 3 had no control at all: a key twice in an object, FMT-1, and a
witness on a step that is not a lift, FMT-9.

Since when cannot be settled from this repository. The sweep test came with
the working copy at `0.4.0rc14`, as the comment above it says, when the set
held twelve probes. The fragment test is not dated. The ten misses of the
first run in 0.4 were reported before both.

**Found** in work package 4 of milestone 0.9. The new probes of the checker
were run against `tests/test_checker.py` alone, and two of them were missed
there. The question why the probes of work package 3 had passed led to the two
tests.

**Now:** the tests that read the set from the tree carry the marker
`probe_set`, and the runner leaves out exactly those. Every run starts with a
control, a probe that changes nothing a test can see. It has to be missed, and
a run whose control is caught stops before it reports anything.
`tests/test_scripts.py` checks in a project of its own that the runner reports
a miss where there is one. The docstring of `scripts/mutation_probe.py`
describes it. The first whole sweep after work package 4.1 is the first that
can show a gap in the set.

**Worth keeping:** the runner is a check of the other checks, and it had no
negative control of its own. A tool that can only answer yes needs what every
other check here needs: a case where the answer has to be no.

## A collision the checker verified could not be written or shown

**Said, by `docs/contracts.md` as released with `0.9.0`:** under FMT-12 and
TEX-3, that `dumps` writes every certificate it can hold and that the view is
made from the text `Certificate.loads(text).dumps()` returns. Under FMT-8,
that a base lies in a polynomial ring and in a field of fractions over a base
that contains it.

**True:** for a map over a base, `dumps` tried only the bases and the
quadratic fields. A collision whose points hold a parameter, which FMT-8
allows and both readers accept, had no domain on that list. The file of
`x^2` over `ZZ` with the points `t` and `-t` over `ZZ[t]` was `VERIFIED` by
the checker and by `kellermap verify`. `dumps` refused it under FMT-5, and
`kellermap latex` refused it with exit status 1, because the view writes the
file again first.

**Found** by the audit of `0.10.0rc1`, which wrote that file.

**Now:** FMT-8 adds the polynomial rings and then the fields of fractions in
the free symbols of the collision, sorted by name, to the order `dumps` tries
for a map over a base. TEX-5 shows the parameters of a collision by its rule.
`tests/test_certificate.py` writes and reads back `t, -t`, `1/t, -1/t` and a
collision in `t1` and `t_1`, and `tests/test_latex.py` shows the last.

**Worth keeping:** the readers and the writer had one list each, and the
lists disagreed in one corner. A test that writes what a reader accepts finds
such a corner; a test that reads what the writer writes does not.

## A number with too many digits was refused without an obligation

**Said, by `docs/contracts.md` as released with `0.9.0`:** under "Which of
these can fail on supplied data", that FMT-1 and FMT-6 can fail on a file from
outside, and that each of them is a reason to refuse it. Under CHK-6, that the
checker exits with 1 for a refused file and with 2 for an error of the call.

**True:** FMT-6 set no limit on the length of a number. Python limits the
conversion between an integer and its decimal text, by default to 4300
digits. A coefficient or the version with more digits made both readers fail
with a `ValueError` that named no obligation. `kellermap verify` reported it
as an error of the call and exited with 2, and `kellermap latex` printed a
traceback. In a process with that limit lifted the same file reached the
checks, so whether a file was read depended on the process.

**Found** by the audit of `0.10.0rc1`, which wrote a coefficient and a version
of 4301 digits into the file of the chain to `securityqq10`.

**Now:** FMT-6 limits a number and a JSON integer to 4300 digits. Both readers
refuse a longer one under FMT-6, before Python converts it, and `dumps`
refuses to write one. The limit of the process is not changed.
`tests/test_certificate.py`, `tests/test_checker.py` and `tests/test_cli.py`
hold the cases with the limit of the process at its default, lifted and
raised, and five probes of `scripts/mutation_probe.py` remove each check.

**Worth keeping:** a limit that a file format does not state is still a
limit, set by whatever the reader runs on. Stating it makes it the same for
every reader.

## A radicand could stop both readers

**Said, by `docs/contracts.md` as released with `0.9.0`:** under FMT-5, that
the domain of a collision may be a quadratic field `QQ(sqrt(d))` for a
square-free integer `d` other than `0`, `1` and `-1`, and nothing about the
length of `d`.

**True:** both readers check that `d` is square-free by factoring it. A
product of two primes of 31 digits each kept either reader busy for more than
a minute, so a file of a few hundred bytes could stop the checker before any
check of mathematics ran.

**Found** while work package 6.5 of milestone 0.10 was tested, not by an audit.
The test of a radicand of 4301 digits ran the old code in a process with the
limit of Python lifted, and it did not finish.

**Now:** FMT-5 limits the radicand to 20 digits. Both readers refuse a longer
one under FMT-5 before they factor it, and `dumps` does not try a quadratic
field with a longer one. `tests/test_certificate.py` and
`tests/test_checker.py` hold a prime of 21 digits, positive and negative, and a
prime of 20 digits as the control, and three probes of
`scripts/mutation_probe.py` remove each check.

**Worth keeping:** a check that is cheap for the values a project uses can be
expensive for the values a file can hold. The limit belongs where the value is
read, before the expensive step.

## A collision over a real quadratic field could not be read

**Said, by `docs/contracts.md` as released with `0.9.0`:** under FMT-5, that
the domain of a collision may be a quadratic field, and that an element
`[a, b]` is `a + b sqrt(d)`. Under FMT-12, that `dumps` writes the domain
FMT-8 chooses, and that reading inverts writing.

**True:** both readers built `a + b sqrt(d)` as an expression and let SymPy
find it in the field. SymPy does that numerically, and with SymPy 1.14 it
failed on `10**100 sqrt(2)`. Both readers raised `CoercionFailed`, which names
no obligation, and `kellermap verify` and `kellermap latex` ended with a
traceback. `dumps` made the same conversion, took the failure for a
coordinate outside the field, and refused the collision under FMT-5. Every
number of the file was within FMT-6, and its radicand within FMT-5.

**Found** by the audit of `0.10.0rc2`, with `x^2` at `+-10**100 sqrt(2)`.

**Now:** both readers build the element from `a` and `b` in the basis of
FMT-5. `dumps` splits a coordinate into the two parts, and only a coordinate
that does not split is left to SymPy. `tests/test_certificate.py`,
`tests/test_checker.py` and `tests/test_cli.py` hold the cases, and four
probes of `scripts/mutation_probe.py` remove the corrections.

**Worth keeping:** a file that gives an element in a basis already says what
the element is. Asking a library to find it again adds a step that can fail.

## A value too long to write made a failure lose its obligation

**Said, by `docs/contracts.md` as released with `0.9.0`:** under STEP-1, that
`verify()` raises `VerificationError` when an obligation fails. Under FMT-11,
that a failure of `Certificate.verify()` names the obligation of the part and
where it failed.

**True:** several messages wrote a computed value, such as an image or a
determinant. Python converts an integer to decimal text only up to a limit,
and a computed value can pass it when every number of the file is within
FMT-6. The message then raised a `ValueError`, and `verify()` raised that
instead of the failure. The file of `x^4300` at `10` and `-10` with the image
`0` failed this way instead of under COL-3, and a normalizing step over `ZZ`
with coefficients of 4300 digits instead of under LIN-6. The checker refused
both files correctly.

**Found** by the audit of `0.10.0rc2`, at COL-3. LIN-6 was found by the search
that followed.

**Now:** STEP-1 says that such a message writes a note in place of the value.
Every message of the library passes a computed value through
`kellermap.errors.shown`, and a test of `tests/test_errors.py` reads the
modules and holds them to it. `tests/test_certificate.py` and
`tests/test_checker.py` hold the two files, and three probes of
`scripts/mutation_probe.py` remove the guard and its uses.

**Worth keeping:** a message is code too, and it can fail. A limit on what a
file holds does not limit what is computed from it.

## A collision read back from its file could compare unequal

**Said, by `docs/contracts.md` as released with `0.9.0`:** under FMT-12, that
`loads(dumps(c))` has the collisions of `c`, equal by value, and that
`dumps(loads(t))` is `t` for every text `t` that `dumps` wrote. Under FMT-8,
that a file writes the first domain of its list that holds the coordinates.

**True:** `Collision` compares its points in the normal form of
`kellermap.canonical`. That form kept a square root in a denominator and a
cube root as they were written. The readers give a coordinate as
`a + b sqrt(d)`. A collision at `1/(1 + sqrt(2))` was read back at
`sqrt(2) - 1`, and at the cube root of `7 + 5 sqrt(2)` at `1 + sqrt(2)`. The
two compared unequal, though the text read back to itself. The same held over
`QQ(sqrt(-23))`, the field of Gao's map, for a point such as
`1/(1 + sqrt(-23))`, and for `sqrt(2)` written as a quotient with five square
roots in the denominator. The cube root of `7 + 5 sqrt(2)` minus `sqrt(2)` is `1`.
`dumps` wrote it over `QQ(sqrt(2))` and not over `ZZ`, and its text did not
read back to itself. A cube root of `-1` was refused under FMT-5, though it
lies in `QQ(sqrt(-3))`. No verdict was wrong: COL-3 and COL-4 decide with
`agree`, which found the points equal.

The form also kept a large square factor in a radicand. With the primes
`p = 65537` and `q = 65539`, a collision at `sqrt(p^2 q)` was written over
`QQ(sqrt(q))` and read back at `p sqrt(q)`, and the two compared unequal. In a
process that had written such a file, a second `Collision` at the same root
could stop with an `AttributeError` that names no obligation: SymPy remembers
the factorization `dumps` made, and its `sqrtdenest` does not expect a root
that becomes a product when it is built again.

**Found** in work package 7.1 of milestone 0.10, while the finding of the
audit of `0.10.0rc2` on large coordinates was corrected. The cube roots were
found by the work package that corrected it. The quotient with five roots was
found by the audit of `0.10.0rc3`, after work package 7.3 had said the defect
was corrected. The square factor was found by the audit of `0.10.0rc4`, after
work package 8.2 had said the same, and the `AttributeError` in work package
9.1, by a test written for the square factor.

**Now:** FMT-12 is unchanged, and the code follows it. The normal form writes
a number of degree one or two as `a + b sqrt(d)`, and it clears every square
root from a denominator, without a limit on the number of terms. It takes a
square factor out of a radicand of at most 20 digits, and out of a longer one
where another coordinate of the collision shows the factor.
`docs/contracts.md` says so under `Collision`, and the module
`kellermap.canonical` states the boundary. `tests/test_canonical.py`,
`tests/test_collision.py` and `tests/test_certificate.py` hold the cases above,
and eleven probes of `scripts/mutation_probe.py` remove the steps.

Work package 7.3 wrote this paragraph first, and it said that the form is
reached wherever SymPy computes the minimal polynomial. That was wrong, since
a number written with square roots did not go through its minimal polynomial,
and `radsimp` cleared the denominator only up to four terms. Work package 8.2
corrected the code and this paragraph. Neither was in a release. The roadmap
and the module said after work package 8.2 that no file holds a radicand with
a large square factor, and that was wrong as well.

**Worth keeping:** a round trip that compares texts does not test the
equality of the objects. Both halves of FMT-12 need a test of their own.

## A rounded evaluation was accepted as a collision

**Said, by `docs/contracts.md` as released with `0.9.0`:** under COL-3, that
`verify()` checks by evaluation that `F` sends every point to the image. Under
FMT-11, that `Certificate.verify()` checks every collision of a certificate.

**True:** a point or a map could hold a `Float`, and then the evaluation was
rounded. `Collision.at` built a collision of the injective map `x + 10^20` at
`0.25` and `0.5`, with the image `10^20`, and `Collision.verify` and
`Certificate.verify` accepted it. The same held for `x + 1` at `1e-30` and
`2e-30`, and for a map with a `Float` coefficient at exact points. Over `QQ`,
two `Float`s that both round `0.1` were accepted as two points. The checker
refused every file written from these collisions, under COL-3 or COL-4, since
a file holds exact numbers only. So the false verdict was in the Python
interface and not in a file.

**Found** by the audit of `0.10.0rc3`. `0.9.0` has it as well.

**Now:** COL-8 says that a collision holds no `Float` and that `verify()`
refuses a map over an inexact domain or with a `Float` in a component.
`tests/test_collision.py`, `tests/test_errors.py` and
`tests/test_certificate.py` hold the cases, and four probes of
`scripts/mutation_probe.py` remove the checks.

**Worth keeping:** a check of exact equality must not run on rounded values.
Say which numbers an obligation accepts, not only how it compares them.

## An infinite value was accepted as two points

**Said, by `docs/contracts.md` as released with `0.9.0`:** under COL-4, that a
`Collision` whose points coincide cannot be built.

**True:** a coordinate could be `oo`, `-oo`, `zoo` or `nan`, as a SymPy value
or as a Python float. COL-4 finds two points equal when their difference is
zero, and `oo - oo` is `nan`. So `Collision.at` built a collision of the zero
map at `oo` and `oo`, and `Certificate.verify` accepted it. The same held for
`AccumBounds(0, 1)`, for `O(t)`, and for a quotient whose denominator is zero
and is only seen to be zero in the normal form. `dumps` refused every such
collision under FMT-5, so no file held one. The zero map is not injective. No
false collision of an injective map was found.

**Found** by the audit of `0.10.0rc5`, at the infinities, at `nan` and at the
quotient. `0.9.0` has it as well. `AccumBounds` and `O(t)` were found when the
finding was checked.

**Now:** COL-8 refuses a coordinate whose difference with itself is not zero.
`tests/test_collision.py` and `tests/test_errors.py` hold the cases, and two
probes of `scripts/mutation_probe.py` remove the check.

**Worth keeping:** a test for equality that answers "not shown equal" does not
show that two values differ.

## A root that SymPy had not evaluated stopped the constructor

**Said, by `docs/contracts.md` as released with `0.9.0`:** under COL-4, that
equality of points is decided by value, so that two spellings of one point are
one point.

**True:** `sqrt(-23)` made with `evaluate=False` is another spelling of
`i sqrt(23)`. `Collision` stopped at it with an `AttributeError` that names no
obligation. The same held for the unevaluated roots of `-2`, `-1`, `0` and `1`,
for a root whose radicand is an unevaluated sum, and for each of these inside
a larger expression. `sympify` with `evaluate=False` makes such roots.
`sqrtdenest` of SymPy builds each part of an expression again and expects that
a root stays a root. No wrong result was returned.

**Found** by the audit of `0.10.0rc5`, at a root with an integer under it.
`0.9.0` has it as well. The unevaluated sum was found when the finding was
checked.

**Now:** the normal form builds the whole expression again before it calls
`sqrtdenest`. `tests/test_canonical.py`, `tests/test_collision.py` and
`tests/test_certificate.py` hold the cases, and two probes of
`scripts/mutation_probe.py` remove the step.

**Worth keeping:** the entry "A collision read back from its file could compare
unequal" names an `AttributeError` with the same cause. It was corrected there
for one kind of root. When a library stops at an input, ask what it assumes
about all inputs, and not only about the one at hand.

## The Artin–Schreier example named the wrong map

**Said, by `docs/contracts.md` as released with `0.7.0`, `0.8.0` and `0.9.0`:**
among the reasons for COL-7, that over a field of characteristic `p` the
Artin–Schreier map `X + X^p` has Jacobian one and identifies the `p` elements
of the prime field. The docstring of `_characteristic_zero` in `collision.py`
said the same.

**True:** on the prime field `x^p = x`, so `X + X^p` is `X -> 2X` there, which
is injective for odd `p`. For `p = 3` the images of `0`, `1`, `2` are `0`, `2`,
`1`. The map that sends the prime field to zero is `X - X^p`. Over `GF(2)` the
two are one map, so the example `X + X^2` over `GF(2)` in `docs/api.md` was
right. COL-7 itself was not affected.

**Found** by the audit of `0.10.0rc3`.

**Now:** both places name `X - X^p` and say that they named `X + X^p` before.

**Worth keeping:** check a general example at a second case. The case `p = 2`
hides the sign.

## The report of the checker confirmed claims whose checks were left out

**Said, by `kellermap_check` as released with `0.9.0`, and by `kellermap
verify`:** under `claims`, the statements of a file that the checker
confirmed, whatever checks the caller had left out with `--skip`. CHK-7 in
`docs/contracts.md` says that `claims` holds what the checker confirmed.

**True:** the claims were taken from the file and not from the checks. With a
check left out, the report could state a claim that is false. Three cases on
the file of the chain to `securityqq10`: with the last point of a collision
replaced by its first, `--skip COL-4` confirmed three distinct points. With
the first coordinate of the image set to zero, `--skip COL-3` confirmed the
collision. With the coefficient of the last step doubled, `--skip BCW-1`
confirmed that the step takes its map to the next. The verdict was
`INCOMPLETE` each time, and the exit status 3, as CHK-6 asks. The defect was
in what the report said beside the verdict. Without `--skip` the report was
right, so a `VERIFIED` file was never affected.

**Found** by the audit of `0.10.0rc1`, which made the three changes.

**Now:** CHK-7 binds each claim to the checks of the objects it is about. A
claim is stated only when none of them was left out, and otherwise it goes to
what is not claimed, with the identifiers left out. The report also withdraws
the Keller property of map 0 when the check of the first step that would show
it was left out. `tests/test_checker.py` holds the three cases, through
`check` and through the command line, and three probes of
`scripts/mutation_probe.py` remove each binding.

**Worth keeping:** a report has two parts, the verdict and the text beside it.
The controls of CHK-8 tested the verdict. The text needs controls of its own.

## The release 0.9.0 called figures the smallest that were not

**Said, in `docs/references.md` as released with `0.9.0`:** under "What that
does and does not establish", that composing published constructions reaches
the smallest figures anybody has published at the cubic homogeneous stage and
for the quartic gradient form, which were 19 and 38. Under "What the pipeline
of milestone 0.6 makes of it", that 19 equals the smallest cubic homogeneous
figure the page records. Under "What the comparison establishes", that 13 is
the smallest count recorded at degree three. The docstring of
`examples.spacerat11` called eleven the smallest dimension at degree three
this project knows of.

**True:** de Bondt, arXiv:2610.24889v1, published 18 cubic homogeneous
variables and a quartic in 36 on 17 October 2026, two weeks before the
release. The sentence about 13 was wrong for longer. It contradicted the table
on the same page, which has listed Spacerat's eleven since milestone 0.6. The
sentence about eleven became wrong after the release, when keller-zero
published a map of degree three in ten variables on 27 November 2026.

**Found** when milestone 0.10 opened, by a search of the literature that
`AGENTS.md` asks for before a number leaves the repository. That search was not
made for the release of 0.9. The sentence about 13 was found while the page
was corrected.

**Now:** `docs/references.md` lists the new figures in its tables by stage and
says that de Bondt's are smaller than 19 and 38. The sentences above say what
holds now, and none of them names a smallest figure. The docstring of `spacerat11` no longer
calls eleven the smallest. The roadmap of 0.10 records the measurement that
takes the pipeline to 18 and 36 from two other maps.

**Worth keeping:** 0.9 changed no figure, and that made the check look
unnecessary. A figure can become wrong without any change in this repository,
because its claim is about the literature. The check is owed at every release
that ships the claim.

## The references page said that `F13` could not be in the suite

**Said, in `docs/references.md` under "Related counterexamples, by stage":**
that Macfarlane's `F13` is not in the suite and cannot be, because its
repository carries no licence, and the table at degree three marked it "no".

**True:** `tests/data.py` holds it as `MACFARLANE_COMPONENTS`, and the tests
and `scripts/reconstruct_macfarlane13.py` read it from there.
`docs/provenance.md` said so correctly. The reason given was right; the
conclusion ignored the file that exists for this case.

**Found** in work package 3.1 of milestone 0.10, while the same paragraph was
changed for de Bondt's twelve.

**Now:** the table marks `F13` as in the suite from a checkout, as it marks
the nineteen-dimensional map, and the paragraph says where it stands.

**Worth keeping:** a sentence about the suite is a claim about the code, and
`tests/data.py` is part of the suite even though no distribution ships it.

## Two spellings of one number were accepted as two points

**Said, by `docs/contracts.md` as released with `0.9.0`:** under COL-4, that
equality of points is decided by value, so that two spellings of one point are
one point.

**True:** that held for the numbers whose normal form `kellermap.canonical`
finds. `sin(1)^2 + cos(1)^2` and `1` were accepted as two points, and so were
`log(6)` and `log(2) + log(3)`, and `e^i` and `cos(1) + i sin(1)`. The same
held for functions of a parameter. `dumps` refuses each of these numbers, so
no file held such a collision.

**Found** when the findings of the audit of `0.10.0rc5` were checked. The audit
does not name it. `0.9.0` has it as well.

**Now:** COL-4 asks for a proof that two points are distinct, and it says which
proofs there are. A pair without one is refused. `tests/test_canonical.py` and
`tests/test_collision.py` hold the cases.

**Worth keeping:** a number that a program computes is not a proof that the
exact value is not zero, unless the program also bounds the error. The strict
evaluation of SymPy was tried first. It returned `-3e-135` for the error
function at `sin(1)^2 + cos(1)^2 - 1`, which is zero.

## A parameter assumed to be zero gave two points

**Said, by `docs/contracts.md` as released with `0.9.0`:** under COL-4, that a
`Collision` whose points coincide cannot be built.

**True:** a SymPy symbol can carry assumptions, and COL-4 took no notice of
them where the difference of two coordinates is rational. With `z` assumed to
be zero, `z` and `-z` were accepted as two points, and `Certificate.verify`
accepted them as a collision of the square map. The same held for `a - 2` and
`2 - a` where `a` is assumed to be prime and even, and for every other
difference that the assumptions make zero. A file holds no assumption, and
`dumps` refused each of these collisions, so no file held one.

**Found** by the audit of `0.10.0rc6`. `0.9.0` has it as well.

**Now:** COL-4 gives a parameter with assumptions a value that satisfies them,
and the difference has to be nonzero there, at a value where both points are
defined. `tests/test_canonical.py` and `tests/test_collision.py` hold the
cases.

**Worth keeping:** a parameter with assumptions is not an indeterminate. It
stands for the values that satisfy them, and that can be one value only.

## A coordinate without a value was accepted

**Said, by `docs/contracts.md` as released with `0.9.0`:** under `Collision`,
that a collision is stated about points of `k^n`.

**True:** `1/z` was accepted as a coordinate where `z` is assumed to be zero,
beside another coordinate that tells the points apart. Such an expression has
no value, so there is no point. The same held for `1/(a - 2)` where `a` is
assumed to be prime and even, and for a parameter assumed to be infinite.
`dumps` refused each of them, so no file held one.

**Found** when the findings of the audit of `0.10.0rc6` were checked. The audit
does not name it. `0.9.0` has it as well.

**Now:** COL-8 refuses a coordinate that is undefined at every value of its
parameters that was put in. `tests/test_collision.py` holds the cases.

**Worth keeping:** an expression that equals itself need not have a value.

## Points were accepted that have no common value

**Said, by `docs/contracts.md` as released with `0.9.0`:** of `Collision`:
"Distinct points of `k^n` sharing one image."

**True:** where parameters carry assumptions, `Certificate.verify` accepted
points for which no value of the parameters gives such a collision. Let `e` be
`0` or `1`. The points `(e, totient(1 - e))` and `(0, totient(1 - e))` differ at
`e = 1` only, where the totient of `0` is not defined. With two such parameters
and their sum `s`, the three points `1/s`, `1/(s - 1)` and `1/(s - 2)` were
accepted, and at each of the three values of `s` one of them has a pole. The
points `0`, `1` and `e` were accepted as three, and they are never more than
two. A parameter without assumptions gave the first case as well, beside a
Kronecker delta. `dumps` refused each of these, so no file held one.

**Found** by the audit of `0.10.0rc7`, except for `0`, `1` and `e`, which it
names and does not count as a defect. `0.9.0` has all of it.

**Now:** COL-4 asks for one choice of the parameters at which every coordinate
is proved to have a value and every two points are proved to differ.
`tests/test_collision.py` holds the cases.

**Worth keeping:** a value that was not seen to be missing is not a value that
was shown. The proof has to carry both statements.

## A function had two values at one argument

**Said, by `docs/contracts.md` as released with `0.9.0`:** of `Collision`:
"Distinct points of `k^n` sharing one image."

**True:** `Certificate.verify` accepted points that differ only where an
undefined function would need two values at one argument. Let `d` be `1` at
`t = 3` and `0` elsewhere, as a Kronecker delta. The points
`(d, 1/(f(t) - f(3)))` and `(0, 1/(f(t) - f(3)))` differ at `t = 3` only, and
there the second coordinate has a pole, whatever `f` is. `dumps` refused each
of these, so no file held one.

**Found** by the audit of `0.10.0rc7`. `0.9.0` has it as well.

**Now:** COL-4 gives a function one value at one argument, and different values
only at arguments that are shown to differ. `tests/test_collision.py` holds the
cases.

**Worth keeping:** `f(t)` and `f(3)` are two expressions and need not be two
values.

## A factor that is zero hid a pole

**Said, by `docs/contracts.md` as released with `0.9.0`:** of `Collision`:
"Distinct points of `k^n` sharing one image."

**True:** `Certificate.verify` accepted points that are equal wherever both have
a value. Let `a` be `sin(1)^2 + cos(1)^2`, which is `1`, and let `e` be `0` or
`1`. The coordinate `(1 - e)/(e - a)^2` is `1` at `e = 0` and has a pole at
`e = 1`. It was accepted as different from `1`. SymPy does not see that the
denominator is zero at `e = 1`, and it writes the product with the factor zero
as zero. The same held without assumptions, for `(t - 3)/(t - 2 - a)^2` beside
a Kronecker delta. `dumps` refused each of these, so no file held one.

**Found** by the audit of `0.10.0rc8`. `0.9.0` has it as well.

**Now:** COL-4 asks for a value of every part before SymPy puts the parts
together. `tests/test_collision.py` holds the cases.

**Worth keeping:** a simplification can remove the part that had no value. What
is checked after it is another expression.

## A coordinate without any value was accepted beside another one

**Said, by `docs/contracts.md` as released with `0.9.0`:** under `Collision`,
that a collision is stated about points of `k^n`.

**True:** `Certificate.verify` accepted a coordinate that has no value at any
choice of its parameters, if another coordinate tells the points apart. Let `e`
be `0` or `1`. `totient(e(1 - e))` is the totient of `0` in both cases, which is
not defined. Beside `0` and `1` it was accepted as a coordinate of two points.
The same held for `1/(f(1) - f(a))` with `a = sin(1)^2 + cos(1)^2`. `dumps`
refused each of these, so no file held one.

**Found** by the audit of `0.10.0rc8`. `0.9.0` has it as well. The
candidates of `0.10.0` refused some of these coordinates, and COL-4 of
`0.10.0rc8` allowed the others by an exception.

**Now:** COL-4 asks for a proof that every coordinate has a value. So it also
refuses coordinates such as `erf(1)`, which have a value that it cannot show.
`tests/test_collision.py` holds the cases.

**Worth keeping:** an exception for what is not known also lets through what is
wrong.

## An error of SymPy stopped the constructor

**Said, by `docs/contracts.md` as released with `0.9.0`:** under COL-4: "the
constructor raises `ValueError`." The module `kellermap.errors` says that the
exception of a constructor carries the identifier of its obligation.

**True:** SymPy can stop with an error while it computes a normal form. At the
coordinate `log(1/log(a)) + t` with `a = sin(1)^2 + cos(1)^2` it divides by
zero, and the constructor of `Collision` ended with that `ZeroDivisionError`. No
collision was accepted, but the failure named no obligation. The same holds for
other errors, such as a `RecursionError`. `Collision.at` has the defect at a
second place. It evaluates the map at the first point before the constructor
runs. For the map `x + sqrt(2)` and the points `1/log(a)` and `0` that
evaluation divides by zero.

**Found** when the findings of the audit of `0.10.0rc8` were checked. The audit
does not name it. The second place was missed then, and the audit of `0.10.0rc9`
found it. `0.9.0` has both.

**Now:** the constructor refuses the points under COL-4. `verify()` raises under
COL-3, and so does `at()` at the first point. The error of SymPy is the cause of
the exception.
`tests/test_collision.py` holds the cases.

**Worth keeping:** a list of the errors that another library raises is never
complete.

## Two parameters became one expression, and a false collision was accepted

**Said, by `docs/architecture.md` as released with `0.9.0`:** "Every other
symbol occurring in a component belongs to the coefficient domain." And by
`docs/contracts.md`: "The image is the image."

**True:** `Certificate.verify` accepted collisions of maps that are injective.
SymPy takes any expressions as the parameters of a coefficient domain and
treats them as independent. The library computed in the domain and read the
result as an expression, where they are not independent. Over `QQ(t, t^2)` with
the parameters `U` and `V` the map `(V - U^2) x` has an inverse. As an
expression its coefficient is zero, so `0` and `1` were accepted as two points
with one image, and `determinant()` was zero. Over `QQ(x^2)` the parameter holds
the variable of the map, so the translation `x + U` was evaluated as `x + x^2`.
The same held for one symbol at two levels of a domain, as in `QQ[t][z][t]`,
and for a domain such as `EX[t]`.

These domains have to be built by hand and given to `from_ring`. No file held
one, and none of the maps of this project uses one. The constructor from
expressions chose a domain such as `ZZ[pi]`, where the parameter is no symbol.
No false collision is known there. But `extend()` could give a new variable a
name that a coefficient such as `sin(x2)` holds.

**Found** by the audit of `0.10.0rc10`. `EX[t]` was found when the audit was
checked. `0.9.0` has all of it.

**Now:** MAP-5 refuses such a domain when the map is built. The constructor from
expressions uses `EX` for `pi` and `sin(t)`. `tests/test_polynomial_map.py`
holds the cases.

**Worth keeping:** two parameters are independent only if nothing relates what
they are written as.

## A message failed at the coefficient domain, and the obligation was lost

**Said, by `docs/contracts.md` as released with `0.9.0`:** `verify()` raises
`VerificationError`, which names the obligation. FMT-5 there: "Writing a map or
a collision over any other domain is refused and cites this obligation."

**True:** the message wrote the domain, and that can fail. The text of a finite
field holds its prime, and Python does not write an integer of more than 4300
digits. COL-7 and other refusals then ended with a `ValueError` that names
nothing. `dumps` stopped with an `AttributeError` at the map `x^2 + pi`, because
it asked `pi` for its name. Nothing false was accepted.

**Found** by the audit of `0.10.0rc10`. The entry on values that are too long to
write is the same defect. It was corrected for computed values, and domains were
listed as safe.

**Now:** a message writes a note in place of such a domain, STEP-1, and `dumps`
cites FMT-5. `tests/test_errors.py` reads the source of every message for it.

## A collision was accepted for a map with a coefficient that has no value

**Said, by `docs/contracts.md` as released with `0.9.0`:** COL-3, that `F` sends
every point to the image.

**True:** a coefficient of `F` could be an expression without a value. With `a`
for `sin(1)^2 + cos(1)^2`, which is `1`, the map `x(x - 1)/(a - 1)` divides by
zero. `Certificate.verify` accepted `0` and `1` as its collision, because the
coefficient cancels in the comparison. No file held such a map.

**Found** when the findings of the audit of `0.10.0rc10` were checked.

**Now:** COL-9 asks for a proof that every coefficient of a map over `EX` has a
value. `tests/test_collision.py` holds the cases.

**Worth keeping:** the proof that COL-4 asks of the points is needed for the map
as well.

## A residue class became a free symbol, and a false collision was accepted

**Said, by `docs/contracts.md` as released with `0.9.0`:** COL-3, that `F` sends
every point to the image.

**True:** `Certificate.verify` accepted collisions of maps that are injective,
over a domain that SymPy calls `FiniteExtension`. An element of `QQ[t]/(t^2 - 2)`
is a class, and SymPy writes it as an expression in the symbol `t`. The relation
`t^2 = 2` is not in the expression. So the identity had the collision of `t^2`
and `2`, which are two expressions and one element. With `x` for `t` the
translation `x - a`, where `a^2 = 2`, was read as `x - x`, and `sqrt(2)` and
`-sqrt(2)` were accepted.

Such a domain has to be built by hand and given to `from_ring`. No file held one,
and none of the maps of this project uses one.

**Found** by the audit of `0.10.0rc11`.

**Now:** MAP-5 lists the domains a map can have, and `FiniteExtension` is not
among them. `tests/test_polynomial_map.py` holds the cases.

**Worth keeping:** a list of what is allowed answers for the types nobody has
looked at. A list of what is refused does not.

## A step verified although its data held the name of a new variable

**Said, by `docs/contracts.md` as released with `0.9.0`:** BCW-3, that a factor
with a fresh variable "cannot be built at all", and CHC-5, that a generator of
the target is new.

**True:** over `EX` both could be built. `EX` takes every expression for a
coefficient, also one with the name of a variable that the step introduces. A
`BCWStep` with the factor `u x^2` and the fresh variable `u` was built and
verified. A `CompressionStep` with the basis vector `(u, 0)` and the variable `u`
verified as well, although its embedding was written as `u -> (u^2, 0)`, which is
not linear. No false collision is known from it. A map over `EX` had to be given
to `from_ring`, and no file held one.

**Found** by the audit of `0.10.0rc11`.

**Now:** the constructors compare the names, MAP-5. `tests/test_polynomial_map.py`
holds the cases.

## A step divided by an expression that is zero

**Said, by `docs/contracts.md` as released with `0.9.0`:** LIN-6, that
"`det J(source)(0)` has to be a unit of the coefficient domain", and CHC-2, that
the basis vectors "are linearly independent".

**True:** over `EX` neither was shown. Let `b` be `sin(1)^2 + cos(1)^2 - 1`, which
is zero. SymPy does not see that, and `EX` divides by `b`. So `b x`, which is the
zero map, was normalized to the identity, and the step verified. A basis vector
`(b, 0)` passed as independent. The hull of the points `(b, s)` and `(b, -s)` had
dimension two, and the true dimension is one. `conjugate` accepted `b` as an
entry.

The same holds without a division. A translation by `1/b`, or a `BCWStep` with
`1/b` in a factor, verified as well. And two scalings by `e` and by `1 - e`, where
`e` is `0` or `1`, made a chain that verified, although no value of `e` makes both
invertible. No false collision is known from any of this, since COL-3 and COL-4
look at the points. A map over `EX` had to be given to `from_ring`, and no file
held one.

**Found** by the audit of `0.10.0rc11`, for the division. The steps without one
and the chain were found when the finding was checked and corrected.

**Now:** STEP-6 asks that the maps and the data of a step have values together,
with the reciprocals its inverse needs. RED-9 asks it of a chain, and FAC-1,
CHC-2, CHC-8 and CNJ-1 of a unit over `EX`. `tests/test_step_values.py` holds the
cases.

**Worth keeping:** an identity between fractions says something only where the
fractions have values.

## A check of the compression had no control

**Said, by `docs/contracts.md` as released with `0.9.0`:** RED-5, that the output
check inside `transport()` "has a control of its own for each step type".

**True:** `CompressionStep.transport` had none. The check was there and worked. A
probe that removes it was reported as `CAUGHT`, because a count of
`scripts/benchmark_counts.json` moves with it. No test had asked whether a step
with a wrong target is refused.

**Found** in work package 16.2 of milestone 0.10, when its probes were run without
the test of the counts.

**Now:** `tests/test_compression.py` holds the control. The test of the counts
carries the marker `cost`, and the runner of the probes leaves it out.

**Worth keeping:** a probe is caught by the first test that fails, and that need
not be a test of the promise.

## An algebraic coefficient was read as zero, and a false collision was accepted

**Said, by `docs/contracts.md` as released with `0.9.0`:** COL-3, that `F` sends
every point to the image.

**True:** `Certificate.verify` accepted collisions of maps that are invertible,
over an algebraic field. SymPy stores the generator of `QQ.cyclotomic_field(2)`,
which is `-1`, as a polynomial that is not reduced, and its expression is `0`. With
it as a coefficient, built by `term_new`, the map `-x` was read as the zero map,
and `sqrt(2)` and `-sqrt(2)` were accepted. The product `x * unit` is reduced and
was never concerned.

The same happened in a field whose polynomial does not belong to its generator.
`QQ.algebraic_field` takes such a pair without an error. With `T^2 - 2` and the
root `1` the unit `T - 1` is read as `0`.

Such a map has to be built by hand and given to `from_ring`. No file held one, and
none of the maps of this project is over such a field.

**Found** by the audit of `0.10.0rc12`, for the element that is not reduced. The
field was found when the finding was checked. Work package 16.1 had looked at such
fields and reported that it found no false collision. That was true of the cases
it tried, and it tried too few.

**Now:** MAP-5 asks for reduced coefficients of the field of the ring, and for the
minimal polynomial of the generator. `tests/test_polynomial_map.py` holds the
cases.

**Worth keeping:** a search that finds no counterexample says what was searched,
and a case left open needs a check and not a search.

## Two parts of a proof held at different values of a parameter

**Said, by `docs/contracts.md` as released with `0.9.0`:** FMT-11, that a
certificate verifies the chain and each collision, and CHC-8, that
`collision_hull` returns the hull of the collision.

**True:** over `EX` the two parts could hold at different values of the parameters.
Let `r` be a real number. The step from `x` to `(|r| + r) x` is invertible for
`r > 0`, and `0` and `|r| - r` are a collision of the target for `r < 0`. The
certificate with both verified. So a map that is a scaling of the identity seemed
to have a collision.

In the same way `collision_hull` returned dimension two for three points that span
a plane only where two of them are one point. A map over `EX` had to be given to
`from_ring`, and no file held one. None of the maps of this project is over `EX`.

**Found** by the audit of `0.10.0rc12`, for the hull. The certificate was found
when the finding was checked. RED-9 of the candidate had said that a collision has
a choice of its own, and gave that as a limit. The limit was a false certificate.

**Now:** FMT-13 asks for one choice for the whole certificate, and CHC-8 for points
that differ where the pivots are not zero. `tests/test_step_values.py` holds the
cases.

**Worth keeping:** a limit that is written down has to be tried for a false result
before it is left as a limit.

## The polynomial inside a number was taken as a proof for itself

**Said, by `docs/contracts.md` in `0.10.0rc13`:** MAP-5, that the polynomial of an
algebraic field is the minimal polynomial of the number that generates it. And
COL-3, that `F` sends every point to the image.

**True:** SymPy has the class `AlgebraicNumber`, which holds a root and a
polynomial. A caller can supply both, and SymPy does not compare them. It returns
the polynomial when it is asked for the minimal polynomial of the number. So a
field made from such a number passed MAP-5, whatever the root was. With
`T^2 - 2` and the root `1` an invertible map had a collision that verified. With
the cache of SymPy switched off it always did, and otherwise it depended on what
was computed before.

With the cache it happened in a field that is right, too. Two such numbers with the
same root are equal for SymPy. If a number with the root `sqrt(3)` and the
polynomial `T - 1` was made in the same process, the normal form of `sqrt(3) - 1`
over the field of `T^2 - 3` was `0`. The map `(sqrt(3) - 1) x` had the collision
`0` and `1` then. A field made from `sqrt(3)` directly holds no such number and
was not concerned.

**Found** by the audit of `0.10.0rc13`, for the field. The cache was found when the
finding was checked. Both cases are accepted since `0.10.0rc3`, where the normal
form began to use the minimal polynomial. `0.9.0` refuses them.

**Now:** MAP-5 asks for the minimal polynomial of each number inside the generator.
The normal form of a value reads such a number by its root, and not by its
polynomial. `tests/test_polynomial_map.py` and `tests/test_canonical.py` hold the
cases.

**Worth keeping:** a check that asks an object about itself shows nothing. And an
equality that leaves out a part of its objects lets a cache exchange them.

## A composition of maps over `GF(5)` was a map over `ZZ`

**Said, by `docs/api.md` as released with `0.9.0`:** that `F.compose(G)` is
`F o G`, and that different but compatible coefficient domains are unified.

**True:** if the two rings differed, also only in their monomial order, the domain
of the result was found from the expressions of the coefficients. Over `GF(5)`
these are integers. So the composition of `x^5` and `x + 1` was `(x + 1)^5` over
`ZZ`, with the value `32` at `1` and a derivative that is not zero. Its
coefficients modulo `5` were right.

The steps of a reduction keep one ring, so they do not use this way. No
certificate was concerned, and none of the maps of this project is over `GF(n)`.

**Found** by the audit of `0.10.0rc13`.

**Now:** MAP-6 says how the domain is found, from the two domains.
`tests/test_polynomial_map.py` holds the cases.

**Worth keeping:** an expression is the value of an element and not the element.
What the domain says is lost on the way through it.

## A step with a wrong target verified over a right algebraic field

**Said, by `docs/contracts.md` as released with `0.9.0`:** TRA-1, BCW-1, UNI-1,
CHC-1 and SYM-1, that the target of a step is what its data makes of the source.

**True:** the data of a step is kept as an expression. SymPy writes an element of a
field that was made from an `AlgebraicNumber` with that number. Two such numbers
with one root are equal for SymPy, whatever polynomial they hold, and its cache
returns one for the other. After a number with the root `sqrt(79)` and the
polynomial `T - 1` was used in the same process, the shift `sqrt(79) - 1` was read
as `0`. So the identity verified as the translation by it. The same happened to
the coefficient and to the factors of a BCW step, to the basis of a compression,
and to the source of a unipotent step and of a symmetric lift. A reduction and a
certificate with such a step verified as well. The value of a map and the matrix of
a linear step could be wrong in the same way.

It needs a number that contradicts itself, made by hand, and a field that holds a
number with the same root. `QQ.algebraic_field(sqrt(79))` holds none. A file of a
certificate holds no such field, and no map of this project is over one.

**Found** by the audit of `0.10.0rc14`, for the translation, the compression, the
lift and the coefficient. The factors and the unipotent step were found when the
finding was checked. The entry "The polynomial inside a number was taken as a proof
for itself" says that `0.9.0` refuses its cases. That is so for a collision, and not
for a step.

**Now:** MAP-5 says that no expression of the library holds such a number.
`tests/test_algebraic_numbers.py` holds the cases.

**Worth keeping:** a defect that is closed at one place has to be looked for at its
cause. The cause was the object in the expression, and not the place that read it.

## A composition with the identity made a parameter a unit

**Said, by `docs/contracts.md` in `0.10.0rc14`:** MAP-6, that a composition with the
identity over a part of the domain of a map changes no map.

**True:** the identity over `QQ(t)` moved a map over `QQ(t)[u]` to `QQ(u, t)`. MAP-6
made every parameter of the result a unit when one of the two domains had a field of
fractions at some level. So the map `u x`, which has no inverse over `QQ(t)[u]`, had
one after the composition, and a `LinearStep` verified with it. The values were
right, and the step was right over the domain it named. The domain was another one
than that of the map.

**Found** by the audit of `0.10.0rc14`. The defect came with work package 18.2, so
no release has it.

**Now:** MAP-6 says which parameters can stand in a denominator. These are the ones
that can do so in one of the two domains. The coefficients are moved level by level
and not as expressions. `tests/test_polynomial_map.py` holds the cases.

**Worth keeping:** whether a domain is a field is a statement about each of its
parameters, and not about the domain as a whole.

## A product that is zero stopped a composition over `Z/4Z`

**Said, by `docs/api.md` as released with `0.9.0`:** that `F.compose(G)` is `F o G`.

**True:** over `GF(n)` with a composite `n` a product of two coefficients can be
zero. SymPy 1.14 keeps such a zero in the polynomial and raises a `KeyError` when it
adds the term. So the composition of `(2 x, y)` with itself over `GF(4)` stopped,
and so did `ElementaryFactor.apply_to`. An expression with a power that is zero, as
`(2 t + 2)^2 + y` over `GF(4)[t]`, could not be read as a factor either. No wrong
result was given.

None of the maps of this project is over such a domain.

**Found** by the audit of `0.10.0rc14`, for the composition and the factor. The
reading of an expression was found when the finding was checked.

**Now:** over a domain with zero divisors the substitution is a sum of products of
polynomials, which hold no zero, and powers of sums are written out before an
expression is read. `tests/test_positive_characteristic.py` holds the cases.

**Worth keeping:** the derivative had the same defect, and `0.7.0rc6` corrected it
there only. Each operation of SymPy that builds a term without a look at its
coefficient has it.
