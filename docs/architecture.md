# Architecture

## Overview

The goal of **kellermap** is to construct and verify reductions of polynomial
maps with constant Jacobian determinant: the three stages of Bass, Connell and
Wright, and since milestone 0.6 the two constructions of Theorem 3 of
arXiv:2608.12543v2 that carry a cubic homogeneous map to the gradient form of a
quartic.

The central design principle is that every reduction step produces a
**machine-verifiable certificate**.

Rather than proving correctness globally, the reduction is decomposed into
independent local transformations. Each transformation is verified by checking
explicit polynomial identities. The correctness of a complete reduction follows
immediately by induction over the sequence of verified steps.

This page explains why the design is what it is. What the verification surface
is *required* to guarantee is stated normatively in `contracts.md`, one
numbered obligation at a time; where the two disagree, `contracts.md` governs.

---

## Where the pipeline forks

After the first stage of the Reduction Theorem the pipeline has two ends. They
are two ends and not one route with an optional detour, and the distinction is
the reason this section exists.

The **counterexample end** is what milestone 0.6 built: unipotent reduction,
homogenization, collision-hull compression, symmetric lift. It carries a
collision through every step and arrives at the gradient form of a quartic,
which is the object Zhao's Vanishing Conjecture is about.

The **theorem end** is Theorem 2.1(b) of Bass, Connell and Wright. Its normal
form is cubic homogeneous, linear in every variable except the homogenizing
parameter, and quadratic only in that parameter. Every variable, not only the
ones the source began with: the coordinates the earlier stages buy are held to
the same condition. This library produced the first of the three and
neither of the other two until milestone 0.7. That is a gap in the Reduction
Theorem and not a defect in what exists.

`DescentStep` belongs to neither end. It is the fourth move of the two
published reductions at degree three, it lowers a dimension by one where
`CompressionStep` lowers it to the rank of a hull, and it is the only step type
whose target may have a higher degree than its source. Nothing produces one
yet: the two changes it verifies come from a caller, and the search for them is
a separate question.

The two ends share the unipotent reduction and the homogenization, and they
part before both, at degree three. A multi-affine endpoint at that degree is
reached by further `BCWStep`s under UNT-12; the two stages after it preserve
the property, and HOM-11 and HOM-12 say so at the end of the chain.

### Why it is a fork

Three reasons, and the first two are about the constructions rather than about
cost.

**The symmetric lift does not carry the property.** For
`P(X, Y) = i sum_j Y_j h_j(X + i Y)` a square in `y_j` arises exactly from the
term `Y_j h_j(X + i Y)` when `x_j` occurs in `h_j`. So `P` is multi-affine only
when `h` is multi-affine *and* every component of the displacement is free of
its own variable. The second condition is a separate statement about the
diagonal of the Jacobian, and the refinement does not produce it. Thompson's
twenty-four-variable map has the second and not the first.

**Nothing downstream asks for the property.** A multi-affine quartic is
harmonic, but a nilpotent Hessian already gives `Delta(P) = 0` through the
trace, so the refinement adds no hypothesis at the first power, and nothing
follows for the higher ones the Vanishing Conjecture is about. No source this
project cites uses multi-affineness in that direction, and `docs/references.md`
carries the check rather than this page.

**The cost runs the other way.** The refinement roughly triples the dimension
at degree three, so a chain that reaches the gradient form in 38 variables
today would reach it in about 130. The determinant of that form at 38 variables
already did not finish in nineteen hours; the measurements are in
`docs/contracts.md` under UNT-12 and under SYM-7.

So the refinement completes the theorem and does not join the counterexample
chain. A caller who wants the normal form of Theorem 2.1(b) takes the second
end. A caller who wants a counterexample to the Vanishing Conjecture takes the
first, and neither pays for the other.

---

## Design Principles

The implementation follows five guiding principles.

1. **Mathematical correctness**

   Every transformation must preserve the mathematical meaning of the map.
   Verification has higher priority than execution speed.

2. **Immutable mathematical objects**

   Public mathematical objects are immutable whenever possible. Internally,
   mutable low-level objects are never shared with callers.

3. **Local verification**

   Every reduction step carries its own proof certificate.

4. **Sparse polynomial arithmetic**

   Polynomial arithmetic is performed in
   `sympy.polys.rings.PolyRing`. General SymPy expressions are restricted to
   the input and output boundary.

5. **Measured optimization**

   Additional arithmetic kernels or external dependencies are considered only
   after reproducible benchmarks show that the PolyRing implementation is
   insufficient.

---

## Package layout

```
kellermap/
├── polynomial_map.py     PolynomialMap
├── elementary.py         ElementaryFactor, ElementaryAutomorphism
├── linear.py             Transvection, Transposition, Dilation,
│                         LinearAutomorphism, over_field
├── collision.py          Collision
├── reduction.py          Step, LinearStep, TranslationStep, Reduction,
│                         Provenance
├── context.py            ReductionContext
├── variables.py          VariableFactory, IndexedVariableFactory,
│                         FixedVariableFactory
├── search.py             search, peel's counterpart from the source:
│                         Candidate, enumerate_candidates, anchors,
│                         conjugate, diagonal_matching
├── peeling.py            peel, Undo, moves, factor
├── untargeted.py         reduce_to_degree3 and reduce_to_multi_affine, the
│                         walks with no target: untargeted_candidates,
│                         ordered_steps, remaining_weight,
│                         multi_affine_steps, remaining_excess,
│                         ReductionOutcome
├── guards.py             what the three walks check before they begin
├── compression.py        CompressionStep, collision_hull
├── descent.py            DescentStep
├── lift.py               SymmetricLiftStep
├── vanishing.py          VanishingWitness, laplacian
├── examples.py           the Keller maps written out more than once
├── errors.py             VerificationError
└── bcw/                  BCWStep, UnipotentStep, HomogenizationStep,
                          and the grading helpers the last two share
```

