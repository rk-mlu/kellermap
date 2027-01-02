# Roadmap

The project follows an incremental development strategy. Every milestone should
leave the repository in a fully functional, typed, formatted, and tested state.

This page carries the open milestone and the long-term goals. The plans of the
milestones that have been released, 0.1 to 0.9, are in `docs/milestones.md`.
They were moved there in work package 1 of milestone 0.9. From then on a
milestone moves there in its release commit, and a test in
`tests/test_documentation.py` holds the two pages to the declared version.

---

# Version 0.10

The literature after 0.9, and the rank of the cubic part.

## Why this milestone

`0.9.0` was released on 31 October 2026. Three publications have changed what
`docs/references.md` calls the smallest published figures. One of them
appeared before that release.

- **de Bondt, arXiv:2610.24889v1**, 17 October 2026. Counterexamples to
  JC(12,3), HJC(18,3) and HVC(36,4): twelve variables at degree three, 18
  cubic homogeneous, and a quartic gradient form in 36. The paper also skips
  the reduction to degree three and reaches HJC(15) and HVC(30) at degree
  seven, and it gives non-homogeneous forms in 17 and 34.
- **keller-zero**, `open-challenges/keller-zero` on GitHub, MIT licence. A map
  of degree three in ten variables with determinant `-2`, submitted on
  27 November 2026 under the handle SecurityQQ. Spacerat's map had eleven.
- **Wang and Yan, arXiv:2610.36495**, v2 of 22 December 2026. A Keller map of
  `C^3` of degree at most four is a tame automorphism. In dimension three only
  degrees five and six remain open.

`docs/references.md` says that 19 and 38 are the smallest published figures at
their stages. That has been wrong since 17 October, and `0.9.0` shipped it.
`AGENTS.md` asks for the literature to be checked again before a number leaves
the repository. That check was not made at the release.

## What was measured when the milestone opened

The pipeline of milestone 0.6 was run, unchanged, on the two new maps of degree
three. The run took place on 2026-12-23 on `paddy4`, with Python 3.10.20 and
SymPy 1.14.0. It used a script outside the tree, and it counted in the way
`scripts/measure_pipeline.py` counts. As a control, the same script reproduced
the row of `spacerat11` in that script's table: 60, 56 and 386.

| from | unipotent | cubic homogeneous | compressed | gradient form |
| --- | ---: | ---: | ---: | ---: |
| `securityqq10`, 10 | 20 | 21, 67 monomials | 18, 60 | 36, `P` of 408 |
| `debondt12`, 12 | 24 | 25, 52 monomials | 18, 45 | 36, `P` of 330 |

Every step was verified, and the collision was carried through to the lift.
Both maps are published with two points, so each lift carries those two. The
first row is under a gate since WP 3: `scripts/measure_pipeline.py` recomputes
it, and a test holds this table against that script.

Three things are worth stating.

The pipeline reaches 18 and 36 without a change to the library. Those are de
Bondt's figures. He reaches them by a direct stabilization, and the pipeline
reaches them through the stages of Section 4 and the compression. No priority
is claimed. Whether his 18 and the two 18 of this table are linearly
equivalent has not been checked.

De Bondt's map was transcribed from the text of his PDF for this run only. It
was not in the tree then. The text extraction left one exponent ambiguous, in
the component `x5 + x2^3`. Three other readings were tried, and each gave a
map of degree seven. The reading taken gave a map of degree three, and its
chain verified. It was not compared with his ancillary files then. WP 3.1 made
that comparison, the ancillary file has this reading, and the map is now in
`tests/data.py`.

The ten-variable map was taken from `submissions/SecurityQQ/gadget.json` at
commit `654a8ec` of that repository. Its Lean proofs were not checked here.
The library checked the map itself: the determinant, the degree and the
collision.

## The rank of the cubic part

Let `F = X + F_(2) + F_(3)` be a map in `MA^1`. Write the coefficients of the
cubic part as a matrix, one row per component and one column per cubic
monomial. Call its rank `r`.

`r` does not change under a linear change of the target. So the normalization
does not change it. A linear conjugation of `F` does not change it either, and
such a conjugation can leave cubic terms in only `r` components while the
linear part stays the identity. De Bondt's Theorem 2.2, with `d = 3`, takes a
Keller map and gives a cubic homogeneous map in `n + c + 1` variables, where
`c` is the number of components that carry a cubic term. Applied after that
conjugation, it gives `n + r + 1`. Van Rijn applied this to one map before de
Bondt's paper appeared. WP 5 states the argument in full and says who
published what, and `scripts/measure_rank.py` builds the map on every row of
the table below.

Until WP 6.1 this paragraph said "gives" without "takes a Keller map". The
audit of `0.10.0rc1` found that the argument of WP 5 needs that hypothesis.
WP 5 says where.

The run that opened the milestone computed `r` for seven maps. WP 5 added the
last two rows and the last column:

| map | `n` | `r` | `n + r + 1` | after compression | `n + r + 1`, compressed |
| --- | ---: | ---: | ---: | ---: | ---: |
| `securityqq10` | 10 | 7 | 18 | 18 | 18 |
| `spacerat11` | 11 | 7 | 19 | 19 | 19 |
| `alpoege12` | 12 | 7 | 20 | 20 | 20 |
| `debondt12` | 12 | 5 | 18 | 18 | 18 |
| `alpoege13` | 13 | 8 | 22 | 22 | 22 |
| `macfarlane13` | 13 | 6 | 20 | 20 | 20 |
| `alpoege15` | 15 | 8 | 24 | 23 | 23 |
| `bcw17` | 17 | 8 | 26 | 23 | 23 |
| `alpoege19` | 19 | 7 | 27 | 27 | 27 |

"After compression" is the pipeline of milestone 0.6: unipotent reduction to
`2n`, homogenization to `2n + 1`, then `CompressionStep`. Its figures stand
where the pipeline put them, and the column repeats them for the comparison.
The last column applies `CompressionStep` to the map of `n + r + 1` variables
instead.

The pipeline of 0.6 was not run on `macfarlane13` and `alpoege19`, and until
WP 6.1.1 their cells said "not computed". Their figures now come from the
collision hull of the map in `2n + 1` variables, which the script computes
under `--hull`. The dimension of that hull is the dimension that
`CompressionStep` reaches. WP 6.1.1 says more.

On the seven maps where the pipeline was run, its compression never ends above
`n + r + 1`, and it ends there on five of them. When WP 5 was written, that
was a hint and not a result. The audit of `0.10.0rc1` proved it. For one
normalized Keller map and one set of points, the two compressions give
linearly conjugate maps. "The audits" below states the result and its proof.
So on every Keller map of degree three with a collision, the pipeline's
compression ends at or below `n + r + 1`.

It bears on the question that milestone 0.6 recorded and did not answer: is
the dimension at degree three the right quantity for a search to minimize?
`docs/milestones.md` has it under "Version 0.6". De Bondt's twelve has two
variables more than the ten-variable map and reaches the same 18, because its
`r` is two smaller. A search towards a small lift could minimize `n + r`
rather than `n`. That lowers the bound. It is not known to lower the
dimension after compression: from `alpoege15` and `bcw17` the compression ends
below the bound.

Until WP 6.1 the paragraph above ended: "If the hint holds, a search towards a
small lift should minimize `n + r` and not `n`." The result of the audit
makes `n + r + 1` a bound and does not support "should".

## The packages

Internal versions `0.9.k`, tags `wp/0.9.k`.

**WP 1** is this plan. Documentation only. It states no obligation, adds no
check and changes no code.

**WP 2** brings `docs/references.md` to the literature of today. It is
documentation only.

- The tables by stage gain the new rows: ten variables at degree three, de
  Bondt's twelve at degree three, his 18 cubic homogeneous and his 36 for the
  quartic gradient form.
- The sections that call 11, 19 and 38 the smallest figures are rewritten to
  the present position.
- De Bondt's other routes stand at stages the tables do not have: the
  non-homogeneous 17 and 34, and the routes at degree seven to 15 and 30. One
  paragraph records them.
- Wang and Yan go under "The counterexample".
- `docs/errata.md` gains an entry: `0.9.0` called figures the smallest
  published that were not.

The literature is searched again on the day the package is written, and the
page says on which day.

*Done in WP 2.* The search on 23 December 2026 found nothing newer than the
three publications above. Five things differ from the plan.

The package changes one docstring, so it is not documentation only in the
strict sense. The docstring of `examples.spacerat11` called eleven the
smallest dimension at degree three this project knows of. It now says that
eleven is the smallest in that module and not the smallest published.

A fourth sentence was wrong, and it was not in the plan. "What the comparison
establishes" called 13 the smallest count recorded at degree three. It has
contradicted the table on the same page since milestone 0.6. The entry in
`docs/errata.md` covers it beside the other three.

Wang and Yan stand in a subsection of their own under "The counterexample",
because their result concerns degree in dimension three and not the maps the
section describes.

The table at degree three lists de Bondt's maps of Sections 4.4 and 4.5 as
well. Their determinants were not computed, and the cells stay empty.

The section "Is reusing a carrier known?" gains a paragraph, because
keller-zero names the same move and its ten-variable map depends on it.

**WP 3** adds the ten-variable map to `kellermap.examples`, with its
collision. The source is the file and commit named above. `docs/provenance.md`
records the source, the commit, the author's handle, the licence, and what the
submission says about how the map was found. The tests check the determinant
`-2`, the degree three and the collision. `scripts/measure_pipeline.py` gains
the row. Its tables of carriers and Laplacians gain the figures of that row,
and they live in this section. The row is cheap, unlike the two rows that 0.9
left out of that script.

*Done in WP 3.* `kellermap.examples` holds `securityqq10` and
`securityqq10_collision`, and `tests/test_examples.py` checks the dimension,
the degree, the determinant `-2`, the collision, and the MIT notice in the
docstring. `scripts/measure_pipeline.py` runs the chain on it. Its figures
stand in the first table of this section, and its carriers and Laplacians
here:

| stage | n | diagonal ones | carrier | complement |
| --- | ---: | ---: | ---: | ---: |
| `securityqq10`, `UnipotentStep` | 20 | 16 | 14 | 6 |
| `securityqq10`, `HomogenizationStep` | 21 | 17 | 15 | 6 |
| `securityqq10`, `CompressionStep` | 18 | 14 | 12 | 6 |
| `securityqq10`, `SymmetricLiftStep` | 36 | 25 | 9 | 27 |

| form | variables | `P` | `P^2` | `Delta(P^2)` |
| --- | ---: | ---: | ---: | ---: |
| `securityqq10` | 36 | 408 | 60 961 | 9 334 |

`Delta(P)` and `Delta^2(P^2)` are zero, as for the other lifts.

Three things are worth stating.

The MIT notice stands in the docstring and not in a file of its own. The
maintainer asked for it in the wheel as well, and a docstring ships in the
wheel and the source archive with the values it covers. `docs/provenance.md`
points to it and does not repeat it.

The figures of this row stand here and not beside the older rows on
`docs/references.md` and `docs/milestones.md`. A figure lives in the milestone
that produced it, and a released milestone is not edited. The script names
the row in `ADDED`, and the tests read this section for it. A control changes
one cell of each of its three tables here and requires the row to go missing.

The test in `tests/test_lift.py` that holds the first three rows of the table
of 0.9 against the script now takes the rows that are not in `ADDED`, and
requires three of them.

**WP 3.1** puts de Bondt's twelve into `tests/data.py`, as decision 2 below
settled. It was added after WP 3, when the maintainer took that decision, and
it is numbered 3.1 because WP 4 was already planned.

*Done in WP 3.1.* `tests/data.py` holds the map of Section 4.6 as the paper
writes it: the extended map `F`, the elementary map `E`, the cubic map `E(F)`,
and the two points. It is named `debondt12` in this section, by the convention
of author and dimension. Three things are worth stating.

The ancillary file `anc/section4c.mac` of the submission was read. It writes
`F`, `E` and the two points as the paper does, and it settles the exponent the
text of the PDF left open: the fifth component of `F` is `x5 + x2^3`. The file
is not vendored, for the reason this project gives for fixed data generally.

`tests/test_examples.py` checks the degree, the determinant one, that the map
lies in `MA^1`, that five components carry a cubic term, and the collision.
`tests/test_lift.py` runs the four stages on it and holds the second row of
the first table of this section, with a control that changes one cell.

The row is not in `scripts/measure_pipeline.py`. That script ships in the
source archive and reads nothing from `tests/data.py`, and the test is skipped
where the file is absent. The rank table above names the map as well; WP 5
puts that table under a gate.

While the paragraph on licences in `docs/references.md` was changed, it turned
out to say that Macfarlane's `F13` could not be in the suite. `tests/data.py`
holds it. The page is corrected, and `docs/errata.md` has the entry.

