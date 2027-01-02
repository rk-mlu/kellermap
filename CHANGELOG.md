# Changelog

Notable changes per release. The plan of a milestone and its reasoning live in
`docs/roadmap.md` while the milestone is open and in `docs/milestones.md` after
its release, the binding obligations of the verification surface in
`docs/contracts.md`.

## 0.10.0rc15

The fifteenth release candidate. It corrects the three findings of the audit of
`0.10.0rc14`, and two more ways to them that were found when the audit was
checked. Steps with a wrong target were accepted. They need an `AlgebraicNumber` of
SymPy whose polynomial the caller supplied and that does not fit its root, made in
the same process. No map of this project is concerned.

### Corrected

- A step with a wrong target could verify over a right algebraic field that holds
  a number with the same root. This concerns translations, BCW steps, unipotent
  steps, compressions and symmetric lifts. The value of a map and the matrix of a
  linear step could be wrong in the same way. This was shipped with `0.9.0`.
- The composition of a map over `QQ(t)[u]` with the identity over `QQ(t)` was a map
  over `QQ(u, t)`, where `u` has an inverse. This is so since `0.10.0rc14`.
- `compose` and `ElementaryFactor.apply_to` stopped with a `KeyError` over `GF(n)`
  for a composite `n`, if a product of coefficients is zero. So did the reading of
  an expression with a power that is zero. This was shipped with `0.9.0`.

### Changed

- No expression of the library holds an `AlgebraicNumber`, MAP-5. A component over
  `QQ.cyclotomic_field(5)` is written with the root and not with `zeta`.
- `PolynomialMap.from_ring` refuses a coefficient over `EX` that holds such a
  number. The constructor for expressions writes it by its root.
- A parameter is a unit in the domain of a composition only if it is one in a
  domain of the two maps, MAP-6.

`docs/contracts.md` amends MAP-5 and MAP-6.

### Evidence

`docs/roadmap.md` under "The audit of the fourteenth candidate" has the table of
findings, and the paragraphs of WP 19.1 and WP 19.2 say what changed.
`docs/errata.md` records the defects in its last three entries.

## 0.10.0rc14

The fourteenth release candidate. It corrects what the audit of `0.10.0rc13`
found, and one more way to the first defect that was found when the audit was
checked. Certificates were accepted that are false. They need an
`AlgebraicNumber` of SymPy whose polynomial the caller supplied and that does not
fit its root. No map of this project is concerned.

### Corrected

- A false collision was accepted for a map over an algebraic field that was made
  from such a number. This is so since `0.10.0rc3`, and `0.9.0` is not concerned.
- If such a number was made in the same process, a false collision could be
  accepted over a right field that holds a number with the same root. This is so
  since `0.10.0rc3`, and `0.9.0` is not concerned.
- `compose` returned a map over another coefficient domain if the rings of the two
  maps differ, also only in their monomial order. Two maps over `GF(5)` had a
  composition over `ZZ`. This was shipped with `0.9.0`.
- `compose` refused a map with a coefficient such as `pi` and the identity. This
  is so since `0.10.0rc11`.

### Changed

- The polynomial of each `AlgebraicNumber` inside the generator of an algebraic
  field has to be the minimal polynomial of its root, MAP-5.
- A value is compared by the root of such a number, and not by its polynomial.
- `compose` builds the domain of the result from the domains of the two maps,
  MAP-6. If one of them is over `QQ`, the result is, also if its coefficients are
  integers.
- `compose` raises a `ValueError` if the two domains have no common one, such as
  `GF(5)` and `GF(7)`.

`docs/contracts.md` adds MAP-6 and amends MAP-5.

### Evidence

`docs/roadmap.md` under "The audit of the thirteenth candidate" has the table of
findings, and the paragraphs of WP 18.1 and WP 18.2 say what changed.
`docs/errata.md` records the defects in its last two entries.

## 0.10.0rc13

The thirteenth release candidate. It corrects what the audit of `0.10.0rc12`
found, and two defects that were found when the audit was checked. Certificates
were accepted that are false. They need a coefficient of an algebraic field that
is built by hand, or a map over `EX`. No map of this project is concerned.

### Corrected

- A false collision was accepted for a map with a coefficient of an algebraic
  field that is not reduced, such as the generator `unit` of
  `QQ.cyclotomic_field(2)`. This was shipped with `0.9.0`.
- A false collision was accepted for a map over an algebraic field whose
  polynomial does not belong to its generator. SymPy builds such a field without
  an error. This was shipped with `0.9.0`.
- Over `EX`, a certificate was accepted whose chain and whose collision hold at
  different values of a parameter only. This was shipped with `0.9.0`.
- Over `EX`, `collision_hull` returned a dimension that the points have only where
  two of them are one point. This was shipped with `0.9.0`.

### Changed

- A coefficient over an algebraic field has to be reduced and has to belong to the
  field of the ring, MAP-5. The product with the one of the field is reduced.
- The polynomial of an algebraic field has to be the minimal polynomial of its
  generator, MAP-5.
- Over `EX`, `Certificate.verify` asks for one choice of the parameters at which
  the chain and all collisions have values and the points of each collision
  differ, FMT-13. Two collisions that hold at different values only need two
  certificates.
- Over `EX`, `collision_hull` tries a second order of the points before it
  refuses.

`docs/contracts.md` adds FMT-13 and amends MAP-5, CHC-8 and FMT-11.

### Evidence

`docs/roadmap.md` under "The audit of the twelfth candidate" has the table of
findings, and the paragraphs of WP 17.1 and WP 17.2 say what changed.
`docs/errata.md` records the defects of `0.9.0` in its last two entries.

## 0.10.0rc12

The twelfth release candidate. It corrects what the audit of `0.10.0rc11` found,
and what was found when the audit was checked. Collisions were accepted that are
false, over a coefficient domain that has to be built by hand. Over `EX`, steps
were accepted that divide by an expression that is zero. No map of this project
is concerned.

### Corrected

- A false collision was accepted for a map over a domain that SymPy calls
  `FiniteExtension`, such as `QQ[t]/(t^2 - 2)`. This was shipped with `0.9.0`.
- Over `EX`, a step could divide by a hidden zero such as
  `sin(1)^2 + cos(1)^2 - 1`. The zero map was normalized to the identity, and
  `collision_hull` returned a dimension that is too large. This was shipped with
  `0.9.0`.
- Over `EX`, a step verified although its data or one of its maps had no value,
  and a chain verified although its steps have no values together. This was
  shipped with `0.9.0`.
- Over `EX`, the data of a `BCWStep` or a `CompressionStep` could hold a variable
  that the step introduces. This was shipped with `0.9.0`.
- A map with a variable that has the name of the alias of its algebraic field was
  built, and SymPy stopped with a `TypeError` when a value was put in. Such a map
  is refused now.

### Changed

- A map is built over the domains that MAP-5 lists, and over no others. The field
  with four elements is refused, since SymPy has it only as a `FiniteExtension`.
- Over `EX`, `verify()` of a step asks for one choice of the parameters at which
  its maps and its data have values, STEP-6. `verify()` of a `Reduction` asks for
  one choice for all its steps, RED-9.
- Over `EX`, a pivot, the coefficient of a `Dilation` and an entry of `conjugate`
  have to be shown not to be zero. `erf(1)` is refused there, although it is not
  zero.
- Over `EX`, `collision_hull` raises where it cannot show that a pivot is not
  zero. It returned a dimension before.

`docs/contracts.md` adds STEP-6 and RED-9 and amends MAP-5, RED-3, FAC-1, LIN-6,
CNJ-1, CHC-2 and CHC-8.

### Evidence

`docs/roadmap.md` under "The audit of the eleventh candidate" has the table of
findings, and the paragraphs of WP 16.1 to WP 16.3 say what changed.
`docs/errata.md` records the defects of `0.9.0` in its last four entries.

## 0.10.0rc11

The eleventh release candidate. It corrects what the audit of `0.10.0rc10`
found, and two defects that were found when the audit was checked. Collisions
were accepted that are false. They need a coefficient domain built by hand, or
a map with a coefficient that has no value. No map of this project is concerned.

### Corrected