The subpackage holds one paper: Bass, Connell and Wright of 1982.
`BCWStep` is Proposition (3.1); `UnipotentStep` and `HomogenizationStep` are
the second and third steps of Section 4, and `grading.py` holds what those two
share, which is reading a displacement by degree and asking whether a Jacobian
is nilpotent through one determinant.

Everything else is at the top level, and the rule there is *not* that nothing
is specific to a reduction method. It was until milestone 0.6.
`compression.py` and `lift.py` are Theorem 3 of arXiv:2608.12543v2, which is as
specific as `BCWStep` is and belongs to somebody else again. They are at the
top level because `bcw/` names one paper, and putting a second author's
construction inside it would say it was theirs — the same misnomer the
subpackage was created to avoid, in the other direction.

So the layout says two things and not one. `bcw/` is an attribution. The top
level is everything that is not that attribution, which includes both what any
work on Keller maps needs — the maps, `EA_n(k)`, `GL_n(k)`, collisions, chains,
the naming of fresh generators — and constructions from other papers.

A chain of certified identities is not a notion of the 1982 paper, and a second
reduction method reuses `Reduction`, `Collision` and `ReductionContext`
unchanged; milestone 0.6 did exactly that twice. `LinearStep` composes an
element of `GL_n(k)` on the left; that Chapter II, Proposition (1.1) does so
does not make the operation theirs.

Keeping the subpackage one level down also removes an ambiguity the code
carried while the package itself was called `bcw`: `BCW` now always means the
1982 paper.

`search.py`, `peeling.py` and `untargeted.py` are specific to one reduction
method as well: all three look for a sequence of `BCWStep`. They are outside
the subpackage because they are not certificates. None returns evidence of
anything. A `SearchOutcome`, a `PeelOutcome` and a `ReductionOutcome` hold a
chain that has been built and verified, or nothing. Looking for a
factorization and certifying one are separate questions, and the directory says
so.

Four walks and not two, and they differ in what bounds them. `search` is given
a target and a pool and divides a displacement. `peel` is given a target and
divides it backwards. `reduce_to_degree3` is given neither and splits a leading
monomial instead, which is a narrower rule and therefore a different space: a
step `peel` can take need not be one `untargeted_candidates` offers, and an
audit of `0.5.0rc1` found a page claiming otherwise.

`reduce_to_multi_affine` is the fourth, added in 0.7, and it is not the third
with another stopping rule. It starts at degree three, where the third stops
and where its enumerator is empty by UNT-2; it anchors on the monomials that
square a variable rather than on the leading ones; and it measures itself by
`remaining_excess` rather than by `remaining_weight`, which is zero everywhere
it runs. The two share `BCWStep` and nothing else. They are in one module
because they are the two walks that are given no target, which is the
distinction the directory draws.

`guards.py` holds the questions all three answer before they spend anything: whether the bounds are numbers a walk can count with, and whether the
endpoints leave a chain to look for at all (REV-11). It is a module rather than
a helper in any one file because the searches share nothing else, and
because the alternative was tried: both checks existed twice, with different
messages, and the copies drifted. One refused a negative `selection_limit`
where the other did not, and one made the REV-11 test before the walk where the
other made it inside. Both gaps were found by audits, one release apart.

`examples.py` is fixed data and carries no obligations. It is inside the
package because the maps in it may be distributed. The one that may not is in
`tests/data.py`, which the source archive excludes.

## Main Objects

```
PolynomialMap  ←──uses──  VariableFactory  ←──holds──  ReductionContext
        │
        ├── ElementaryFactor ──► ElementaryAutomorphism ──┐
        │                                                 │
        └── LinearFactor ──► LinearAutomorphism ──┐       │
                                                  │       │
                                            LinearStep  BCWStep
                                            TranslationStep
                                            DescentStep
                                                  │       │
                                                  └───┬───┘
                                                      │
                                                   Step (protocol)
                                                      │
                            ┌─────────────────────┼
                      UnipotentStep       HomogenizationStep
                      CompressionStep     SymmetricLiftStep
                                                      │
                              Reduction  ←──carries──  Collision
```

Eight step types, and `DescentStep` is the one milestone 0.7 added; the diagram
omitted it until `0.7.0rc7`, which is what an audit of `0.7.0rc6` found against
this page and the head of `linear.py` at once.

The four types on the lower branch satisfy the protocol and are built from
nothing on the upper one. They are not compositions of automorphisms at all,
which is why the diagram forks: `LinearStep`, `BCWStep` and `DescentStep` are
made of the factors above them -- `DescentStep` conjugates by two
`ElementaryAutomorphism` -- and the others are made of a formula.

`VariableFactory` stands beside this hierarchy rather than in it. It is a
naming policy, not a mathematical object, and every level that extends a map
passes one down. `ReductionContext` checks that a factory keeps the promises
its protocol makes, across a whole chain.

`Collision` also stands beside the hierarchy. It holds no map, because the same
points are a collision of every map that identifies them, and a reduction
verifies them against each map of a chain in turn.

---

## PolynomialMap

Represents a polynomial map

    F : Kⁿ → Kⁿ

Version 0.1 intentionally models polynomial endomorphisms.

Future versions may generalize this to arbitrary polynomial maps

    Kⁿ → Kᵐ.

Responsibilities:

- evaluation
- simultaneous composition
- Jacobian matrix
- Jacobian determinant
- degree and order
- displacement `F - X` and filtration degree
- stable extension

### Public boundary

The constructor accepts

- a tuple or iterable of SymPy `Symbol` objects,
- a tuple or iterable of polynomial SymPy `Expr` objects.

The public properties `variables`, `components`, `matrix`, `jacobian()` and
`determinant()` expose immutable SymPy objects suitable for inspection,
printing, testing and LaTeX output.