**WP 4** looks for a chain to the ten-variable map. `peel` runs from
`examples.alpoege()` and not from its normalization, because the map has
determinant `-2`. REV-11 forces this, as it did for `spacerat11`. The run takes
a budget.

- If it finds a chain, the chain goes into `tests/chains.py` and gets a
  reconstruction script that does not use the library. The checker has to
  agree with that script, as CHK-8 asks for the other chains. CHK-8 speaks of
  eight chains, and its wording is amended visibly. The steps are compared
  with the offer of the untargeted enumerator, as for `spacerat11`. The chain
  also says whether Alpoege's third point arrives.
- If it finds none, the section records what this run did not find, and
  nothing more.

WP 4 is done. `peel` found a chain of six steps and examined seven maps. The
budget was the default of 20 000 maps.

The first run returned at once, with nothing examined and the space reported
exhausted. Alpoege's map is written over `x1`, `x2` and `x3`, and the published
map over `x`, `y`, `z` and seven more. REV-11 refuses a pair whose source
generators are missing from the target, before any search. The run that found
the chain starts from Alpoege's map written in `x`, `y` and `z`. The test that
holds the chain has the first run as its negative control.

| | dimensions | degrees |
| --- | --- | --- |
| the chain | 3, 5, 6, 7, 8, 9, 10 | 7, 7, 5, 5, 5, 5, 3 |

Its end equals the published map after the generators are reordered. Step 1
buys both factors. Step 3 buys one coordinate and uses it in both slots, so it
subtracts a square, as one step of the chain to `spacerat11` does. Steps 2, 4,
5 and 6 take one factor from a coordinate an earlier step bought.

`scripts/reconstruct_securityqq10.py` recomputes the six steps without the
library, with the published map and its two points. `tests/chains.py` builds
the chain with the library from the data of that script, so FMT-10 and CHK-8
run on it. CHK-8 said "each of the eight chains" and is amended where it
stands.

**The third point arrives.** All three of Alpoege's points are carried to the
end and have one image. Two of them are the points the source publishes. The
third is

```
(-1, 3/2, 13/2, -3/2, -2, -9/4, 1, 7/2, -21, -153/8)
```

in the order of the published generators. The source does not print it. The
script holds it apart from the two published points, because it is this
project's and not the source's. `examples.securityqq10_collision()` keeps the
two published points.

**None of the six steps is one the untargeted enumerator offers.** Each step
was compared with every candidate `untargeted_candidates` produces at the map
before it. Each candidate was built with the names the step uses, in every
order. The comparison was run on three chains of the tree first:

| chain | steps that match a candidate |
| --- | ---: |
| `alpoege12` | 10 of 10 |
| `macfarlane13` | 2 of 7 |
| `spacerat11` | 0 of 6 |
| `securityqq10` | 0 of 6 |

The chain to `alpoege12` came out of the enumerator, so ten of ten is the
control. The rows of `macfarlane13` and `spacerat11` repeat what
`docs/references.md` records for them. The statement is the narrow one, as
for `spacerat11`: a chain of six steps reaches the map, and it is not one the
enumerator produces. Whether another untargeted chain reaches the map was not
tested.

**WP 4.1** puts the chain of WP 4 into the tree as a certificate file. The
maintainer took decision 4 after WP 4 found the chain.

- The file is `docs/certificates/securityqq10.json`. It is what
  `Certificate.dumps` writes for the chain that `tests/chains.py` builds: the
  seven maps, the six steps, Alpoege's three points at the source and the
  three points at the end. `docs/` ships in the source archive and not in the
  wheel, and the file goes where `docs/` goes.
- Every value in it is under terms that allow distribution. Alpoege's map and
  his three points are printed in arXiv:2608.05392v1 under CC BY 4.0. The map
  at the end is keller-zero's under MIT. The maps between and the carried
  points are computed by this project. FMT-1 allows no key for a notice, so
  `docs/certificates/README.md` carries the attribution, the statement of
  changes, the MIT notice, and how to check the file.
- `docs/contracts.md` under "Files and the licence rule" is amended first. It
  says that the repository holds no certificate file. The amended text names
  the condition a file has to meet and says that the tree holds only the files
  a list in `tests/test_certificate.py` names.
- The test that fails on every file becomes a test that fails on every file
  not on the list. Each listed file has to be the one the library writes
  today, character for character, and the checker has to return `VERIFIED`
  for it. A control shows that a file not on the list is still found.

WP 4.1 is done as planned. `python -m kellermap_check` and `kellermap verify`
both return `VERIFIED` for the file. A test checks that the README beside it
carries the MIT notice and the CC BY attribution. `README.md` and
`docs/api.md` said that the repository keeps no certificate file and are
corrected.

The amendment of the contract found a wrong sentence in decision 4 of this
plan, and the decision says so where it stands.

**WP 4.2** adds the chains to `alpoege12` and `spacerat11` as certificate
files, after the maintainer's decision. Both meet the condition of WP 4.1
without a change of the contract. Each begins at Alpoege's map under CC BY
4.0. The first ends in a map of this project, and the second in `Phi` of
Section 6 of arXiv:2608.05392v1, under the same licence. The list in
`tests/test_certificate.py` gains two entries, and the README beside the
files gains a section for each, with the statement of changes for `Phi`.

WP 4.2 is done as planned. The checker returns `VERIFIED` for both files.

**WP 5** measures the rank. A script computes `n`, `r`, `n + r + 1` and the
dimension after compression for every map of degree three that the tree
holds. That includes the maps in `tests/data.py` where the file is present,
and the script reports "not checked" where it is absent. The table above moves
under a gate. The argument for `n + r + 1` is either written out in full or
withdrawn. The package states no obligation.

WP 5 is done. The argument holds, and here it is in full. Let `k` be a field
of characteristic zero. Let `F = X + Q + K` be a Keller map of degree three in
`MA^1` over `k`, in `n` variables, with `Q` homogeneous of degree two and `K`
homogeneous of degree three. Since `J(F)(0) = I`, the constant determinant of
`F` is 1. Let `C` be the coefficient matrix of `K` and `r` its rank. Steps 1
to 5 do not use that `F` is Keller. Step 6 does.

1. *`r` is an invariant of the normalized forms of `F`.* Take `A F(B X + a) + b`
   with `A` and `B` invertible. Its cubic part is `A K(B X)`, because a
   translation of the source changes only the parts of lower degree.
   Substituting `B X` into a cubic form is an invertible linear map of the
   space of cubic forms. So the coefficient matrix becomes `A C T` with `T`
   invertible, and its rank is `r`. `LinearStep.normalize` is the case
   `B = I`, `a = 0`.
2. *At least `r` components carry a cubic term,* in every such form, since a
   matrix has at least as many non-zero rows as its rank.
3. *Exactly `r` can be reached.* Let `P` be the invertible matrix that brings
   `C` to its reduced row echelon form, so that the last `n - r` rows of `P C`
   are zero. Then `F' = P F(P^-1 X)` lies in `MA^1`, carries a cubic term in
   `r` components, and maps the points `P p` of a collision of `F` to one
   image.
   Write `F' = X + Q' + K'` with homogeneous parts as for `F`. Steps 4 to 6
   use these parts and write `Q_i` and `K_i` for the components of `Q'` and
   `K'`.
4. *The construction.* This is Theorem 2.2 of arXiv:2610.24889v1 at `d = 3`,
   written out. Let `i_1, ..., i_r` be the components of `F'` with a cubic
   part, and take new variables `y_1, ..., y_r` and `s`. The map `G` has the
   components `x_i + s Q_i - s^2 y_k` for `i = i_k`, `x_i + s Q_i` for every
   other `i`, `y_k + K_(i_k)` for each `k`, and `s`. So `G = X + H` in
   `n + r + 1` variables with `H` homogeneous of degree three.
5. *The collision is carried.* `G(p, -K_(i_1)(p), ..., -K_(i_r)(p), 1)` is
   `(F'(p), 0, ..., 0, 1)`. Distinct points stay distinct and share one image.
6. *`G` is Keller.* The last row of `J(G)` is `(0, ..., 0, 1)`, so `det J(G)`
   is the determinant of the block in `x` and `y`. That block is
   `[[I + s J(Q'), -s^2 E], [J(K_r), I]]`, where `E` places `y_k` in row
   `i_k` and `K_r` collects the `r` cubic components. The Schur complement of
   the identity block gives
   `det(I + s J(Q') + s^2 E J(K_r)) = det(I + s J(Q') + s^2 J(K'))`. `J(Q')`
   is linear and `J(K')` quadratic in `x`, so this is `det J(F')(s X)`.
   Since `J(F')(X) = P J(F)(P^-1 X) P^-1`, `F'` is a Keller map with the
   determinant of `F`, which is 1. So `det J(G)` is 1.

So every Keller map of degree three in `MA^1` with a collision gives a cubic
homogeneous map `X + H` with a collision in `n + r + 1` variables. By 1 and 2,
no affine change of `F` gives fewer by this construction. None of the
construction is this project's. Van Rijn applied it to his twelve-variable
map, whose cubic part has rank six, and reached 19. He calls it
rank-compressed homogenization. Prellberg's arXiv:2608.12543 displays it as
equation (18), in version 3 of 15 September 2026 at the latest, a month before
de Bondt's paper. De Bondt's Theorem 2.2 states the general form, for the
`c` components that carry a cubic term. The conjugation in 3 is van Rijn's
choice of a basis of the cubic part, stated for every map.
`docs/references.md` says where each of them stands. Nothing here says that `n + r + 1` is a lower bound for any other
route: the pipeline reaches 23 from `alpoege15` and `bcw17`, below 24 and 26.

Until WP 6.1.2 the paragraph above said: "The theorem is de Bondt's. The
conjugation in 3 is this project's step, and it may well be known." It was
known. The audit of `0.10.0rc1` pointed to equations (18) to (20) of
Prellberg's version 2. The maintainer supplied version 3, whose Section 5 has
them, and van Rijn's record was read at the revision Prellberg cites. Both were
sources of `docs/references.md` before this milestone opened, and that page
named the figure 19 and not the construction behind it. The claim of a step
of this project was not checked against them.

Until WP 6.1 the hypothesis and the conclusion said "a map of degree three in
`MA^1`", without "Keller". Step 6 used the Keller property without stating
it, so the argument as written was wrong. The audit of `0.10.0rc1` found it
and gave a counterexample. `F = x - x^3` over `QQ` lies in `MA^1` and has the
collision `F(0) = F(1)`. The construction gives `G = (x - s^2 y, y - x^3, s)`
with `det J(G) = 1 - 3 s^2 x^2`. Every map of the table is a Keller map, and
the script computes the determinant of each result, so no figure changes.

`scripts/measure_rank.py` checks 1, 3, 4, 5 and 6 on every row of the table.
First it checks that the points of the source are at least two, distinct, and
share one image. It computes `r` before and after the normalization, the
number of cubic components after `P`, the dimension, the degree of `H`, and
the determinant, exactly, with the library. For each point `p` it compares
the image of the lifted point with `(F'(p), 0, ..., 0, 1)`. `make measure`
runs it on the six maps of `kellermap.examples`. With `--data` it adds the
three maps of `tests/data.py` and reports "not checked" without that file. A
test holds `r` of those three in the fast suite and is skipped without the
file. The table above is held against the script by `tests/test_rank.py`.

Until WP 6.1 the script counted the images instead of comparing them, and it
did not check the source. The audit showed two changes it accepted: `s^3`
added to the first component of `G`, and a source with a single point. Both
are negative controls in `tests/test_rank.py` now. The last sentence of the
paragraph above named `tests/test_documentation.py` until WP 6.1, which was
wrong.

The last column of the table comes from `--compress`, which is not a gate
because it runs for minutes. It was run once, with `--data`, when this package
was written. On the seven maps where both routes were run, the two
compressions end in the same dimension. Whether they end in the same map was
not checked. From `macfarlane13` the construction gives 20 and compression
keeps it. From `alpoege19` it gives 27, and compression removes nothing.

The audit of `0.10.0rc1` answered the open question: the two compressed maps
are linearly conjugate. "The audits" below states the result. By it, the
pipeline would also end in 20 from `macfarlane13` and in 27 from `alpoege19`.
WP 6.1.1 computed the two hulls, and they end there.

The search question of milestone 0.6 stays open, because a smaller bound is
not known to give a smaller dimension after compression. A search towards a
small lift could minimize `n + r` rather than `n`. That is a milestone of its
own, as "What is not planned" says. Until WP 6.1 this paragraph began "The
hint stands as it was."

Two deviations from the plan. The plan had the script report "not checked"
where `tests/data.py` is absent. It does so under `--data`, and `make measure`
runs it without that flag, so the source archive checks the six other rows
and its expected set of unchecked scripts does not change. The column "after
compression" was not recomputed by the new script. Its figures have a home
already, and the test holds the column against those homes.