- A collision of an injective map was accepted if the parameters of its
  coefficient domain are expressions that depend on each other, such as `t` and
  `t^2`, or hold a variable of the map. Such a domain is refused now. This was
  shipped with `0.9.0`.
- A collision was accepted for a map over `EX` with a coefficient that has no
  value, such as `1/(sin(1)^2 + cos(1)^2 - 1)`. This was shipped with `0.9.0`.
- Over `EX`, a factor, a coefficient, a shift or a basis vector of a step could
  hold a variable of the map. It is refused under the obligation that refuses it
  over every other domain.
- A refusal could end with a `ValueError` that names no obligation, when its
  message wrote a coefficient domain with a very long number. This was shipped
  with `0.9.0`.
- `Certificate.dumps` stopped with an `AttributeError` at a map with `pi` in a
  coefficient. It cites FMT-5 now.

### Changed

- The parameters of a coefficient domain have to be symbols with distinct names,
  MAP-5. `PolynomialMap.from_ring` refuses a domain such as `QQ[pi]`.
- `PolynomialMap` holds a map with a coefficient such as `pi` or `sin(t)` over
  `EX`, and no longer over `ZZ[pi]`. Its points can then be numbers such as
  `sqrt(2)`.
- Over `EX`, `extend()` refuses a new name that a coefficient holds already.
  Another factory gives other names.
- `Collision.verify` refuses a map over `EX` with a coefficient that is not shown
  to have a value, COL-9. That includes `erf(1)`.

`docs/contracts.md` adds MAP-5 and COL-9 and amends STEP-1.

### Evidence

`docs/roadmap.md` under "The audit of the tenth candidate" has the table of
findings, and the paragraphs of WP 15.1 to WP 15.3 say what changed.
`docs/errata.md` records the defects of `0.9.0` in its last three entries.

## 0.10.0rc10

The tenth release candidate. It corrects what the audit of `0.10.0rc9` found.
Both findings concern the errors that `Collision` raises, and neither concerns
which collisions are accepted.

### Corrected

- `Collision.at` could stop with an error of SymPy that names no obligation,
  when it evaluated the map at the first point. It now raises a
  `VerificationError` under COL-3, with that error as its cause. This was
  shipped with `0.9.0`.
- The message for an error in a computation said that SymPy had stopped, also
  if the error came from this library. It now names the type of the error and
  what was computed.

### Changed

`Collision.at` refuses a first point with the wrong number of coordinates under
COL-1. The exception is an `InvariantError`, which is a `ValueError` as before.

`docs/contracts.md` amends COL-3 and COL-4. No obligation is added.

### Evidence

`docs/roadmap.md` under "The audit of the ninth candidate" has the table of
findings, and the paragraphs of WP 14.1 say what changed. `docs/errata.md` names
the first defect in the entry "An error of SymPy stopped the constructor".

## 0.10.0rc9

The ninth release candidate. It corrects what the audit of `0.10.0rc8` found,
and a defect found when the findings were checked. All of them concern the
Python interface of `Collision` and were shipped with `0.9.0`. No file could
hold a collision that is refused now.

### Corrected

- A part of a coordinate that has no value could disappear when SymPy
  multiplied it by zero. So `(1 - e)/(e - a)^2` was accepted as different from
  `1`, where `a` is `sin(1)^2 + cos(1)^2` and `e` is `0` or `1`. COL-4 now asks
  for a value of every part before SymPy puts the parts together.
- A coordinate that has no value at any choice of its parameters, such as
  `totient(e(1 - e))`, was accepted beside a coordinate that tells the points
  apart.
- An error of SymPy in the normal form or in a comparison stopped the
  constructor or `verify()` without naming an obligation. It is now a failure
  of COL-4 or COL-3, with the error of SymPy as its cause.

### Changed

COL-4 asks for a proof that every coordinate has a value, also for one that
shares no parameter with the others. So a coordinate such as `erf(1)`, a
derivative, an integral or a sum that SymPy keeps, or a parameter that does not
commute is refused, also beside other coordinates. The message names the
coordinate.

`docs/contracts.md` amends COL-3, COL-4 and STEP-1. No obligation is added.

### Evidence

`docs/roadmap.md` under "The audit of the eighth candidate" has the table of
findings, and the paragraphs of WP 13.1 to WP 13.3 say what changed.
`docs/errata.md` has an entry for each defect.

## 0.10.0rc8

The eighth release candidate. It corrects what the audit of `0.10.0rc7` found.
All of it concerns the Python interface of `Collision` and was shipped with
`0.9.0`. No file could hold a collision that is refused now.

### Corrected

- Points were accepted that differ only where one of their coordinates has no
  value, such as `e` and `0` beside `totient(1 - e)`, where `e` is `0` or `1`.
- Three points were accepted that are never defined at one choice of the
  parameters, since each pair of points was looked at alone.
- An undefined function could have two values at one argument, so
  `1/(f(t) - f(3))` counted as defined at `t = 3`.

### Changed

COL-4 asks for one choice of the parameters for the whole collision. At this
choice every coordinate has to be shown to have a value, and every two points
have to be shown to differ. So `0`, `1` and `e` are refused as three points,
though no two of them are equal as functions of `e`.

A collision that is in order can be refused where a coordinate holds an
unevaluated derivative or integral, or a function such as `erf`, and shares a
parameter with another coordinate. Points such as `f(2)` and `f(3)`, for an
undefined function `f`, are accepted now.

`docs/contracts.md` amends COL-4 and says under COL-8 that the assumptions of
an undefined function are read. No obligation is added.

### Evidence

`docs/roadmap.md` under "The audit of the seventh candidate" has the table of
findings, and the paragraphs of WP 12.1 and WP 12.2 say what changed.
`docs/errata.md` has two entries for the defects, which `0.9.0` has.

## 0.10.0rc7

The seventh release candidate. It corrects what the audit of `0.10.0rc6` found,
and a defect found when the findings were checked. All of them concern the
Python interface of `Collision`. No file could hold a collision that is refused
now.

### Corrected

- A parameter that SymPy assumes to be zero, or to have one value only, counted
  as free, so `z` and `-z` were accepted as two points. COL-4 now reads the
  assumptions of a parameter. This was shipped with `0.9.0`.
- A coordinate without a value under the assumptions of its parameters, such as
  `1/z` where `z` is assumed to be zero, was accepted. COL-8 refuses it. This
  was shipped with `0.9.0`.
- A derivative, an integral or a function such as `totient(t)` in a coordinate
  could stop the constructor with an error from SymPy, depending on the order
  of the coordinates. The next coordinate is now tried. The defect was new in
  `0.10.0rc6`.

### Changed

A collision with parameters that carry assumptions can be refused although it
is in order, since the constructor puts in values from a fixed list. A
parameter without assumptions is not concerned where the coordinates are
rational.

`docs/contracts.md` amends COL-4 and extends COL-8. COL-4 now says that a proof
by intervals assumes that the intervals of `mpmath` are correct, and
`tests/test_enclosures.py` compares them with exact arithmetic. It also says
that the assumptions of a parameter are not read in the coefficients of a map.
No obligation is added.

### Evidence

`docs/roadmap.md` under "The audit of the sixth candidate" has the table of
findings, and the paragraphs of WP 11.1 to WP 11.3 say what changed and which
test failed before. `docs/errata.md` has an entry for each defect that `0.9.0`
has.

## 0.10.0rc6

The sixth release candidate. It corrects what the audit of `0.10.0rc5` found,
and a defect found when the findings were checked. All of them concern the
Python interface of `Collision` and were shipped with `0.9.0`. No file could
hold a collision that is refused now.

### Corrected

- A collision accepted an infinite or undefined coordinate, such as `oo` or
  `nan`, and such a point given twice counted as two points. COL-8 refuses the
  value.
- A square root that SymPy had not evaluated, such as that of -23, stopped the
  constructor with an `AttributeError` from SymPy. It now gives the same
  collision as the evaluated root.
- Two spellings of one number, such as `sin(1)^2 + cos(1)^2` and `1`, were
  accepted as two points. COL-4 now asks for a proof that two points are
  distinct, and refuses them without one.

### Changed

A collision is refused where nothing proves that its points are distinct, also
if they are. That holds for a point that differs from another only in a value
such as `erf(1)` or a sum to infinity. `docs/contracts.md` says under COL-4
which proofs there are.