Two members cross into the sparse representation rather than staying at the
expression boundary, and are public because internal algorithms and callers
building on them need the fast path: `ring` and `to_polynomials()`. Both are
covered by the cloning rule below.

`docs/api.md` is the reference for the whole surface; its examples are
executed by the test suite.

The package ships a `py.typed` marker. Without it the annotations stop at
the project boundary: a consumer running mypy sees every member of `kellermap`
as `Any`, however strictly the project checks itself. Members typed in
terms of SymPy stay `Any` downstream regardless, since SymPy ships no
type information.

### The ring is cloned, not shared

`PolyRing` is not a value object. Its `gens` are `PolyElement` instances and
therefore mutable dicts, and SymPy reads them in `from_expr` and `ring_new`.
A map that handed out its internal ring would let a caller change what it
computes: `F.ring.gens[0].clear()` altered `F.displacement()` while
`F.components` still reported the original map.

Every value object therefore clones the ring it is given and never hands out
the one it computes with. Four paths carry it:

- `from_ring()` clones the caller's ring and rebinds the components onto the
  clone,
- `ring` returns a further clone,
- `to_polynomials()` binds its copies to that clone, since a `PolyElement`
  carries a reference to its ring,
- `extend()` passes the clone to the variable factory.

The clone is built fresh on every access to `ring`, and once per call to
`to_polynomials()`. Caching it would defeat the purpose: all callers would
share one clone, and the first to mutate it would corrupt what every later
caller sees. Cloning costs microseconds even in dimension 17.

Cloning covers the coefficient domain, recursively. A composite domain owns
mutable generators just as a ring does, and domains nest — `QQ[X3][S]` carries
such state at two levels. Sharing the domain left the ring consulting a
caller's object: after `caller_domain.gens[0].clear()` the supposedly isolated
ring converted `T*u` to `0`. Coefficients are rebound onto the cloned domain,
since a `PolyElement` or `FracElement` carries a reference to its own ring or
field.

The same nesting matters for naming. `reserved_names()` walks the whole domain
chain, not just its top level: over `QQ[X3][S]`, reading `domain.symbols` alone
finds `S` and misses `X3` — enough for a stable extension to hand out a
coordinate named `X3` and collapse it with the parameter. `validate_ring()`
rejects that collision up front, which SymPy itself only does for the top
level.

Both constructors run that check. The expression constructor did not, and
`sring` will place a symbol that is already a generator into the coefficient
domain as well when it appears with different assumptions — same name,
different objects. The result was a map that looked valid, printed one glyph
for two things in `components`, and failed only later in `extend()`.

Cloning must not go through `PolyRing.clone()`. That method is memoised by
SymPy's `cacheit`, and cloning a ring that is *itself* a clone returns the
same object. Isolation built on it does nothing for any map produced by
`from_ring()` — which is every result of `compose()` and `extend()` — while
still passing a test that only exercises the expression constructor.
`clone_ring()` constructs a `PolyRing` directly instead.

Rebinding likewise cannot go through `PolyElement.set_ring()`, which
short-circuits on value-equal rings and returns the original. `copy_polynomial()`
takes the target ring and rebuilds through `from_terms()`.

The clones are value-equal, so they compose, compare and coerce
interchangeably with the internal ring, and remain usable as arguments to
`from_ring()`, `ElementaryFactor` and a `VariableFactory`.

### Matrices

`matrix` and `jacobian()` return `sp.ImmutableMatrix`. For `matrix` this is
load-bearing rather than decorative: the property is cached, so a mutable
matrix would let a caller alter the value of every subsequent evaluation
while `components` still reported the original map. `sp.Matrix(F.matrix)`
gives a mutable copy where one is wanted.

Generators must have pairwise distinct *names*, not merely be distinct
symbols. Two `Symbol` objects with different assumptions compare unequal but
print identically, and `PolyRing` accepts both, yielding two generators that
no expression can tell apart. Both constructors reject this.

### Internal representation

Internally a map stores

```
PolyRing
private tuple[PolyElement, ...]
```

The ring is constructed with the map variables as generators. Every other
symbol occurring in a component belongs to the coefficient domain. Thus an
indeterminate `T` in `MA_n(k[T])`, or a symbolic coefficient, does not
contribute to degree or order.

A parameter of the coefficient domain has to be a symbol, and all of them have
distinct names, MAP-5. SymPy would allow `pi` or `sin(t)` as a parameter. A
map with such a coefficient is held over `EX`, whose elements are expressions.
The domain below the parameters is one of a list, for the same reason.
Otherwise the ring and the expressions could describe two different maps.

`EX` divides by every expression that SymPy does not see to be zero. So over `EX`
nothing is taken for a unit, and nothing is taken to have a value, unless
`kellermap.canonical` shows it with numbers put in for the parameters. COL-9 asks
this of a collision, STEP-6 of a step, RED-9 of a chain, FMT-13 of a certificate,
and FAC-1 of a pivot.

`PolyElement` inherits from `dict` and is mutable, and so is a coefficient
that is itself a `PolyElement` — over `k[T]` the copy must therefore descend
recursively, not stop at the top level. Therefore:

- coordinate polynomials remain private,
- the expression-level constructor copies its internal polynomials,
- `from_ring()` copies all supplied polynomials,
- `to_polynomials()` returns defensive copies.

This preserves the value semantics of the frozen `PolynomialMap` class.

### Composition

For maps over the same ring, composition uses the simultaneous multivariate
substitution implemented by `PolyElement.compose()`.
Over a domain with zero divisors it is a sum of products of polynomials instead,
because that method stops at a product of coefficients that is zero.

If two maps have the same generators but different coefficient domains, both are
first moved to a common `PolyRing`. Its domain is built from the two domains,
MAP-6, and not from the expressions of the coefficients, which do not show a
characteristic. Two domains without a common one are refused. The usual reduction
pipeline should keep all related maps in one ring so that this fallback remains
exceptional.