Why this order. `docs/references.md` states something false today, so it goes
first. The example comes before its chain, because `peel` needs a target. The
measurement comes last, because its table includes the new example. No package
reshapes an interface, so no restructuring has to come first.

## Decisions

1. **The name of the example.** By the convention of `spacerat11` it is the
   author's handle and the dimension. Decided: `securityqq10`.
2. **De Bondt's twelve.** His paper carries the arXiv non-exclusive
   distribution licence. That licence lets arXiv distribute the paper and
   grants nothing to anyone else. So the map can stand in `tests/data.py`,
   like the two maps whose licence could not be established, or nowhere. The
   proposal is `tests/data.py`. Then a test can hold its row from a checkout.
   Decided: `tests/data.py`. WP 3.1 says how.
3. **The MIT notice.** The MIT licence asks that its copyright notice and
   permission notice go with every substantial portion. The proposal is that
   the docstring of the example carries the copyright line and points to
   `docs/provenance.md`, which carries the notice. Whether a map of ten
   components needs the notice in the wheel as well is the open part of this
   question. Decided: the notice goes into the wheel as well. WP 3 says how.
4. **A certificate file in the tree.** The chain of WP 4 would be the first
   chain in which every map has a licence that allows distribution.
   `docs/contracts.md` says under "Files and the licence rule" that the
   repository holds no file, and a test fails on one. A file of this chain
   would be an example that a reader outside this project can check. The
   proposal is to decide this after WP 4, when it is known whether the chain
   exists. Decided: the chain of WP 4 becomes the first certificate file.
   WP 4.1 says how.

   The first sentence of this decision is wrong. The chains to `alpoege12`,
   `alpoege13`, `alpoege15`, `bcw17` and `spacerat11` also hold only values
   whose terms allow distribution. They begin at Alpoege's map, which
   arXiv:2608.05392v1 prints under CC BY 4.0. They end in a map of this
   project or, for `spacerat11`, in a map of the same paper. Only the chains
   to `alpoege19` and `macfarlane13` end in a map without a licence. The
   sentence was found while WP 4.1 amended the contract, and it is kept here
   because the decision was taken on it. After WP 4.1 the maintainer decided
   that the chains to `alpoege12` and `spacerat11` get a file as well. WP 4.2
   says how.
5. **Claims of an incomplete report.** Finding 3 of the audit allows two
   corrections. A report that is not `VERIFIED` could list no claim at all,
   or each claim could appear only when every check it rests on has run. The
   first is simpler and throws away what was confirmed under a narrow
   `--skip`. The proposal is the second. Decided: the second. WP 6.3 says how.
6. **Long integers.** Finding 5 allows a limit or an exact conversion of any
   length. The proposal is a limit of 4300 digits, the default of Python,
   enforced by both readers and the writer with an obligation. The limit of
   the process stays as it is. Decided: the limit. WP 6.5 says how.
7. **A parametric collision of a map over a ground ring.** Finding 4 allows
   the writer to be repaired or the readers to be narrowed. The proposal is
   to repair the writer: the parameters are the free symbols of the points
   and the image, in the order of their names, and the ring is the polynomial
   ring unless a denominator needs the field of fractions. Decided: the
   writer. WP 6.4 says how.

## What is not planned

No change to any search or to its objective. The rank is measured and not
used. A new objective would be a milestone of its own, as 0.6 said.

No step type for de Bondt's direct stabilization of degree `d`. It reaches 15
and 30 without the reduction to degree three. It is a candidate for a later
milestone. It goes beyond Bass-Connell-Wright, so its obligations would come
first and would mark it as an extension.

No check of the Lean proofs of keller-zero.

The research questions 0.9 left aside stay aside. They are listed in
`docs/milestones.md` under "Version 0.9", "What is not planned".

No minimality and no priority. In particular, 18 and 36 are de Bondt's
figures.

## The audits

`0.10.0rc1` was tagged when the packages above were done. Its audit
recomputed the three certificate files, the chain to `securityqq10` and the
nine rows of the rank table independently, and found no defect in them. It
found seven defects and some smaller points, and it recommended a second
candidate.

| finding | defect | since |
| ---: | --- | --- |
| 1 | the argument of WP 5 used the Keller property without stating it | `0.10.0rc1` |
| 2 | the test of the list of certificate files missed a file named `dist` and compared text rather than bytes | `0.10.0rc1` |
| 3 | under `--skip`, the report of the checker listed claims whose checks did not run, a false one among them | `0.9.0` |
| 4 | a parametric collision of a map over a ground ring verified, and the library could not write it | `0.9.0` |
| 5 | an integer of more than 4300 digits made both readers raise an error that names no obligation | `0.9.0` |
| 6 | the rank script accepted a wrong image and a source with a single point | `0.10.0rc1` |
| 7 | a test of the packaging depended on the wording of a message of uv | `0.4.0` |

Findings 3 to 5 are in the released `0.9.0`, so `docs/errata.md` records
them. The others were never in a release, and the corrections stand where the
text was wrong.

### The two compressions are linearly conjugate

The audit also proved the observation WP 5 left open. Let `F` be a Keller map
of degree three in `MA^1` over a field `k` of characteristic zero, with a
collision of at least two points in `k^n`. Let `L` be the map in `2n + 1` variables
that `UnipotentStep` and `HomogenizationStep` give from `F`, and `G` the map
of WP 5 in `n + r + 1` variables, each with its transported points. Then
`CompressionStep` gives linearly conjugate maps from `L` and from `G`. In
particular both end in the same dimension, and it is at most `n + r + 1`.

The points have to lie in `k^n`. `Collision` admits points over an extension
of `k`, but `collision_hull` computes over the coefficient domain of the map
and refuses a point outside it. For a collision over an extension, both maps
are first taken over one field that holds the points, and the statement holds
there.

In the coordinates of the note the second map is van Rijn's rank-compressed
homogenization. This project has not found the comparison of the two hulls in
van Rijn's record or in Section 5 of Prellberg's version 3, which compute the
hull of that map alone. That is not a search of the literature.

The proof, in the coordinates of the script. Let `E` be the `n` by `r` matrix
that places `y_k` in row `i_k`. The linear map
`J(z, y, s) = (P^-1 z, -P^-1 E y, s)` is injective and satisfies
`L(J(v)) = J(G(v))`. It sends the lifted points of `G` to the transported
points of `L`. Both maps are `X` plus a cubic homogeneous displacement, so the
two displacements and their polarizations satisfy the same identity. The
collision hull starts from the span of the points and adds the values of the
polarization, step by step, as `src/kellermap/compression.py` says. By
induction, `J` maps each step of the hull of `G` onto the same step of the
hull of `L`. On the two hulls, `J` is a linear isomorphism that conjugates
the two restrictions. The note of the audit gave the dimension of every step
of both hulls for all nine maps. WP 6.1.1 recomputed them, and they stand
there.

The result compares two constructions on one map and one set of points. It
says nothing about different starting maps, such as de Bondt's twelve and the
ten-variable map, which both reach 18. It does not make `n + r + 1` a lower
bound, and the compression can end below it.

`docs/provenance.md` names the model that carried out the audits, under "How
this repository was written". It says there that this proof and the
counterexample of finding 1 are the audit's.

### The packages of the second candidate

**WP 6.1** corrects WP 5 and its script, findings 1 and 6, and records the
result above. Documentation and a script. It states no obligation.

**WP 6.2** corrects the test of the list of certificate files, finding 2.
Only named directories at the top of the tree are skipped. Paths are compared
in POSIX form, and each listed file byte for byte with what the library
writes. The members of a built source archive are searched as well.
`.gitattributes` fixes the line ends of the files. A file named `dist` and a
file with CRLF line ends are the negative controls.

**WP 6.3** binds the claims of the checker's report to the checks that ran,
finding 3. CHK-7 is amended first. A claim appears only when every check it
rests on has run.

**WP 6.4** lets the library write what the checker accepts for a parametric
collision, finding 4. FMT-8 is amended first with the rule for the parameters
and the ring of such a collision. The writer and the LaTeX view follow it.

**WP 6.5** gives long integers a refusal, finding 5. The file format gets a
limit on the number of digits, and both readers and the writer enforce it with
an obligation. The contract is amended first.

**WP 6.6** corrects finding 7 and the smaller points of the audit.

Why this order. WP 6.1 corrects a wrong statement of mathematics. WP 6.2
guards what the archive distributes. WP 6.3 to WP 6.5 change the two programs,
each with its contract first, and the most serious defect comes first. The
smaller points come last.

WP 6.1 is done. Each correction stands where the text was wrong, with a
sentence that says what it said before. The script checks the source
collision and compares each image. `tests/test_rank.py` gains the two changes
of the audit as negative controls, the counterexample `x - x^3`, and a check
of `L(J(v)) = J(G(v))` and of the points on `securityqq10`. The proof above
does not rest on that check. It is a cross-check of the coordinates.

**WP 6.1.1** puts the dimensions of the steps of both hulls under a gate,
after the maintainer's decision. They are the figures of the note of the audit,
which are not in the tree.

WP 6.1.1 is done. `scripts/measure_rank.py` checks on every row that `J` is
injective, that `L(J(v)) = J(G(v))` holds as an identity, and that `J` sends
the lifted points to the points of `L`. `make measure` runs those checks. With
`--hull` the script computes the collision hull of `G` and of `L` with
`collision_hull`, and both have to pass the dimensions below. That takes
minutes, so it is not a gate, like `--compress`. It was run once, with
`--data`, when this package was written. A test computes both hulls of
`securityqq10` in the fast suite.

| map | dimensions of the steps of both hulls |
| --- | --- |
| `securityqq10` | 2, 4, 11, 18, 18 |
| `spacerat11` | 3, 10, 19, 19 |
| `alpoege12` | 3, 9, 19, 20, 20 |
| `debondt12` | 2, 5, 16, 18, 18 |
| `alpoege13` | 3, 9, 20, 22, 22 |
| `macfarlane13` | 2, 4, 11, 20, 20 |
| `alpoege15` | 3, 9, 19, 22, 23, 23 |
| `bcw17` | 3, 9, 19, 22, 23, 23 |
| `alpoege19` | 3, 10, 22, 27, 27 |

The first entry is the dimension of the span of the points, which here is
their number. The iteration stops when a step adds nothing, so the last entry
repeats the one before. The note of the audit stopped where the hull is the
whole space and left that repetition out. Apart from it, the note and this
table agree on every row. The last entry is the dimension after
compression, and the table of the rank holds the same figure in its last two
columns.

The two last cells of the column "after compression" were filled from this
run, for `macfarlane13` and `alpoege19`. That is a deviation from WP 5, which
held the column against the homes of the pipeline of 0.6. For those two maps
the home is now this script.

**WP 6.1.2** corrects the attribution of the construction of WP 5, after the
copy of Prellberg's version 3 confirmed the pointer of the audit. It is
documentation only.

WP 6.1.2 is done. The argument of WP 5 says that the construction was
published by van Rijn for one map and by de Bondt in general, and that the
conjugation is van Rijn's choice of basis made general. The entries of van
Rijn and of Prellberg in `docs/references.md` name the construction.
`docs/errata.md` gains no entry: the sentence stood only in `0.10.0rc1`, which
was not released.

WP 6.2 is done. "Files and the licence rule" in `docs/contracts.md` was
amended first, for the file and for the view. The search of the tree leaves
out the build directories at its top and nowhere else. A listed file is
compared byte for byte with what `dumps` writes. `tests/test_packaging.py`
reads every member of the source archive it builds and of the wheel, and
refuses an unlisted file, a listed file whose bytes differ from the tree, a
missing listed file, and a view. `.gitattributes` keeps LF in the three files.
The controls are a file `docs/dist`, a file with CRLF line ends, and an archive
written by the test that holds both, a view and a gap.

One more hole was found while the control of the audit was run on a copy of
the tree. The fixture of `tests/test_packaging.py` copied the repository with
patterns that hold at every level, `dist` among them. A file `docs/dist` was
dropped from the copy before the build, so the new test of the archive could
not have seen it. The patterns for build directories now hold at the top of
the copy only, and a control shows that a file of such a name below the top is
copied. With both changes, the control of the audit fails three tests: the
search of the tree, the search of the archive, and the comparison of bytes.

WP 6.2.1 corrects WP 6.2. The new test of the line ends reads `.gitattributes`,
and the source archive did not ship that file. `make release` failed in
`sdist-test`, which runs the shipped tests from the archive; the gates the
assistant runs had run them from the tree only. The file is now on the list of
the archive in `pyproject.toml` and in `SHIPPED` in `tests/test_packaging.py`.
Since then each work package is committed after a green `make release` on its
own state.

WP 6.3 is done. CHK-7 was amended first, and its amendment says what it said
before. The report states a claim only when no check of the objects it is
about was left out: the step, the collision, or for the witness the witness,
its collision and its step. A claim that is withheld goes to what is not
claimed, with the identifiers left out. The report also withdraws the Keller
property of map 0 when the first step checks its source and that check was
left out. `docs/errata.md` records the defect, which `0.9.0` shipped.

