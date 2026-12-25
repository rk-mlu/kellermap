# Certificate files

This directory holds certificate files in the format of `docs/contracts.md`,
under "The certificate file". A reader can check each of them without this
library:

```
python -m kellermap_check docs/certificates/securityqq10.json
python -m kellermap_check docs/certificates/alpoege12.json
python -m kellermap_check docs/certificates/spacerat11.json
```

`kellermap verify` runs the same checker. Both come with the wheel of
`kellermap`, and the checker does not import the library.

`docs/contracts.md` says under "Files and the licence rule" which files may
stand here. `tests/test_certificate.py` holds the directory to a list. Each
listed file has to be the one the library writes for its chain today, and the
checker has to return `VERIFIED` for it.

## `securityqq10.json`

A chain of six `BCWStep`s from Alpoege's map in three variables to the map of
degree three in ten variables of keller-zero. Both have Jacobian determinant
`-2`. The file holds the seven maps, the six steps, Alpoege's three points at
the source and the three points the chain carries to the end. The three points
at each end share one image, so the map at the end is not injective.

`tests/chains.py` builds the chain from the step data of
`scripts/reconstruct_securityqq10.py`, and `Certificate.dumps` writes it. The
milestone 0.10 section records how the chain was found.

### Where the values come from

- Alpoege's map and his three points. The map was announced by L. Alpoege on
  X on 20 July 2026, without a licence. The values here are those of
  Section 3 of arXiv:2608.05392v1, equation (1) and Proposition 3.1: Álvaro
  Castañeda, Gerardo Honorato and Francisco Valenzuela-Henríquez, *The weak
  Markus–Yamabe conjecture fails in dimension 14*, 5 August 2026,
  <https://arxiv.org/abs/2608.05392v1>. The paper is licensed CC BY 4.0,
  <https://creativecommons.org/licenses/by/4.0/>. Changes: the
  generators `x1`, `x2` and `x3` of that paper are named `x`, `y` and `z`, so
  that they match the map at the end of the chain. The formulas are not
  altered.
- The map at the end. It is the map of `submissions/SecurityQQ/gadget.json`
  of <https://github.com/open-challenges/keller-zero>, at commit
  `654a8ec202b86a9e2ae0f7a0e931fb80c0b0b296`, by SecurityQQ. The generators
  keep their names. The file writes the map in the format of
  `docs/contracts.md`. The licence of that repository is below.
- The five maps between, the six steps and the three points at the end are
  computed by this project. Two of the three points at the end are the two
  the source of the map publishes. The third is computed here and is not
  printed there.

## `alpoege12.json`

A chain from Alpoege's map in three variables to the map of degree three in
twelve variables of this project, `examples.alpoege12()`. The first step is the
linear normalization of Chapter II, Proposition (1.1) of Bass, Connell and
Wright. Ten `BCWStep`s follow, which a beam search over the untargeted
enumeration found. `scripts/reconstruct_alpoege12.py` says more about that
search. The file holds the twelve maps, the eleven steps, Alpoege's three points
at the source and the three points the chain carries to the end.

`tests/chains.py` builds the chain from the step data of
`scripts/reconstruct_alpoege12.py`.

### Where the values come from

- Alpoege's map and his three points, as for `securityqq10.json` above, but
  without a change: the generators are `x1`, `x2` and `x3`, as in the paper.
- Every other map, every step and the points at the end are computed by this
  project.

## `spacerat11.json`

A chain of six `BCWStep`s from Alpoege's map in three variables to the map of
degree three in eleven variables that Section 6 of arXiv:2608.05392v1 prints
as `Phi`. Both have Jacobian determinant `-2`. The file holds the seven maps,
the six steps, Alpoege's three points at the source and the three points the
chain carries to the end.

`tests/chains.py` builds the chain from the step data of
`scripts/reconstruct_spacerat11.py`.

### Where the values come from

- Alpoege's map and his three points, as for `alpoege12.json`.
- The map at the end and its three points. They are those of Section 6 of
  arXiv:2608.05392v1, the paper named for `securityqq10.json`, licensed CC BY
  4.0,
  <https://creativecommons.org/licenses/by/4.0/>. Changes: the generators are
  renamed to `x1` to `x11`, as `examples.spacerat11()` names them, and the
  components stand in the order in which the chain introduces the generators.
  The formulas are not altered. The paper credits a GitHub gist by Spacerat
  for the calculation. The gist carries no licence, so no value here comes
  from it.
- The five maps between and the six steps are computed by this project.

### The licence of keller-zero

```
MIT License

Copyright (c) 2026 Open Challenge List contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to
deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
IN THE SOFTWARE.
```