`docs/contracts.md` extends COL-8, amends COL-4, and says under `Collision`
which normal form an unevaluated expression has. No obligation is added.

`mpmath` is a direct dependency. SymPy requires it already.

### Evidence

`docs/roadmap.md` under "The audit of the fifth candidate" has the table of
findings, and the paragraphs of WP 10.1 to WP 10.3 say what changed and which
test failed before. `docs/errata.md` has an entry for each defect.

## 0.10.0rc5

The fifth release candidate. It corrects what the audit of `0.10.0rc4` found,
and a defect found while those corrections were made. Two of the defects were
shipped with `0.9.0`.

### Corrected

- A collision at a square root whose radicand has a square factor could read
  back unequal, and with a large factor `dumps` refused it, though it wrote
  the same number with the factor taken out. A collision now takes the square
  factors out of the radicands of all its coordinates together.
- A second collision at such a root could stop with an `AttributeError` from
  SymPy, once the radicand had been factored. The square factors are now taken
  out before SymPy denests a root.
- The clearing of a denominator, new in `0.10.0rc4`, multiplied by conjugates
  that change nothing, and the integers on the way grew without need. It now
  skips them. The result was right.
- Two sentences of `docs/roadmap.md` were wrong: one on the patch of the
  audit of `0.10.0rc3`, and one on the square roots that no file holds.

### Changed

`docs/contracts.md` amends the paragraph on the normal form under `Collision`,
and FMT-5 says which square roots `dumps` does not split. No obligation is
added, and FMT-8 and FMT-12 are unchanged.

### Evidence

`docs/roadmap.md` under "The audit of the fourth candidate" has the table of
findings, and the paragraphs of WP 9.1 to WP 9.3 say what changed and which
test failed before. `docs/errata.md` extends its entry on a collision that
read back unequal.

## 0.10.0rc4

The fourth release candidate. It corrects what the audit of `0.10.0rc3`
found. Three of the defects were shipped with `0.9.0` or earlier.

### Corrected

- `Collision.at`, `Collision.verify` and `Certificate.verify` accepted a
  collision of an injective map when its points or the coefficients of the
  map were floating-point numbers, since the evaluation was rounded. The
  checker refused the files. A collision now refuses a `Float`, and
  `verify()` refuses a map over an inexact domain or with a `Float`, COL-8.
- A number of a quadratic field written as a quotient with five or more
  square roots in the denominator kept its spelling, and a collision at it
  read back unequal. The normal form now clears every square root from a
  denominator, without a limit on the number of terms. `dumps` no longer
  clears the denominator a second time.
- Three smaller points of the audit: the Artin–Schreier example among the
  reasons for COL-7 named the wrong map, `docs/architecture.md` described the
  normal form as it was before, and `docs/contracts.md` counted its
  amendments of milestone 0.10 short.

### Changed

`docs/contracts.md` adds COL-8, the first obligation of milestone 0.10. It
amends the paragraph on the normal form under `Collision`, whose claim of
`0.10.0rc3` was too wide. A collision with a `Float` coordinate, which the
Python interface accepted before, is refused now.

### Evidence

`docs/roadmap.md` under "The audit of the third candidate" has the table of
findings, and the paragraphs of WP 8.1 to WP 8.3 say what changed and which
test failed before. `docs/errata.md` has an entry for each defect that a
release shipped.

## 0.10.0rc3

The third release candidate. It corrects what the audit of `0.10.0rc2` found,
and a defect found while those corrections were made. All three defects were
shipped with `0.9.0`.

### Corrected

- A valid certificate over a real quadratic field with a large coordinate
  failed in both readers, and `dumps` refused it. Both readers now build an
  element from its two rationals in the basis of FMT-5, and `dumps` splits a
  coordinate into them.
- A wrong image or a wrong determinant whose value has more digits than
  Python writes made `verify()` raise an error without an obligation. A
  message now writes a note in place of such a value, and the failure keeps
  its obligation and its place, STEP-1.
- A collision read back from its file could compare unequal to the one
  written, though FMT-12 says it is equal. The normal form of
  `kellermap.canonical` now writes a number of a quadratic field as
  `a + b sqrt(d)` and clears a square root from a denominator. A collision at a
  cube root that is an integer was written over a quadratic field, and two
  collisions for which FMT-8 names a domain were refused. All of them are
  written as FMT-8 says now.
- Four smaller points of the audit: the field of the collision hull, where
  WP 5 uses that the map is Keller, a test of the LaTeX view, and two old
  wordings.

### Changed

`docs/contracts.md` amends STEP-1 and says under `Collision` what the normal
form decides. FMT-12 is unchanged; the code was changed to follow it.

### Evidence

`docs/roadmap.md` under "The audit of the second candidate" has the table of
findings, and the paragraphs of WP 7.1 to WP 7.4 say what changed and which
test failed before. `docs/errata.md` has an entry for each defect that `0.9.0`
shipped.

## 0.10.0rc2

The second release candidate. It corrects what the audit of `0.10.0rc1`
found, and one defect found while those corrections were tested. Four of the
defects were shipped with `0.9.0`.

### Corrected

- The argument for the size of the cubic homogeneous map under WP 5 left out
  that the map has to be a Keller map, and `scripts/measure_rank.py` did not
  check the collision it started from. The roadmap now states the hypothesis
  and the identity that relates the two compressions, and names the
  construction as van Rijn's and de Bondt's. The script checks the source
  collision and compares each image.
- The report of the checker stated claims whose checks the caller had left out
  with `--skip`. A claim now appears only when every check it rests on has
  run, CHK-7.
- `dumps` could not write a collision with parameters over a map over a base,
  which both readers accept, and `kellermap latex` refused such a file. FMT-8
  and TEX-5.
- A number with more digits than Python converts by default stopped both
  readers with an error that named no obligation. FMT-6 now limits the
  number of digits to that default, and the readers and `dumps` refuse a
  longer number.
- The radicand of a quadratic field was factored however long it was, and a
  long one could stop both readers. FMT-5 now limits its number of digits.
- The search for certificate files reaches what the source archive and the
  wheel ship, and compares bytes. The source archive ships `.gitattributes`,
  which a shipped test reads.
- A test of the source archive failed with uv 0.13, whose message no longer
  names the directory. It now reads the cause from the archive.

### Changed

`docs/contracts.md` amends CHK-7, FMT-5, FMT-6, FMT-8, TEX-5 and the search
under "Files and the licence rule". Each amendment says what it said before.

### Evidence

`docs/roadmap.md` under "The audits" has the table of findings, and the
paragraphs of WP 6.1 to WP 6.6 say what changed and which test failed before.
`docs/errata.md` has an entry for each defect that `0.9.0` shipped.

## 0.10.0rc1

The milestone brings the project to the literature of today. It adds two maps
published since 0.9.0, a chain to the smaller of them, the first certificate
files in the tree, and a measurement of the rank of the cubic part. It is the
first release candidate, and it goes to an external audit.

### Added

- `examples.securityqq10()` and `securityqq10_collision()`, the map of degree
  three in ten variables of keller-zero, with its MIT notice in the docstring.
- `scripts/reconstruct_securityqq10.py`, a chain of six steps from Alpoege's
  map to it, replayed without the library. It is the ninth chain under the
  controls of the checker, CHK-8.
- Three certificate files under `docs/certificates/`, with the notices their
  sources ask for. `kellermap verify` checks each of them.
- `scripts/measure_rank.py`, which builds a cubic homogeneous map from the rank
  of the cubic part and checks it, run by `make measure`.
- De Bondt's map of twelve variables in `tests/data.py`, which the source
  archive excludes.

### Changed

`docs/contracts.md` allows a certificate file in the tree where every value in
it is under terms that allow distribution. It used to allow none. CHK-8 no
longer counts the chains it applies to. Both amendments are visible where they
stand.

### Corrected

The release 0.9.0 called figures the smallest that were not, and the
references page said that Macfarlane's map could not be in the suite.
`docs/errata.md` has both entries.

### Evidence

`docs/roadmap.md` under "Version 0.10" says what each package did, with the
measurements and the argument for the rank. `docs/references.md` holds the
figures of the literature.

## 0.9.0