The three changes of the audit are tests through `check` and through the
command line, and each failed before the correction. A control shows that a
skip withholds only the claims it touches. Three new probes of
`scripts/mutation_probe.py` remove each binding. Each was run alone in a copy
of the tree against `tests/test_checker.py`, with the probe of CHK-7 that was
already there, and all four were caught. The whole sweep is the maintainer's.

WP 6.4 is done. FMT-8 and TEX-5 were amended first. For a map over a base,
`dumps` now tries the polynomial rings and then the fields of fractions in the
free symbols of a collision, sorted by name, in the order `lex`, after the
bases and the quadratic fields. A free symbol with assumptions is refused
under FMT-7, as a parameter of a map is. The view shows the parameters of a
collision by the rule of TEX-5. `docs/errata.md` records the defect, which
`0.9.0` shipped. The regressions are the ones the audit asked for: `t, -t`,
`1/t, -1/t`, and a name with an underscore beside one without, each written,
read back and verified, and the last shown. The file of the audit itself is
written back. The test of the view compares the line of a point. A first
version looked for `\mathit{t\_1}` anywhere in the view, found it in the
name of the domain, and passed on the old code. Two probes of
`scripts/mutation_probe.py` remove the new domains of FMT-8 and the names of
TEX-5. Each was run alone in a copy of the tree against
`tests/test_certificate.py` and `tests/test_latex.py`, and both were caught.

WP 6.5 is done. FMT-6 was amended first. A number has at most 4300 digits in
its numerator and in its denominator, and a JSON integer at most 4300 digits,
the sign not counted. Both readers check the length before Python converts the
text, and `dumps` checks the value before it writes it. The refusal names
FMT-6 at the place of the number, and a JSON integer at the file, since the
parser meets it before its place is known. The version is one of them, so a
version of 4301 digits is refused under FMT-6 and one of 4300 under FMT-1.
The limit of the process is not changed. Under a limit lower than the default,
a number within FMT-6 can still fail to convert, and the amendment says so.
`docs/errata.md` records the defect, which `0.9.0` shipped.

The tests take a coefficient, a negative one, a denominator, the version, an
exponent and the radicand of a quadratic field, each of 4301 digits. Both
readers refuse each of them, with the limit of the process at its default,
lifted and raised. `dumps` refuses a coefficient, a denominator, an exponent
and a point. The controls are values of 4300 digits, which are read,
verified and written back. On the old code the radicand in a process with the
limit lifted or raised went into the factorization and did not come back;
that run was stopped after ten minutes. Five probes of
`scripts/mutation_probe.py` remove each check. Each was run alone in a copy of
the tree against `tests/test_certificate.py`, `tests/test_checker.py` and
`tests/test_cli.py`, and all five were caught.

Found and not corrected here. A radicand within the limit can still stop both
readers. Both check that it is square-free by factoring it, and a product of
two primes of 31 digits each kept either reader busy for more than a minute.
This is not finding 5, and the fix is a decision about FMT-5.

WP 6.6 is done. It corrects finding 7, the radicand found in WP 6.5, and the
smaller points of the audit.

Finding 7. The control of `tests/test_packaging.py` that builds with the old
list of exclusions looked for `venv314` in the message of the failed build.
uv 0.13.15 fails the build as it should and names the absolute symlink and
the virtual environment, but not the directory. The test now packs the source
archive alone, reads `venv314/` from it, and then requires the full build to
fail. It passes with uv 0.11.32 and with uv 0.13.15, and the old test fails
with 0.13.15.

The radicand. The maintainer decided on a limit in FMT-5. FMT-5 was amended
first: the radicand has at most 20 digits. Both readers refuse a longer one
before they factor it, and `dumps` does not try a quadratic field with a
longer one, so such a collision is refused under FMT-5. 20 digits are far
above `-23`, the one radicand the project uses. A product of two primes of 10
digits each is factored at once, with SymPy 1.12 and 1.14 alike. The tests take
a prime of 21 digits, positive and negative, and a prime of 20 digits as the
control, which is written, read back and verified. `docs/errata.md` records
the defect, which `0.9.0` shipped. Three probes of
`scripts/mutation_probe.py` remove the checks. Each was run alone in a copy of
the tree against `tests/test_certificate.py` and `tests/test_checker.py`, and
all three were caught.

The smaller points:

- The test of the chains in `tests/test_checker.py` compared the generators
  at the end of a chain with their own order, which holds for every list of
  distinct names. It now compares them with the order the script builds:
  `variables()` for `spacerat11` and `securityqq10`, whose chains reach their
  coordinates in another order than their names, `apply_steps` for
  `alpoege19`, and `X` for the rest. A control shows that the order of
  `spacerat11` is not the order of its names.
- `docs/certificates/README.md` names the authors and the title of
  arXiv:2608.05392v1 beside the files and links to the paper.
  `docs/references.md` now spells the third author Valenzuela-Henríquez, as
  the paper does.
- `docs/api.md` has an example for `securityqq10` and its collision. It says
  that the certificate file holds three points at the end where the source
  prints two.
- The paragraph on de Bondt's map under WP 2 is in the past tense, and says
  that the map is now in `tests/data.py`. `docs/provenance.md` names the chain
  of Thompson's map as the one that does not start from Alpöge's. The comment
  in `.github/workflows/ci.yml` no longer counts the reconstructions, and
  `CONTRIBUTING.md` says that `make check-full` runs the fast tests and the
  slow ones.
- The remark on `docs/roadmap.md` at line 416 of the candidate was already
  settled in WP 6.1, which points the paragraph to `tests/test_rank.py`.
- The template of `docs/deposit.md` is updated with the release, as the audit
  asks.

### The audit of the second candidate

`0.10.0rc2` was tagged after WP 6.6. Its audit found each of the seven
corrections done. It recomputed the nine rows of the rank table, both hulls
and the three certificate files, and found no defect in them. It found two
defects in the general path of the certificate files and some smaller
points, and it recommended a third candidate.

| finding | defect | since |
| ---: | --- | --- |
| A | a collision over a real quadratic field with a large coordinate made both readers fail, and `dumps` refused it | `0.9.0` |
| B | a wrong image whose computed value has more digits than Python converts by default made `verify` fail with an error that names no obligation | `0.9.0` |
| C | the field of the hull, the use of the Keller property in WP 5, a test of the view, and two old sentences | -- |

Findings A and B are in the released `0.9.0`, so `docs/errata.md` records
them. Neither of them gave a false verdict in the audit. The audit came with a
patch for A and B, which the packages below take as a draft.

### The packages of the third candidate

**WP 7.1** corrects finding A. Both readers build an element of a quadratic
field from its two rationals, in the basis of FMT-5. `dumps` splits a
coordinate into the two parts.

**WP 7.2** corrects finding B. Every message on the path of `verify` that
writes a computed value is checked, and all of them get one guard, not only
the message of COL-3.

**WP 7.3** takes the smaller points of finding C. They became WP 7.4, as
said below.

Why this order. Finding A refuses a valid file, which is the more serious
defect. Finding B refuses a wrong file with the wrong error. The smaller
points come last.

WP 7.1 is done. FMT-5 is not amended, since it says already that `[a, b]` is
`a + b sqrt(d)`. Before, both readers built that expression and let
`from_sympy` of SymPy find it in the field, and SymPy does that numerically.
With SymPy 1.14 it fails on `10**k sqrt(2)` from `k = 76` on, up to 100, the
last that was tried, and on `10**100 sqrt(2) / 7`. Over `QQ(sqrt(-23))` it
did not fail in the tests. Now both readers build the element from `a` and
`b`. `dumps` clears a root from a denominator and takes half the sum and half
the difference with the conjugate. A coordinate that does not split this way
is left to `from_sympy`, as before. The cube root of `7 + 5 sqrt(2)`, which
`kellermap.canonical` keeps, is one of them. `docs/errata.md` records the
defect, which `0.9.0` shipped.

The tests take the family of the audit, `x^2 - 2 a x` at `a + b sqrt(d)` and
`a - b sqrt(d)`. With `d` from 2 and -23, `a` from 0 and 1/3, and `b` from
`10**100` and `10**100 / 7`, each certificate is written, read back and
verified. A file written by hand at `+-10**100 sqrt(2)` is verified by both
readers and passes the three programs. The same file with an image that is
off by one is refused under COL-3 by both. On the old code the four cases over
`sqrt(2)` and the file failed. The forty cases of the audit, run as a script,
passed 32 times on the old code and 40 times on the new. Four probes of
`scripts/mutation_probe.py` remove the corrections. Each was run alone in a
copy of the tree against `tests/test_certificate.py`, `tests/test_checker.py`
and `tests/test_cli.py`, and all four were caught. That was measured on the
tree of WP 7.1. Since WP 7.3 the normal form clears the denominator before
`dumps` sees it, so the probe that removes the second clearing was missed, as
the audit of `0.10.0rc3` found. WP 8.2 removed the second clearing and its
probe.

Found and not corrected here. FMT-12 says that the collisions of
`loads(dumps(c))` are those of `c`, equal by value. `Collision` compares its
points in the form `kellermap.canonical` gives, and that form keeps a root in
a denominator. A collision at `1/(1 + sqrt(2))` is read back at
`sqrt(2) - 1`, the same number, and the two collisions compare unequal. COL-4
is not affected, since it decides with `agree`, which finds the two points
equal. The text reads back to itself. `0.9.0` has this too. Whether
`Collision` or FMT-12 gives way is a decision for the maintainer.

The maintainer decided that `Collision` gives way, so that the code follows
the contract. A package of its own does it after WP 7.2.

WP 7.2 is done. STEP-1 was amended first: a message that would write a value
with more digits than Python converts writes a note in its place, and the
failure keeps its obligation and its place. The audit found the defect at
COL-3. A search of the messages found it at LIN-6 as well, on the determinant
of a normalizing step over `ZZ` whose coefficients are within FMT-6. Every
message of `VerificationError` and `InvariantError` in the library now passes
a computed value through one function, `kellermap.errors.shown`. Names,
domains, positions and sizes are written as before. The refusals of `loads`
write only values of the file, which FMT-6 limits, and the checker writes no
computed value. It refused both files correctly before. `docs/errata.md`
records the defect, which `0.9.0` shipped.

The audit's patch was the draft. It guarded the message of COL-3 alone, and
LIN-6 would have kept the defect. A test of `tests/test_errors.py` reads every
module of the library and fails on a computed value that a message writes
without `shown`. On the old code it failed for ten modules. Its control is a
message that writes a determinant. The two files, `x^4300` at `10` and `-10`
with the image `0`, and the normalizing step, fail on the old code with a
`ValueError`. On the new code they fail under COL-3 and LIN-6 at their places,
with the note. With the limit of the process lifted or raised they fail the
same way and write the value. The control at the default limit is
`x^4298`, whose image is written. Three probes of
`scripts/mutation_probe.py` remove the guard and the two uses. Each was run
alone in a copy of the tree against `tests/test_errors.py`,
`tests/test_certificate.py` and `tests/test_checker.py`, and all three were
caught.

The package that makes `Collision` follow FMT-12 is WP 7.3. The smaller points
of finding C move from WP 7.3 to WP 7.4.

WP 7.3 is done. FMT-12 is not amended. `kellermap.canonical` gives
`Collision` its normal form, and it now writes a number of degree one or two
as `a + b sqrt(d)` and clears a square root from a denominator.
`docs/contracts.md` says so under `Collision`. A number in a radical of higher
index or in a function is replaced by a root of a factor of degree one or two
of its minimal polynomial. That root is taken only when the minimal polynomial
of the difference is `z`, since SymPy 1.14 returned `z^3 - 1` for
`-(-1)^(1/3)`, which is not irreducible. Both steps run only on an expression
that holds such a number or a square root in a denominator. `docs/errata.md`
records the defect, which `0.9.0` shipped.

The work package found more than the case of WP 7.1. The cube root of
`7 + 5 sqrt(2)` read back unequal as well. The same cube root minus `sqrt(2)`,
which is `1`, was written over `QQ(sqrt(2))` and not over `ZZ`, and its text
did not read back to itself. A cube root of `-1` and the cube root times `T`
were refused under FMT-5, though FMT-8 names a domain for each. The tests of
`tests/test_certificate.py` write and read back eight spellings and check the
domain. `tests/test_canonical.py` checks eleven pairs of a spelling and its
form, and that the normal form keeps the value. All of them failed on the old
normal form, and the value checks, which are the controls, passed there.

`agree` decides more than before. The difference of the two sides of
Ramanujan's identity of cube roots has the minimal polynomial `z`, so the two
are found equal. They keep two normal forms, since the number has degree
three. `tests/test_canonical.py` recorded the old answer as the boundary, and
the test now records the new one.