### Jacobian and determinant

Partial derivatives are computed directly on sparse `PolyElement` objects.
The public Jacobian is converted to an expression-valued SymPy matrix only at
the output boundary.

The determinant must not be computed by first expanding a general
expression-valued matrix. Two strategies operate on the sparse representation.

`carrier_indices()` reports the coordinates spanning a unipotent block of the
Jacobian: those with `dF_i/dX_i = 1` whose mutual dependencies are acyclic.
Stable extensions, elementary automorphisms and BCW-reduced maps produce this
shape by construction. Writing the Jacobian as

    | A  B |
    | C  D |,      D = I + L,  L nilpotent

gives `det J = det(D) det(A - B D^-1 C) = det(A - B D^-1 C)`, so an `n x n`
determinant becomes one of size `n - len(carrier)`. Only `D^-1 C` is formed,
through the Neumann series `sum_k (-L)^k C`, never `D^-1` itself. In dimension
17 this takes the determinant computation from roughly a minute to under ten
milliseconds; an elementary automorphism is unipotent throughout, so its
determinant is one by structure rather than by expansion.

Unipotence is decided on the dependency graph rather than by taking powers,
and it is verified rather than inherited. Termination of the Neumann series is
not evidence for it: with an empty head block the series terminates whatever
`L` is, and the empty Schur complement would then report determinant one for
an arbitrary map.

Otherwise a `DomainMatrix` over the polynomial-ring domain computes the
determinant. That path remains the reference against which the optimized one
is cross-checked.

### Degree and order

Degree and order are obtained directly from exponent tuples in the sparse
monomial support:

- `degree()` is the largest total degree,
- `order()` is the smallest occurring total degree,
- the zero map has degree `0` and order `math.inf`.

Neither is preserved by stable extension. The added coordinates `X_{n+i}` are
monomials of degree exactly one, so for `m > 0`

    deg(F^[m]) = max(deg F, 1),      ord(F^[m]) = min(ord F, 1).

What survives is the displacement: `F^[m] - X` differs from `F - X` by zero
components only, so its degree and order — and therefore the filtration
degree — are unchanged. That is the invariant BCW actually relies on, and the
one a reduction step must record.

---

## ElementaryAutomorphism

Two objects, because `EA_n(k)` is a group and its generators are not closed
under composition.

`ElementaryFactor` is a generator, in the sense of BCW p. 304: `F` in
`MA_n(k)` is elementary if for some `j` the difference `F_i - X_i` vanishes
for `i != j` and is independent of `X_j` for `i = j`. So

    X_j  |-->  X_j + P,      P free of X_j,

with no coefficient on `X_j`. The paper draws the inverse straight from the
definition, `(F^-1)_i - X_i = -(F_i - X_i)`:

    X_j  |-->  X_j - P,

where `P` survives the substitution unchanged precisely because it does not
involve `X_j`. The condition on `P` is enforced at construction.

A scaling `X_j |-> a X_j + P` with `a != 1` is a polynomial automorphism but
not an elementary one: its displacement `(a - 1) X_j` depends on `X_j`.
Admitting it would put elements of determinant other than one into
`EA_n(k)` — and the argument that a reduction step preserves the Jacobian
determinant rests on every element of `EA_n(k)` having determinant one.
Scalings belong to the linear part, which Proposition (1.1) separates; if
they are needed they get their own type rather than a parameter here.

`ElementaryAutomorphism` is an element of `EA_n(k)`, stored as the ordered
product `f_1 o ... o f_k` of the factors that build it, with the empty product
as the identity. Composition concatenates, inversion reverses and inverts.
Proposition (3.1) needs this: its `G` is a single factor, its `H` is a product
of two.

Responsibilities:

- evaluation
- inverse
- composition
- conversion to `PolynomialMap`
- filtration level, since the proposition places its factors in `EA^1` or
  `EA^0` and a step must record which

Every factor uses the `PolyRing` context of the maps it acts on; mismatches
are rejected rather than coerced.

### The factorization is kept

The product is not multiplied out. Two different factorizations of the same
automorphism are different objects and compare unequal, even though their
`PolynomialMap`s agree. This is deliberate. "Invertible" is a claim; "here are
the generators and their inverses" is a proof, and a certificate has to
exhibit the factorization it used.

### What is structural and what is not

The Jacobian determinant of a factor is one, and hence so is that of any
product: the Jacobian is the identity except for row `j`, whose off-diagonal
entries are the partials of `P` and whose diagonal entry is one. This is a
theorem, not a computation, and it is what allows `BCWStep.verify()` to check
determinants at every step.

The filtration level is *not* structural. Factors in `EA^0` can multiply to
something in `EA^1`: `X_1 |-> X_1 + X_2` composed with `X_1 |-> X_1 - X_2` is
the identity, which lies in every `EA^d`. `MA^d` being a submonoid gives a
lower bound only, so `ElementaryAutomorphism.filtration_degree()` forms the
map.

### Applying a factor

`apply_to()` composes a factor with a map on the left. Only one coordinate
changes, so one polynomial composition suffices where a full map composition
would perform `n`. This is the reason the class exists rather than everything
being a `PolynomialMap`, and it is checked against `PolynomialMap.compose()`
in the tests.

---

## Filtration

Bass–Connell–Wright filter the monoid by the order of the displacement:

    F ∈ MA^d_n(k)   ⟺   ord(F - X) > d

and put

    EA^d_n(k) = EA_n(k) ∩ MA^d_n(k).

The distinction is not cosmetic. Proposition (3.1) places `G` and `H` in
`EA^1` during degree reduction, but only in `EA^0` once `H` is allowed to make
`F'` linear in each variable, because the factorization `aM = PQ` may then
produce a linear `P`. Section 4 correspondingly uses `G(T), H(T)` in
`EA^0_2n(k[T])`.