The milestone gives a certified chain and its witness a file, a checker that
reads the file without the library, a LaTeX view of a file the checker
verifies, and a program that runs both. It also repairs the runner of the
mutation probes, which could not report a miss. Two release candidates and two
external audits.

### Added

- `Certificate`, with `dumps` and `loads`: a chain, the collisions of its maps
  and a witness in one JSON file, FMT-1 to FMT-12. Every map is written once
  and every step as the parameters of its constructor. A step read from a file
  is `SUPPLIED`, so verifying it is a check that can fail.
- `kellermap_check`, a package of its own in the same wheel, which imports
  nothing of `kellermap`. `check(text)` returns a report or raises `Refusal`
  naming the obligation that failed, and `python -m kellermap_check FILE`
  exits with 0, 1, 2 or 3, CHK-1 to CHK-8. On the chains of the eight
  reconstruction scripts it agrees with what the scripts compute.
- `to_latex(text)`, the LaTeX view of a file the checker verifies, TEX-1 to
  TEX-6.
- The program `kellermap`, with `verify` and `latex`, CLI-1 to CLI-4.
- `InvariantError`, a `ValueError` that names the obligation a constructor
  enforces, and the `location` of a `VerificationError`.
- LIN-7, TRA-9 and UNI-13, which make the conditional chain of Theorem 2.1(b)
  explicit for every step type between `reduce_to_multi_affine` and the
  homogenization.

### Changed

Every constructor invariant a file can break raises `InvariantError` with its
identifier. It is a subclass of `ValueError`, so a caller who caught one still
does. `docs/contracts.md` lists the identifiers in its section on errors.

The plans of the released milestones moved from `docs/roadmap.md` to
`docs/milestones.md`, and each kind of statement has one home, as `AGENTS.md`
says under "Where a statement lives".

### Corrected

The runner of the mutation probes reported every probe of its set as caught,
whatever the tests did, because two of its own tests failed under every probe.
It now leaves them out and starts every run with a control that has to be
missed. The first whole sweep with it found nine probes without a control.
Each has a control now, or a statement in `docs/contracts.md` that its clause
cannot fail on its own. `docs/errata.md` records what the earlier runs
reported.

### Evidence

The audit of `0.9.0rc1` found the checker's reader raising `TypeError` on a
list or an object at two places where it has to refuse the file. `0.9.0rc2`
corrected it, and a search that put every kind of JSON value at every place
of the small certificate files found no other such place. That search is a
slow test now. The audit of `0.9.0rc2` found no defect and recommended the
release. `docs/milestones.md` under "Version 0.9" has the record of both
audits and the measurements of every package. The count of probes stands in
`scripts/mutation_probe.py`.

## 0.8.0

The milestone added the last link of the chain: a witness to Zhao's Vanishing
Conjecture, built from the symmetric lift, with the finite checks that can be
made on it. It also made the scripts say what they lack and when they ran, and
added a runner that compares the cost of the pipeline across releases. Three
audits over three release candidates found no defect in the witness.

### The witness

`VanishingWitness` takes a `SymmetricLiftStep` of a cubic homogeneous Keller
map, a collision of its gradient map, and a depth, VAN-1 to VAN-5. By Theorem 3,
part 4, of arXiv:2608.12543v3 its form is a counterexample to the conjecture.
`verify()` checks the lift and the collision, the hypothesis
`Delta^m(P^m) = 0` up to the depth, two by default, and `Delta(P^2) != 0`. The
conclusion, `Delta^m(P^(m+1)) != 0` for infinitely many `m`, is VAN-5. It is
derived from the verified lift and the collision and not computed. Values at
small `m` do not decide it. A non-zero value at any `m` above the index bound
`(3^(n-1) - 3) / 2` would. That bound comes from the bound `3^(n-1)` on the
degree of a polynomial inverse, and at forty variables it has nineteen digits.

VAN-3 and VAN-4 cannot fail on a lift that verifies. They are cross-checks of
this library's arithmetic against Zhao's Theorem 4.3 and Corollary 3.9, and
their negative controls call the two check functions on forms that are not
lifts. Depth `k` of VAN-3 is the vanishing of the parts of degrees `2` to `2k`
of the determinant of the lift, so it checks SYM-7 to that depth. That step is
this project's derivation and is marked as one.

### Figures

`Delta(P^2)` of the forty-variable lift of Thompson's map has 8 630 monomials,
the figure Section 4 of the paper states. Two methods reach it: the library's
`laplacian`, and the derivatives of `scripts/reconstruct_prellberg40.py`, which
does not use the library. The three chains of the pipeline give 8 999, 11 446
and 12 709 for their own lifts, which have nothing published to be compared
with. On the maintainer's machine the forty-variable form passes depth three:
`P^3` has 3 369 739 monomials and `Delta^3(P^3) = 0`.

### Scripts

From the source archive, which is the Zenodo deposit, three scripts failed in
three different ways for lack of `tests/data.py`. They now report "not
checked" and exit with 3. `make reconstruct` and `make measure` run every
script and end with a summary, and `sdist-test` runs both from the archive and
requires exactly those three not to be checked.

Every measurement prints its machine, its date, the versions and the state of
the working tree, through `scripts/_report.py`.

`scripts/benchmark.py` and `make benchmark` record counts that do not depend
on the machine, and times beside them. A comparison of two records fails on a
changed count, and it fails where nothing was compared: with no item in
common, or with a common item that has no count in either record. It only
reports times, and those only for two records of one machine. The counts of the
two cheap items are a gate of the suite, through the same comparison.

### Corrected

The roadmap had stated the Vanishing Conjecture with its hypothesis in place
of its conclusion, and set a target that cannot exist. `docs/errata.md`
records it. A roadmap delivered within work package 1 carried a whole
milestone twice; it never reached the repository, and a test now requires
every top-level heading of that page to occur once.

### Evidence

78 mutation probes, seven of them new for the witness. Five tables in the
documentation are held against the scripts that recompute them row by row; the
new one is the Laplacian table, whose first row comes from the script without
the library and the others from the one with it.

`docs/errata.md` holds 31 entries at this release. Two of the four new ones
are about the conjecture: a theorem stated without its source at hand, and
then a claim about it stated more strongly than its own figure allowed. The
third counted a computation of the published figure that does not exist. The
fourth is about `docs/provenance.md`: its list of third-party material had
left out Alpöge's map since milestone 0.6.

Three release candidates and three external audits. None of them found a
defect in the witness or in the arithmetic of the library. What they found was
in what the pages said a finite computation can decide, and in when the
benchmark comparison reports agreement. The first is recorded in
`docs/errata.md`, and the second is the rule stated under Scripts. The audit of
`0.8.0rc3` recommended the release. The third and fourth new entries of the
errata were found after it, while the release was prepared.

## 0.7.0

The milestone finished the half of the Reduction Theorem the homogenization
cannot supply, added the step type the two published derivations use and this
library had none for, and settled what a search without a target reaches. Six
audits over thirteen release candidates then turned it into something else as
well: the point at which this library became correct over coefficient rings
that are not fields.

### Theorem 2.1(b)

`reduce_to_multi_affine` reaches a cubic map in which no variable occurs
squared. HOM-11 and HOM-12 say at the end of the chain that the property
arrived, over every variable except the homogenizing parameter and not only
over the ones the source began with. The walk is a second enumerator and not
the degree reduction with another stopping rule, UNT-12: it measures itself by
`remaining_excess`, and a count of squared monomials would not serve, because
the first step on `y^3` replaces one by two while the measure falls.

`alpoege13` reaches the normal form at 39 variables, `alpoege12` at 47,
`spacerat11` at 49. The order inverts against the dimension. The refinement is
a branch and not a stage, for the reason `docs/architecture.md` gives under
"Where the pipeline forks".

### The descent

`DescentStep` deletes a coordinate that two elementary changes have made
triangular, DSC-1 to DSC-7. It verifies a claim a caller supplies; there is no
`build`, so every instance is `SUPPLIED`, and searching for the two changes is
a separate question.

### Coefficient rings that are not fields

Where 0.6 worked over a field, this release works over any commutative ring
the elimination can ask about, and every part of that came out of an audit.