Found and not corrected here. A number of a quadratic field whose minimal
polynomial SymPy cannot compute keeps its spelling. `dumps` would still write
it through `from_sympy`, and it would be read back in another form. No such
number was found.

WP 7.4 is done. It takes the four smaller points of finding C. None of them
changes a figure, and none was a defect of a released statement, so
`docs/errata.md` has no entry.

1. The statement that the two compressions are linearly conjugate now asks
   for a collision in `k^n`, and says what to do for one over an extension.
2. The introduction of WP 5 says that steps 1 to 5 do not use that `F` is
   Keller. Until WP 7.4 step 3 said that `F'` is a Keller map with
   determinant 1, which uses it. That sentence moved to step 6, the one step
   that needs it, with the reason it holds.
3. The test of `tests/test_latex.py` for a generator named `i` looked for the
   upright unit anywhere in the view. The name of the domain has it as well,
   so the test passed on that name alone. It now checks the formula
   `F_{0} = i + \mathrm{i} y^{2}`, as the audit proposed. On a view that
   writes the unit in the formula as `i`, the old test passes and the new one
   fails.
4. `docs/contracts.md` said under CHK-4 that the checker can afford its
   determinants "on all eight" chains, and that CHK-8 asks for the verdict on
   "the eight chains". Both now name the eight chains of milestone 0.9, since
   0.10 added a ninth. The comment of `compression.py` on the polarization
   named DOM-1 as the reason for characteristic zero. It names CHC-8, which
   says since milestone 0.6 that DOM-1 does not fix it.

### The audit of the third candidate

`0.10.0rc3` was tagged after WP 7.4. Its audit found the defects of the
second candidate corrected. It recomputed the nine rows of the rank table,
both hulls and the three certificate files, and found no defect in them. It
found two defects in the Python interface and two smaller points, and it
recommended a fourth candidate.

| finding | defect | since |
| ---: | --- | --- |
| A | `Collision.at`, `Collision.verify` and `Certificate.verify` accepted a collision of an injective map whose points or coefficients were `Float`s | `0.9.0` |
| B | a number of a quadratic field written as a quotient with five square roots in the denominator kept its spelling, and the collision read back unequal | `0.9.0` |
| C | a probe of `scripts/mutation_probe.py` on the second clearing of a denominator in `dumps` was missed | `0.10.0rc3` |
| D | the Artin–Schreier example under COL-7, the description of the normal form in `docs/architecture.md`, and the count of amendments in `docs/contracts.md` | `0.7.0` for the example |

Findings A and B are in the released `0.9.0`, and the example of finding D
since `0.7.0`, so `docs/errata.md` records them. The checker refused every
file written from the collisions of finding A.
Finding B gave no wrong verdict. The audit came with a patch for A to C, which
the packages below take as a draft.

### The packages of the fourth candidate

**WP 8.1** corrects finding A, under a new obligation COL-8. **WP 8.2**
corrects finding B and finding C, which depends on it. **WP 8.3** takes the
smaller points of finding D.

The maintainer decided two questions. COL-8 is a new obligation and not an
amendment of COL-7, since COL-7 is about the characteristic. And the second
clearing of a denominator is removed in WP 8.2 and not tested by itself,
since after the correction of B no coordinate reaches it with a square root in
its denominator.

WP 8.1 is done. COL-8 was written first. The constructor of `Collision`
refuses a coordinate that holds a `Float`, as an invariant like COL-4. And
`verify()` refuses a map over an inexact domain or with a `Float` in a
component, after COL-7 and before COL-1. The components are searched because
SymPy puts `x + 1.5 sqrt(2)` in `EX`, which counts as exact. The audit's
patch searches the components too, and it extended COL-7 instead. The checker
needs no new check, since a file cannot hold a `Float`. `docs/errata.md`
records the defect, which `0.9.0` shipped.

The tests take the three cases of the audit, `x + 10^20` at `0.25` and `0.5`,
`x + 1` at `1e-30` and `2e-30`, and two `Float`s that round `0.1` over `QQ`.
All three were accepted on the old code and are refused under COL-8 now. Their
controls are the same points written exactly, which are refused under COL-3
and COL-4. A map over `RR` and a map in `EX` with a `Float` are refused under
COL-8, and the exact maps are their controls. On the old code the eleven new
cases of `tests/test_collision.py` and the case of `Certificate.verify` failed,
and the five controls passed. The first draft took the ring of the map twice
and raised a count of `scripts/benchmark_counts.json`, as the audit had seen
with its own draft. `verify()` now takes the ring once, and the counts are
unchanged. Four probes of `scripts/mutation_probe.py` remove the checks. Each
was run alone in a copy of the tree against `tests/test_collision.py`,
`tests/test_errors.py` and `tests/test_certificate.py`. The probe that drops
the check of the domain was missed at first: over `RR` every coefficient is
written as a `Float`, so the search of the components found each map. Only a
map whose components are all zero shows no `Float`. A test of the zero map
over `RR` was added, and then all four were caught.

WP 8.2 is done. `kellermap.canonical` clears a square root from a
denominator itself and no longer calls `radsimp`, which stops at four terms.
Numerator and denominator are multiplied by the images of the denominator
under the automorphisms that change the signs of its square roots, one for
each generator. The generators come from a base of pairwise coprime radicands
found with `gcd`, since SymPy leaves a large radicand unfactored. `I` is left
to `cancel`, as before. A number written with rationals, `i` and square roots
of integers now reaches `a + b sqrt(d)` without its minimal polynomial. The
audit's patch searched for `a` and `b` instead and kept `radsimp` for the
first four terms. The minimal polynomial was measured as a fallback first: it
took seconds on the case of the audit and did not finish in four minutes with
`sqrt(-2)` in the numerator.

WP 7.3 wrote under `Collision` in `docs/contracts.md`, and in
`docs/errata.md`, that the form is reached wherever SymPy computes the minimal
polynomial. That was wrong for a number written with square roots, which is
finding B. Both places are corrected, and the paragraph under `Collision` says
so as an amendment. The docstrings of `kellermap.canonical` and of
`_coordinate` in `kellermap.certificate` said the same and are corrected too.

Finding C goes with it. `_quadratic_parts` in `kellermap.certificate` called
`radsimp` a second time. Its input is in the normal form, so the call changed
nothing, and its probe was missed. The call and the probe are removed.

The tests add six spellings to `tests/test_canonical.py`, with three, five,
seven and nine square roots below, `i` among them, and a parameter. The case
of the audit is written and read back in `tests/test_certificate.py`. On the
old code five of the spellings and the round trip failed, and their value
checks, which are the controls, passed. The sixth, `sqrt(2)` over `sqrt(6)`,
`sqrt(10)` and `sqrt(15)`, passed on the old code as well. It is there for the
coprime base, since its radicands share factors. Longer quotients are not
written in a test: with a root left in the denominator, writing the one with
seven roots and `i` took more than four minutes, and a probe that leaves it
would hold up the sweep. Two probes of `scripts/mutation_probe.py` remove the
coprime base and the exclusion of a square from it. A test of the result of
`canonical` did not catch them, since a wrong sign change only multiplies by a
further factor, and only a factor of value zero would change the result. No
such case was found. Tests of the two helpers catch them. The five probes on
`kellermap.canonical` were run alone in a copy of the tree against
`tests/test_canonical.py`, `tests/test_certificate.py` and
`tests/test_collision.py`, and all five were caught.

One boundary is named rather than closed. SymPy takes a large square factor
out of a radicand only where the rest is a perfect power, so `sqrt(p**2 * q)`
can stay as it is, and it is not written `p sqrt(q)`. This paragraph went on
that `dumps` refuses such a coordinate under FMT-5, so that no file holds one.
That was wrong. The audit of `0.10.0rc4` found a file that does, and WP 9.1
corrects it.

WP 8.3 is done. It takes the three points of finding D. None of them changes
a figure.

1. The reasons for COL-7 in `docs/contracts.md` and in `collision.py` named
   the Artin–Schreier map `X + X^p` as one that sends the prime field to one
   point. On the prime field it is `X -> 2X`, which is injective for odd `p`.
   The map is `X - X^p`. Over `GF(2)` the two agree, so the example of
   `docs/api.md` and of the audit of `0.7.0rc6` stays. `0.7.0` released the
   sentence, and `docs/errata.md` records it.
2. `docs/architecture.md` described the normal form of `kellermap.canonical`
   as `cancel(together(...))` for rational functions. It now says what
   WP 7.3 and WP 8.2 added, and points to the module for the boundary.
3. The paragraph on milestone 0.10 in `docs/contracts.md` counted eight
   amendments and ended at WP 6.6. It now counts ten, with STEP-1 from WP 7.2
   and the paragraph on the normal form under `Collision` from WP 7.3. The
   audit asked as well that the roadmap say when a result of a probe was
   measured. The paragraph of WP 7.1 now says it.

### The audit of the fourth candidate

`0.10.0rc4` was tagged after WP 8.3. Its audit found the defects of the third
candidate corrected. It recomputed the nine rows of the rank table, both hulls
and the three certificate files, and found no defect in them. It found two
defects in the normal form of `kellermap.canonical` and two wrong sentences,
and it recommended a fifth candidate for them.

| finding | defect | since |
| ---: | --- | --- |
| A | a collision at `sqrt(p^2 q)` read back unequal, and with a large factor `dumps` refused it, while `p sqrt(q)` was written | `0.9.0` |
| B | the clearing of a denominator multiplies by a conjugate that changes nothing, and squares the denominator each time | `0.10.0rc4` |
| C | the roadmap on the patch of the audit of `0.10.0rc3`, and on the radicands no file holds | `0.10.0rc4` |

No verdict was wrong. COL-4 was tried on seven pairs of spellings of one point,
with radicands of up to 65 digits, and it refused each on `0.9.0` and on
`0.10.0rc4`. The audit came with a patch for all three.

### The packages of the fifth candidate

**WP 9.1** corrects finding A and the second sentence of finding C, which is a
claim about A. **WP 9.2** corrects finding B. **WP 9.3** corrects the first
sentence of finding C.

WP 9.1 is done. The paragraphs on the normal form in `docs/contracts.md`, under
`Collision` and under FMT-5, were written first. FMT-8 and FMT-12 are unchanged.
`square_factors` in `kellermap.canonical` writes the radicands over the base of
pairwise coprime integers that WP 8.2 introduced for the denominators, and
takes out every square. `Collision` passes the radicands of all its
coordinates together. What then stays within 20 digits is factored.

This is not the patch of the audit. The patch divides a long radicand by each
short one it finds and tests the quotient for a square, so it needs the short
root in some coordinate. Two long radicands `p^2 q` and `r^2 q` have the field
`QQ(sqrt(q))` and no short root. The patch leaves their collision refused, and
the common base finds `q`. The maintainer chose the common base.

A second defect was found on the way, and `0.9.0` has it. SymPy remembers the
factorizations it has made. Once a radicand was factored, and `dumps` factors
it, `sqrt(p^2 q)` becomes `p sqrt(q)` when it is built again. `sqrtdenest` of
SymPy 1.14 builds a root again, expects a root, and stops with an
`AttributeError`. So a second collision at a root that was made before the
first `dumps` could stop there. `canonical` now takes out the square factors
before it calls `sqrtdenest`. The patch of the audit has the defect.

The same memory hid gaps in the first draft of the tests. A test parameter
taught SymPy the factorization, and the tests after it passed without the code
they are about. Two probes were missed for that reason and for a missing case.
`tests/roots.py` now builds the roots without evaluation, and a fixture clears
the memory of SymPy before each of these tests.

On the old code 21 of the new cases fail, three of them because
`square_factors` does not exist there. The checks of the value, the refusal of
a long root alone and the comparisons by `agree` pass there, and they are the
controls. Six probes of `scripts/mutation_probe.py` remove the steps.

One boundary remains, and FMT-5 names it now. A root whose radicand has more
than 20 digits, alone in its collision, is refused by `dumps`, although FMT-8
may name a field for it. To find the field would take a factorization without
a limit.

WP 9.2 is done. `_cleared` skips a sign change that leaves the current
denominator as it is. Before, it multiplied numerator and denominator by the
denominator itself. The base of the radicands gives one sign change for each
of its elements, which can be more than there are roots, and the first ones can
make the denominator rational already. On the four roots of the audit, 14 sign
changes were applied and three have an effect. The denominator reached 258424
bits, and it has 127 now. The result was right, so there is no entry in
`docs/errata.md`, and the code was in no release.

The loop skips and does not end at the first sign change without effect, since
a later one can still have one. `sqrt(6) + sqrt(7) + sqrt(14)` is such a
denominator. One test records the integers on the way, not a time, and it
fails on the old code. A second one takes that denominator, and both fail when
the loop ends early. Two probes of `scripts/mutation_probe.py` hold this. The
work for roots that are really independent is unchanged: each doubles the
degree.