A reduction step must therefore record which filtration level it establishes,
not merely that its elementary factors are invertible.

`PolynomialMap` exposes this as

```
order()
displacement()
filtration_degree()
is_in_MA(d)
```

where `filtration_degree()` is `ord(F - X) - 1`, so that the identity lies in
every `MA^d`.

---

## The linear part

The normalization of Chapter II, Proposition (1.1) needs an element of
`GL_n(k)`,
and only some Gauss operations are elementary in the sense of the paper. A
transvection `X_i ↦ X_i + a X_j` is: `a X_j` is free of `X_i`, and
`Transvection.as_elementary_factor()` hands it to `elementary.py` unchanged, in
`EA^0` rather than `EA^1`. A transposition and a dilation are not — a dilation
displaces `X_i` by `(a - 1) X_i`, which involves `X_i`, and a transposition
moves two coordinates and has determinant `-1`.

The shortest argument needs no factorization at all: every element of
`EA_n(k)` has determinant one, and the transformation normalizing Alpöge's map
has determinant `-1/2`. That is why the linear part gets its own type rather
than a scaling parameter on `ElementaryFactor`, and why `LinearStep` is the
only kind of step permitted to change the Jacobian determinant.

`LinearAutomorphism` mirrors `ElementaryAutomorphism` throughout: ordered
product, factorization kept rather than multiplied out, composition by
concatenation, inversion by reversal, determinant as a product of factor
determinants without forming a matrix.

`is_elementary` on a product is sufficient, not characteristic. Two equal
transpositions multiply to the identity, which lies in `EA_n(k)` although
neither factor does. The property reports on the factorization that was
supplied. A certificate can check that without forming any matrix.

Dilations need their coefficient to be a unit. A map read off a paper over `ZZ`
passes through `over_field()` where its linear part has a determinant that is
not a unit, and not otherwise: a unimodular linear part factors over `ZZ`
itself, which is FAC-1. Where the widening is needed it stays a visible step,
because two maps over different coefficient domains are different objects here
and the arithmetic must not widen one quietly.

---

## Looking for a step sequence

Three walks, and they have almost nothing in common beyond what they return.
Two of them are given a target and differ in the direction they take it from;
the third is given none. This said "two directions" until 0.5 added the third,
and an audit read it after the paragraph above already listed all three.

`search(source, target, pool)` walks from the source. It has to be told what a
fresh coordinate may carry, because nothing in the source says: the pool is
read off the target's carriers, and SEA-8 and SEA-13 bound how far a factor may
depart from it. Its cost is that a value the target no longer carries -- a
coordinate some later step rewrote -- makes the chain inexpressible rather than
merely unfound, which is a failure that looks exactly like an empty space.

`peel(source, target)` walks from the target and is told nothing else. A step
that introduces `X_u` leaves it in exactly two components, its own and the
residue of the one it acted on, so a coordinate occurring anywhere else was
read by a later step and cannot be the last introduced. That is REV-2, and it
is the whole reason the direction is cheap: six candidates for the last step of
the published nineteen-dimensional map against the hundred and forty the
forward enumerator offers. The factors fall out of the arithmetic instead of
being supplied, and so does the coefficient, which is fixed by a linear
condition rather than searched.

A peel is not a certificate. What it produces is a structure: target, slots,
dropped coordinates and a constant, all named rather than indexed. The chain is
rebuilt forwards with `BCWStep.build`, verified, and only then a `Reduction`.
That the two agree is checked and not assumed, which is REV-5 and the reason
peeling could be added without touching what a certificate means.

`reduce_to_degree3(source)` is told neither a target nor a pool. With no
displacement to divide it splits a leading monomial instead, which UNT-1
describes, and that is a narrower rule than either of the other two follow: a
step `peel` can take need not be one this enumerator offers. The chain it walks
into is decided by the order of UNT-10 and bounded by the measure of UNT-3,
which is what makes an exhausted space a statement rather than a report about a
budget.

Peeling reaches the published nineteen-dimensional map in eighteen examined
maps; the forward search does not reach it under any setting tried, and SEA-14
says which chains are outside it in principle. Both targeted directions are
bounded by
rules that are decisions rather than facts, and every one of those rules is
named in `contracts.md` so that a failure can be attributed to one.

## Certificates

A step certifies one identity between two maps. `Step` is a protocol rather
than a base class — a step is anything that can say what it starts from, what
it reaches, how it got there, and how to carry a collision across, and nothing
has to inherit to qualify.

Seven kinds exist, and until milestone 0.6 they were all of one shape. The
three that were there first compose automorphisms. `LinearStep` composes an
element of `GL_n(k)` on the left, `TranslationStep` a shift, and `BCWStep` is
one application of Proposition (3.1): with `H = (…, X_u + P, X_v + Q)` and
`G = (…, X_i - coefficient * X_u X_v, …)`, where the classical case of the
paper is `coefficient = 1` and BCW-11 admits any non-zero constant of the
coefficient domain,

    F' = G ∘ F^[m] ∘ H.

`G` and `H` are *derived* from the index and the two factor slots by that
formula, and are never stored beside them. Storing both a factorization and
the automorphisms built from it would allow the two to disagree, and the
identity check would then compare one of them against the other.