`factorize` brings a column to a unit pivot by a Euclidean fold where the
domain has one and by a bounded search everywhere else, FAC-1. The search tests
three combinations per ordered pair of rows and applies the one that reaches a
unit; it is incomplete and says so, FAC-2. All 13296 invertible `2x2` matrices
over `Z/4`, `Z/6`, `Z/8`, `Z/9`, `Z/10` and `Z/12` factor.

LIN-6 decides a normalization by multiplying the transformation the step
exhibits against `J(F)(0)`. It used to re-derive the inverse through
`factorize` and read that refusal as a singular linear part, so a sound
certificate over `ZZ[T]` was rejected with a message that was false of it. A
certificate may not rest on a search that FAC-2 declares incomplete.

WID-1 and WID-2 are new. A widening produces a field or refuses, asked of the
whole tower of domains: `Z/4Z` widens to itself and `(Z/4Z)[T]` to something
SymPy calls a field while `2 * 2` is zero in it. A message names `over_field()`
only where the widening exists and changes the domain.

MAP-4 is new. Every determinant is taken without dividing, by Bird's
algorithm, after the Schur complement that divides nowhere. What it replaces
does not only raise over a residue ring: `DomainMatrix.det()` answers `0` for
`[[0, 0, 1], [0, 1, 0], [2, 0, 0]]` over `Z/4Z`, whose determinant is `2`. That
reached the verification surface, since LIN-3 compares determinants, and it
rules out keeping the old route and catching its exception.

### What a determinant costs, and SYM-7

SYM-7 states a consequence this library does not compute, and it is a
departure from UNI-10, HOM-7 and CHC-6 on a measurement. The cost follows the
carrier and not the dimension: the unipotent step, the homogenization and the
compression leave four or six, and the gradient form of a quartic carries no
unipotent block at all, leaving 28 by 28 with 13589 monomials for
`spacerat11`. Three routes on that complement under twenty hours and 24 GB
each, one of them the elimination MAP-4 replaced, and none returns.

`scripts/measure_pipeline.py` recomputes every cell of that table for all three
chains and `make measure` runs it. The figures it holds were wrong for a while
and nothing noticed, because nothing recomputed them.

### What the search does and does not reach

`reduce_to_degree3` reaches dimension 13 from Alpoege's map in seven steps and
never spends its budget, so what bounds it is the greedy rule and the offer.
Searched exhaustively under a hard bound of eleven, the offer runs out with
nothing of degree three to find from five of the six maps of the published
chain, and an external beam driver reached the same answer from the sixth.
Both searches enumerate one offer, so the two negatives are one negative.

Widening that offer was measured and does not pay. The three ways to widen it
cost a branching factor of nine at Alpoege's map, and no single one of them
makes the published chain reachable.

### Evidence

71 mutation probes, each a deliberate defect the suite has to catch, and the
count is written once and held against the set. Four tables in the
documentation are held against the scripts that recompute them row by row
rather than number by number, which is the difference between a test and the
look of one. Runtimes live on one page, dated and naming the machine, and the
contract states what the argument needs rather than the number.

`docs/errata.md` holds 27 entries at this release. Two of the newest are about
figures that went stale with nothing recomputing them, and both repairs are
gates rather than corrected numbers. The third is about a procedure no gate
can see, written down while it was being done the first time and read back at
the second.

## 0.6.0

The second and third stages of the Reduction Theorem, and the two constructions
that carry the result to the form the literature compares. Everything before
this milestone stopped at degree three, which is BCW's first stage, while the
published figures are cubic homogeneous, which is the third.

Two stages and not the whole theorem. Theorem 2.1(b) asks for a normal form
that is also linear in each original variable and quadratic only in `T`; this
milestone does not produce that refinement, and `(x + y^3, y)` homogenizes to a
verified five-dimensional target that still carries a `y^3`. The reduction the
usual corollary needs -- cubic homogeneous with nilpotent Jacobian -- is
unaffected, and `docs/references.md` says which is which.

The pipeline, from the smallest degree-three map this project holds, with every
step verified and the collision carried to the far end:
`examples.spacerat11` at 11 variables, 22 after the unipotent reduction, 23
cubic homogeneous, 19 after collision-hull compression, and 38 for the gradient
form of a quartic over `Q(i)`. `scripts/measure_pipeline.py` recomputes that
and the same for the two larger maps.

What that is worth and what it is not is in `docs/references.md`. Nineteen and
thirty-eight are the smallest figures published at either stage and they were
published elsewhere first, on 30 July 2026, by a different route. No priority
is claimed and no minimality. The forms this project produces are denser than
the published ones: 386 monomials against 350 at the quartic stage.

Three pages were split out of `docs/references.md`, which had grown to four
subjects at once. `docs/provenance.md` holds what an audit reads and
`docs/errata.md` what this project reported wrongly and corrected — eighteen
entries, five of them findings of the audits of this milestone's release
candidates.

### Added

- `kellermap.bcw.UnipotentStep` — Section 4's second step, which doubles the
  dimension and makes the Jacobian of the displacement nilpotent. Obligations
  UNI-1 to UNI-12.
- `kellermap.bcw.HomogenizationStep` — the third step, which adds one variable
  and makes the displacement cubic homogeneous. The first step type that is not
  a composition, and whose transport runs forward only. Obligations HOM-1 to
  HOM-10.
- `kellermap.CompressionStep` and `collision_hull` — Theorem 3 of
  arXiv:2608.12543v1. The one step that lowers the dimension, restricting to
  the subspace a collision generates. Obligations CHC-1 to CHC-10.
- `kellermap.SymmetricLiftStep` — part 3 of the same theorem: the gradient of a
  quartic over `k(i)`, which is the object Zhao's Vanishing Conjecture is
  about. The first step that changes the coefficient domain. Obligations SYM-1
  to SYM-12.
- `examples.thompson24_homogeneous` and `examples.spacerat11`, with their
  collisions — two published maps this project did not write, transcribed from
  the licensed presentations. `docs/provenance.md` records the terms.
- `scripts/reconstruct_spacerat11.py` and `scripts/measure_pipeline.py`, joined
  to `make reconstruct` and `make measure`.
- `docs/provenance.md` and `docs/errata.md`.
- `CITATION.cff`, shipped in the source archive, and `docs/deposit.md`, which
  holds the description text and the procedure of the Zenodo deposit rather
  than leaving the wording of a permanent record to a browser session. The
  version stands in four places now and `tests/test_documentation.py` holds
  the four together.
- The DOI of this version, `10.5281/zenodo.22299353`, in `CITATION.cff` and in
  `README.md`. Zenodo reserves a DOI on a draft, so it was written in before
  the archive was built and the archive carries the DOI of the record it goes
  into. `docs/deposit.md` had the two steps the other way round and now says
  to reserve first; a test holds the two places together, with a control for a
  Markdown link whose label and target disagree.
- The concept DOI, `10.5281/zenodo.22299351`, in `README.md`. It resolves to
  the newest version and is the one to cite for the software rather than for a
  state. Zenodo assigns it at publication and not before, so this entry and
  the two files it names were written after the tag `v0.6.0`, which does not
  carry them. `CITATION.cff` states a version and keeps the version DOI.

### Changed

- `examples.thompson24` is `examples.thompson24_homogeneous`. A map that is not
  at degree three carries its stage in its name, since `alpoege19` is nineteen
  variables at degree three and the compression reaches a cubic homogeneous map
  in nineteen by another route.
- `kellermap.bcw.grading` holds what the second and third steps share, which is
  reading a displacement by degree and asking whether a Jacobian is nilpotent
  through one determinant.
- `docs/references.md` states the position and no longer tells the story of how
  it was corrected; `docs/errata.md` does that.
- `docs/provenance.md` gains "How this repository was written", which is the
  one place stating which generative models were used, in which roles, what
  the arrangement found, and who answers for the result. `CITATION.cff` and
  the Zenodo description point at it rather than repeating it.
- `AGENTS.md` gains the rule that a new way of distributing the repository is
  checked against the licence rule before it is used. It has now failed twice
  at a channel nobody checked, and `docs/deposit.md` records the check for the
  third.
- The `Documentation` list in `README.md` still described `references.md` as
  the page holding the provenance of the fixed data, which stopped being true
  when this milestone split it. It names all seven pages now.

### Fixed