WP 9.3 is done. The paragraph of WP 8.1 said that the patch of the audit of
`0.10.0rc3` did not search the components of the map. It does, and the
paragraph says so now. The commit message of WP 8.1 says that the audit's draft
looked at the domain only. That is wrong as well, and the message stays as it
is. The reason for COL-8 is not affected: exact arithmetic and the
characteristic are two obligations.

### The audit of the fifth candidate

`0.10.0rc5` was tagged after WP 9.3. Its audit found the three findings of the
audit before corrected. It recomputed the rank table, both hulls and the three
certificate files again, and found no defect in them. It found two defects in
the Python interface of `Collision`, and it recommended a sixth candidate. A
third defect was found when the two were checked.

| finding | defect | since |
| ---: | --- | --- |
| A | an infinite or undefined value is accepted as a coordinate, and given twice it counts as two points | `0.9.0` |
| B | a square root that SymPy has not evaluated, such as that of -23, stops the normal form with an `AttributeError` | `0.9.0` |
| not in the audit | two spellings of one number, such as `sin(1)^2 + cos(1)^2` and `1`, count as two points | `0.9.0` |

`dumps` refuses each collision of the first and the third row, so no file
holds a false one. The audit came with a patch for A and B. It names four
values of SymPy for A and the powers of a rational number for B. Checking it
found inputs of both kinds that it leaves open: `AccumBounds(0, 1)`, `sin(oo)`
and `O(t)` for A, and the unevaluated roots of `-20 - 3` and of `i^2` for B.

### The packages of the sixth candidate

**WP 10.1** corrects finding A, **WP 10.2** corrects finding B, and
**WP 10.3** corrects the third defect. The maintainer decided for the last
that the code changes. The other way was to state the boundary.

WP 10.1 is done. The clause of COL-8 was written first. The constructor of
`Collision` refuses a coordinate whose difference with itself is not zero. The
patch of the audit looks for `oo`, `-oo`, `zoo` and `nan` in the coordinate
instead. That leaves the values above open, and it refuses a convergent sum to
infinity, which holds the symbol `oo` and equals itself. The check uses
`agree`, as COL-4 does, so a coordinate that passes it is found equal when it
is given twice.

There is one check, in the constructor, after the last rewriting of the
coordinates. `Collision.at` evaluates the map before it reaches the
constructor, and the evaluation returns such a value without an error.

On the old code 14 new cases fail, in `tests/test_collision.py` and
`tests/test_errors.py`. The controls pass there: a parameter, a number and a
sum that SymPy keeps are accepted beside zero, and each is refused under COL-4
when it is given twice. Two probes of `scripts/mutation_probe.py` remove the
check and its half for the image. The checker needs no change, since FMT-6
admits none of these values.

WP 10.2 is done. `canonical` builds the whole expression again before it calls
`sqrtdenest`. This takes the place of the step that WP 9.1 put there, which
took out the square factors at the same point. That step was for one kind of
root that changes when it is built again, the root whose radicand was factored
in the meantime. The step now covers every kind, and the square factors are
taken out once, at the end.

The patch of the audit evaluates the powers of a rational number with the
exponent `1/2` or `-1/2` and keeps the step of WP 9.1. A radicand that is an
unevaluated sum is no rational number yet, so its root stays, and
`sqrtdenest` stops at it.

On the old code 15 new cases fail, in `tests/test_canonical.py`,
`tests/test_collision.py` and `tests/test_certificate.py`. The controls are
unevaluated roots of integers above one, which pass there. Each case of
`tests/test_canonical.py` also shows that `sqrtdenest` stops at it, so it is
about the new step. Of the two probes of `scripts/mutation_probe.py`, one takes
the place of the probe on the step of WP 9.1. The other builds only the whole
expression again and not its parts.

WP 10.3 is done. The clause of COL-4 was written first. The constructor asked
whether two points are equal, and it took "not found equal" as distinct. It now
asks for a proof that they are distinct. `differ` in `kellermap.canonical`
gives it, and `docs/contracts.md` says under COL-4 what it covers.

The plan was to use the strict evaluation of SymPy, `N(..., strict=True)`. It
is no proof. It takes the value of a function such as `erf` as correct to the
last digit, also where the argument is zero and has only been computed to be
small. A hidden zero under `sign` gave -1. So the numbers come from the
interval arithmetic of `mpmath`, and a function outside of the list in COL-4
gives no proof.

Two defects of `mpmath` 1.3 were found on the way, and `differ` avoids both.
The logarithm of a rectangle whose upper edge is the negative real axis comes
back with its bounds in the wrong order. Such a rectangle is refused. And the
argument of a complex number can lie outside of its interval, by about one unit
in the last place. Every value of a function is widened by 1024 units.

This refuses input that was accepted before. A convergent sum to infinity
beside `0` was a control of WP 10.1, and it is refused now under COL-4. The
control moved to a pair that a second coordinate tells apart. An undefined
function of parameters stays allowed, because two tests of
`tests/test_lift.py` rest on it, from the audits of `0.6.0rc4` and
`0.6.0rc5`.

`mpmath` is imported directly, so `pyproject.toml` names it. SymPy requires it
anyway, and the lock file holds the version it held before.

One thing is left. The normal form of a single coordinate can take very long
where SymPy computes a minimal polynomial of high degree. A sum of fifth roots
of an identity of Ramanujan did not finish within a minute. No obligation
speaks about that, and it was so before.

### The audit of the sixth candidate

`0.10.0rc6` was tagged after WP 10.3. Its audit found the two findings of the
audit before corrected, and it recomputed the rank table, both hulls and the
three certificate files without a defect. It found two defects in the proof
that COL-4 asks for since WP 10.3 and a wrong reference in `docs/contracts.md`,
and it recommended a seventh candidate. A fourth point was found when the
findings were checked.

| finding | defect | since |
| ---: | --- | --- |
| A | a parameter with assumptions counts as free, so `z` and `-z` are two points where `z` is assumed to be zero | `0.9.0` |
| B | a derivative, an integral or a function such as `totient(t)` stops the constructor with an error of SymPy, depending on the order of the coordinates | `0.10.0rc6` |
| C | a paragraph of `docs/contracts.md` refers to the wrong paragraph above it | `0.10.0rc6` |
| not in the audit | a coordinate such as `1/z` is accepted where `z` is assumed to be zero, so it has no value | `0.9.0` |

A file holds no assumption, by FMT-7, so none of these concerns a file. The
audit came with a patch. It is not taken for A, since it refuses points that
are distinct and that `0.10.0rc6` accepts: the sum of 20 positive parameters
beside `0`, and a parameter assumed to be imaginary, irrational or
transcendental beside `0`.

### The packages of the seventh candidate

**WP 11.1** corrects finding B. **WP 11.2** corrects finding A and the fourth
point, and extends COL-8 for that. **WP 11.3** corrects finding C and states
what COL-4 assumes of `mpmath`.

WP 11.1 is done. `differ` gives a parameter a value with `xreplace`, and that
also replaces the variable of a derivative or an integral. SymPy refuses the
result with an error, and in `0.10.0rc6` the error ended the comparison before
the next coordinate was read. Such a value is now left out. The patch of the
audit does the same. It names derivatives and integrals. A search over the
functions of SymPy found the same for functions such as `totient`, which
refuse a number that is no integer.

The four new cases of `tests/test_collision.py` fail on the code of
`0.10.0rc6`. Three hold their control, the same points with the coordinates in
the other order. The fourth is `totient(t)` beside `0`, which has to be
accepted, since its value at 3 is 2. One probe of `scripts/mutation_probe.py` lets the error
through.

WP 11.2 is done. The clauses of COL-4 and COL-8 were written first. `distinct`
in `kellermap.canonical` now compares two whole points, and `differ` is the
same for two values. A parameter with assumptions is given a value that
satisfies them, also where the difference is rational. A parameter without
assumptions is still an indeterminate there, and the normal form decides.

The first draft looked at each coordinate alone. That is not enough. Where `e`
is `0` or `1`, the points `(e, 1/(1 - e))` and `(0, 1/(1 - e))` differ only at
`e = 1`, where they are undefined, and the draft accepted them. So one value is
put into all coordinates of both points.
The same case is possible without assumptions, with a Kronecker delta that is
not zero at one place only.

`has_value` asks for COL-8 whether a coordinate has a value under the
assumptions. The first draft refused `bell(n, u, t)` and sums such as
`Sum(1/n**2, (n, 1, n))`, where no number can be put in. Nothing is known of
these, and they are allowed.

Both clauses rest on a fixed list of values, so they can refuse a pair or a
coordinate that is in order. `docs/contracts.md` says so and gives a case. The
points that the patch of the audit refuses are accepted, and they are among
the tests. The 368 expressions over the functions of SymPy that led to WP 11.1
were tried again, each with the coordinates in both orders, and the order
decides nothing.

Eight probes of `scripts/mutation_probe.py` are new. Three older probes were
adapted to the new code.

WP 11.3 is done, and no code of the library changed. The reference of finding C
now names the paragraph it speaks of. COL-4 says that a proof by intervals
assumes that the interval `mpmath` computes holds the value. The audit
recommended to name the assumption and to repeat the comparison when `mpmath`
changes. It compared the intervals with a library that is not a dependency
here. `tests/test_enclosures.py` does it with a reference of its own, which
uses integers only and has a bound for its error. The logarithm, `pi` and the
roots are checked by the inverse function.

The reference finds the defect of `mpmath` that WP 10.3 describes. Without the
widening the logarithm misses the value at some of the fixed points, and the
exponential function at none. At the 67 precisions from 60 to 258 bits that
were tried, one unit in the last place was enough at every point. The library
adds 1024 units, and a test asks that 64 are enough. This is evidence and not a
proof.

The maintainer decided to say one more thing in COL-4. The assumptions of a
parameter are read in a coordinate and not in the coefficients of a map, where
a parameter is an indeterminate.

### The audit of the seventh candidate

`0.10.0rc7` was tagged after WP 11.3. Its audit found the corrections of the
seventh candidate in order, and it recomputed the rank table, both hulls, the
three certificate files and the intervals of `mpmath` without a defect. It
found three defects in the proof that COL-4 asks for, and it recommended an
eighth candidate. All three were confirmed, and `0.9.0` accepts the same points.

| finding | defect | since |
| ---: | --- | --- |
| A | a coordinate whose value SymPy refuses to compute counts as defined, so two points can differ only where they are undefined | `0.9.0` |
| B | `f(t)` and `f(3)` are given different values at `t = 3`, so a pole disappears | `0.9.0` |
| C | each pair of points has a domain of its own, so three points can be accepted that are never defined at once | `0.9.0` |

None of these concerns a file, since `dumps` refuses each of the points. The
audit came with a patch, and it is not taken. It corrects the reported cases
and keeps the principle that led to the last three audits: a coordinate counts
unless it is seen to be undefined. So it still accepts `e` beside `0`, for `e`
in `0` and `1`, with the second coordinate `erf(1/(1 - e))` in both points.

The maintainer decided for the opposite principle. There has to be one choice
of the parameters for the whole collision at which every coordinate is proved
to have a value and all points are proved to differ. The audit recommended a
choice for each pair on a common domain. The difference is a case such as `0`,
`1` and `e`, which are distinct in pairs and never three points.

### The packages of the eighth candidate

**WP 12.1** corrects findings A and C. **WP 12.2** corrects finding B and gives
an undefined function a real function as its value.

WP 12.1 is done. COL-4 was rewritten first. `unproved_pair` in
`kellermap.canonical` replaces `distinct`. It reads all points and the image at
once, and `_has_shown_value` asks for a proof that a coordinate has a value: the
normal form, or a bounded rectangle from interval arithmetic. `_put_in` builds
a coordinate from its parts and notices a part without a value. A coordinate
that is not shown to have a value is allowed only if it shares no parameter
with another one.

One choice has to serve all points now, so a fixed list of choices fails more
often. Where there are few combinations of the values, all of them are tried.

WP 12.1 already refuses the points of finding B, because `f(3)` is not shown to
have a value. It also refuses points with such a function that are in order,
and WP 12.2 is to accept them again. Points are refused for good where an
unevaluated derivative or integral shares its parameter with another
coordinate. `0.10.0rc7` accepted these. A reference in exact arithmetic was
compared with the constructor on random collisions whose parameters are `0` or
`1`. No collision was accepted that the reference refuses.

WP 12.2 is done. The paragraph on undefined functions in COL-4 was written
first. At a choice, `_value_at` keeps a table for each undefined function, with
its arguments and values. Two arguments get different values only if they are
shown to differ, so the table is always the table of a function. `f(t)` and
`f(3)` have one value at `t = 3`, and `f(2)`, `f(3)` and `f(2t)` are accepted
as points again. The assumptions of a function are read at every argument now,
so COL-8 refuses `1/z(3)` for a function `z` that is zero.

