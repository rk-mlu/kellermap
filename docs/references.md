# References

Sources this project builds on, and what the figures in them mean beside this
project's own.

Two pages were split out of this one in work package 9 of milestone 0.6, when
it had grown to four subjects at once. `docs/provenance.md` says where each
fixed map came from, under what licence, and what an agreement with it is
evidence for. `docs/errata.md` says what this project reported wrongly and
corrected. This page states the position as it now stands.

Status note: the counterexample below has been checked publicly by many people
and reconstructed geometrically, but as of this writing it has not completed
journal peer review. This file records what is publicly documented, not a
verdict on it.

---

## The reduction

**Bass, H., Connell, E. H., Wright, D.** *The Jacobian conjecture: reduction of
degree and formal expansion of the inverse.* Bulletin of the American
Mathematical Society (New Series) **7** (1982), no. 2, 287–330.

- Project Euclid: <https://projecteuclid.org/euclid.bams/1183549636>
- DOI: <https://doi.org/10.1090/S0273-0979-1982-15032-7>

The paper this library implements. References in the source and tests give page
numbers from it:

| Cited as | Content |
| --- | --- |
| p. 302 | `MA_n(k)`, its monoid structure under composition and its grading |
| p. 303 | `MA_n^0(k)`, `MA_n^1(k)` and the filtration `MA_n^d(k)` by `ord(F - X)` |
| Chapter II, Proposition (1.1), p. 303 | `F = (X + F(0)) o F_(1) o F'` with `F' in MA^1`: translation, then linear normalization |
| p. 304 | elementary automorphisms, `EA_n(k)`, `EA_n^d(k)`, the stable extension `F -> F^[m]` |
| Proposition (3.1), p. 305 | degree reduction to 3 by stabilization and two elementary automorphisms |
| Chapter II, §4, p. 306 | proof of the Reduction Theorem; homogenization over `k[T]` |


---

## The counterexample

**Alpöge, L.** Announcement of an explicit counterexample to the Jacobian
conjecture. X, 20 July 2026.
<https://x.com/__alpoge__/status/2079028340955197566>

The post displays `4:19 · 20 July 2026` to a reader in Germany. X localizes a
timestamp to the reader, so that is 02:19 UTC if the reader's zone was CEST,
and the calendar date depends on where it is read. The date above is the one a
reader in central Europe sees. Nothing on this page rests on the time of day,
and the paragraph exists so that a later reader who sees a different date knows
why.

The map in `tests/test_polynomial_map.py` and the normalization input of
`examples.bcw17()` are this map:

    F(x, y, z) = ( (1+xy)^3 z + y^2 (1+xy) (4+3xy),
                   y + 3x (1+xy)^2 z + 3x y^2 (4+3xy),
                   2x - 3x^2 y - x^3 z )

with `det J(F) = -2` identically, and the three collision points

    (0, 0, -1/4),  (1, -3/2, 13/2),  (-1, 3/2, 13/2)

all mapping to `(-1/4, 0, 0)`. Degree 7, dimension 3. The test suite recomputes
the determinant and all three images rather than asserting them from the source.

The announcement carries no licence. The licensed presentation the values were
checked against is Section 3 of arXiv:2608.05392v1, licensed CC BY 4.0. Its
equation (1) is the same map in the same coordinates and component order, and
its Proposition 3.1 gives the same three points. Section 3.4 of
arXiv:2608.00222v1, also CC BY 4.0, writes the map out as well.

Akhil Mathew suggested the problem; the announcement credits Anthropic's Claude
Fable 5 with finding the map. The conjecture is thereby false for every
dimension `n >= 3` — append identity coordinates — while `n = 2` remains open.

### Secondary accounts

- **Tao, T.** *A digestion of the Jacobian conjecture counterexample.* 21 July
  2026.
  <https://terrytao.wordpress.com/2026/07/21/a-digestion-of-the-jacobian-conjecture-counterexample/>
  A geometric reconstruction of how the map arises.
- **Buzzard, K.** *Human mathematicians are being outcounterexampled.* Xena
  Project, 20 July 2026.
  <https://xenaproject.wordpress.com/2026/07/20/human-mathematicians-are-being-outcounterexampled/>
  Records the provenance and a Lean formalization by Paul Lezeau.
- **Secret Blogging Seminar.** *The new counterexample to the Jacobian
  conjecture.* 20 July 2026.
  <https://sbseminar.wordpress.com/2026/07/20/the-new-counterexample-to-the-jacobian-conjecture/>
- **Wolfram MathWorld.** *Jacobian Conjecture.*
  <https://mathworld.wolfram.com/JacobianConjecture.html>
- **Archive of Formal Proofs.** *Jacobian_Counterexample.*
  <https://isa-afp.org/entries/Jacobian_Counterexample.html>
  An independent machine-checked verification of the three-dimensional map in
  Isabelle/HOL. It covers the published counterexample, not the
  seventeen-dimensional reduction of it used here.

### A second family of counterexamples

Shuhong Gao, *Counterexamples to the Jacobian conjecture in dimensions greater
than two*, arXiv:2608.00222v1, 31 July 2026.

The paper gives a self-contained account of the tangent-sweep mechanism that
Speyer isolated in Alpöge's map, and generalizes it from plane curves to
direction fields on hypersurfaces, producing counterexamples in every dimension
above two and, in each dimension, of arbitrarily large geometric degree. Five
explicit maps are worked out. Its §3.5 gives a second three-dimensional one,
built on a rational quartic curve with two cusps and a node.

The paper carries an AI disclosure: the idea and framework are the author's,
and a language model assisted in the proofs and the writing. Recorded because
provenance is recorded, not because it changes what a verified identity is
worth.

That map, called `G` there, was checked here against the paper's own claims,
and the checks are worth listing because they are what a second source is for:

| Claim of Theorem 3.5 | Recomputed here |
| --- | --- |
| component degrees 4, 11, 12 | 4, 11, 12 |
| Jacobian determinant identically 2 | 2 |
| generic fiber of four points | a fiber of three exhibited, see below |

The fiber count itself was not recomputed. What was recomputed is a collision,
which is what makes the map a counterexample and what this project can check:
over the target `(0, 1, 1)` the three points

    (0, 1/2, -1/4),
    (±2√23·i/23, 1/6 ± 2√23·i/3, -253/6 ± √23·i/3)