- `scripts/reconstruct_macfarlane13.py` carried a transcription of Macfarlane's
  map, and the source archive ships `scripts/`. His repository carries no
  licence, so the archive was distributing mathematics whose terms could not be
  established. The script reads it from `tests/data.py` now, which is the
  pattern `reconstruct_alpoege19.py` has had since 0.5.
- A sentence in `docs/references.md` wrapped so that a number began a line, and
  Markdown read it as an ordered list. A test now covers the class.
- The source archive shipped a suite that failed: one test imported
  `tests/data.py`, which the archive excludes on purpose. It skips now, and
  `make sdist-test` unpacks the archive, installs it and runs the suite the
  archive ships. `build-test` never saw this, because it runs the tests of the
  working tree. The fault had stood since 0.5.

### Found in review

None of these reached a release. Every one was introduced inside this
milestone and found before it closed, by six external audits of the release
candidates and by the maintainer. They are listed because a defect that was
caught is evidence about the review and not an embarrassment, and because the
first of them is five defects that are one defect.

- **The orientation of the two lifted points went through five orderings.** A
  collision is a set, so `SymmetricLiftStep.transport` has to decide which of
  the two points is which. The first version took the order the tuple happened
  to carry, and two equal collisions transported to two unequal results that
  both verified. `str`, `srepr` and `Basic.compare` each replaced the one
  before and each failed on a pair the next audit produced: two symbols of one
  name with different assumptions, one symbol written two ways, two `Function`
  classes of one name. What they had in common is not the choice of key. Each
  was used instead of an equality test rather than after one, which asks a
  single key to agree on everything equal and separate everything unequal. The
  released version asks `==` first, then `Basic.compare`, then metadata of the
  class, and refuses under SYM-8 where all of that ties. `docs/errata.md`
  carries the five in full, and the fifth is the only one that did not replace
  the version before it.
- `collision_hull` and `CompressionStep` did field arithmetic over any
  coefficient domain, and the symmetric lift had no domain boundary at all.
  All three require a field of characteristic zero now, which is what Theorem 3
  assumes. A value the domain cannot represent raises the `ValueError` CHC-2
  promises rather than the domain's own error, and a source over `GF(5)` no
  longer reaches SymPy's `UnificationFailed`.
- `CompressionStep` stored basis entries as they arrived, so two spellings of
  one element gave two steps that verify alike and compare unequal. They go
  through the domain now.
- `SymmetricLiftStep.build` failed over an algebraic number field, because
  adjoining `i` there gives a field whose elements `convert` cannot unify with
  the source's. Coefficients go through SymPy now.
- SYM-8's residual was compared with `expand`, which does not decide equality
  for a rational function, so a collision that holds was refused.
  `canonical.agree` decides it now, and so do the two comparisons beside it.
- The two halves of SYM-4's domain check were one branch, so a finite field
  reached the characteristic alone and the field half had no control of its
  own. Two branches, two messages, two probes.
- `make release` deleted the wheel it had just checked, because `sdist-test`
  began by emptying `dist/`. The archive is built into its own directory now,
  and `make dist-complete` requires exactly one wheel and one archive before
  `dist-check` runs.
- A test asserted `hash(one) == hash(b and other)`, which is `hash(other)`
  because `b` is truthy. It checked the intended claim by accident.
- The contract page and the code disagreed four times about which obligation
  covers what. CHC-8 cited DOM-1 for characteristic zero, which DOM-1 does not
  say; CHC-2's error type was one thing on the page and another in the
  constructor; SYM-4 and a docstring cited CHC-4 for a boundary that is CHC-2
  and CHC-8; and SYM-8 claimed an order total on expressions, named an
  implementation two versions stale, and did not list its own refusal among
  what supplied data can fail.
- Documentation claimed six step types where there are seven, or claimed of
  "every other step" something two of them no longer satisfy, in three rounds,
  and twice an entry of this file reported that cleanup as finished when it was
  not. `README.md` and this file called the milestone "the rest of the
  Reduction Theorem", where Theorem 2.1(b) asks in addition for a form linear
  in each original variable. `docs/provenance.md` did not list
  `examples.spacerat11` among the third-party maps, and the advice to use
  `over_field()` was wrong for a finite field, whose field of fractions is
  itself.

### Known limits

- SYM-7 is stated and not checked. The determinant of the gradient form follows
  from the identity and the source; computing it on the forty-variable lift did
  not finish in eight hours, where the same determinant at a random point takes
  22 seconds. `docs/roadmap.md` carries the measurement and milestone 0.7 the
  bottleneck.
- The chains `peel` finds are mostly not chains the untargeted search offers:
  none of six for `spacerat11`, two of seven for `macfarlane13`. Why is a
  measurement for 0.7.
- Nothing here computes `Delta^m(P^m)`, so the last link of the chain this
  project follows is not in the repository. It is milestone 0.8.
- `SymmetricLiftStep.transport` can refuse a collision that holds. It orients
  the pair itself, because a collision is a set, and two points that are
  unequal, compare equal and carry the same class metadata -- module, qualified
  name, declared assumptions and construction keywords -- cannot be ordered by
  anything it reads. No total order on SymPy expressions is claimed and the
  refusal is what stands in place of one. It is deterministic, and every
  collision this milestone produces is far from it.

## 0.5.0

Searching without a target. The question changes from "does this chain reach
that map" to "reduce this map to degree three", and the answer is a chain the
library found rather than one it was given.

`reduce_to_degree3` takes a source and nothing else. It reaches degree three
from Alpoege's normalized map in seven steps into dimension 13 and from Gao's
in twenty-nine into thirty-nine, and both chains verify. The chains computed by
hand take eight steps into fifteen and eight into seventeen.

What that is worth and what it is not is in `docs/references.md`. Thirteen
variables at degree three were reached a month earlier by A. Macfarlane, by a
route this library has no construction for, and no priority is claimed. A
seven-step BCW chain reaches his map from the same source, found by `peel`;
that chain is not one the untargeted enumerator can currently produce, and an
earlier draft of this entry said otherwise.
No minimality is claimed either, and the measurement behind that refusal is in
`docs/roadmap.md`.

The repository is English throughout since this milestone, tests included, and
a gate holds it there.

### Added

- `kellermap.untargeted` — an enumerator and a search that need no target.
  `untargeted_candidates` offers the steps Proposition (3.1) allows at a map,
  `ordered_steps` sorts them by what they remove, `remaining_weight` is the
  measure that bounds the walk, and `reduce_to_degree3` walks it. Obligations
  UNT-1 to UNT-11.
- `over=` on `search` and `peel`, so the coefficient ring is something a caller
  states rather than something inferred. `SearchOutcome` and `PeelOutcome`
  carry the ring they searched. Obligations DOM-1 to DOM-4.
- `examples.gao_quartic` and `gao_quartic_collision` — the second source map
  this project has, from arXiv:2608.00222 Section 3.5, licensed CC BY 4.0. Its
  collision is the only one here whose points are not rational.
- `examples.alpoege13` and `alpoege13_collision` — the thirteen-dimensional
  cubic reduction the search finds, with Alpoege's three points carried
  through.
- `scripts/reconstruct_alpoege13.py` and `scripts/reconstruct_macfarlane13.py`
  — two more independent renderings in plain SymPy, and
  `scripts/untargeted_space.py` and `scripts/search_cost.py`, which recompute
  the figures the UNT obligations rest on.
- `tests/test_language.py` — a gate that keeps the repository in English, with
  `scripts/foreign_words.py` as its audit instrument.

### Changed

- `kellermap.canonical` denests square roots, so two spellings of one algebraic
  number are one point. Without it a `Collision` could be built whose points
  coincide, which COL-4 forbids, and a correct image written as a nested
  radical was rejected. The module states what it does not claim: a radical of
  higher index.
- `undo` in `peeling` computes in the polynomial ring rather than in SymPy
  expressions. Measured by alternating runs: about a fifth off the peel.
- `Candidate` carries a coefficient and reports the filtration level a step
  reaches, in both directions.

### Found in review

None of these reached a release. Every one was introduced inside this
milestone and found before it closed, by five external audits of the
release candidates and by the maintainer. They are listed because a defect
that was caught is evidence about the review and not an embarrassment, and
because several of them were introduced by the fix for the one before.