A formula with free coefficients was tried first as the value of a function.
The table replaced it, because a formula rarely satisfies an assumption such as
odd. The functions bring more parts that need a value, so all combinations are
tried for the parts with the fewest values, whatever the others are. The
comparison with the reference in exact arithmetic was repeated on random
collisions with undefined functions, and again none was accepted that the
reference refuses. Every random collision that WP 12.1 accepts was accepted
again.

### The audit of the eighth candidate

`0.10.0rc8` was tagged after WP 12.2. Its audit found the corrections of the
eighth candidate in order, and it recomputed the rank table, both hulls, the
three certificate files and the intervals of `mpmath` without a defect. It
found one defect and one open question in COL-4, and it recommended a ninth
candidate. Both were confirmed, and a small defect was found with them.
`0.9.0` has all three.

| finding | defect | since |
| ---: | --- | --- |
| A | SymPy writes zero times a part without a value as zero, so a pole can disappear | `0.9.0` |
| B | COL-4 allows a coordinate that is not shown to have a value if it shares no parameter with another one, and such a coordinate can have no value at all | `0.9.0` |
| C | SymPy can stop with a `ZeroDivisionError` in the normal form, so the constructor names no obligation | `0.9.0` |

The audit does not name C. None of these concerns a file, since `dumps` refuses
each of the points. For B the audit proposed to ask for the missing proof in
`Certificate.verify` only. The maintainer decided to remove the exception from
COL-4, so that there is one rule for every coordinate.

### The packages of the ninth candidate

**WP 13.1** corrects finding A, **WP 13.2** finding B, and **WP 13.3**
finding C.

WP 13.1 is done. COL-4 said before that every part of a coordinate needs a
value, and the code did not do it. `_put_in` now checks each part before SymPy
puts it together with the others. The patch of the audit does the same, and the
code follows it here. It goes one step further in the intervals: `_enclosure`
asks for a bounded rectangle of every part and not of the last one only. No
coordinate is known for which this makes a difference, so the test uses a
rectangle made for it. A reference in exact arithmetic was compared with the
constructor on random collisions with hidden poles. It found the defect in
`0.10.0rc8`, and none after the correction.

WP 13.2 is done. The exception is gone from COL-4, and with it `_entangled` from
`kellermap.canonical`. Every coordinate of the points and of the image needs a
proof that it has a value, at one choice for all. If a coordinate is never shown
to have one, the message of COL-4 now names it. Refused for good are a
coordinate such as `erf(1)`, a derivative, an integral or a sum that SymPy
keeps, and a parameter that does not commute. `0.10.0rc8` accepted these beside
another coordinate. Five tests that came with the audits of `0.10.0rc6` and
`0.10.0rc7` ask for the old answer, and they fail now as intended. The clause
of COL-8 on assumptions stays. COL-4 would refuse the same coordinates, but
COL-8 says that they have no value.

WP 13.3 is done. The first plan was to take the `ZeroDivisionError` of finding C
only. A search over random expressions then found a `RecursionError`, a
`TypeError` and a `ValueError` of SymPy as well, in the normal form and in the
comparison. So there is one rule for every error: nothing is shown, and the
constructor refuses the points under COL-4, or `verify()` raises under COL-3.
SymPy also stops when it writes such an expression, and the message has a note
in its place. The same search finds no error without an obligation now.

### The audit of the ninth candidate

`0.10.0rc9` was tagged after WP 13.3. Its audit found the corrections of
WP 13.1 and WP 13.2 in order, and it recomputed the rank table, the hulls, the
three certificate files and the intervals of `mpmath` without a defect. It
found no collision that is accepted wrongly. It found two defects in the
messages of WP 13.3 and recommended to correct them before the release, with a
check of the correction only. Both were confirmed.

| finding | defect | since |
| ---: | --- | --- |
| A | `Collision.at` evaluates the map at the first point before the constructor runs, and an error there names no obligation | `0.9.0` |
| B | the message says that SymPy stopped, also if the error comes from this library | `0.10.0rc9` |

None of these concerns a file or the checker.

### The package of the tenth candidate

**WP 14.1** corrects both findings and is done. An error at the first point is
now a failure of COL-3, and a wrong number of coordinates there one of COL-1.
The message names the type of the error and what was computed, and it no longer
names SymPy. This follows the patch of the audit, with two differences: the
message of COL-1 has the words of `verify()`, and `docs/errata.md` says that
`0.9.0` has finding A.

The search of WP 13.3 missed finding A, since each of its maps had rational
coefficients. It was repeated with maps over `EX`, and `at()` was the only place
it found. A second search carried collisions through the translation, the linear
step, the symmetric lift and the compression. Every refusal of a `transport`
there named an obligation.

### The audit of the tenth candidate

`0.10.0rc10` was tagged after WP 14.1. Its audit found WP 14.1 in order, and it
recomputed the rank table, the hulls, the three certificate files and the
intervals of `mpmath` without a defect. It also looked at coefficient domains
whose parameters are not symbols, and it advised against a release. All four
findings were confirmed. A whole sweep of `scripts/mutation_probe.py` ran on
`0.10.0rc10`, and every probe was caught. No probe asked this question.

| finding | defect | since |
| ---: | --- | --- |
| A | a parameter can hold the variable of the map, so the map is evaluated as another one, and a false collision is accepted | `0.9.0` |
| B | two different coefficients can be one expression, so a false collision of an invertible map is accepted | `0.9.0` |
| C | `dumps` stops with an `AttributeError` for a parameter that is no symbol | `0.9.0` |
| D | the message of a refusal can fail when it writes the coefficient domain, and the obligation is lost | `0.9.0` |

No file holds such a domain, and the maps of this project do not use one.

### The packages of the eleventh candidate

**WP 15.1** corrects findings A and B, and **WP 15.2** findings C and D.
**WP 15.3** closes the case that WP 15.1 left open.

WP 15.1 is done. MAP-5 in `docs/contracts.md` says which coefficient domains a
map can have, and the constructors refuse the others. The patch of the audit
compares the images in the domain, when a collision is verified. It was not
taken. It accepts a false collision over `EX[t]`, which the audit does not name,
it leaves the determinant of an invertible map at zero, and it refuses `sqrt(2)`
and `-sqrt(2)` as a collision of `x^2 + pi`.

The rule has a price. `from_ring` refuses a domain such as `QQ[pi]`, and two
parameters with one name are refused also if their assumptions differ. A map
such as `x1 + pi*x2` can no longer be extended by the default names, since the
next name would be `x2` and the ring over `EX` does not show that it is taken.
Another factory gives other names. The whole fast suite passed before the tests
of the package were added, so no map of this project was concerned.

WP 15.1 left one case open. COL-4 asks for a proof that each coordinate of a
point has a value. Nothing asked this of a coefficient of the map. A coefficient such as
`1/(sin(1)^2 + cos(1)^2 - 1)` has none, since its denominator is zero, and a
collision of such a map was accepted. `0.9.0` accepts it too.

WP 15.2 is done. Every message writes a coefficient domain and its
characteristic through `shown`, and `tests/test_errors.py` no longer takes them
for safe. Finding C needed no change of `dumps`. Since WP 15.1 a map with `pi`
is over `EX`, which FMT-5 refuses. SymPy writes a domain in some of its own
computations, and an error there is still its own, STEP-1 says so.

WP 15.3 is done. COL-9 was written first. Over `EX`, `Collision.verify` makes the
choice of COL-4 again with the coefficients of the map among the values. It is a
new obligation and no part of COL-4, since COL-4 is about the points alone and
the constructor knows no map. The price was put to the maintainer before: a
coefficient such as `erf(1)` is refused in a collision, because nothing here
shows that it has a value. The other domains are not concerned.

### The audit of the eleventh candidate

`0.10.0rc11` was tagged after WP 15.3. Its audit found the four findings before
it corrected and recomputed the rank table, the hulls, the certificate files and
the intervals without a defect. A test of its own compared COL-9 with 225
decisions, and all of them were right. It advised against a release. All four
findings were confirmed.

| finding | defect | since |
| ---: | --- | --- |
| A | SymPy writes a residue class of a `FiniteExtension` as a free symbol, so a false collision of a translation is accepted | `0.9.0` |
| B | over `EX` the library divides by an expression that is zero, so the zero map is normalized to the identity, and a hull has a dimension too many | `0.9.0` |
| C | a target variable of a compression can stand in the basis or in a coefficient of the source | `0.9.0` |
| D | a factor of a `BCWStep` can hold a fresh variable, and the constructor accepts it | `0.9.0` |

`0.9.0` has B, C and D for a map that is given to `from_ring` over `EX`. The
constructor from expressions did not use `EX` before WP 15.1. So WP 15.1 made
these three easier to reach.

### The packages of the twelfth candidate

**WP 16.1** corrects findings A, C and D, and **WP 16.2** finding B. **WP 16.3**
takes a test out of the probe runs. It was added when WP 16.2 was checked.

WP 16.1 is done. MAP-5 lists the domains that a map can be built over, and it
says that a new variable is compared with the names in the coefficients and in
the data of a step. The audit proposed to refuse `FiniteExtension` alone. When
its findings were checked, an algebraic field turned up that has an alias with
the name of a variable. SymPy then stopped with a `TypeError` when a value was
put in. The alias counts as a name now. The check of the names is one function
for all five steps that bring variables, and not one for the two of the audit.

The price of WP 16.1 is the field with four elements and its like. SymPy has them only as
a `FiniteExtension`. No map of this project is over one.

One case is left as it is. `AlgebraicNumber` takes a polynomial and a root from
its caller and does not compare them, so a field can be built in which the square
of `sqrt(3)` is `2`. A search for a false collision over such a field found none,
because COL-3 and COL-4 refused each one that was tried. The object contradicts
itself before a map is built from it. WP 17.1 found a false collision over such a
field, and MAP-5 refuses the field since then.

WP 16.2 is done. The audit proposed to ask for a proof that a divisor is not
zero, in `Dilation`, in the pivots and in the hull. That is in FAC-1, CHC-2 and
CHC-8 now, and in CNJ-1, which the proposal did not have. It is not enough. A
translation by `1/b`, a factor `x^2/b` and a homogenization of a source with a
coefficient `1/b` divide by nothing, and with `b = 0` they are steps between
maps that do not exist. So STEP-6 asks for the counterpart of COL-9: one choice
of values at which the maps, the data and the reciprocals of a step have a value.
Every identity that `verify()` checks holds there, since `EX` calculates with
fractions.

RED-9 was not planned. The plan was to say in the text that two steps can have
different choices. Then a chain of two scalings was tried, by `e` and by `1 - e`
with `e` in `0` and `1`. It verified, and it went from determinant `1` to
`e (1 - e)`, which is zero for both. So a chain asks for one choice for all its
steps, and RED-3 is amended.

The price is a refusal where SymPy and the intervals show nothing. `erf(1)` is no
pivot now, though it is not zero. A hull with an unknown pivot is refused, and
its true dimension is not computed. A chain over `EX` with many parameters can be
refused if no choice is found. None of this changes a map over another domain.

The probes of WP 16.2 were run without the test of the reference counts, and an
old one was missed: `CompressionStep.transport` without the check of its output.
RED-5 says that each step type has a control for this. The compression had none,
and the sweeps caught the probe only because a count of the benchmark moves.
`tests/test_compression.py` has the control now.

WP 16.3 is done. The test of the reference counts carries the marker `cost`, and
the runner of the probes leaves it out. A probe that removes a check saves work,
so that test can fail where nothing tests the promise. The probes on `kellermap`
that WP 16.2 had not run were put against this test alone. It caught seven of
them, and each of the seven is caught by a test of its promise too. So the output
check of the compression was the only case.

### The audit of the twelfth candidate

`0.10.0rc12` was tagged after WP 16.3. Its audit found the four findings before it
corrected. It recomputed the rank table, the hulls, the certificate files and the
intervals, and compared STEP-6 and RED-9 with 697 decisions, without a defect. It
advised against a release. All three findings were confirmed.

| finding | defect | since |
| ---: | --- | --- |
| A | a coefficient of an algebraic field that is not reduced is read as another element, so a false collision of `-x` is accepted | `0.9.0` |
| B | the dimension of a hull is shown at values of the parameters at which two points of the collision coincide | `0.9.0` |
| C | the order of the points decides whether the dimension of a hull is shown | `0.10.0rc12` |

Two more defects turned up when the findings were checked. Both give a false
certificate, both are in `0.9.0`, and the proposal of the audit does not close
them. A field whose polynomial does not belong to its generator has the defect of
A. And the chain of a certificate and its collisions had choices of their own, as
RED-9 said. So a chain that is invertible for `r > 0` only, and a collision of its
target for `r < 0` only, verified together, although the source is the identity.

### The packages of the thirteenth candidate