`UnipotentStep` is of that shape too: it is Section 4's second step, `G(1) ∘
F^[n] ∘ H(1)`, and what is new about it is that the two factors are computed
from the source rather than chosen, so nothing about it is searched for.

The other three broke three assumptions this page used to make, one each, and
each is a property some steps have and no longer all.

`HomogenizationStep` is not a composition. There is nothing to factor: the
target is `(X + N_(1)T² + N_(2)T + N_(3), T)`, which is not conjugate to the
source and does not have its dimension. What relates the two is a slice at
`T = 1`, so what is exhibited is the formula, and `transport` runs forward
only. The three steps written before it carry a collision both ways, because an
automorphism is invertible; the symmetric lift after it does not either.

`CompressionStep` lowers the dimension, restricting to the subspace a collision
generates. Its target shares no generator with its source, so RC-4 covers all
of them rather than an added half; `build` needs a collision as well as a
source, since a different collision generates a different subspace; and
`transport` may refuse a collision that genuinely holds for the source, when
its points leave that subspace.

`SymmetricLiftStep` changes the coefficient domain, adjoining `i`. Every other
step keeps it, and `guards.settled` uses equality of domains as an invariant no
chain of `BCWStep` crosses. Its target is also the gradient of a form it
exhibits, which is a stronger object than a Keller map and is the point of
having it.

None of that changes what a `Step` is. The protocol asks what a step starts
from, what it reaches, how it got there and how to carry a collision, and
nothing in STEP-1 to STEP-6 asks a target to extend its source or to keep its
domain. Seven types satisfy it and a `Reduction` holds them in one chain.

### Factor slots

A step is given two slots, and each supplies one factor. `Fresh(P, u)`
introduces a new generator `u`, whose component in the target is `u + P`.
`Carried(j)` reuses coordinate `j` of the source, which already has the form
`X_j + P`. `m` is the number of *distinct* fresh variables -- two slots may
name one, in which case the step introduces it once -- so a step introduces
two, one or no generators.

Reusing a coordinate is not in the paper. It is admitted because the identity
holds for every `m`, and because a reduction that reuses carriers reaches a
lower dimension. The seventeen-dimensional reduction of Alpöge's map
introduces `x1²` twice and `x1x2` twice; avoiding both duplications takes it
to dimension 15.

At `m = 0` the step performs no stabilization and `H` is the identity, so it
is not an application of Proposition (3.1). It is the identity that
proposition rests on, which holds for every `m`. An earlier plan gave that
case its own simpler type. The slot form was chosen instead, because
`F' = G ∘ F` alone does not record which product was removed, from which
component, or through which two carriers.

Transport differs in one respect. For `m ≥ 1` at least one slot contributes a
zero at the padded image, so the image is unchanged apart from padding. At
`m = 0` both contributions are real values and the image moves.

Two things are wider than the paper states them, because the reduction of
Alpöge's map to dimension 17 needs both and the identity holds for both. `P·Q`
is any subsum of the target component rather than the factorization of a single
leading monomial — one step removes four monomials of degrees 7, 6, 5 and 4 at
once. And the target component is any component: step seven acts on component
11, which step four introduced.

### Verification raises, and says which obligation failed

`verify()` returns nothing and raises `VerificationError`, carrying the stable
identifier of the obligation from `contracts.md` and, inside a chain, the index
of the step. A boolean would collapse six distinct obligations into one bit,
and the first question anyone asks of a failed certificate is which one failed.

### Provenance

A step records whether its target was supplied or computed by `build()`. For a
supplied target the identity check compares an externally computed map against
the formula and can fail; for a constructed one it compares the implementation
against itself and cannot. That is a self-check, not evidence, and the
distinction has to survive into any review — so `Reduction` propagates the
weaker provenance of its steps rather than averaging it away.

The label is recorded, not given: the public constructor takes no such
argument and always writes `SUPPLIED`, because a target reaching it came from
outside. `build()` is the only route to `CONSTRUCTED`. That guards against
mislabelling by accident and not against deliberate forgery — Python has no
privacy — and it is worth reading it as the former rather than the latter.

Because the label is observable, it is part of the value. Leaving it out of
equality would give equal objects a disagreeing attribute, and a set or cache
could quietly replace a supplied step by a constructed one with the same
target.

The same honesty applies within a step. Some obligations cannot fail on
supplied data at all: the determinant equality follows from the identity
together with every element of `EA_n(k)` having determinant one, and the
exhibited inverses come from the definition. They are retained because they are
cheap on the maps a reduction produces and localize an error to the step that
made it. `contracts.md` says per type which obligations are load-bearing.

---

## Reduction

A chain of steps, and the induction over them.

```
steps: tuple[Step, ...]
```

Verification consists of checking every step and the adjacency of consecutive
maps, and stops there. That the target is a Keller map, or has degree three,
follows from the local certificates; recomputing it would be a second and
independent argument, which is not what a certificate is for. What the chain
reports — degrees, dimensions, filtration level — it reports rather than
constrains.

Nothing requires a step to make progress. Two steps of the reference reduction
leave the degree at seven, because they remove top-degree terms from a
component that is not the deepest one. A certificate certifies correctness;
whether a step makes progress is a question for the search, and
`untargeted.py` is where it is answered.

Transport is what the structure exists for. Each step carries a collision from
its source to its target and verifies it on both sides. A chain that completes
has therefore checked the counterexample at every intermediate map, not only at
the two ends. A degree reduction that loses the collision it started from has
reduced the wrong thing.

---

## Variable Management

Stable extensions introduce fresh generators and therefore create a new
`PolyRing` containing the old generators and the new identity coordinates.
Existing coordinate polynomials are transferred into the enlarged ring without
passing through general expressions.

Naming those generators is isolated in `kellermap.variables` as a

```
VariableFactory
```

a callable taking a ring and a count and returning that many symbols.
`PolynomialMap.extend()` accepts one; omitting it uses
`DEFAULT_VARIABLE_FACTORY`.

### Purity is a correctness requirement

**A factory must be a pure function of its arguments.** Two calls with the
same ring and count must return the same names, and no call may influence a
later one.

This follows from stable extension being a monoid homomorphism,

    (F o G)^[m] = F^[m] o G^[m],

whose two sides reach `extend()` through three separate calls. A factory that
counted upwards would name the sides differently and break the identity
*silently*: both sides remain perfectly valid polynomial maps, so nothing
raises, and only a structural comparison notices.

The requirement is why `IndexedVariableFactory` is a frozen dataclass without
state. It is also the constraint a `ReductionContext` inherits: anything that
must remember something across calls belongs there, and the context is then
responsible for handing the *same* factory to every side of such an identity.