- A grouped candidate could take the monomial equal to its divisor, leaving a
  constant cofactor, so `H` reached `EA^-1` and the chain that came back did
  not verify. Found by an external audit. The filtration level reported `0`
  there, which is why it stayed silent.
- `polynomials_over` treated an indeterminate of the coefficient domain as a
  later coordinate, so a pool value over `ZZ[T]` raised `GeneratorsError`
  where 0.4 had answered. Found by an external audit.
- `over` of the wrong type raised `VerificationError` where the error table
  promises `TypeError`, and `SearchOutcome.domain` shared a mutable domain
  with the caller. Both found by an external audit.
- `reduce_to_degree3` overran its budget: the check sat on entry to a frame
  and not between siblings, so at `budget=1` the walk descended into all
  twenty-two children of the root and reported one. All twenty-two are still
  built there, because ordering builds every candidate before choosing; what
  was wrong was descending into them. `examined` now says which of the two it
  counts, and it is the maps the walk descended into.
- `context` of the wrong type raised `AttributeError` from inside, and only
  when the source had degree above three. It raises `TypeError` at either
  degree.
- `SearchOutcome.domain` and the other two handed the same object out on
  every read, so a caller could reach into a frozen outcome. The accessor
  copies.
- The Gao attribution carried a title assembled from the abstract rather than
  the paper's own, which is the part CC BY asks for first.
- `docs/references.md` claimed that Macfarlane's map lies in the space the
  untargeted enumerator describes. Two of the seven steps do; the rest are
  outside it. `peel` searches a wider space, and the page says so now.
- `scripts/reconstruct_macfarlane13.py` still claimed the map lies in the
  space the untargeted enumerator describes. rc2 corrected that in
  `references.md` and here and left the script, which is a correction made in
  two places out of three.
- `references.md` cited the positions of the two matching candidates. A
  second audit reached different positions for the same steps, because no
  convention for matching a step against a proposal is written down. The
  positions are gone and which steps match stays.
- Four documentation leftovers: the docstring of `alpoege13` said the
  literature check was outstanding, a test comment said "no ranking",
  `architecture.md` opened its search section with "two directions", and the
  rc2 entry above said twenty-two maps were built where the defect was
  descending into them.
- The outcomes stored the copied ring in `_domain`, which put that name into
  the generated signature, the repr and `__match_args__`. The parameter is
  `domain` again, by `InitVar`, and the repr reports the ring by hand.
- The hash-seed test compared the step count and the dimension, which two
  different chains can share. It compares a fingerprint of the steps.
- The three outcome types ignored the coefficient ring in equality and
  hashing. Two results that agree on everything else and not on the ring are
  not the same result, which is the reason DOM-4 exists. Introduced in rc3 by
  the fix for the field name.
- `domain` looked optional: declaring it as an `InitVar` beside a property of
  the same name made the property object the parameter's default, so omitting
  it raised `AttributeError` from inside instead of `TypeError` at the call.
  The three constructors are written out by hand now.
- `references.md` explained the wrong candidate positions by a missing
  convention for matching. There is one, it gives 15 and 6, and the figures
  were simply wrong; the evasion is replaced by the correction.
- Two audit references named the wrong release candidate.
- `MACFARLANE_THIRD_POINT` in `tests/data.py` was cited by `references.md`
  and checked by nothing; the reconstruction script checked its own copy. A
  test compares the cited value against the chain the library computes.
- `dataclasses.replace` failed on all three outcome types: a hand-written
  constructor took `domain` while the field was `_domain`, so `fields()` and
  the signature disagreed. `domain` is a descriptor-typed field now, which is
  a field under that name and still copies the ring on read.
- The equality test required different hashes for different results, which
  asks more than Python promises. It requires inequality, and equal hashes
  for equal results.
- One audit reference named the wrong release candidate, and one line in
  `references.md` was not wrapped.

### Known limits

- `reduce_to_degree3` recurses once per step, so a chain longer than about 970
  steps raises `RecursionError` rather than reporting that it was cut off. The
  longest chain produced here is twenty-nine.
- No figure at BCW's third stage. The homogenization is not implemented, so
  nothing here compares with a cubic-homogeneous count.

## 0.4.0

Searching for a reduction rather than verifying one that is presented, and the
certified factorization of the published nineteen-dimensional Keller map of
degree three. `TranslationStep` completes the linear normalization, `search()`
walks from the source and `peel()` from the target, and the published chain is
a verified `Reduction` in the test suite, an independent rendering in plain
SymPy, and a search result.

What that factorization is worth is stated precisely in `docs/references.md`.
A chain was reconstructed by an external audit of this project and verified
here twice and independently. The backward search then found a second one, of
seventeen steps like the first, in eighteen examined maps. It is a chain and
not the chain, and no minimality is claimed for it.

The milestone went through fifteen release candidates and a series of external
audits. What each candidate changed is in the history of this file; the
candidates carry no public tag.

### Added

- `TranslationStep` — the first factor of Chapter II, Proposition (1.1), which
  completes the linear normalization for maps outside `MA^0`. Obligations TRA-1
  to TRA-8.
- `search(source, target, pool)` — a forward search for a step sequence, under
  SEA-1 to SEA-14, with `enumerate_candidates`, `anchors` and `Candidate`. It
  is told what a fresh coordinate may carry.
- `peel(source, target)` — a backward search, taking a chain off the target,
  under REV-1 to REV-12. It needs neither a value pool nor supplied names, and
  recovers the fifteen-dimensional reduction in eight examined maps where the
  forward search needs sixty-two and a value the published map no longer
  carries. `PeelOutcome`, `SearchOutcome` and `Undo` come with it.
- `BCWStep` takes a `coefficient` (BCW-11) and admits two `Fresh` slots naming
  one variable (BCW-12). Both are extensions beyond Proposition (3.1), marked
  as such, and the published chain needs both.
- `PolynomialMap.reordered()` — the generator order of a chain is the order its
  steps introduced them, and a target may name them differently.
- `PolynomialMap.identity()` — the identity was written out forty-one times,
  twenty-one of them repeating their own variable list.
- `kellermap.examples` — the Keller maps this repository writes out more than
  once, chosen by two counted criteria.
- `tests/test_alpoege19.py` and `scripts/reconstruct_alpoege19.py` — the chain
  as a verified `Reduction` and as an independent rendering.
- Gates for the agreements that had none: `tests/test_admissible_shapes.py` for
  every admissible shape of a step through every operation,
  `tests/test_ascii.py` for pure-ASCII Python files,
  `tests/test_documentation.py` for what the prose claims about the code,
  `tests/test_packaging.py` for what the source archive ships, and
  `tests/test_scripts.py` for the drivers.
- `scripts/mutation_probe.py` — it breaks one fragment of the source in a copy
  of the project, runs the suite, and reports whether anything noticed. Full
  statement coverage says a line ran; it does not say that removing the line
  would be caught, and those are different questions.

### Changed

- `Collision.transport` appends one coordinate per fresh generator rather than
  one per `Fresh` slot, which matters once two slots may name one variable.
- `m` counts distinct fresh variables, for the same reason. BCW-1 and BCW-2 are
  amended for the coefficient and for the shared name.
- The fixed maps moved to where their provenance puts them: `kellermap.examples`
  for the ones this project may distribute, `tests/data.py` for the
  nineteen-dimensional map, whose licence could not be established. The source
  archive does not carry that file.
- The source archive is defined by a positive list of what it ships rather than
  by a list of what it does not. A list of exclusions cannot be completed
  against names nobody has chosen yet, and the promise above it was that the
  archive does not depend on the state of the working directory.
- `docs/contracts.md` names a third gap beside the two it already named. Full
  statement coverage is not full obligation coverage; and full obligation
  coverage is not the same as every obligation being pinned by something.
- The release chain runs the coverage gate, the three reconstructions and the
  distribution metadata check automatically rather than by hand, on both ends
  of the supported Python range.

### Fixed

- `docs/references.md` attributed the filtration `MA_n^d(k)` to p. 304 of the
  paper. It is on p. 303; p. 304 opens with the decomposition of `GA_n(k)`.
  Read off the scan page by page, and the pages are separate rows now, since
  one row covering three pages is how they came to be confused.
- One Python file in the tree was not pure ASCII, against the project's own
  agreement, with no gate to attribute it to.