**WP 17.1** corrects finding A and the field. **WP 17.2** corrects B and C, and it
asks for one choice for the whole certificate. The maintainer agreed to the price
before: over `EX` a certificate is refused if no such choice is found.

WP 17.1 is done. It extends MAP-5 by two clauses. The check of the coefficients is
the one of the audit. The check of the field compares its polynomial with the
minimal polynomial that SymPy computes for the generator, once for each field. All
fields that the constructors of SymPy chose themselves passed it. A coefficient
that is not reduced is refused and not reduced, as `from_ring` changes nothing it
is given.

WP 17.2 is done. CHC-8 asks that the points differ at the choice that shows the
pivots, and a hull that is refused is computed once more with the points without
parameters first. Both are the proposals of the audit. The second is a help and no
complete search, and CHC-8 says so.

FMT-13 is new and not from the audit. RED-9 had given the separate choices of a
chain and a collision as a limit. Then the identity was scaled by `|r| + r`, and
the target had the collision `0` and `|r| - r`. The certificate verified, although
one of the two factors is zero for every real `r`. So a certificate asks for one
choice for everything in it. That is more than two independent collisions need,
and two certificates can hold them. The rule is the same for a step, a chain and a
certificate then.

### The audit of the thirteenth candidate

`0.10.0rc13` was tagged after WP 17.2. Its audit found the corrections of WP 17
in place, compared FMT-13 with 719 decisions for each of `EX` and `EXRAW`,
and recomputed the rank table, the hulls, the certificate files and the intervals,
without a defect. It advised against a release. Both findings were confirmed.

| finding | defect | since |
| ---: | --- | --- |
| A | a wrong polynomial inside an `AlgebraicNumber` passes MAP-5, so a false collision is accepted | `0.10.0rc3` |
| B | `compose` loses the coefficient domain when the two rings differ, so maps over `GF(5)` have a composition over `ZZ` | `0.9.0` |

Finding A goes further than the audit says. Through the cache of SymPy, a wrong
number gives a false collision over a right field too, and the proposal of the
audit does not close that.

### The packages of the fourteenth candidate

**WP 18.1** corrects finding A. **WP 18.2** corrects finding B.

WP 18.1 is done. MAP-5 compares the polynomial of each number inside the generator
with the root of that number, as the audit proposed. The normal form of a value
reads such a number by its root and its coefficients. These are what SymPy compares
when it looks into its cache, so it does not matter which of two equal numbers it
returns. `as_expr` of SymPy could not be used for it, since it returns the
coefficients after a reduction with the polynomial.

A field can still be refused although it is right, if a wrong number with the same
root was made in the process before. SymPy then puts the wrong one into the field.

WP 18.2 is done. MAP-6 is new, and it says how `compose` finds the domain for two
maps over different ones. The audit proposed the unification of SymPy for the whole
domains. That stops at a parameter that stands at two levels, as for `ZZ[t][u]` and
`ZZ[t]`, where the old way gave a result. So the parameters are collected, and only
the bases are unified. Two domains without a common one are refused now. Before,
maps over `GF(5)` and `GF(7)` had a composition over `ZZ`.

### The audit of the fourteenth candidate

`0.10.0rc14` was tagged after WP 18.2. Its audit found the corrections of WP 18
in place. It recomputed the rank table, the hulls, the certificate files and the
intervals, and compared FAC-1, STEP-6, RED-9 and FMT-13 with independent decisions,
without a defect. It advised against a release. All three findings were confirmed.

| finding | defect | since |
| ---: | --- | --- |
| A | through the cache of SymPy, the data of a step over a right algebraic field is read as another number, so a step with a wrong target verifies | `0.9.0` |
| B | the composition with the identity over `QQ(t)` moves a map over `QQ(t)[u]` to `QQ(u, t)`, where `u` is a unit | `0.10.0rc14` |
| C | `compose` and `ElementaryFactor.apply_to` stop with a `KeyError` over `GF(n)` if `n` is not prime and a product is zero | `0.9.0` |

Finding A is the cache that WP 18.1 met. That package closed it for the normal form
of a value and not for the other ways through an expression.

### The packages of the fifteenth candidate

**WP 19.1** corrects finding A. **WP 19.2** corrects findings B and C.

WP 19.1 is done. The audit proposed to read a coefficient by its root at each place
where it comes back from an expression. That leaves the places that nobody listed.
With its proposal, a wrong target of a BCW step and of a unipotent step was still
accepted, because a factor is read in another way. So the cause is removed
instead. The copy that a map keeps of an algebraic field writes its elements without
an `AlgebraicNumber`, and what the library is given is written by its root before
it is read. MAP-5 says so, and it refuses such a number in a coefficient over `EX`.

The price is the notation. A component over `QQ.cyclotomic_field(5)` holds the root
`CRootOf(...)` and not `zeta`. None of the maps of this project is over such a field.

The limit of WP 18.1 remains. A right field can be refused if a wrong number with
the same root was made in the process before.

WP 19.2 is done. For finding B the audit proposed to keep the domain of one map if
it holds the other one, and to build a field of fractions in all other cases. MAP-6
goes further. `QQ(t)[u]` and `QQ(t)[v]` give `QQ(t)[u, v]`, so a parameter is a unit
in the result only if it is one in a domain of the two maps. The coefficients are
moved level by level, because SymPy does not read every element of such a domain
from an expression. Over `GF(5)[q](s)` it does not read `q`.

For finding C the substitution over a domain with zero divisors is a sum of products
of polynomials. The same `KeyError` came from a third place, the reading of an
expression with a power that is zero. That is corrected as well.

The audit also ran the gates with a release candidate of SymPy, `1.15.0rc3`. Its
`uv` had taken that one on its own. 14 tests failed. The audit found no wrong
acceptance behind them, but another form of some expressions and other messages. The
gates install released versions only now, and one test holds the Makefile to it. The
14 tests are adapted when SymPy 1.15 is released.

## Where the milestone stands

WP 1 is this plan. WP 2 to WP 5 are done, with WP 3.1, WP 4.1 and WP 4.2.
All seven decisions are taken. The audit of `0.10.0rc1` led to WP 6.1 to
WP 6.6, and all of them are done, with WP 6.1.1, WP 6.1.2 and WP 6.2.1.
The audit of `0.10.0rc2` led to WP 7.1 to WP 7.4, and all of them are done.
The audit of `0.10.0rc3` led to WP 8.1 to WP 8.3, and all of them are done.
The audit of `0.10.0rc4` led to WP 9.1 to WP 9.3, and all of them are done.
The audit of `0.10.0rc5` led to WP 10.1 to WP 10.3, and all of them are
done. The audit of `0.10.0rc6` led to WP 11.1 to WP 11.3, and all of
them are done. The audit of `0.10.0rc7` led to WP 12.1 and WP 12.2, and
both are done. The audit of `0.10.0rc8` led to WP 13.1 to WP 13.3, and all of
them are done. The audit of `0.10.0rc9` led to WP 14.1, and it is done.
The audit of `0.10.0rc10` led to WP 15.1 to WP 15.3, and all of them are done.
The audit of `0.10.0rc11` led to WP 16.1 to WP 16.3, and all of them are
done. The audit of `0.10.0rc12` led to WP 17.1 and WP 17.2, and both are done.
The audit of `0.10.0rc13` led to WP 18.1 and WP 18.2, and both are done.
The audit of `0.10.0rc14` led to WP 19.1 and WP 19.2, and both are done.

What a reviewer of `0.10.0rc15` should read first. The section "The audit of the
fourteenth candidate" with its table of findings, and the paragraphs of WP 19.1
and WP 19.2, which say what changed and where they leave the proposals of the
audit. Then MAP-5 and MAP-6 in `docs/contracts.md`. Then `_written_by_roots`,
`_common_domain`, `_denominators`, `_image`, `substituted` and `_readable` in
`kellermap.polynomial_map`. `tests/test_algebraic_numbers.py`,
`tests/test_polynomial_map.py` and `tests/test_positive_characteristic.py` have the
cases. There are four questions for them. Is there still a way for an
`AlgebraicNumber` into an expression of the library? Is there another object of
SymPy whose equality leaves out a part that the library reads? Does MAP-6 give a
unit, or take one away, for some pair of domains? And which other operation of
SymPy keeps a term with the coefficient zero, or refuses an element of a domain
with several levels? The entries of `docs/errata.md` are its last three.

What a reviewer of each candidate from `0.10.0rc9` to `0.10.0rc14` was asked to
read first is still the way into the corrections before. For `0.10.0rc14` that is
the section "The audit of the thirteenth candidate" with WP 18.1 and WP 18.2, MAP-5
and MAP-6 in `docs/contracts.md`, the paragraph on an `AlgebraicNumber` under
`Collision`, `_fits_its_generator` and `_moved` in `kellermap.polynomial_map`, and
`written_out` in `kellermap.canonical`. For `0.10.0rc13` it is
the section "The audit of the twelfth candidate" with WP 17.1 and WP 17.2, CHC-8
and FMT-13 in `docs/contracts.md`, `validate_coefficients` and
`_validate_algebraic` in `kellermap.polynomial_map`, `shown_together` in
`kellermap.canonical`, `collision_hull` in `kellermap.compression`, and
`Certificate.verify` in `kellermap.certificate`. For `0.10.0rc12` it is
the section "The audit of the eleventh candidate" with WP 16.1 to WP 16.3, STEP-6,
RED-9 and FAC-1 in `docs/contracts.md`, `names_in_use` in
`kellermap.polynomial_map`, `is_unit` in `kellermap.linear`, and `values_of` and
`verify_values` in `kellermap.reduction`. For `0.10.0rc11` it is
the section "The audit of the tenth candidate" with WP 15.1 to WP 15.3, COL-9 and
STEP-1 in `docs/contracts.md`, `validate_coefficients`, `to_coefficient` and
`to_polynomial` in `kellermap.polynomial_map`, and `Collision.verify`. For
`0.10.0rc10` it is "The audit of the ninth candidate" with WP 14.1, COL-3, and
`Collision.at` and `_stopped` in `kellermap.collision`. For `0.10.0rc9` it is
"The audit of the eighth candidate" with WP 13.1 to WP 13.3, COL-4, `_put_in`,
`_shown_values`, `without_shown_value` and `_enclosure` in `kellermap.canonical`,
and the entries "A factor that is zero hid a pole", "A coordinate without any
value was accepted beside another one" and "An error of SymPy stopped the
constructor". `tests/test_enclosures.py` is the evidence for what COL-4 assumes
of `mpmath`.
Before that stand "The audit of the seventh candidate" with WP 12.1 and
WP 12.2, "The audit of the sixth candidate" with WP 11.1 to WP 11.3, "The audit
of the fifth candidate" with WP 10.1 to WP 10.3, "The audit of the fourth
candidate" with WP 9.1 to WP 9.3, "The audit of the third candidate" with
WP 8.1 to WP 8.3, and "The audit of the second candidate" with WP 7.1 to
WP 7.4. The rest of the milestone starts at the section "The audits", WP 6.1 to
WP 6.6, and the argument for `n + r + 1` under WP 5.

The literature was checked again for WP 2 when this milestone was planned, on
the day `0.10.0rc1` was cut. It was searched again on 25 December 2026, when
`0.10.0rc2` was cut, and on 26 December 2026, when `0.10.0rc3` was cut.
`0.10.0rc4` was cut on 27 December 2026 and rests on the search of the day
before. It was searched again on 28 December 2026, when `0.10.0rc5` was cut,
and `0.10.0rc6` was cut on the same day. `0.10.0rc7` was cut on 29 December
2026, `0.10.0rc8`, `0.10.0rc9` and `0.10.0rc10` on 30 December 2026, and
`0.10.0rc11` and `0.10.0rc12` on 31 December 2026, and `0.10.0rc13` and
`0.10.0rc14` on 1 January 2027, and `0.10.0rc15` on 2 January 2027. All nine rest
on the search of 28 December 2026. Nothing found changes a table of
`docs/references.md`.

`0.10.0rc1` was tagged after WP 5, `0.10.0rc2` after WP 6.6, `0.10.0rc3`
after WP 7.4, `0.10.0rc4` after WP 8.3, `0.10.0rc5` after WP 9.3,
`0.10.0rc6` after WP 10.3, `0.10.0rc7` after WP 11.3, `0.10.0rc8` after
WP 12.2, `0.10.0rc9` after WP 13.3, `0.10.0rc10` after WP 14.1,
`0.10.0rc11` after WP 15.3, `0.10.0rc12` after WP 16.3, `0.10.0rc13` after
WP 17.2, `0.10.0rc14` after WP 18.2, and `0.10.0rc15` after WP 19.2.

---

# Long-term Goals

- dimensions well beyond the current benchmark,
- reproducible and independently replayable reduction certificates,
- publishable heuristic and benchmark results,
- optional accelerated arithmetic without changing certificate semantics,
- automated verification of complete BCW reductions.