### Extending twice must equal extending once

Stable extension composes,

    (F^[m])^[l] = F^[m+l],

so an extension of size `m` followed by one of size `l` must allocate exactly
the names a single extension of size `m + l` would, in that order. A reduction
stabilizes step by step and must land where one stabilization lands.

This does *not* follow from purity, and the two requirements are stated
separately for that reason. A factory naming its output after the size of the
ring it was handed — `g2_1, g2_2` for a two-generator ring — is pure and never
collides, so `extend()` finds nothing to object to, yet

    (F^[2])^[2] -> g2_1, g2_2, g4_1, g4_2
    F^[4]       -> g2_1, g2_2, g2_3, g2_4.

Names must be drawn from a sequence determined by the ring alone, with the
count deciding only how far along it to walk, never entering the name.

### Naming convention

`IndexedVariableFactory` produces `prefix1, prefix2, ...`, skipping names
already taken. Given no explicit prefix, it reads the convention off the
existing generators: a ring generated by `x1, ..., x17` extends by `x18, x19`,
not by `X18, X19`. A reduction composes many extensions, and a map whose
coordinates follow two competing schemes is needlessly hard to read against
the paper. Generators carrying no such convention — `x, y` — fall back to the
prefix `X`, which is the behaviour that predates the factory.

### Collision avoidance

`reserved_names()` reports the names a fresh generator must not take:
generators of the ring, and symbols of the coefficient domain. An
indeterminate `T` in `MA_n(k[T])` is not a generator, but reusing its name
would still collapse two distinct objects.

Avoiding collisions is the factory's responsibility, and `extend()` rechecks
the result rather than trusting it — count, type, pairwise distinctness, and
disjointness from the reserved names. This is the one validation in the class
that guards against silence rather than against an error: `PolyRing.clone()`
accepts a duplicated generator name and yields a ring in which two coordinates
denote the same generator.

### Scope

`VariableFactory` covers naming and nothing else. `ReductionContext` keeps
names reproducible across a complete reduction sequence, and is deliberately
thin: it names generators, extends rings and maps, and knows nothing about
steps. Which step to take is the search's question, and a context that knew
would be the wrong object to ask.

The context does not trust the factory. Both properties a factory promises are
cheap to check, and both are checked on every call — purity by asking twice and comparing,
composition by allocating `count` names at once and then one at a time. The
reason is the one this section already gives twice: neither failure raises
anywhere downstream. A counting factory and one naming its output after the
size of the ring it was handed both produce perfectly valid polynomial maps,
just not the ones the identity needs.

A step takes its two variables as data rather than taking a context. That is
not only separation of concerns: a supplied certificate has to record the
generators it used, or it could not be checked at all, so the variables belong
to the certificate whether a context produced them or not.

---

## Polynomial Arithmetic Strategy

### One answer to what zero means

Comparisons inside a `PolyRing` need no zero test: the domain canonicalizes on
the way in, so `(T^2 - 1)/(T - 1)` is already `T + 1` before anything looks at
it, and two equal elements are the same object in the same normal form.

`Collision` is the one surface where that does not hold, and it does not hold
on purpose. Its coordinates are points of the coefficient field rather than
polynomials, and pushing them through a domain would tie a collision to one
map — which is precisely what `Collision` avoids by holding no map at all. They
therefore arrive as `Expr` and are compared as `Expr`, and `expand` is the
wrong tool there because it does not clear a denominator.

`kellermap.canonical` holds the one answer. For rational functions it is
`cancel(together(...))`, a decision procedure for that class, and most of the
coefficient domains of this project fall into it. For numbers it does more,
because a collision may lie over a quadratic field, as the one of Gao's map
does over `QQ(sqrt(-23))`. Nested square roots are denested, a square root is
cleared from a denominator, and a number of degree one or two is written as
`a + b sqrt(d)`. That is the form the readers of a certificate file give, so a
collision read back from its file is equal to the one written, as FMT-12 asks.
The module says what the form claims and where it stops. Coordinates are put
into that form as they enter, so equality and hashing stay consistent with
each other.

The paragraph above described the rational functions only until work package
8.3 of milestone 0.10. Work packages 7.3 and 8.2 had extended the normal form
to numbers of quadratic fields, and an audit of `0.10.0rc3` found the page
behind. The remaining
`Expr`-level comparisons in the package — the determinant checks in
`compression.py`, `lift.py` and `guards.settled` — use the same function,
defensively rather than out of need: their values come out of a ring and are
normalized already. Having a second, cheaper answer to the same question is
how the original defect arose.

This paragraph named the pivot tests in `factorize` among them until
`0.7.0rc11`, and an audit of `0.7.0rc10` found that `linear.py` does not
import `canonical` at all. It has not since `0.7.0rc7`, which moved the
elimination into `ring.domain`: "is this entry zero" and "is this entry a
unit" are asked of the domain there, so the question this section is about
does not arise in that file. One answer per question is still the rule; the
answer is the domain's and not this module's.

The third of the three is the one in `guards.settled`, added in `0.4.0rc11`.
It compared with `!=` until `0.4.0rc12`, which produced no wrong answer for
values that come out of a ring, and which was a second answer to the question
this section exists to have one answer to. An audit found it by reading rather
than by testing.


`PolyRing` is the canonical polynomial representation of the project.
`Expr` is not an alternative computational backend; it is an interchange and
presentation format.

The core operations are implemented as follows:

| Operation | PolyRing primitive |
| --- | --- |
| addition and multiplication | `PolyElement` arithmetic |
| simultaneous composition | `PolyElement.compose()` |
| partial derivative | `PolyElement.diff()` |
| degree and order | iteration over exponent tuples |
| homogeneous parts | monomial support filtering |
| Jacobian determinant, unipotent block | Schur complement, Neumann series on `PolyElement` |
| Jacobian determinant, general case | `DomainMatrix` over `PolyRing.to_domain()` |
| conversion to output | `PolyElement.as_expr()` |