### Withdrawn

- The reading that the numbering `w1` to `w16` of the published map is the
  order the coordinates were introduced in. It is a topological order of the
  final carrier values and not a chronology; the chain settled it, and the
  paragraph that argued otherwise stays in `docs/roadmap.md`, withdrawn rather
  than deleted.

### Known limitations

- A reused factor must be carried by a coordinate of the source of that step,
  not by an earlier map in the chain.
- The forward search has a stated boundary, SEA-14: no coefficient other than
  one, and no step whose two slots are one fresh coordinate. Reporting no
  result for either is an exhausted space and not a deferral. Peeling has
  neither restriction.
- A `Collision` holds points over the coefficient domain of its map. The second
  family of counterexamples recorded in `docs/references.md`, arXiv:2608.00222
  §3.5, has a collision that is not rational, so reaching it needs a collision
  over a number field. It is named as a second source for 0.5.
- The coefficient ring is part of the search space and not a matter of
  presentation. A step preserves the domain, so the source fixes what is
  reachable, and a benchmark figure has to say which space it belongs to.
- No minimality and no priority is claimed for any dimension reached here.
  `docs/references.md` says what a comparison with the literature does and does
  not establish.
- A peel spends its time in SymPy expression work rather than in coefficient
  arithmetic, measured under `cProfile`. Working in the ring throughout, which
  `undo` still does not, is the lever, and it is 0.5 work.

## 0.3.0

Steps that reuse a carrier. A step no longer always introduces two new
generators, and a reduction that reuses them reaches a lower dimension:
`alpoege15`, this project's own reduction of Alpöge's map to dimension 15, is
derived and verified.

### Added

- `Fresh` and `Carried` — the two kinds of factor slot. `Fresh(P, u)`
  introduces a new generator whose component becomes `u + P`. `Carried(j)`
  reuses coordinate `j` of the source, which already has the form `X_j + P`.
- `BCWStep.m` — the number of generators the step introduces, which is 2, 1
  or 0.
- `BCW-10` — a reused slot must name a carrier. Its first two clauses are
  constructor invariants; the third is checked by `verify()` and gives the
  step its meaning, since the identity holds without it.
- `tests/test_alpoege15.py` and `scripts/reconstruct_alpoege15.py` — the
  fifteen-dimensional map, derived by the library and computed independently
  in plain SymPy.

### Changed

- `BCWStep` takes two factor slots instead of `P`, `Q` and a pair of
  variables. This is a breaking change to the constructor and to `build()`.
  Migration from 0.2:

  ```python
  # 0.2
  BCWStep.build(F, i, P, Q, (u, v), level)
  BCWStep(F, target, i, P, Q, (u, v), level)

  # 0.3
  BCWStep.build(F, i, Fresh(P, u), Fresh(Q, v), level)
  BCWStep(F, target, i, Fresh(P, u), Fresh(Q, v), level)
  ```

  Two `Fresh` slots are exactly the earlier step. `P`, `Q` and `variables`
  remain readable as properties.
- `BCW-2` allows `target.dimension == source.dimension + m`. This is the only
  binding obligation the milestone weakens rather than extends, and the reason
  0.3 is a minor release.
- `BCW-8` covers every `m`. A point gains one coordinate per `Fresh` slot. For
  `m ≥ 1` the image is unchanged apart from padding; at `m = 0` it moves to
  `c_index - c_u * c_w`.
- `BCW-9` states what `SUPPLIED` claims: the target was not produced by this
  library in this run, and nothing about who computed it.
- Documentation uses plainer language throughout. Metaphors for technical
  facts, rhetorical constructions and long sentences were removed, so that the
  text is easier for readers who do not have English as a first language.

### Known limitations

- The translation `(X − F(0))` is still not implemented, so a map must already
  fix the origin. Neither driving example needs it.
- A reused factor must be carried by a coordinate of the source of that step,
  not by an earlier map in the chain.
- Searching for a factorization rather than verifying one that is presented is
  the next milestone.

## 0.2.0

The verification framework. A reduction is now a chain of certified
identities rather than a computation one has to trust, and the
seventeen-dimensional cubic counterexample in the test suite is *derived* from
Alpöge's map instead of being asserted.

### Added

- `Collision` — distinct points sharing one image, verified by evaluation and
  carried across steps. It holds no map, since the same points are a collision
  of every map that identifies them.
- `VerificationError` — carries the identifier of the obligation that failed
  and, inside a chain, the index of the step.
- `kellermap.linear` — `GL_n(k)` as an ordered product of Gauss generators:
  `Transvection`, which is elementary in the sense of the paper, and
  `Transposition` and `Dilation`, which are not. `over_field()` widens a
  coefficient domain explicitly, since a dilation needs a unit.
- `kellermap.reduction` — the `Step` protocol, `LinearStep` for the linear
  normalization of BCW Chapter II, Proposition (1.1), and `Reduction`, which
  verifies every step and every join and nothing else.
- `Provenance` — whether a step's target was supplied or computed. For a
  supplied target the identity check compares an externally computed map
  against the formula and can fail; for a constructed one it compares the
  implementation against itself. The distinction is recorded rather than
  averaged away.
- `kellermap.bcw.BCWStep` — one certified application of Proposition (3.1),
  with `G` and `H` derived from `(index, P, Q, variables)` rather than stored
  beside them. Two things are wider than the paper states them: `P·Q` may be
  any subsum of the target component, and the target component may be any
  component.
- `ReductionContext` — checks that a `VariableFactory` keeps its promises
  across a chain, rechecking purity and composition on every call.
- `kellermap.canonical` — the single normal form the package compares in.
- `docs/contracts.md` — every obligation of the verification surface, stated
  normatively before the implementation, with a stable identifier that the
  exception cites when it fails.
- `scripts/reconstruct_bcw17.py` — the same reduction in plain SymPy, without
  this library, as an independent second implementation of formula (1).
- A published cubic Keller map in dimension 19 as a second regression example,
  recomputed rather than trusted.

### Changed

- `tests/test_bcw17.py` derives its map: a `Reduction` of eight steps from
  Alpöge's map, verified step by step, carrying the three-point collision from
  `k³` to `k¹⁷`. Only the last step is supplied, because the intermediate maps
  are published nowhere; a negative control shows the check there bites.
- The linear normalization is cited as Chapter II, Proposition (1.1), p. 303,
  not as §4. Section 4 carries the same formula but with the linear part
  already in `EA⁰`; the step this library performs is the other one.
- Full statement coverage is enforced (`fail_under = 100`), and `make release`
  gained the coverage and `twine check` gates.

### Fixed

Findings from two external audits of the release candidates, none of which
required new functionality.

- `Collision` compared coordinates with `expand`, which does not clear a
  denominator; over `k(T)` two spellings of one point were accepted as two
  points. Coordinates are now put into normal form on entry, which also keeps
  equality and hashing consistent.
- `BCWStep` checked its factors by symbol name, which refused a valid `T·x`
  over `k[T]`, accepted a fresh variable named `T`, accepted two symbols of one
  name, and accepted non-polynomials. `P` and `Q` now pass through the source's
  ring.
- `provenance` was a public, unchecked constructor argument, so a supplied step
  could claim to be constructed. It is no longer settable, and it is part of
  equality and hashing.
- `LinearStep.normalize()` accepted a map with `F(0) ≠ 0` and built a step that
  then failed its own verification. Proposition (1.1) puts a translation first;
  such a source is now refused with that reason.
- `BCWStep.build()` consumed its `variables` argument twice, so a generator was
  consumed by the first construction.

### Known limitations

- The translation `(X − F(0))` is not implemented, so a map must already fix
  the origin. It is elementary in the sense of the paper and needs no new
  non-elementary type.
- `BCWStep` fixes two fresh variables per step, so a reduction that shares
  carrier variables across steps cannot be expressed as a chain of them.
- Searching for a factorization rather than verifying a presented one is a
  later milestone; see `docs/roadmap.md`.

## 0.1.0

The algebraic foundations: polynomial maps over a sparse `PolyRing` with value
semantics, simultaneous composition, Jacobian matrices and determinants via the
unipotent carrier block, stable extension with an injectable variable factory,
and elementary automorphisms with the filtration of `EA_n(k)`.