are distinct and share their image. The paper's own sample point `(0, 1/2,
-1/4)` over `(0, 1, 1)` is the first of them.

Two properties matter for how this map could be used, and neither is a defect:

- Its coefficients include `3/8`, `9/4` and `43/2`, so it is over `QQ`, and its
  determinant is 2, so it is not normalized. Alpöge's map is over `ZZ` with
  determinant −2, and the two derived reductions are over `QQ` with determinant
  one. This is a third combination, and since a step preserves the coefficient
  domain it is a different search space again.
- The collision above is not rational: two of its three points live over
  `Q(√-23)`. Alpöge's collision is rational, and every `Collision` in this
  repository so far has been.

  This page said that carrying it would need the coefficient domain to be a
  number field. That was wrong, and it was written from an idea about how the
  code works rather than from trying it. A collision holds SymPy expressions
  and is evaluated as expressions, so its points may live over an extension
  while the map lies over `QQ`: COL-2 forbids a variable of the map, and an
  algebraic number is a constant. Work package 6 of 0.5 built the map from
  §3.5, put the three points into a `Collision` and transported them through a
  linear step, a BCW step and a two-step chain. All of it held on the tree as
  it stood.

  What did not hold was the normal form. `cancel` treats a radical as an atom,
  so two spellings of one algebraic number were reported as two points, which
  is COL-4 read backwards, and a correct image written as a nested radical was
  rejected, which is the false negative COL-3 warns about one class of number
  earlier. `kellermap.canonical` denests square roots since 0.5, writes every
  number of a quadratic field as `a + b sqrt(d)` since 0.10, and says what it
  does not claim. The points above are inside that class; a number of degree
  three would not be.

Gallagher's family, reference [12] of the same paper, contains an instance of
geometric degree four as well; the author states that the map above was
obtained independently.

Licensed CC BY 4.0, as the arXiv listing states. The map is in the repository
since work package 7 of 0.5, as `kellermap.examples.gao_quartic`, with its
collision beside it. The licence asks for three things, and all three are given
here and in the docstring of the map.

- **Attribution.** Shuhong Gao, *Counterexamples to the Jacobian conjecture in
  dimensions greater than two*, arXiv:2608.00222v1, Section 3.5.
- **Licence.** CC BY 4.0, <https://creativecommons.org/licenses/by/4.0/>.
- **Changes.** Yes. The map is transcribed into SymPy from the closed form the
  paper gives, and the two quotients are carried out rather than left standing.
  The collision is built from the three points the paper records, and its image
  is computed here rather than copied. Nothing about the mathematics is
  altered; the presentation is.

It is written as the paper writes it, from the closed form of `p`, `q` and
`gamma`, and the two divisions are the paper's own. That they come out exact is
its claim and this project's check: `PolynomialMap` refuses a component that is
not a polynomial, so a division that did not divide would fail at construction.

The name says geometric degree and not dimension. `bcw17` and `alpoege15` are
reductions and their dimension is what distinguishes them; this paper carries
two maps in three variables, the cuspidal cubic of §3.4 and the quartic here,
and the geometric degree is what tells them apart.

### Low degree in three variables

**Wang, J., Yan, D.** *Quartic Keller Maps and Tameness in Three Variables.*
arXiv:2610.36495v2, 22 December 2026. Version 1 is of 27 October 2026.

The paper proves that a Keller map of `C^3` of total degree at most four is an
automorphism, and that this automorphism is tame. It proves the same over every
field of characteristic zero. The paper names the case of degree three as
known before. In three variables, total degrees five and six then remain open.
Alpöge's map has total degree seven. Gao's map of §3.5 has components of
degrees 4, 11 and 12, so its geometric degree is four and its total degree is
twelve.

Nothing in this library rests on the paper, and nothing in it was checked
here. It is recorded because it says where the question in dimension three
stands.

---

## Whose conjecture, and whose chair

Where the name comes from, which is not where the conjecture comes from. This
sits after the counterexample rather than at the end of the page because it
belongs to the same subject: what was refuted, by whom it was posed, and why
that is a longer story than the attribution suggests.

**Rodríguez Díaz, L. O.** *On the Origin of the Jacobian Conjecture.* Comptes
Rendus Mathématique **364** (2026), 363–370.
<https://doi.org/10.5802/crmath.831>

The conjecture is conventionally attributed to Keller (*Ganze Cremona
Transformationen*, Monatshefte für Mathematik und Physik **47** (1939),
299–306). This study traces the statement to Ludwig Kraus in 1884 and finds a
gap in his attempted proof — so "87-year-old problem" understates it.

**Keller, Eduard Ott-Heinrich** (1906–1990). Doctorate under Max Dehn in
Frankfurt, 1929; habilitation on Cremona transformations under Georg Hamel at
the TH Berlin, 1933 — the thread that leads to the 1939 paper. Professor in
Dresden from 1947, then holder of the second chair of mathematics at the
Martin-Luther-Universität Halle-Wittenberg from 1951, succeeding Heinrich W. E.
Jung, until his emeritation in 1971; he continued to lecture there into the
1980s and died in Halle.

- MacTutor: <https://mathshistory.st-andrews.ac.uk/Biographies/Keller/>
- Catalogus Professorum Halensis:
  <https://www.catalogus-professorum-halensis.de/keller-ott-heinrich.html>
- Chair succession at Halle:
  <https://disk.mathematik.uni-halle.de/history/allgemein/prof_hal_wb_45_69.html>

Sources differ on the year of the Halle appointment, and they differ within
Halle. The university archive's Catalogus Professorum states that Keller was
appointed on 1 November 1951, citing his personnel file, and that he held a
second appointment from 1 September 1969 until his emeritation in 1971.
MacTutor also gives 1951. The chair succession page of the mathematics
institute lists 1952–1971, as do the German Wikipedia and the anniversary
article in *Beiträge zur Algebra und Geometrie*.

The text above follows the archive, since it gives a precise date and names the
file it rests on. Nothing in this project depends on the year.

---

## What the pipeline reaches

Milestone 0.6 built the second and third stages of the Reduction Theorem, the
collision-hull compression and the symmetric lift. Running all four on the
degree-three maps this project held then gives the table below. The row of
`securityqq10` came with milestone 0.10 and stands in the section of that
milestone.
`scripts/measure_pipeline.py` recomputes it, checks every step through the
library's verification surface, and fails if a figure here changes without the
script changing with it.

| from | unipotent | cubic homogeneous | compressed | gradient form |
| --- | ---: | ---: | ---: | ---: |
| `spacerat11`, 11 | 22 | 23, 60 monomials | 19, 56 | 38, `P` of 386 |
| `alpoege12`, 12 | 24 | 25, 60 monomials | 20, 55 | 40, `P` of 398 |
| `alpoege13`, 13 | 26 | 27, 73 monomials | 22, 68 | 44, `P` of 506 |

Every step is verified: the identity of each certificate, the determinant where
it is affordable, the homogeneity, and the collision carried through. The
exception is the determinant of the gradient form, which SYM-7 states as a
consequence and does not compute, for the reason measured under work package 7
of `docs/milestones.md`.

### Against the published figures

Both numbers this pipeline reaches were published before it reached them, by
one source, and this page said otherwise for a week. `docs/errata.md` records
what it said.

**van Rijn, R.** *A twelve-variable degree-three Keller counterexample.*
`royvanrijn/jacobian-research`, commit of 30 July 2026.
<https://github.com/royvanrijn/jacobian-research>

That record derives a twelve-variable degree-three map from Macfarlane's `F13`
by what it calls a coordinate-pair restriction, and states three upper bounds
together: 12 at degree three, 19 cubic homogeneous, and 38 for the quartic
gradient form. It says of itself that it is an upper-bound theorem and not a
minimality or priority claim.

The nineteen comes from what the record calls rank-compressed
homogenization, in its section "Homogeneous consequence". The cubic parts of
the twelve components span a space of dimension six, and the record builds
`G19(z, w, tau) = (z + tau Q(z) + tau^2 B w, w - (C_1, ..., C_6)(z), tau)`,
with `B` the first six coordinate directions. It states the construction for
this map only, with no general form and no source. It is the construction of
work package 5 of milestone 0.10, in one instance: `12 + 6 + 1` variables.
This paragraph was written in milestone 0.10 from the record at revision
`4c9316ad2f46c14310f6dc3b886d419ec3e46beb`, the one Prellberg cites. On the
default branch the file no longer stands at its old path.

So 19 and 38 are its figures as well as this project's, by a different route
and a month earlier. What was new here is neither number.

The other figures at those stages are Thompson's 24 and Macfarlane's 20 for the
cubic homogeneous form; Prellberg's 40 for the quartic, from Thompson's 24 by
compressing first; and 48 from the same 24 by the de Bondt-van den Essen
construction applied directly, recorded in

**Santibáñez Leal, F.** *The consequence cascade of the Jacobian
counterexample, with an explicit dimension-48 witness against the Hessian
conjecture.* Zenodo, 23 July 2026. <https://zenodo.org/records/21504303>

which reports a quartic potential in 48 variables with 382 monomials over
`Q(i)` and a two-point collision, and which corrects the nilpotency index of
Thompson's map from 17 to 18. Nothing here rests on that index; this page has
never asserted it and the Prellberg reconstruction does not recompute it.

Smaller figures at both stages were published on 17 October 2026, in

**de Bondt, M.** *Alpöge's counterexample to the JC, Economic Stabilization,
and Zhao's Vanishing Conjecture.* arXiv:2610.24889v1, 17 October 2026.

The paper starts from a rescaled and permuted form of Alpöge's map. Section
4.6 reduces it to a map of degree three in twelve variables, of which five
components carry a cubic term. The table in Section 4.7 takes that map to a
cubic homogeneous one in 18 variables and to a quartic in 36. Its Theorem 2.2
makes the map unipotent and homogeneous in one step. That step costs one
variable for each degree a component has above two, and one more for the
homogenizing variable. All maps of the paper are over the integers or the
Gaussian integers.

The paper carries the arXiv non-exclusive distribution licence. That licence
lets arXiv distribute the paper and grants nothing to anyone else, so nothing
is transcribed from it here.

So 19 and 38 have not been the smallest published figures at their stages
since 17 October 2026. `docs/errata.md` records that `0.9.0` said they were.

### What that does and does not establish

It establishes that composing published constructions reaches van Rijn's
figures at those two stages, and that every step of the composition carries a
machine-checkable certificate. Two routes arriving at 19 and 38 independently
is evidence about the numbers and not about either route. When the table was
made, in milestone 0.6, those were the smallest published figures. De Bondt's
18 and 36 are smaller. From two other maps of degree three the same
composition reaches 18 and 36 as well, and `docs/roadmap.md` has that
measurement under "Version 0.10".

What it does not establish is that anything here is first. It is not: those two
bounds were stated on 30 July 2026, and this project reached them on 30 August
by a chain of five constructions none of which is its own.

It establishes nothing about minimality. The number depends on the map the
pipeline starts from. `spacerat11` was the smallest degree-three map this
project knew of when the table was made, and a smaller one has been published
since. `docs/milestones.md` records the open question of whether the dimension
at degree three is even the right thing to minimize. `docs/roadmap.md` under
"Version 0.10" measures a second quantity beside it. Those measurements are
hints and not a theorem.

It establishes no new mathematics. The eleven-variable map is Spacerat's, the
two stages are Bass, Connell and Wright's, the compression is Prellberg's, and
the lift is de Bondt and van den Essen's. The last two are one sentence on this
page elsewhere and were one sentence here, which credited Prellberg with both.
His version 2 says otherwise about his own paper: the symmetric lift is de
Bondt and van den Essen's construction, the polarization subalgebra it goes
through is known, and what is his is the collision-generated non-injective
Keller subspace and the control it gives over that lift, left unchanged. What
this project contributed is the composition and the certificates. It once said it had also contributed the observation that nobody
had put these five pieces in a row; somebody had reached the same two numbers
by a different route a month earlier.

The density goes the other way and the table says so. At 38 variables, which is
the comparison to make, Prellberg's `P` has 340 monomials and this project's
386; at 40 his has 350 and this project's, reached by a different route, 398.
The 38 against 38 was missing here until `0.7.0rc4` and the paragraph compared
his 40 with this project's 38, which is not a comparison. Smaller in dimension
is not smaller in every sense, and which of the two matters depends on what a
reader wants the witness for.

---

## Collision-hull compression, and the fortieth variable

**Thomas Prellberg**, *Collision-Generated Compression for Homogeneous Keller
Maps*, arXiv:2608.12543v2, 31 August 2026, School of Mathematical Sciences,
Queen Mary University of London. The submission is licensed CC BY 4.0,
<https://creativecommons.org/licenses/by/4.0/>, which covers its ancillary
file as part of it.

Version 1, 12 August 2026, carried the title *Collision-Hull Compression for
Homogeneous Keller Maps and a Forty-Variable Counterexample to Zhao's Vanishing
Conjecture* and the ancillary file `anc/check_quartic_40.py`. Both names are
kept here because the provenance of fixed data in this repository points at
that file and at that version: `examples.thompson24_homogeneous` and
`scripts/reconstruct_prellberg40.py` were transcribed from it, and a
transcription is from the bytes it was made from. Version 2 renames the
ancillary file to `anc/check_collision_hulls.py` and gives a hash of it.

Lemma 2 and Theorem 3 keep their numbers and their statements in version 2, so
the citations in `kellermap.compression` and `kellermap.lift` name it.

Version 2 states a cryptographic digest for its ancillary file. The copy read
while this page was written has that digest, so the file described and the file
read are the same file. Nothing from it is vendored here, for the reason this
project gives for fixed data generally: what it holds that this repository
needs is already held in this repository's own idiom, and a second copy in the
source's format would add a closed loop rather than a check. It also carries
van Rijn's twelve-variable map and the nineteen-variable one, which are third
party twice over -- copied into that file from a repository note -- and neither
is transcribed here.

This is the most directly relevant reference this page carries after Alpöge's
own, and it settles two questions that stood open here.

### What it says

Theorem 3 gives compression as a canonical construction rather than a device.
For `F = id + h` Keller with `h` homogeneous of degree `d`, and a collision
`F(p) = F(q)` with `p != q`, let `T` be the symmetric `d`-linear polarization
of `h` and put

    W_0     = span{p, q}
    W_(v+1) = W_v + span{ T(w_1, ..., w_d) : w_j in W_v }.

The stable value `W` is the smallest linear subspace containing both points and
invariant under `h`. The restriction to it is again Keller, its Jacobian is
nilpotent, and the collision survives.

Theorem 1 and Proposition 6 apply that to Thompson's twenty-four-variable map.
The sequence of dimensions is `2, 4, 11, 20, 20`, and the subspace it generates
is exactly Macfarlane's twenty-dimensional invariant subspace. So the
twenty-four to twenty compression recorded above is not a fortunate choice of
four linear forms: it is what the collision itself generates.

Part 3 of Theorem 3 is the symmetric lift. Over `K = k(i)`,

    P_W(x, y) = i * sum_j y_j * hbar_j(x + i*y)

is homogeneous of degree `d + 1` with nilpotent Hessian, and `id - grad(P_W)`
is a noninjective Keller map, with the second point given explicitly by
`rho = (I + J hbar(q)^T)^(-1) (p - q)`. For `d = 3` the result is a
counterexample to the quartic case of Zhao's Vanishing Conjecture.

The paper claims no global minimality. Corollary 7 states a route-specific one:
forty is minimal among examples obtained by restricting Thompson's map to an
invariant subspace containing the collision and then applying the lift
unchanged.

### What version 2 adds

A published treatment of a route this page already records. Van Rijn's
nineteen and thirty-eight are on this page under "Against the published
figures" and have been since a week after they were stated; what version 2 adds
is not those two numbers.

What it adds is what a paper adds to a repository note. The
collision-generated sequence of that nineteen runs `2, 4, 11, 19, 19`, so the
hull is the whole space, and Proposition 8 draws the consequence: no proper
invariant linear restriction retaining that collision can lower the
thirty-eight-variable lift, in any codimension. The lift is written out with
340 monomials against the 350 of the forty-variable one, and with its own
explicit collision over `Q(i)`. The monomial count is the figure this page had
no way to compare against before.

Section 5 of version 3 writes van Rijn's twelve-variable map out, with its
rank-compressed homogenization as equation (18), the two lifted points as
equation (19), and the sequence `2, 4, 11, 19, 19` as equation (20). The audit
of `0.10.0rc1` found the same equations in version 2. This page did not name
the construction until work package 6.1.2 of milestone 0.10, and the roadmap
of that milestone then called its general form this project's step.
`docs/roadmap.md` says how it was corrected.

The two route-specific minimality statements are the paper's, and neither is a
claim of global minimality; the paper says so and this page repeats it because
the distinction is the one this project keeps getting wrong.

Two five-variable examples are named and set aside as answering different
questions: a degree-fourteen polynomial with constant non-zero Hessian
determinant and non-injective gradient, which is not a homogeneous
Hessian-nilpotent quartic, and a counterexample to the generalized conjecture
that uses a third-order operator rather than the Laplacian. Their variable
counts are not comparable with the quartic problem, and nothing on this page
should be read against them.

### That version cites this project

Version 2 names `kellermap` in its introduction, as an independent
computational uptake of the construction: that this repository's documentation
reconstructs the twenty-dimensional closure calculation on its own and adopts
collision-generated compression in the design of the stage after the
homogenization.

That is a citation and not a validation, and the difference matters here. It
records that the construction was used, not that anything in this repository
was checked by its author. What was checked is what `docs/provenance.md` and
this page list: the gates a person ran and six external audits of the
candidates for milestone 0.6. A reader who takes the sentence for a second
opinion on this repository would be taking it for more than it says.

### What version 3 changes

Version 3, 15 September 2026, was read when milestone 0.8 opened. The
statements this repository cites keep their numbers and their wording: Lemma 2,
the four parts of Theorem 3, Proposition 6, Corollary 7 and Proposition 8. The
figures are unchanged, and so is the digest of the ancillary file. The
citations of version 2 on these pages and in the code therefore stay correct.
It is licensed CC BY 4.0, as the versions before it. Nothing is transcribed
from it.

Two things are new. Theorem 3 adds that the collision hull is equivariant under
a linear change of coordinates. And the citation of this project now names
`0.7.0rc9` and describes the chain from 23 to 19 to 38 variables as reproducing
the collision-hull dimension of the paper. That holds for the dimension and not
for the map: the nineteen-variable maps are not equal as written, and their
lifts have 386 and 340 monomials.

It also adds references on the Hessian Conjecture and a geometric account of
the three-variable map. The paper says itself that the first are not dimension
comparisons with the quartic problem.

### What was recomputed here

Recomputed by `scripts/reconstruct_prellberg40.py`, which make reconstruct runs,
in plain SymPy and without this library:

| | reported | recomputed |
| --- | --- | --- |
| `h` is cubic homogeneous | yes | agrees |
| `F(p) = F(q) = p`, `p != q` | yes | agrees |
| polarization dimensions | 2, 4, 11, 20, 20 | agrees |
| `P` homogeneous of degree 4 | yes | agrees |
| monomials of `P` | 350 | 350 |
| `id - grad(P)` has the stated collision | yes | agrees |
| Thompson's `H` is cubic homogeneous, four relations | yes | agrees |
| `H` restricted along the embedding is `h` | yes | agrees |
| monomials of `Delta(P^2)` | 8 630 | 8 630 |

Since milestone 0.8 the script also checks `Delta(P) = 0` and
`Delta^2(P^2) = 0`, which the paper does not report. Both are the hypothesis of
Zhao's conjecture at small depth, and `docs/milestones.md` under "Version 0.8"
says what they are worth.

Not recomputed: the nilpotency index of `J h`, which costs matrix powers over a
polynomial ring. The ancillary file checks it.


### What it means for this project

The compression is now a construction with a name, a proof and an algorithm,
where it was an open design question. It is also implementable in a few lines:
iterate the polarization on the span of the collision points until the
dimension stops growing.

It applies to homogeneous maps. Everything this project produces at degree
three is not homogeneous — the maps carry quadratic terms as well — so the
construction sits after the homogenization and not before it. That is the order
`docs/milestones.md` had already chosen for 0.6, and this is the reason for it
rather than a preference.

Part 3 also writes out the step that has been recorded here as architecturally
absent: the symmetric lift over `Q(i)` is the de Bondt–van den Essen gradient
form, with the image of the collision given explicitly. The chain this project
follows — Jacobian Conjecture, BCW reduction, gradient form, Zhao's Vanishing
Conjecture — is closed end to end in one paper.

---

## The Vanishing Conjecture

**W. Zhao**, *Hessian nilpotent polynomials and the Jacobian conjecture*,
Trans. Amer. Math. Soc. 359 (2007), no. 1, 249-274. Published by the American
Mathematical Society. It is cited here and nothing is transcribed from it.

The results this project uses, by number:

| | what it says |
| --- | --- |
| Theorem 3.4 | for a Hessian-nilpotent `P`, the potential `Q_t` of the formal inverse of `z - t grad(P)` has the coefficients `Delta^m(P^(m+1))`, up to constants |
| Corollary 3.9 | `Delta(P^2) = 0` gives `Q_t = P` |
| Theorem 4.3 | the Hessian of `P` is nilpotent exactly when `Delta^m(P^m) = 0` for all `m >= 1`, and exactly when this holds for `m <= n` |
| Theorem 7.2 | the conjecture for homogeneous quartics is equivalent to the Jacobian Conjecture |
| Proposition 7.4 | under the Jacobian Conjecture, `Delta^m(P^(m+1)) = 0` for `m > ((d-1)^(n-1) - (d-1)) / (d-2)` |

The conjecture is Conjecture 7.1: for a Hessian-nilpotent `P`,
`Delta^m(P^(m+1)) = 0` for all large `m`. The condition
`Delta^m(P^m) = 0` is its hypothesis and not its conclusion, and
`docs/errata.md` records that this project once had the two the other way
round.

Theorem 3, part 4, of arXiv:2608.12543 applies Theorems 3.4 and 4.3 to the
symmetric lift, and that is the route by which a lift with a collision becomes
a counterexample. `docs/contracts.md` under VanishingWitness states what this
library checks about it, and `docs/milestones.md` under "Version 0.8" what a
finite computation can show.

---

## alpoege13, the first chain a search found

Seven steps from Alpöge's normalized map into dimension 13, degree three,
determinant one, carrying the three points of Alpöge's collision. Found in work
package 11 of milestone 0.5 by a greedy walk over the widened offer of UNT-6 to
UNT-9, not by hand.

`scripts/reconstruct_alpoege13.py` recomputes it in plain SymPy without the
library, as the other three reconstructions do for their chains. It is the one
where that matters most: the other three write down a computation somebody did
by hand, and this one writes down a computation a program did.

The determinant is checked at three sample points rather than as a polynomial.
Thirteen variables over `QQ` are past what expression-level elimination
manages, and the technique the library uses to get past it is the
implementation the script exists to be independent of. A value other than one
falsifies the claim; agreement at three points does not prove it, and the
script says so.

### What it establishes

Three distinct preimages of one image, in dimension 13, at degree three. That
is against the eight steps into 15 of `alpoege15` and the eight into 17 of
`bcw17`.

### What it does not establish

Not minimality. The walk that found it takes the best single step at every map
and never looks sideways, and a search that spent dimension as a cost might do
better.

Not priority, and this is now settled rather than pending. The literature was
checked under work package 13 and thirteen variables at degree three were
reached a month earlier by A. Macfarlane; the section above says so. The number
appears in `README.md` and `CHANGELOG.md` with that sentence beside it. This
paragraph said the check was still outstanding until an audit of `0.5.0rc1`
read it after the check had been made.

The rule that produced it is measured on this map alone. The same rule did not
finish on Gao's in twenty-five minutes.

## Related counterexamples, by stage

BCW reduce in three stages, and a dimension means nothing without saying which
stage it is at. The tables are sorted by stage for that reason. Within a stage
the rows are comparable; across stages they are not, and the same map appears
at two stages if two of its forms are published.

These are *different* reductions of the same source, not alternative
descriptions of one another.

The literature was searched again for these tables on 28 December 2026.

### Degree three

| Source | Dimension | Determinant | In the suite |
| --- | --- | ---: | --- |
| <https://github.com/open-challenges/keller-zero>, `examples.securityqq10()` | 10 | −2 | yes |
| <https://gist.github.com/Spacerat/08b4a43f6b6ca57178efabc220170ce8> | 11 | −2 | yes |
| <https://github.com/royvanrijn/jacobian-research> | 12 | 1 | no |
| M. de Bondt, arXiv:2610.24889, Section 4.6 | 12 | 1 | yes* |
| M. de Bondt, arXiv:2610.24889, Section 4.5 | 12 | | no |
| this project, `examples.alpoege12()` (derived) | 12 | 1 | yes |
| A. Macfarlane, `F13` | 13 | 1 | yes* |
| this project, `examples.alpoege13()` (derived) | 13 | 1 | yes |
| M. de Bondt, arXiv:2610.24889, Section 4.4 | 14 | | no |
| this project, `examples.alpoege15()` (derived) | 15 | 1 | yes |
| this project, `examples.bcw17()` (derived) | 17 | 1 | yes |
| <https://rhicksrad.github.io/jacobian-degree3/> | 19 | −2 | yes* |
| A. Long, arXiv:2607.18186 | 39 | | no |

### Cubic homogeneous

| Source | Dimension | In the suite |
| --- | --- | --- |
| M. de Bondt, arXiv:2610.24889, Section 4.7 | 18 | no |
| <https://github.com/royvanrijn/jacobian-research> | 19 | no |
| this project, from `spacerat11` | 19 | derived, not stored |
| A. Macfarlane, `G20` | 20 | no |
| this project, from `alpoege12` | 20 | derived, not stored |
| <https://github.com/wtho704/explicit-cubic-homogeneous-jacobian-counterexample> | 24 | yes |
| A. Long, arXiv:2607.18186 | 79 | no |

### Quartic gradient form

| Source | Dimension | In the suite |
| --- | --- | --- |
| M. de Bondt, arXiv:2610.24889, Section 4.7 | 36 | no |
| <https://github.com/royvanrijn/jacobian-research> | 38 | no |
| this project, from `spacerat11` | 38 | derived, not stored |
| arXiv:2608.12543v2 | 40 | derived, not stored |
| arXiv:2608.12543v2 | 38 | no |
| Zenodo 21504303 | 48 | no |

\* Three maps at degree three are in the suite from a checkout and not from the
source archive, which excludes `tests/data.py`: the nineteen-dimensional map,
Macfarlane's `F13` and de Bondt's twelve. They are somebody else's
mathematics. For the first two a licence could not be established, and the
licence of the third grants nothing to anyone but arXiv. Without the file the
tests that need them skip themselves and say why.

"derived, not stored" means the suite builds the map from a stored one and
verifies every step, and holds no copy of the result.
`scripts/measure_pipeline.py` recomputes all six of those rows.

Two rows entered the suite in milestone 0.6. Thompson's map came in with work
package 4 as `examples.thompson24_homogeneous`, because the compression is
checked against it; Spacerat's came in with work package 6 as
`examples.spacerat11`, because the pipeline through it reaches nineteen. Both
are transcribed from the licensed presentation and not from the link in the
row, which `docs/provenance.md` records.

Macfarlane's `G20` and van Rijn's twelve-variable map are not in the suite.
Neither repository carries a licence, so they are cited and not copied.
Macfarlane's `F13` stands in `tests/data.py`, as the nineteen-dimensional map
does.

De Bondt's twelve of Section 4.6 stands in `tests/data.py` since milestone
0.10. His paper carries the arXiv non-exclusive distribution licence, which
grants nothing to anyone but arXiv. His other maps are cited and not copied.

The ten-variable map of keller-zero carries the MIT licence. It is in the
suite since milestone 0.10, as `examples.securityqq10`, with the notice of
that licence in its docstring. `docs/provenance.md` records the rest.

The two cells left empty in that table were not computed.

### Stages these tables do not have

Some published figures belong to none of the three tables, because they sit
at another degree or are not homogeneous. They are not comparable with the
rows above.

- De Bondt, arXiv:2610.24889, gives a unipotent map of degree three in 17
  variables that is not homogeneous, and a quartic potential in 34 variables
  that is not homogeneous either. At degree seven, without the reduction to
  degree three, he gives a unipotent map in 14 variables, a homogeneous one in
  15, and potentials in 28 and 30 variables.
- keller-zero gives a map of degree four in seven variables. De Bondt's table
  in Section 4.7 gives eight at that degree.

The two rows belonging to this project are both marked *derived*, and both mean
the same thing by it: the suite builds each of them from Alpöge's map and
verifies the chain. They differ in when that became possible. The
seventeen-dimensional map has been derived since version 0.2, by a chain of
eight steps — the linear normalization and seven `BCWStep` — with the collision
transported along. The fifteen-dimensional one has been derived since 0.3, when
steps that reuse a carrier became expressible.

What a derivation does and does not establish is a separate question from
whether there is one, and the two cases differ there. The provenance section
below says what is evidence and what is a self-check, for each.

Both maps moved into `kellermap.examples` in 0.4, which changes where they are
written and not who computed them.

The rows are not directly comparable. BCW reduce in two stages, first to
degree 3 and then to cubic homogeneous form; the 24-variable map has completed
both, the others only the first. A conservative Bass–Connell–Wright route on
the same source is reported at 79 variables.

The determinant column also records a difference in the coefficient ring, and
it is not a matter of presentation. The two derived maps begin with the linear
normalization of Chapter II, Proposition (1.1), which divides by the
determinant, so they carry genuine fractions — `1/2`, `-1/2`, `-3/2` — and live
over `QQ`. The dimension-19 map keeps the determinant −2, so it was never
normalized, and it and its whole chain are over `ZZ` with integer coefficients
throughout.

Since a `BCWStep` preserves the coefficient domain, the domain of the source
fixes the domain of everything reachable from it. Normalizing first is
therefore a choice about the search space and not only about the shape of the
first step: over `ZZ` a step coefficient must be an integer, over `QQ` it need
not. Milestone 0.5 searches without a fixed target and has to make that choice
deliberately; `milestones.md` records it.

The column does not make the dimensions incomparable. The normalization is a
linear step, so it changes neither the dimension nor the degree. On
`spacerat11` it gives a map in eleven variables, of degree three, with
determinant one, and `scripts/measure_pipeline.py` makes that step at the start
of its chain.

Comparing them meaningfully needs certificates, which 0.2 introduced.
Reproducing the dimension-19 map's own step sequence was the target of 0.4 and
is done: the suite holds it as a verified `Reduction`, `peel` finds a second
valid chain of seventeen steps in eighteen examined maps, and "The chain to the
nineteen-dimensional map" below records how and by whom. Reproducing published
dimensions more generally is the first target of 0.5, and improving them is
secondary.

### Where the counts come from

The published counts follow the same elementary step and differ in how it is
applied.

**Campbell, L. A.**, *Reduction theorems for the strong real Jacobian
conjecture*, arXiv:1303.3853, Theorem 5, Step 1. States the step in the form
used here: `F` is stably equivalent to `(f_1 - (y + a)(z + b), f_2, …, f_n,
y + a, z + b)`, removing a term `ab` of a component at the cost of two new
variables. No reuse of an earlier variable.

**Long, C. D.**, *Small counterexamples to the Gaussian Moments Conjecture*,
arXiv:2607.18186, Proposition 2.1. Tracks the same reduction for the same
source map. With `c(d)` the number of degree-lowering steps for one monomial of
degree `d`, the recursion `c(d) ≤ 1 + c(p+1) + c(q+1) + c(p) + c(q)` gives
`c(4) = 1`, `c(5) ≤ 2`, `c(6) ≤ 3`, `c(7) ≤ 5`, and the support of the
normalized map needs at most 18 steps, hence `3 + 2·18 = 39` variables at
degree 3. The author calls the resulting figure a transparent upper bound and
not an optimization.

Set beside each other, at the same degree-≤3 stage:

| route | variables |
| --- | --- |
| tracked bound, one step per monomial | 39 |
| published explicit reduction | 19 |
| this project, without reusing carriers | 17 |
| this project, reusing two carriers | 15 |
| this project, found by search | 13 |

The steps down from 39 to 17 come from choosing the factorization better —
`P · Q` may be any subsum of the target component, so one step can remove
several monomials. The step from 17 to 15 comes from reusing a carrier, and
the step from 15 to 13 from letting a search choose both, which is what work
packages 11 and 11.1 of milestone 0.5 built.

### Degree three is not cubic homogeneous

The table above is one milestone of the Reduction Theorem and not its end. BCW
prove it in three steps: reduction to degree three, making `J(F)` unipotent,
and homogenization. Every figure in the table is at the first of those.

That matters for reading any other number against them, because the published
figures that are easiest to find are at the third. Long, arXiv:2607.18186,
tracks the same reduction of the same map and reports 39 variables at degree
three and 79 after the homogeneous reduction, which he describes as
conservative rather than optimized. So a figure from after the first stage is
not comparable with a figure from before it.

Which stage costs what: the second, p. 306, is the one that doubles, where
`G(T) o E(T)^[n] o H(T)` is a map in `2n` variables. The third, p. 307, costs
one variable, `L = (X + N(T), T)`. Together `2n + 1`, and Long's two figures
are that arithmetic exactly, since `2 * 39 + 1 = 79`.

What this project builds is those two stages, and since `0.7.0` the whole of
Theorem 2.1. Part (b) of that theorem asks for a normal form that is in
addition linear in every variable except `T` and quadratic only in `T` -- every
variable and not only the ones the source began with, so the coordinates the
earlier stages buy fall under it too. `reduce_to_multi_affine` reaches the
first half and HOM-11 and HOM-12 check both at the end of the chain.

It is a branch and not a stage, so a chain that is not asked for it still ends
cubic homogeneous with nilpotent Jacobian and need not be multi-affine:
`(x + y^3, y)` homogenizes to a verified five-dimensional target that still
carries a `y^3`, where the refinement takes the same map to a verified
thirteen. `docs/architecture.md` says under "Where the pipeline forks" why the
chain towards the gradient form does not take that branch.

Nothing on this page rests on the refinement. The corollary the literature uses
-- and every figure compared below -- needs the cubic homogeneous form and not
the multi-affine one. An audit of `0.6.0rc1` found the claim stated too widely
in `README.md` and `CHANGELOG.md`, and `docs/errata.md` records it.

### Thompson's twenty-four variables

W. Thompson, posted to the Secret Blogging Seminar on 20 July 2026 and archived
at https://github.com/wtho704/explicit-cubic-homogeneous-jacobian-counterexample.
Following Alpöge's counterexample, an explicit Bass–Connell–Wright reduction to
a map in 24 variables in which every non-zero component of the displacement is
a homogeneous cubic. Reported alongside it: 54 cubic monomials, Jacobian
determinant identically one, an explicit rational collision, two independently
written exact verifiers, and a nilpotence certificate.

Two things about it belong here rather than in a comparison.

It is cubic homogeneous, so it is at BCW's third stage and not the first. It is
therefore comparable with Long's 79 and not with the 13 of `alpoege13`.

Milestone 0.6 built both stages, so the figure at that stage is certified now.
`alpoege13` normalized, made unipotent and homogenized is 27 variables, and
compressed it is 22: below Thompson's 24 and above Macfarlane's 20. Every step
verifies and `scripts/measure_pipeline.py` recomputes both numbers against this
page.

The figure was a measurement in plain SymPy and outside the library while 0.6
was being cut, and this paragraph said so and drew no comparison from it,
because the determinant was among the things that computation did not check as
a polynomial. What the certificate adds is exactly that. What it does not add
is priority or minimality: 22 is smaller than 24 by a different route, and
`docs/errata.md` records that this project once read more into such a
comparison than it establishes.

The nilpotence index was corrected. Thompson reports `(JN)^17 = 0`; an
independent verification, Zenodo record 21504303 of 23 July 2026, reports the
index as 18 rather than 17 while confirming the map itself. That correction is
recorded because a page that cites a result should cite its state and not its
first announcement.

Thompson states plainly that he claims neither priority nor global minimality,
and asks whether an earlier explicit cubic-homogeneous reduction is known. This
project takes the same position for the same reason, and it is worth saying
that the posture is shared rather than borrowed.

### Thirteen variables were reached a month earlier

A. Macfarlane, https://github.com/Amacfa/keller-counterexamples-13-20,
timestamped 22 July 2026. An explicit thirteen-variable Keller map of degree
three with determinant one and a two-point collision, obtained by restricting
Thompson's twenty-four-variable cubic-homogeneous form to an invariant
subspace. The same repository carries a twenty-variable cubic-homogeneous map
by the same construction, four below Thompson's.

Both were recomputed here from the published coefficients, in SymPy and
without this library, on 25 August 2026:

| | reported | recomputed |
| --- | --- | --- |
| `F13`: dimension, degree | 13, 3 | agrees |
| `F13`: Jacobian determinant | 1 | 1 at three sample points |
| `F13`: `F(p) = F(q) = p`, `p ≠ q` | yes | agrees |
| `G20`: dimension, every non-linear term cubic | 20 | agrees |
| `G20`: Jacobian determinant | 1 | 1 at two sample points |
| `G20`: collision, and `gamma(q)` | as printed | agrees exactly |

The map is held in `tests/data.py` as `MACFARLANE_COMPONENTS` and not in
`kellermap.examples`, for the reason the nineteen-dimensional map is: the
repository carries no licence file, so the values are not taken into the
package. It is called `macfarlane13` here and not `F13`, because `alpoege13`
already names Alpöge's map in dimension 13 and the author of the reduction is
what tells the two apart.

So thirteen variables at degree three were reached a month before this project
reached them, by a different route, and `alpoege13` is not first. The two maps
are not the same map: `alpoege13` carries 58 terms and a three-point collision
and comes from Alpöge's map directly, `F13` carries a two-point collision and
comes from compressing Thompson's normal form. Neither is a refinement of the
other.

This is why the wording of the section above was written as it was, and it is
worth saying what that was worth. The claim not made was the claim that would
now be wrong. What survives is a statement about a search on one day, and the
correction cost nothing but this paragraph.

### Eleven variables were reached on the day of the announcement

The smallest published dimension at degree three is not thirteen, and this
project noticed that only while cutting the work package for `alpoege12`, a
month after the entry above was written. The check that found it is the same
one, run again.

Spacerat, "11 variable cubic Jacobian conjecture counterexample", GitHub Gist,
created 20 July 2026, one revision,
https://gist.github.com/Spacerat/08b4a43f6b6ca57178efabc220170ce8
An explicit eleven-variable map of degree three with 52 non-zero monomials,
Jacobian determinant −2, and three rational points in one fibre. Its header
states that the construction, the simplification and the verification code in
it were generated by ChatGPT.


The two records can be put in an order, and this page does not put any weight
on it. The gist header gives 06:58 UTC. The announcement displays 4:19 on 20
July to a reader in central Europe, which is 02:19 UTC under the reading above,
so the announcement comes first by some hours and both fall on 20 July UTC.
Whether the gist's author had seen the announcement, and whose local calendar
said what, is not something these two timestamps establish, and no claim here
needs it: what matters is that a smaller published dimension existed and this
project's check did not find it.

The same map is printed in full as `Phi` in Section 6 of arXiv:2608.05392v1,
Castañeda, Honorato and Valenzuela-Henríquez, 5 August 2026, which cites the
gist as the source of the calculation and adds a block-determinant proof and a
polynomial section of the fibres. That paper is CC BY 4.0. The gist carries no
licence, so where a value is needed it comes from the paper and not from the
gist.

Recomputed here from Section 6, in SymPy and without this library:

| | reported | recomputed |
| --- | --- | --- |
| dimension, degree | 11, 3 | agrees |
| Jacobian determinant | −2 | −2 over `QQ[x1..x11]` |
| three rational points in one fibre | yes | agrees, image `(−1/4, 0, ..., 0)` |

Two things follow for this project, and neither is comfortable.

`alpoege13` was already behind when it was found. The entry above says thirteen
was reached a month earlier and names Macfarlane; the gist above is dated the
same day as Alpöge's announcement, 20 July 2026, and the check that should
have found it did not.
What went wrong is not the rule but its scope: the search was for the number
thirteen and for the phrase "cubic homogeneous", and a gist titled for eleven
variables was outside both. A check for a number one has just reached will not
find a smaller one.

`alpoege12` is not a record either, and the work package that adds it says so
before it says anything else.

### A chain of six steps reaches it, and it is not an untargeted chain

Asked because the number matters and answered by running the backward search at
it, as for `macfarlane13`. `peel` reaches the map from `examples.alpoege()` in
six steps, examining seven maps in about a third of a second. The chain
verifies and its endpoint is the published map after reordering the generators,
component for component.

It runs from Alpoege's map and not from its normalization, and that is forced
rather than chosen. A `BCWStep` preserves the Jacobian determinant; this map
has `-2`, the normalized source has one, and REV-11 rules the pairing out
before any search. Against the normalized pair the peel is exhausted after
ninety-eight maps.

`scripts/reconstruct_spacerat11.py` recomputes the six steps in plain SymPy
without the library, together with the published map and its three points, and
checks the chain against them. Twenty-four checks. One of the six steps names
one bought coordinate in both factor slots, so it subtracts a square; that is
the extension of Proposition (3.1) this project marks wherever it uses it.

**None of the six steps is one the untargeted enumerator offers.** Each
transition was compared against everything `untargeted_candidates` produces at
the map before it, building each candidate with the names the step actually
uses:

| step | matches a candidate |
| ---: | :--- |
| 1 to 6 | no |

Zero of six, where `macfarlane13` gave two of seven. The comparison was
validated before it was believed, on the ten steps of the `alpoege12` chain,
which came out of the enumerator by construction: ten of ten match, at exactly
the candidate positions the driver's result file records. Without that control,
a broken comparison and a real gap are the same output.

So the correct statement is again the narrow one. A six-step chain reaches this
map from Alpoege's, and that chain is not one the untargeted enumerator can
produce. Whether the map is reachable by some other untargeted chain is open
and was not tested.

### What the pipeline of milestone 0.6 makes of it

Nineteen cubic homogeneous variables, by the three stages this milestone
built: 11, then 22 after the unipotent reduction, 23 after the homogenization,
19 after collision-hull compression. Every step is verified by the library and
the three points arrive.

That equals van Rijn's figure, and it is not below it. It is not the smallest
cubic homogeneous figure this page records either: de Bondt's 18 is smaller,
as "Against the published figures" above says. The paragraph used to say it
was one below Macfarlane's 20, with the note that the literature had been
checked and nothing smaller found. That was wrong when it was written, and not
because of anything published since:
"Against the published figures" above states on this same page that 19 and 38
are van Rijn's figures as well as this project's, by a different route and a
month earlier. Two sections of one page disagreed, and the one that was checked
against the literature is the one that was right.

Whether van Rijn's nineteen is the one this pipeline reaches is not established
here, and one figure says the two are at least not written the same way. The
quartic this pipeline lifts from its nineteen has 386 monomials, which
`scripts/measure_pipeline.py` checks against this page; the one Prellberg's
version 2 displays for van Rijn's has 340. A monomial count is not invariant
under a linear change of coordinates, so that rules out equality as written and
not linear equivalence. It fits what this page already says about density: the
forms this composition produces are denser than the published ones.

What it is not is new mathematics. It composes two published constructions,
the eleven-variable reduction and the two stages of Section 4 with Theorem 3 of
arXiv:2608.12543v2. What this project contributed is the composition and the
certificates. No minimality is claimed, here or anywhere.

The number needs its stage attached wherever it is used. `alpoege19` is
nineteen variables at degree *three* and has been in this repository since 0.4;
Terence Tao's comment thread carries the same figure for the same kind of
object. Two nineteens from two routes at two stages, and a bare nineteen names
neither.

### What the eleven-variable construction does that this library cannot

The heading is older than the answer, and the section under it is kept because
the question it asks is still the right one. The gist lists four moves. The
first three this library has had for longer: reducing shared factors
simultaneously, reusing an already introduced coordinate (BCW-10), and
cancelling `x^2 y^2` against the square of an existing one (BCW-12). Its own
intermediate map has twelve variables, which is where `alpoege12` also is.

The fourth is the descent. Two coordinates `f` and `g` occur in the other
components only through `f + g`; after the determinant-one change `f = t`,
`g = s - t` on the source and `(Y_s, Y_t) = (Phi_f + Phi_g, Phi_f)` on the
target, the coordinate `t` survives only in its own component, as
`t + A(rest)`. A triangular coordinate of that shape can be deleted: the
determinant does not change, and two colliding points cannot differ in `t`
alone, so the collision survives with all its points.

**Milestone 0.7 gave it a step type, and this page said otherwise until
`0.7.0rc7`.** It said the library has no form for the move, that a step which
lowers the dimension is something every step type here raises or leaves alone,
and that whether such a step belongs is a question for the roadmap. All three
are now wrong. `DescentStep` is exactly this move. `docs/milestones.md` carries
work package 4, which measured that it was missing rather than assuming it from
a reading of two derivations, and work package 5, which added `DSC-1` to
`DSC-7`. And the dimension claim does not hold for a second, independent
reason: `CompressionStep` lowers a dimension to the rank of a hull. Two step
types lower one, and the sentence was a blanket statement where the page had
only ever checked the BCW family.

What is still true, and is the distinction the heading was reaching for:
`DescentStep` certifies such a move and does not propose one. DSC-7 gives it no
`build`, and neither search constructs one, so the fourth move remains outside
every search here. A derivation that passes through it has to be supplied, not
found. That is a narrower gap than "no form for it" and it is the one that
bears on the roadmap.

`alpoege12` does not admit the move, in either of the two forms that are cheap
to test. No coordinate is deletable on its own — the untargeted search buys a
coordinate in order to use it, so each occurs in some other component — and no
pair of coordinates occurs elsewhere only through its sum. Both checks were
re-run at `0.7.0rc7` and both still come out empty; the first is now a library
check rather than a hand computation, since `DescentStep(alpoege12(), k)` with
the identity for both changes is exactly the question, and it fails for every
`k`. Both checks are narrow: a linear change that creates such a pair from
something else is ruled out by neither.

### A chain reaches it, and it is not an untargeted chain

Asked because the derivation is unlike anything here, and answered by running
the backward search at it. `peel` reaches `macfarlane13` from Alpöge's
normalized map in seven steps, examining eight maps, in about a second. The
chain verifies and its endpoint is his map after reordering the generators.

`scripts/reconstruct_macfarlane13.py` carries those seven steps and recomputes
them in plain SymPy without the library, together with his map from the
published coefficients. Seventeen checks.

The chain also extends his collision. His map is published with two preimages
of one image; carrying Alpöge's three through the chain gives three, and the
first two are his, coordinate for coordinate. The third is recorded in
`tests/data.py` as `MACFARLANE_THIRD_POINT`, separately from his two, because
it is this project's and they are not.

The two derivations account for the difference. His restricts Thompson's
twenty-four-variable form, and what arrives there is what Thompson carried, two
points; Alpöge's map has three and the chain brings all three. The agreement on
the first two is also the sharpest confirmation the chain could get: two
independently computed points matching in thirteen coordinates would not
survive a transcription error.

**This page claimed more than that and was wrong.** It said the map lies inside
the space the untargeted search describes and that only the order of the steps
differs. An external audit of `0.5.0rc1` compared each of the seven transitions
against everything `untargeted_candidates` offers at the map before it:

| step | matches a candidate |
| ---: | :--- |
| 1 to 5 | no |
| 6 | yes |
| 7 | yes |

Two of seven. This table carried the positions of the two matching candidates,
17 and 9. They were wrong: building each candidate with the names the step
actually uses and comparing the resulting step gives 15 and 6, zero-based, and
that comparison is unambiguous. A first correction blamed a missing convention
for matching rather than the figures, which was an evasion. The positions are
left out because they are an artefact of the enumeration order and say nothing
a reader needs, not because they cannot be determined.

Already the first step removes a term that is not a leading monomial of its
component, which is what UNT-1 requires and what `peel` does not. All seven
lower `Phi`, and `peel` searches a wider space than `untargeted.py` offers.

So the correct statement is the narrow one: a seven-step BCW chain reaches
`macfarlane13` from the same source, and that chain is not one the untargeted
enumerator can currently produce. Whether the map is reachable by some other
untargeted chain is open and was never tested; the claim conflated `peel`
finding a chain with the map lying in the offer.

The error is instructive about its own kind. `peel` divides a displacement and
so is bounded by the target; `untargeted_candidates` splits a leading monomial
and is bounded by nothing but the map. That the two spaces differ is stated in
UNT-1 and in the docstring of `enumerate_candidates`, and the sentence was
written anyway.

The twenty-variable map also fills the gap this page left open. The best
cubic-homogeneous count recorded here is 20 and not 24, and this project still
has no figure at that stage, having never carried out the homogenization.

### What the comparison establishes

At the degree-≤3 stage, 13 is reached independently twice: by Macfarlane on
22 July 2026 from Thompson's normal form, and by this project on 24 August 2026
from Alpöge's map by search. Against 15 and 17 of this project's own earlier
chains, 19 published, and 39 tracked as a bound. It is not the smallest count
recorded. Spacerat's 11 was published before either of them, and the
ten-variable map of keller-zero is smaller still. The table under "Degree
three" lists both.

It is not a claim of priority, and the section above says who was earlier. It
is not a claim of minimality either; the reasons are under "What it does not
establish" in the section on `alpoege13`, and the measurement behind them is in
`docs/milestones.md` under WP 12.

What the second arrival is worth is a different thing and worth stating: two
routes that share no construction reached the same count, one by compressing a
larger normal form and one by searching upward from the original map. That is
evidence about the number 13 rather than about either method.

What it does establish is narrower and is the first target the roadmap set for
this comparison: the published nineteen-variable reduction is reproduced here
with a machine-verifiable certificate, seventeen steps each checked against
BCW-1 to BCW-12, and the endpoint compared against data this project did not
compute. Reproducing a published figure and improving on one are separate
results and are reported separately.

### Is reusing a carrier known?

We looked for prior art and did not find it in this literature. Campbell states
the step with two new variables. Long counts two per step. The Bass–Connell–
Wright proof itself introduces a variable for each of `P` and `Q`. None of them
discusses reusing a variable an earlier step introduced.

The underlying idea is not new elsewhere. Computing a polynomial by naming
intermediate results and using each name more than once is what a straight-line
program or an arithmetic circuit does, and eliminating repeated subexpressions
is standard practice in computer algebra. A carrier is the algebraic-geometry
form of such a name: `X_j + P` records `P` in a coordinate, and the reduction
is then a circuit for the map written as a stable extension. In that reading,
the number of variables a reduction needs measures the size of a circuit for
`F`, not the number of its monomials.

We make no claim of novelty. The absence of a reference here says only that a
serious search did not turn one up; the technique is simple enough that it may
well be folklore, and someone who knows the literature better may recognise it
at once. If a source is found, it belongs in this section.

The published maps of degree three use the move as well. The eleven-variable
gist reuses an introduced coordinate, as the section on it says. keller-zero
calls such a coordinate a wire, in `lean/KellerZero/Wire.lean`. Its
ten-variable map saves one variable over the eleven-variable map by letting
one wire serve two components. Neither source discusses whether the move is
known.

This project reaches the ten-variable map from Alpoege's by a chain of six
steps, and four of them take a factor from a coordinate an earlier step
bought. The section of milestone 0.10 records the chain.

### `alpoege15`

Not an external source: this project's own reduction of Alpöge's map, obtained
by letting two steps of the seventeen-dimensional chain share carrier variables
that earlier steps had already bought — `x1²` and `x1x2`, each of which BCW17
buys twice. Degree 3, Jacobian determinant 1, the same three-point collision,
with the first thirteen coordinates of each point identical to BCW17's.

It is held in `kellermap.examples`, with the chain in
`tests/test_alpoege15.py` and a second and independent rendering of it in
`scripts/reconstruct_alpoege15.py`, as
`reconstruct_bcw17.py` does for the seventeen-dimensional map.

Since 0.3 the suite derives it: a `Reduction` of eight steps, two of which
reuse a carrier and therefore introduce one generator instead of two. The last
step is given the fixed components as its target, so BCW-1 compares them
against `G ∘ F^[m] ∘ H`.

Those components are not output of this library. They come from
`scripts/reconstruct_alpoege15.py`, which uses SymPy alone, and its commit
predates the point at which `kellermap` could express the chain at all. In
that sense the target is supplied here exactly as it is for the
seventeen-dimensional map.

The difference from that case is what the agreement is evidence for, not
whether the check can fail. Here the other side is this project's own second
implementation, so the agreement says that two implementations of the same
formulas compute the same thing.

For the seventeen-dimensional map it is the same: those components are the
maintainer's own hand computation, external to the *library* and not to the
*project*. `docs/provenance.md` sorts every fixed map by which of the two it
is, and `docs/errata.md` records that this page once said otherwise.

So at that stage the only external datum a chain is compared against is its
*source*. The endpoint comparison, the one the last step's BCW-1 performs, is
against data this project produced by hand: a real check that can fail, and not
agreement with a third party.

No claim of minimality attaches to it, following the practice of the sources
above — the author of the 24-variable map states plainly that he claims neither
priority nor global minimality. Whether something smaller has appeared should
be rechecked before the number is used outside this repository.

### The dimension-19 map

Retrieved 3 August 2026 from <https://rhicksrad.github.io/jacobian-degree3/>,
a research note posted by the GitHub user *rhicksrad* and dated 20 July 2026.
It is held in `tests/data.py`, which the source archive does not carry; see
below.

The note carries no authority here, and says as much about itself: it is
self-published, was worked out with an LLM, and states that it inherits the
under-review status of the announcement it builds on, which at the time was one
day old. What makes the data usable is that the test suite recomputes it.
Established there, from the components alone:

- dimension 19, degree 3, Jacobian determinant identically −2;
- the map lies in `MA^0` and not in `MA^1`, and its linear part is Alpöge's
  own bordered by the identity — so it has *not* been linearly normalized,
  which is the structural difference from the 17-dimensional map;
- three distinct points sharing one image, that image being Alpöge's
  `(-1/4, 0, 0)` padded with zeros, and the points extending Alpöge's in their
  first three coordinates.

The collision points are not taken from the note's table. The carrier
components have the form `w_j + P_j`, so a preimage satisfies `w_j = -P_j`; the
suite solves that system, whose termination it checks rather than assumes, and
compares the result with the published table afterwards. The two routes are
independent and agree.

The components in `tests/data.py` were transcribed from the note's
rendered text, which loses exponents — `w32` is `w3^2`. On 3 August 2026 the
transcription was checked against the machine-readable
[degree3_map.json](https://rhicksrad.github.io/jacobian-degree3/degree3_map.json)
the note links: all nineteen components agree as polynomials, as do the
variable order and all three points in all nineteen coordinates. That file is
deliberately *not* vendored here. Its coefficients are already held in the
test, in this repository's own idiom, so a second copy in the source's format
would add no check that is not closed-loop — it would compare the test against
a copy rather than against the source — while adding a third-party file of
unclear licence.

Its reduction reuses carriers. The note describes seventeen elementary steps
with sixteen carrier variables, so not two per step, and the carriers `x^2`,
`xy`, `y^2`, `yz`, `xz`, `x^2 y`, `xy^2`, `y^2 z` are building blocks used by
more than one step. Since 0.3 a `BCWStep` can express such a step.

What the note does not publish is the sequence. It gives the map but not its
factorization, so the factorization cannot be read off the way BCW17's can.
Reconstructing it was the work of 0.4, and "The chain to the
nineteen-dimensional map" below records how it was done and by whom.


The note arrives independently at the Schur-complement route this library uses
for the determinant. On this map the difference is not a nicety: the carrier
block reduces the 19×19 determinant to a 3×3 one in a fraction of a second,
while `sp.Matrix(F.jacobian()).det()` did not finish in a quarter of an hour.

---