Potential future accelerators include python-flint or Singular. They are not
planned as parallel public backends. They may be introduced behind the same
polynomial-ring semantics only if benchmarks demonstrate a compelling need.

---

## Testing Strategy

Testing is divided into four levels.

### Unit tests

Verify individual mathematical objects and backend invariants.

Examples:

- `PolynomialMap`
- `VariableFactory`
- `ElementaryAutomorphism`
- `BCWStep`
- simultaneous composition
- coefficient-domain handling
- defensive copying of mutable `PolyElement` objects
- purity and composition of variable factories, and the validation `extend()`
  performs on them
- rejection of empty input and of malformed rings passed to `from_ring()`
- recursive defensive copying where a coefficient is itself a polynomial

### Cross-representation tests

For small examples, compare PolyRing results with independently computed SymPy
expressions. These tests guard the conversion boundary and the custom
integration with `DomainMatrix`.

### Integration tests

Verify complete reduction sequences and their certificates.

### The SymPy lower bound is semantic, not just API

`sympy>=1.14` is not a matter of a missing method. Up to 1.13, `PolyRing.__new__`
interned its rings in a process-wide `_ring_cache`: two constructions with equal
arguments returned *the same object*, so `clone_ring()` could not produce an
isolated ring at all. The value semantics this project promises — no mutable
object shared with a caller — is unreachable on 1.13, and a compatibility shim
for the also-missing `PolyRing.is_element()` would only move the failure later.

`make test-minimum` resolves to the lowest permitted versions and runs the suite
against them. Without it a declared lower bound is a guess: development happens
against current packages, and `sympy>=1.13` sat in `pyproject.toml` unnoticed
even though test collection failed on it.

### Executable documentation

`docs/api.md` is collected by pytest with `--doctest-glob=*.md`. Every example
in it runs on every `make check`, so the reference cannot describe an API the
library no longer has. It is not a substitute for the unit tests: it covers the
surface a reader meets first, not the edge cases.

### Regression and benchmark tests

Known examples from the literature are preserved to guarantee that future
optimizations never change mathematical correctness.

Nine regression examples are kept, and they fall into three groups: what a
chain starts from, what a chain of `BCWStep` reaches, and what the four stages
of milestone 0.6 reach beyond that.

The small one checks Alpöge's degree-seven map in dimension three by asserting
both its constant Jacobian determinant and an explicit collision. Gao's quartic
in three variables is the second source and is checked the same way.

The second is a cubic Keller map in dimension 17 carrying the same collision.
Since 0.2 it is *derived*: the suite verifies a chain of eight steps from the
small one to it and transports the collision along. Only the last step is
supplied, because the intermediate maps in dimensions 5 to 15 are published
nowhere and writing them out ourselves would put this library's own output
behind a `SUPPLIED` label. The external fact is the endpoint, and a negative
control changes one component, so that the test fails if the check does not
work.

The third is `alpoege15`, this project's own reduction of the same source. It
reuses the two carrier values that the seventeen-dimensional chain introduces
twice, and is derived since 0.3. Its target is supplied by an implementation
that does not use this library, so the check can fail; what the agreement
shows is that two implementations of the same formulas compute the same thing,
not that the result matches a published map.

The fourth is a published cubic map in dimension 19, kept as fixed input. The
source publishes the map and not its factorization, so the ordered sequence of
steps had to be reconstructed, and 0.4 did that: the suite holds a chain of
seventeen `BCWStep` ending at the map exactly, and `peel` finds a second valid
chain of seventeen steps in eighteen examined maps. Its steps reuse carriers,
carry coefficients, and one of them puts a single fresh coordinate in both
slots -- BCW-10, BCW-11 and BCW-12, all three extensions beyond the paper.
`references.md` records who reconstructed what and in which order.

Since 0.5 there are three more at degree three, and they are of a different
kind: `alpoege13` and `alpoege12` are chains a *search* found rather than
chains a person wrote, and `spacerat11` is a published map that `peel` reaches
in six steps. What each of them is evidence for differs and
`docs/provenance.md` says so map by map.

Milestone 0.6 adds `thompson24_homogeneous`, which is at BCW's third stage and
not the first, and the six figures `scripts/measure_pipeline.py` derives
without storing: three cubic homogeneous maps and three quartic gradient forms.
Those are regression examples in the same sense as the rest, since every step
of every one of them is verified on the way, but the suite holds no copy of the
result to compare against. What it compares against is Prellberg's published
twenty-dimensional map, component for component, and the sequence
`2, 4, 11, 20, 20`.

See `docs/references.md` for the sources and `docs/provenance.md` for what the
fixed data rests on.

A separate cubic Keller map in 19 variables is described at
`https://rhicksrad.github.io/jacobian-degree3/`. It arises from a different
reduction of the same degree-seven map -- dimension 19, determinant -2 -- and
serves as a performance reference, not as a regression against the dimension-17
example.

Checks whose runtime is measured in minutes carry the `slow` pytest marker and
are deselected by default. The marker records duration, not a timing threshold,
so the suite stays machine-independent.

Correctness tests and performance benchmarks remain separate: timing thresholds
must not make the unit test suite machine-dependent.

---

## Performance

Performance work follows three rules.

1. Benchmark complete BCW-relevant operations, not isolated micro-operations
   alone.
2. Keep conversion between `Expr` and `PolyElement` outside timed inner loops.
3. Avoid recomputing invariants that follow from verified elementary
   transformations.

The initial benchmark suite measures

- construction from expressions,
- composition,
- Jacobian construction,
- determinant computation,
- degree and order,
- stable extension,
- verification of a complete BCW step.

Results from the former expression implementation are retained as a baseline.
