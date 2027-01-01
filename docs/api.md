# API

Every example below is executed by the test suite. If the library changes and
this page does not, `make check` fails.

`architecture.md` explains *why* things are the way they are; this page says
what they do.

---

## Contents

- [Public surface](#public-surface)
- [PolynomialMap](#polynomialmap)
  - [Construction](#construction)
  - [The expression boundary](#the-expression-boundary)
  - [Degree, order and the filtration](#degree-order-and-the-filtration)
  - [Composition](#composition)
  - [Jacobian and determinant](#jacobian-and-determinant)
  - [The identity](#the-identity)
  - [Stable extension](#stable-extension)
  - [Reordering](#reordering)
- [Example maps](#example-maps)
- [Variable factories](#variable-factories)
- [Elementary automorphisms](#elementary-automorphisms)
- [Linear automorphisms](#linear-automorphisms)
- [Collisions](#collisions)
- [Steps and reductions](#steps-and-reductions)
  - [The translation](#the-translation)
- [The BCW step](#the-bcw-step)
- [The unipotent step](#the-unipotent-step)
- [The homogenization](#the-homogenization)
- [Collision-hull compression](#collision-hull-compression)
- [The symmetric lift](#the-symmetric-lift)
- [The vanishing witness](#the-vanishing-witness)
- [The descent](#the-descent)
- [Certificates in a file](#certificates-in-a-file)
  - [The independent checker](#the-independent-checker)
  - [A LaTeX view](#a-latex-view)
  - [The command line](#the-command-line)
- [Finding candidates](#finding-candidates)
- [Assembling a chain](#assembling-a-chain)
- [Peeling a chain off a target](#peeling-a-chain-off-a-target)
- [Naming across a reduction](#naming-across-a-reduction)
- [Guarantees](#guarantees)
- [Errors](#errors)

---

## Public surface

```python
>>> import kellermap
>>> kellermap.__all__
['DEFAULT_VARIABLE_FACTORY', 'Candidate', 'Certificate', 'Collision', 'CompressionStep', 'DescentStep', 'Dilation', 'ElementaryAutomorphism', 'ElementaryFactor', 'FixedVariableFactory', 'IndexedVariableFactory', 'InvariantError', 'LinearAutomorphism', 'LinearFactor', 'LinearStep', 'PeelOutcome', 'PolynomialMap', 'Provenance', 'Reduction', 'ReductionOutcome', 'ReductionContext', 'SearchOutcome', 'Step', 'SymmetricLiftStep', 'TranslationStep', 'Transposition', 'Transvection', 'Undo', 'VanishingWitness', 'VariableFactory', 'VerificationError', 'anchors', 'collision_hull', 'conjugate', 'diagonal_matching', 'enumerate_candidates', 'lowers_the_weight', 'multi_affine_steps', 'field_ring', 'over_field', 'peel', 'reduce_to_degree3', 'reduce_to_multi_affine', 'remaining_excess', 'remaining_weight', 'reserved_names', 'search', 'to_latex', 'untargeted_candidates']

```

Anything not listed there is internal and may change without notice.

---

## PolynomialMap

A polynomial endomorphism `F : k^n -> k^n`.

### Construction

From SymPy expressions:

```python
>>> import sympy as sp
>>> from kellermap import PolynomialMap
>>> x, y = sp.symbols("x y")
>>> F = PolynomialMap((x, y), (x + y**3, y))
>>> F.dimension
2

```

Or directly from elements of a sparse polynomial ring, which is the fast path
used internally:

```python
>>> from sympy.polys.domains import QQ
>>> from sympy.polys.rings import ring
>>> R, a, b = ring("a,b", QQ)
>>> PolynomialMap.from_ring(R, (a + b**3, b)).components
(a + b**3, b)

```

Symbols that are not among the variables become part of the coefficient
domain. They are coefficients, not coordinates, and do not count towards
degree or order:

```python
>>> T = sp.Symbol("T")
>>> G = PolynomialMap((x, y), (T**5 * x + y, x))
>>> G.ring.domain
ZZ[T]
>>> G.degree()
1

```

A parameter of the coefficient domain is a symbol. A coefficient such as `pi`
or `sin(T)` is held as an expression, over the domain `EX`. `from_ring` refuses
a domain whose parameters are not symbols, MAP-5. It also refuses SymPy's
`FiniteExtension`. An algebraic field such as `QQ.algebraic_field(sp.sqrt(2))`
takes its place:

```python
>>> PolynomialMap((x, y), (x + sp.pi * y**2, y)).ring.domain
EX
>>> S, c = ring("c", QQ[sp.pi])
>>> PolynomialMap.from_ring(S, (c,))
Traceback (most recent call last):
    ...
kellermap.errors.InvariantError: [MAP-5] Every parameter of the coefficient domain must be a SymPy symbol. The domain EX holds coefficients such as pi or sin(t).

```

SymPy can hold an element of an algebraic field that is not reduced, and its
expression is another element then. `from_ring` refuses such a coefficient. A
product in the field is reduced:

```python
>>> K = QQ.cyclotomic_field(2)
>>> K.to_sympy(K.unit), K.to_sympy(K.unit * K.one)
(0, -1)
>>> S, c = ring("c", K)
>>> PolynomialMap.from_ring(S, (S.ground_new(K.unit * K.one) * c,)).components
(-c,)

```

### The expression boundary

`components`, `matrix` and `jacobian()` return SymPy objects for inspection,
printing and LaTeX output. The matrices are immutable.

```python
>>> F.components
(x + y**3, y)
>>> F.matrix.T
Matrix([[x + y**3, y]])
>>> F(sp.Integer(2), sp.Integer(3)).T
Matrix([[29, 3]])

```

`to_polynomials()` returns the sparse representation, as defensive copies:

```python
>>> [str(p) for p in F.to_polynomials()]
['x + y**3', 'y']

```

### Degree, order and the filtration

`degree()` is the largest total degree over all components, `order()` the
smallest. The zero map has degree `0` and order `math.inf`.

```python
>>> F.degree(), F.order()
(3, 1)

```

BCW filter by the order of the displacement `F - X`:

    F in MA^d  <=>  ord(F - X) > d

```python
>>> F.displacement().components
(y**3, 0)
>>> F.filtration_degree()
2
>>> F.is_in_MA(2), F.is_in_MA(3)
(True, False)

```

The identity lies in every `MA^d`:

```python
>>> PolynomialMap((x, y), (x, y)).filtration_degree()
inf

```

### Composition

`F.compose(G)` is `F o G`, substituting simultaneously:

```python
>>> H = PolynomialMap((x, y), (y, x))
>>> F.compose(H).components
(x**3 + y, x)
>>> H.compose(F).components
(y, x + y**3)

```

Both maps must carry the same variables in the same order. Over different
coefficient domains the result is over a domain that holds the coefficients of
both, MAP-6. Integers fit into every domain:

```python
>>> from sympy import GF
>>> S, c = ring("c", GF(5))
>>> shift = PolynomialMap((S.symbols[0],), (S.symbols[0] + 1,))
>>> shift.ring.domain
ZZ
>>> power = PolynomialMap.from_ring(S, (c**5,))
>>> power.compose(shift).components, power.compose(shift).ring.domain
((c**5 + 1,), GF(5))
>>> seven, c = ring("c", GF(7))
>>> power.compose(PolynomialMap.from_ring(seven, (c,)))
Traceback (most recent call last):
    ...
ValueError: No domain is known for the coefficients over GF(5) and over GF(7) together.

```

### Jacobian and determinant

```python
>>> F.jacobian()
Matrix([
[1, 3*y**2],
[0,      1]])
>>> F.determinant()
1

```

The determinant is computed over the sparse ring. Where a subset of the
coordinates spans a unipotent block of the Jacobian — which stable extensions,
elementary automorphisms and BCW-reduced maps always produce — it is obtained
from the Schur complement of that block instead of from an `n x n` expansion.
`carrier_indices` reports the block:

```python
>>> F.carrier_indices
(0, 1)

```

An empty tuple means no such block was found and the general path was used:

```python
>>> PolynomialMap((x, y), (x*y + 1, x - y**2)).carrier_indices
()

```

This is a performance property only; both paths return the same polynomial.

`carrier_indices_for_factors` answers a different question and is the one a
step asks. It reports every coordinate whose displacement is free of its own
variable, BCW-10's third clause, with no acyclicity condition and without
picking a block:

```python
>>> F.carrier_indices_for_factors
(0, 1)

```

The two agree here and need not. Over `GF(2)` they come apart completely:

```python
>>> binary, a, b, c = sp.ring("a,b,c", sp.GF(2))
>>> squares = PolynomialMap.from_ring(binary, (a + a**2, b + b**2, c + c**2))
>>> squares.carrier_indices
(0, 1, 2)
>>> squares.carrier_indices_for_factors
()

```

Every displacement there is a square of its own variable, so the Jacobian is
the identity and the block is the whole map, while no coordinate holds a factor
a step could reuse.

### The identity

`PolynomialMap.identity(variables)` builds the identity on those variables.
Written out, the identity repeats its variable list, and a typo in the second
copy gives a map that is not the identity and still constructs:

```python
>>> PolynomialMap.identity((x, y)).components
(x, y)
>>> PolynomialMap.identity((x, y)).determinant()
1

```

The other spelling, `from_ring(ring, ring.gens)`, repeats nothing and keeps its
ring explicit. It stays as it is.

### Stable extension

`F.extend(m)` appends `m` identity coordinates:

```python
>>> F.extend(2).components
(x + y**3, y, X3, X4)

```

Degree and order are *not* preserved. The new coordinates are monomials of
degree exactly one, so for `m > 0`

    deg(F^[m]) = max(deg F, 1),      ord(F^[m]) = min(ord F, 1).

What survives is the displacement, and therefore the filtration degree:

```python
>>> F.extend(2).filtration_degree() == F.filtration_degree()
True

```

### Reordering

`F.reordered(variables)` lists the same map's coordinates in a different
order. Coordinate `i` of the result carries `variables[i]` and the component
that belonged to that generator, so both lists move together:

```python
>>> F.components
(x + y**3, y)
>>> F.reordered((y, x)).components
(y, x + y**3)

```

Nothing about the map changes, and nothing is certified — there is nothing to
certify. Degree, order, filtration degree and the Jacobian determinant all
survive, and the round trip returns the original:

```python
>>> shuffled = F.reordered((y, x))
>>> (shuffled.degree(), shuffled.determinant()) == (F.degree(), F.determinant())
True
>>> shuffled.reordered((x, y)) == F
True

```

Equality compares the variables as an ordered tuple, so the two presentations
are *not* equal until one of them is rewritten. That is what the method is
for: a chain built step by step lists its generators in the order the steps
introduced them, which need not be the order in which a published map lists
the same generators.

```python
>>> shuffled == F
False

```

Anything that is not a permutation of the map's own variables is refused,
since dropping, adding or substituting a generator would be a different map:

```python
>>> F.reordered((x, x))
Traceback (most recent call last):
    ...
ValueError: The order (x, x) is not a permutation of (x, y).

```

---

## Example maps

`kellermap.examples` holds the Keller maps this repository writes out in more
than one place. Two criteria decide what is there: a map is included if it is
repeated, and if its Jacobian determinant is a non-zero constant. Repeated maps
that are *not* Keller maps stay where they are used, because they are written
the way they are precisely for that reason.

```python
>>> from kellermap import examples, over_field
>>> examples.factorable_shear().components
(x1 + x2**2*x3**2, x2, x3)
>>> examples.alpoege().degree(), examples.alpoege().determinant()
(7, -2)

```

They are functions, so importing `kellermap` builds nothing, and each returns
its map over the domain its coefficients imply. Use `over_field` where the
domain a map is read over does not hold the reciprocals an operation needs --
a dilation by a non-unit, most often. It is not needed merely because a domain
is not a field: a unimodular linear part over `ZZ` normalizes over `ZZ`.

```python
>>> examples.parametric_shear().ring.domain
ZZ[T]
>>> over_field(examples.quadratic_shear()).ring.domain
QQ

```

Some of the maps there are somebody else's mathematics, among them `alpoege`,
`gao_quartic` and `securityqq10`. The docstring of each says where it comes
from and under which licence. `docs/references.md` records the sources, what
each claims, and what agreement with it does and does not establish.

`gao_quartic` is the second, from arXiv:2608.00222, licensed CC BY 4.0. Its
collision is the only one here whose points are not rational:

```python
>>> quartic = examples.gao_quartic()
>>> quartic.degree(), quartic.determinant()
(12, 2)
>>> examples.gao_quartic_collision().image
(0, 1, 1)

```

The name says geometric degree and not dimension. `bcw17` and `alpoege15` are
reductions and their dimension is what tells them apart; the paper carries two
maps in three variables, and the geometric degree is what distinguishes those.

`securityqq10` is the cubic map in ten variables of the keller-zero
repository, licensed MIT. Its source publishes two points with one image, and
`securityqq10_collision` returns those two:

```python
>>> ten = examples.securityqq10()
>>> ten.dimension, ten.degree(), ten.determinant()
(10, 3, -2)
>>> len(examples.securityqq10_collision().points)
2

```

The certificate file `docs/certificates/securityqq10.json` holds three points
at the end of its chain, not two. The chain carries all three of Alpoege's
points from the source. Two of the three it reaches are the two above, with
the coordinates in the order in which the chain introduces them. The third is
computed by this project and is not printed in the source.

---

## Variable factories

`extend()` names its new generators through a `VariableFactory`: any callable
taking a ring and a count and returning that many symbols.

```python
>>> from kellermap import IndexedVariableFactory
>>> F.extend(2, IndexedVariableFactory(prefix="u")).variables
(x, y, u1, u2)

```

Without an explicit prefix the convention is read off the existing
generators, so a numbered map stays numbered:

```python
>>> numbered = PolynomialMap(sp.symbols("x1:4"), sp.symbols("x1:4"))
>>> numbered.extend(2).variables
(x1, x2, x3, x4, x5)

```

`reserved_names()` reports what a factory must avoid — ring generators and
coefficient-domain symbols alike:

```python
>>> from kellermap import reserved_names
>>> sorted(reserved_names(G.ring))
['T', 'x', 'y']

```

A custom factory must satisfy two conditions. Both are checked in the test
suite for the shipped implementations, and neither is verified for yours at
runtime, because a violation produces valid maps that are merely the wrong
ones.

**Purity.** The same ring and count must always give the same names.
Otherwise the monoid identity `(F o G)^[m] = F^[m] o G^[m]`, whose sides reach
`extend()` through three separate calls, silently fails.

**Composition.** Extending by `m` and then by `l` must allocate the names a
single extension by `m + l` would:

```python
>>> F.extend(2).extend(2) == F.extend(4)
True

```

This does not follow from purity. A factory naming its output after the size
of the ring it was handed is pure and never collides, yet gives `g2_1, g2_2,
g4_1, g4_2` where a single call gives `g2_1, ..., g2_4`.

What `extend()` *does* check is the result: count, type, pairwise
distinctness, and collisions.

---

## Elementary automorphisms

`EA_n(k)` is a group; its generators are not closed under composition, so
there are two types.

**`ElementaryFactor`** is a generator in the sense of BCW p. 304: the map
fixing every coordinate but one,

    X_j |-> X_j + P,       P free of X_j.

```python
>>> from kellermap import ElementaryFactor
>>> R, X1, X2, X3, X4 = ring("X1,X2,X3,X4", QQ)
>>> G = ElementaryFactor(R, index=0, polynomial=-X3 * X4)
>>> G.to_polynomial_map().components
(X1 - X3*X4, X2, X3, X4)

```

The inverse is read off the definition rather than solved for:

```python
>>> G.inverse().to_polynomial_map().components
(X1 + X3*X4, X2, X3, X4)

```

**`ElementaryAutomorphism`** is an element of the group, stored as the ordered
product of its factors. Proposition (3.1) needs this: its `G` is one factor,
its `H` is two.

```python
>>> from kellermap import ElementaryAutomorphism
>>> H = ElementaryAutomorphism(
...     [ElementaryFactor(R, 2, X2**2), ElementaryFactor(R, 3, X2**2)]
... )
>>> H.to_polynomial_map().components
(X1, X2, X2**2 + X3, X2**2 + X4)

```

Composition concatenates the factorizations, inversion reverses and inverts:

```python
>>> H.compose(H.inverse()).to_polynomial_map() == PolynomialMap.from_ring(R, R.gens)
True

```

`apply_to()` composes with a map on the left. A factor moves one coordinate,
so this performs one polynomial composition where a full map composition would
perform `n`:

```python
>>> target = PolynomialMap.from_ring(R, (X1 + X2**2, X2, X3, X4))
>>> G.apply_to(target) == G.to_polynomial_map().compose(target)
True

```

The determinant is one, structurally, for every factor and every product:

```python
>>> G.determinant(), H.determinant()
(1, 1)

```

The filtration level is not structural. Two factors in `EA^0` can multiply to
something deeper, so `filtration_degree()` forms the map:

```python
>>> up = ElementaryFactor(R, 0, X2)
>>> down = ElementaryFactor(R, 0, -X2)
>>> up.filtration_degree(), down.filtration_degree()
(0, 0)
>>> ElementaryAutomorphism([up, down]).filtration_degree()
inf

```

Two different factorizations of the same automorphism are different objects.
The factorization is the certificate:

```python
>>> cancelling = ElementaryAutomorphism([G, G.inverse()])
>>> empty = ElementaryAutomorphism.identity()
>>> cancelling.to_polynomial_map() == empty.to_polynomial_map(R)
True
>>> cancelling == empty
False

```

---

## Linear automorphisms

The transformation of BCW Chapter II, Proposition (1.1), as an ordered product
of Gauss
operations. Three generators, and which of them are elementary in the sense of
the paper is the reason the module exists.

A transvection is elementary and can be handed to `EA_n(k)` unchanged:

```python
>>> from kellermap import Transvection, Transposition, Dilation
>>> shear = Transvection(R, 0, 1, 3)
>>> shear.is_elementary
True
>>> shear.as_elementary_factor().polynomial
3*X2
>>> shear.as_elementary_factor().filtration_degree()
0

```

A transposition and a dilation are not. A dilation displaces `X_i` by
`(a - 1) X_i`, which involves `X_i`; a transposition moves two coordinates and
has determinant `-1`:

```python
>>> Transposition(R, 0, 1).is_elementary, Transposition(R, 0, 1).determinant()
(False, -1)
>>> Dilation(R, 0, 2).is_elementary, Dilation(R, 0, 2).determinant()
(False, 2)

```

`factorize()` runs Gauss-Jordan elimination and keeps the row operations. The
product of the factors is the matrix again:

```python
>>> from kellermap import LinearAutomorphism
>>> matrix = sp.diag(sp.Matrix([[0, 2], [1, 0]]), 1, 1)
>>> L = LinearAutomorphism.factorize(R, matrix)
>>> L.factors
(Transposition(first=0, second=1), Dilation(index=1, coefficient=2))
>>> sp.Matrix(L.matrix()) == matrix
True
>>> L.determinant()
-2

```

The determinant is the product of the factor determinants, so no matrix is
formed to obtain it. `apply_to()` composes on the left, which recombines the
components without substituting anything:

```python
>>> square = PolynomialMap.from_ring(R, (X1 + X2**2, X2, X3, X4))
>>> L.apply_to(square).components
(2*X2, X1 + X2**2, X3, X4)

```

Dilations need their coefficient to be a unit, which over `ZZ` means `1` or
`-1`. That does not put every map over `ZZ` through `over_field()`: a
unimodular matrix factors there without widening anything, because the
elimination brings the column to a unit pivot rather than dividing by the
first entry it finds.

```python
>>> import sympy as sp
>>> from kellermap import LinearAutomorphism, over_field
>>> integral = PolynomialMap((x, y), (x + y**2, y))
>>> unimodular = LinearAutomorphism.factorize(
...     integral.ring, sp.Matrix([[2, 1], [1, 1]])
... )
>>> sp.Matrix(unimodular.matrix(integral.ring)) == sp.Matrix([[2, 1], [1, 1]])
True

```

Over `EX` a coefficient has to be shown to be a unit, FAC-1. SymPy does not see
that `b` is zero here:

```python
>>> P = PolynomialMap((x, y), (x + sp.pi * y**2, y)).ring
>>> Dilation(P, 0, sp.pi).inverse().coefficient
1/pi
>>> b = sp.sin(1)**2 + sp.cos(1)**2 - 1
>>> Dilation(P, 0, b)
Traceback (most recent call last):
    ...
ValueError: The coefficient -1 + cos(1)**2 + sin(1)**2 of a dilation is not shown to be a unit: no choice of its parameters is found at which it has a value other than zero. See FAC-1.

```

For the same reason `verify()` of a step over `EX` asks that its maps and its
data have values, STEP-6, and a `Reduction` asks it of all its steps together,
RED-9. A `Certificate` asks it of the chain and its collisions together, FMT-13.

This page said until `0.7.0rc11` that a map read off a paper over `ZZ` has to
be widened first. That was true of `0.7.0rc8` and false of `0.7.0rc9`, which
implemented the unimodular case; an audit of `0.7.0rc10` found the page still
saying it. Widening is for a coefficient that is genuinely not a unit, such as
a determinant of `2`, and it stays a deliberate step rather than something the
arithmetic does quietly:

```python
>>> integral.ring.domain, over_field(integral).ring.domain
(ZZ, QQ)

```

Two factorizations of one matrix are different objects, exactly as for
`ElementaryAutomorphism`: the factorization is the certificate.

---

## Collisions

Several distinct points sharing one image. For a Keller map this is the whole
point: it is what makes the map a counterexample rather than merely a
candidate.

```python
>>> from kellermap import Collision
>>> square = PolynomialMap((x, y), (x**2, y))
>>> collision = Collision.at(square, ((1, 0), (-1, 0)))
>>> collision.image
(1, 0)
>>> len(collision), collision.dimension
(2, 2)

```

`Collision.at()` evaluates the map at the first point and verifies the result
before returning it, so it cannot manufacture a collision out of points that
do not collide. Where the image is a claim rather than a consequence, state it
and check it:

```python
>>> Collision(((1, 0), (-1, 0)), (1, 0)).verify(square) is None
True

```

`verify()` returns nothing and raises `VerificationError` on failure, carrying
the identifier of the obligation from `docs/contracts.md` that failed:

```python
>>> from kellermap import VerificationError
>>> try:
...     Collision(((1, 0), (-1, 0)), (0, 0)).verify(square)
... except VerificationError as failure:
...     failure.obligation
'COL-3'

```

Distinct points are a constructor invariant rather than an obligation, and
distinctness is decided by value:

```python
>>> Collision(((sp.Rational(1, 2), 0), (sp.Rational(2, 4), 0)), (0, 0))
Traceback (most recent call last):
    ...
kellermap.errors.InvariantError: [COL-4] Points 0 and 1 are equal; a collision needs distinct points.

```

The refusal is an `InvariantError`. It is a `ValueError`, so code that caught
one before still catches it, and it names the obligation that the constructor
enforces:

```python
>>> from kellermap import InvariantError
>>> try:
...     Collision(((1, 0), (1, 0)), (0, 0))
... except ValueError as refusal:
...     isinstance(refusal, InvariantError), refusal.obligation
(True, 'COL-4')

```

A collision is a claim of exact equality, so its coordinates are exact, COL-8.
The map `x + 10^20` is injective, and evaluated in floating point it sends
`0.25` and `0.5` to the same number. The constructor refuses a `Float`:

```python
>>> shift = PolynomialMap((x,), (x + 10**20,))
>>> Collision.at(shift, ((0.25,), (0.5,)))
Traceback (most recent call last):
    ...
kellermap.errors.InvariantError: [COL-8] Coordinate 0.250000000000000 holds a floating-point number. A collision is a claim of exact equality; write the coordinate exactly, for instance as a Rational.

```

Written exactly, the two points are refused for what they are:

```python
>>> try:
...     Collision.at(shift, ((sp.Rational(1, 4),), (sp.Rational(1, 2),)))
... except VerificationError as failure:
...     failure.obligation
'COL-3'

```

A collision holds no map, because a reduction carries it from one map to the
next. Two operations move it. Appending coordinates is what a stabilizing step
needs:

```python
>>> collision.extended(((2, 3), (-2, 3)), (0, 0)).points[0]
(1, 0, 2, 3)

```

Replacing the image is what composing a map on the left does, since left
composition leaves every preimage where it was:

```python
>>> collision.with_image((4, 0)).verify(PolynomialMap((x, y), (4 * x**2, y)))

```

Equality treats the points as a set. Listing them in another order is the same
certificate:

```python
>>> Collision(((-1, 0), (1, 0)), (1, 0)) == collision
True

```

A collision is stated over characteristic zero only, COL-7, and that is checked
against the map rather than against the points. Over `GF(2)` the map `X + X^2`
really does send `0` and `1` to the same place, and `verify` declines to
certify it:

```python
>>> binary, u = sp.ring("u", sp.GF(2))
>>> artin_schreier = PolynomialMap.from_ring(binary, (u + u**2,))
>>> artin_schreier(sp.Integer(0)) == artin_schreier(sp.Integer(1))
True
>>> Collision.at(artin_schreier, ((0,), (1,)))
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [COL-7] The coefficient domain is GF(2), of characteristic 2. A collision holds its points as expressions and decides their distinctness there, which is a characteristic-zero notion, so this type is stated over characteristic zero only.

```

The points themselves stay a legitimate `Collision`, because the map is not
part of one. It is stating them against *that* map that COL-7 refuses:

```python
>>> over_the_rationals = PolynomialMap((x, y), (x**2, y))
>>> Collision(((1, 0), (-1, 0)), (1, 0)).verify(over_the_rationals) is None
True

```

`docs/contracts.md` gives the reason under COL-7: distinctness is decided in
the normal form of `kellermap.canonical`, which carries no characteristic, so
deciding the image in the coefficient domain and the points outside it would
let two spellings of one point pass as two points.

---

## Steps and reductions

A step certifies one identity between two maps. `Reduction` chains steps and
verifies the joins between them. `LinearStep` is the kind that composes an
element of `GL_n(k)` on the left, which is what BCW Chapter II, Proposition
(1.1) does.

```python
>>> from kellermap import LinearStep, Reduction, over_field
>>> keller = over_field(PolynomialMap((x, y), (x + y**2, y)))
>>> step = LinearStep.normalize(keller)
>>> step.transformation.factors
()
>>> step.verify() is None
True

```

`normalize()` builds the transformation from `J(F)(0)` and marks the step as
claiming to be the normalization, which turns on LIN-6: the transformation has
to be the inverse of the linear part, and the target has to reach `MA^1`.

A step records where its target came from. When the step computed it, the
identity check compares the implementation against itself and cannot fail,
which is weaker evidence and is recorded as such:

```python
>>> from kellermap import Provenance
>>> step.provenance is Provenance.CONSTRUCTED
True
>>> supplied = LinearStep(keller, step.target, step.transformation)
>>> supplied.provenance is Provenance.SUPPLIED
True

```

The public constructor takes no `provenance` argument: a target reaching it
came from outside, and `build()` is the only route to a constructed step. The
label is therefore part of the value, and two steps that disagree about it are
not equal even with the same target:

```python
>>> supplied == step
False

```

`Reduction` verifies each step and each join, and a failure names the step it
came from:

```python
>>> chain = Reduction([step])
>>> chain.verify() is None
True
>>> chain.dimensions(), chain.degrees()
((2, 2), (2, 2))

```

A chain carries a collision from its source to its target, verifying it at
every intermediate map rather than only at the ends:

```python
>>> from kellermap import Collision
>>> square = over_field(PolynomialMap((x, y), (x**2, y)))
>>> flip = LinearStep.build(
...     square, LinearAutomorphism([Transposition(square.ring, 0, 1)])
... )
>>> Reduction([flip]).transport(Collision.at(square, ((1, 0), (-1, 0)))).image
(0, 1)

```

Left composition leaves every preimage where it was and moves only the image.

### The translation

Proposition (1.1) splits `F` as `(X + F(0)) ∘ F_(1) ∘ F'`, so the linear
normalization is the *second* factor. A map that does not fix the origin has
to lose the first one before `LinearStep.normalize` will look at it:

```python
>>> from kellermap import TranslationStep
>>> moved = over_field(PolynomialMap((x, y), (x + y**2 + 1, y + 2)))
>>> LinearStep.normalize(moved)
Traceback (most recent call last):
    ...
ValueError: The map does not fix the origin, so the linear normalization is not the first step: Proposition (1.1) splits F as (X + F(0)) o F_(1) o F', and the translation (X - F(0)) has to come off first. Use TranslationStep.normalize on this map and normalize its target.

```

`TranslationStep.normalize` takes `F(0)` off, and the two steps chain:

```python
>>> shifted = TranslationStep.normalize(moved)
>>> shifted.shift
(1, 2)
>>> shifted.target == keller
True
>>> Reduction([shifted, LinearStep.normalize(shifted.target)]).verify() is None
True

```

A translation is elementary in the sense of the paper, and the step exhibits
the factorization rather than asserting invertibility:

```python
>>> [(factor.index, factor.polynomial) for factor in shifted.translation.factors]
[(0, -1), (1, -2)]

```

It lies in no `EA^d` for `d ≥ 0` all the same, because it leaves `MA^0`. The
degree `-1` belongs to the transformation; what the *step* reports is the `EA`
bound it establishes for its target, and a translation establishes none:

```python
>>> shifted.translation.filtration_degree()
-1
>>> shifted.filtration_level
inf

```

That is the difference that keeps `Reduction.filtration_level()` meaningful:
the level describes the target of the chain, and the translation is a
statement about its source.

---

## The BCW step

Proposition (3.1): two new dimensions, one factorization removed. It lives in
the subpackage, because it is the one object here that is specific to the
paper.

```python
>>> from kellermap.bcw import BCWStep, Fresh
>>> x1, x2, x3, x4, x5 = sp.symbols("x1 x2 x3 x4 x5")
>>> quartic = over_field(
...     PolynomialMap((x1, x2, x3), (x1 + x2**2 * x3**2, x2, x3))
... )
>>> step = BCWStep.build(quartic, 0, Fresh(x2**2, x4), Fresh(x3**2, x5))
>>> step.target.components
(x1 - x2**2*x5 - x3**2*x4 - x4*x5, x2, x3, x2**2 + x4, x3**2 + x5)
>>> step.verify() is None
True

```

`G` and `H` are derived from the index and the two factor slots. They are never
supplied separately, because storing both descriptions would allow them to
disagree:

```python
>>> step.H.factors[0].polynomial, step.H.factors[1].polynomial
(x2**2, x3**2)
>>> step.G.factors[0].polynomial
-x4*x5

```

The declared filtration level is checked rather than inferred. Proposition
(3.1) admits `EA^0` where the factorization has to be linear, and whether a
step leaves `MA^1` is a fact the certificate records:

```python
>>> linear = over_field(PolynomialMap((x1, x2, x3), (x1 + x2 * x3, x2, x3)))
>>> BCWStep.build(
...     linear, 0, Fresh(x2, x4), Fresh(x3, x5), filtration_level=1
... ).verify()
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [BCW-6] H does not lie in EA^1; it reaches EA^0.

```

`P` and `Q` are converted into the source's ring and stored there, so a factor
that is not a polynomial over it is refused at construction rather than failing
later. Parameters of the coefficient domain are not coordinates and are
admitted:

```python
>>> T = sp.Symbol("T")
>>> parametric = PolynomialMap((x1, x2, x3), (x1 + T * x2**2 * x3**2, x2, x3))
>>> parametric.ring.domain
ZZ[T]
>>> BCWStep.build(parametric, 0, Fresh(T * x2**2, x4), Fresh(x3**2, x5)).P
T*x2**2
>>> BCWStep.build(parametric, 0, Fresh(1 / x2, x4), Fresh(x3**2, x5))
Traceback (most recent call last):
    ...
kellermap.errors.InvariantError: [BCW-3] P must be a polynomial over the coefficient domain ZZ[T] in the variables ('x1', 'x2', 'x3'); got 1/x2.

```

A slot may also reuse a coordinate that already carries the factor. The step
then introduces fewer generators, and `m` reports how many:

```python
>>> from kellermap.bcw import Carried
>>> carrying = over_field(
...     PolynomialMap((x1, x2, x3, x4), (x1 + x2**2 * x3**2, x2, x3, x2**2 + x4))
... )
>>> reused = BCWStep.build(carrying, 0, Carried(3), Fresh(x3**2, x5))
>>> reused.m, reused.P, reused.Q
(1, x2**2, x3**2)
>>> reused.target.dimension
5
>>> reused.verify() is None
True

```

With both slots reused the step introduces nothing at all, `H` is the identity,
and the step is `F' = G ∘ F`. The coordinate a slot reuses must actually carry
its factor, which is BCW-10:

```python
>>> twisted = over_field(
...     PolynomialMap((x1, x2, x3, x4), (x1, x2, x3, x4 * x2 + x4))
... )
>>> BCWStep.build(twisted, 0, Carried(3), Fresh(x3, x5)).verify()
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [BCW-10] Slot 0 reuses coordinate 3, but component 3 of the source is not x4 plus something free of it.

```

A step carries a collision by filling the fresh coordinates with `-P(a)` and
`-Q(a)`, leaving the image padded with zeros:

```python
>>> square = over_field(PolynomialMap((x1, x2, x3), (x1**2, x2, x3)))
>>> carried = BCWStep.build(
...     square, 0, Fresh(x2**2, x4), Fresh(x3**2, x5)
... ).transport(
...     Collision.at(square, ((1, 2, 3), (-1, 2, 3)))
... )
>>> carried.points[0], carried.image
((1, 2, 3, -4, -9), (1, 2, 3, 0, 0))

```

A reused slot appends no coordinate, since the step adds no generator for it.
It does affect the image: `G` reduces the target component by the product of
the two slot values there, and a fresh slot contributes zero. So the image
moves only when both slots are reused:

```python
>>> both = over_field(PolynomialMap(
...     (x1, x2, x3, x4, x5), (x1**2, x2, x3, x2**2 + x4, x3**2 + x5)
... ))
>>> pair = Collision(((1, 2, 3, 0, 0), (-1, 2, 3, 0, 0)), (1, 2, 3, 4, 9))
>>> moved = BCWStep.build(both, 0, Carried(3), Carried(4)).transport(pair)
>>> moved.points == pair.points
True
>>> moved.image
(-35, 2, 3, 4, 9)

```

The first coordinate moved from `1` to `1 - 4 * 9`.

---

## The unipotent step

The second step of the Reduction Theorem, Section 4. It doubles the dimension
and makes the Jacobian of the displacement nilpotent. Given `F = X + F_(2) +
F_(3)`, the target is `(X + F_(2) + Y, Y - F_(3))`:

```python
>>> from kellermap.bcw import UnipotentStep
>>> cubic = over_field(
...     PolynomialMap((x1, x2, x3), (x1 + x2**2 * x3, x2, x3))
... )
>>> lift = UnipotentStep.build(cubic)
>>> lift.variables
(x4, x5, x6)
>>> lift.target.components
(x1 + x4, x2 + x5, x3 + x6, -x2**2*x3 + x4, x5, x6)
>>> lift.verify() is None
True

```

There is nothing to choose here. `BCWStep` takes a component and two factors,
`LinearStep` a matrix, `TranslationStep` a shift, `CompressionStep` a
collision; given a source, this one is determined up to the names of the fresh
generators, and `build` is the ordinary route rather than the convenient one.
The homogenization and the symmetric lift are determined too.

`G` and `H` are derived from the source, one factor per component each:

```python
>>> [factor.polynomial for factor in lift.G.factors]
[x4, x5, x6]
>>> [factor.polynomial for factor in lift.H.factors]
[-x2**2*x3, 0, 0]

```

Three obligations constrain the *source*, so `build` cannot make them true and
a constructed step still fails to verify. The map has to lie in `MA^1`, which
is where `LinearStep.normalize` comes in:

```python
>>> linear = over_field(PolynomialMap((x1, x2), (x1 + x2, x2)))
>>> linear.is_in_MA(1)
False
>>> UnipotentStep.build(linear).verify()
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [UNI-2] The source is not in MA^1: its displacement has order 1. Section 4 starts from a map whose displacement has order at least two; LinearStep.normalize produces one.

```

The target leaves `MA^1` itself: its displacement has the linear part `(Y, 0)`.
A step that follows may not assume otherwise, and the step declines to be
applied twice:

```python
>>> lift.target.is_in_MA(1)
False
>>> lift.filtration_level
0

```

A collision is carried by lifting each point with the cubic part of the
displacement. `H` displaces `Y` by `-F_(3)`, so its inverse displaces it by
`+F_(3)`, and the sign is opposite to the BCW step's:

```python
>>> square = over_field(
...     PolynomialMap((x1, x2, x3), (x1**2 + x2**3, x2, x3))
... )
>>> pair = Collision(((1, 2, 3), (-1, 2, 3)), (9, 2, 3))
>>> moved = UnipotentStep.build(square).transport(pair)
>>> moved.points
((1, 2, 3, 8, 0, 0), (-1, 2, 3, 8, 0, 0))
>>> moved.image
(9, 2, 3, 0, 0, 0)

```

That source is not a Keller map and `verify` would refuse it. `transport` does
not: it checks the incoming collision against the source and the outgoing one
against the target, and neither needs the step to apply.

---

## The homogenization

The third step of the Reduction Theorem. It adds one variable and lifts each
part of the displacement by the power of `T` its own degree is short of, so the
result is cubic homogeneous:

```python
>>> from kellermap.bcw import HomogenizationStep
>>> shear = over_field(
...     PolynomialMap((x1, x2), (x1 + x2 + x2**2, x2))
... )
>>> homogenized = HomogenizationStep.build(shear)
>>> homogenized.variable
x3
>>> homogenized.target.components
(x1 + x2**2*x3 + x2*x3**2, x2, x3)
>>> homogenized.verify() is None
True

```

The linear part is lifted by `T**2` and the quadratic one by `T`. `parts`
reports what the formula read, in the order `N_(1)`, `N_(2)`, `N_(3)`:

```python
>>> homogenized.parts
((x2, 0), (x2**2, 0), (0, 0))

```

This step is not a composition, so there is no `EA` level to declare and
`filtration_level` is `math.inf`. What relates the two maps is a slice: setting
`T = 1` returns the source. The target is in `MA^2`, where the unipotent step
before it leaves `MA^1` altogether:

```python
>>> homogenized.filtration_level
inf
>>> homogenized.target.filtration_degree()
2

```

The source has to have nilpotent Jacobian, and being a Keller map is not
enough. `(2*x1, x2/2)` has determinant one and a displacement whose Jacobian is
`diag(1, -1/2)`:

```python
>>> HomogenizationStep.build(
...     over_field(PolynomialMap((x1, x2), (2 * x1, x2 / 2)))
... ).verify()
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [HOM-3] det(I + T J(N)) is -x3**2/2 + x3/2 + 1 and not one, so the displacement of the source does not have nilpotent Jacobian. The second step of Section 4 is what produces one; a Keller source is not enough, because the target's Jacobian is a scaled substitution of this one.

```

A collision moves to the slice `T = 1`. The appended coordinate is one and not
zero, unlike the two steps that append one at all: at `T = 0` only `N_(3)`
survives, and that slice is a different map.

```python
>>> square = over_field(PolynomialMap((x1, x2), (x1**2 + x2**3, x2)))
>>> pair = Collision(((1, 2), (-1, 2)), (9, 2))
>>> moved = HomogenizationStep.build(square).transport(pair)
>>> moved.points
((1, 2, 1), (-1, 2, 1))
>>> moved.image
(9, 2, 1)

```

---

## Collision-hull compression

The smallest subspace containing a collision and invariant under a homogeneous
displacement, and the restriction to it. This is the one step that *lowers* the
dimension, and the one whose target shares no generator with its source.

`collision_hull` runs the iteration and reports the dimensions it passed
through:

```python
>>> from kellermap import CompressionStep, collision_hull
>>> thompson = over_field(examples.thompson24_homogeneous())
>>> pair = examples.thompson24_homogeneous_collision()
>>> basis, dimensions = collision_hull(thompson, pair)
>>> dimensions
(2, 4, 11, 20, 20)
>>> len(basis)
20

```

Those are the figures Theorem 1 of arXiv:2608.12543v2 states for this map. The
basis comes back in reduced row echelon form, which is not a formality: an
unreduced basis spans the same subspace and gives a much denser restriction.

`build` needs the collision as well as the source, since a different collision
generates a different hull. It is the only step type that does:

```python
>>> step = CompressionStep.build(thompson, pair)
>>> step.source.dimension, step.target.dimension
(24, 20)
>>> step.verify() is None
True
>>> step.filtration_level
inf

```

A collision is carried by expressing its points in the basis. A collision whose
points leave the subspace is refused rather than answered, which no other
transport in this library does:

```python
>>> moved = step.transport(pair)
>>> moved.dimension
20
>>> fold = over_field(PolynomialMap((x1, x2, x3), (x1 + x1**2, x2, x3)))
>>> on_the_axis = Collision(((0, 0, 0), (-1, 0, 0)), (0, 0, 0))
>>> line = CompressionStep.build(fold, on_the_axis)
>>> line.transport(Collision(((0, 1, 0), (-1, 1, 0)), (0, 1, 0)))
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [CHC-9] The point 0 of the collision is not in the subspace the step restricts to, so it has no coordinates there. A step compresses along the collision it was built from.

```

That last source is not a Keller map, so `verify` would refuse it; `transport`
does not need CHC-4.

---

## The symmetric lift

The gradient form of a homogeneous Keller map, over `k(i)`. It doubles the
dimension and exhibits a form `P` of one degree more, whose gradient the target
is:

```python
>>> from kellermap import SymmetricLiftStep
>>> cubic = over_field(
...     PolynomialMap((x1, x2, x3), (x1 + x2**3, x2, x3))
... )
>>> step = SymmetricLiftStep.build(cubic)
>>> step.source.dimension, step.target.dimension
(3, 6)
>>> step.form
I*x5**3*x7 - 3*x5**2*x7*x8 - 3*I*x5*x7*x8**2 + x7*x8**3
>>> step.verify() is None
True

```

`P` is quartic where the displacement is cubic, and the target is again cubic.
The coefficient domain gains `i`, which no other step in this library does:

```python
>>> step.source.ring.domain, step.target.ring.domain
(QQ, QQ_I)
>>> step.filtration_level
inf

```

That the target is `id - grad(P)` is what makes it a gradient map, and it is
checked rather than claimed:

```python
>>> import sympy as sp
>>> gradient = tuple(
...     sp.expand(v - sp.diff(step.form, v)) for v in step.variables
... )
>>> gradient == tuple(sp.expand(c) for c in step.target.components)
True

```

A collision is lifted as a pair, and the two points are treated differently:
one goes to `(p, 0)` and the other to `(q + rho, i rho)`. Which is which the
step decides, since a `Collision` compares its points as a set and a caller has
no order to express. Which *two* it does not decide, so a collision of more
than two points is refused:

```python
>>> fold = over_field(PolynomialMap((x1,), (x1 + x1**2,)))
>>> pair = Collision(((0,), (-1,)), (0,))
>>> SymmetricLiftStep.build(fold).transport(pair).points
((0, 0), (-2, -I))
>>> three = over_field(PolynomialMap((x1, x2), (x1 + x1**2, x2 + x2**2)))
>>> SymmetricLiftStep.build(three).transport(
...     Collision(((0, 0), (-1, 0), (0, -1)), (0, 0))
... )
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [SYM-9] The lift carries a pair and this collision has 3 points. Which two are lifted changes the result, so the step does not choose them; narrow the collision before lifting it.

```

`verify` does not compute the determinant of the target. It follows from the
identity and the source, and at the dimensions this construction reaches it is
not affordable; SYM-7 carries the measurement.

---

## The vanishing witness

A lift together with a collision of its gradient map. By Theorem 3, part 4, of
arXiv:2608.12543v3 the form `P` of such a lift is a counterexample to Zhao's
Vanishing Conjecture when the source is cubic. `verify` checks the lift, the
collision, the hypothesis `Delta^m(P^m) = 0` up to a depth, and
`Delta(P^2) != 0`:

```python
>>> from kellermap import VanishingWitness
>>> collided = examples.thompson24_homogeneous_collision()
>>> compressed = CompressionStep.build(thompson, collided)
>>> lifted = SymmetricLiftStep.build(compressed.target)
>>> witness = VanishingWitness(
...     lifted, lifted.transport(compressed.transport(collided))
... )
>>> witness.depth, lifted.target.dimension
(2, 40)
>>> witness.verify() is None
True
>>> witness.form == lifted.form
True

```

The conclusion, `Delta^m(P^(m+1)) != 0` for infinitely many `m`, is VAN-5. It
follows from the collision through the theorem and is not computed. Small `m`
would not decide it. A non-zero value at any `m` above `(3^(n-1) - 3) / 2`
would suffice, and the first integer above that bound has nineteen digits here.

The depth is two unless the caller asks for more. Depth three needs `P^3`,
which has more than three million monomials here. A depth above the number of
variables checks nothing more, by Zhao's Theorem 4.3, and is refused:

```python
>>> VanishingWitness(lifted, witness.collision, depth=41)
Traceback (most recent call last):
    ...
kellermap.errors.InvariantError: [VAN-3] The depth is 41. VAN-3 checks Delta^m(P^m) = 0 for m from one to the depth, so a depth below one checks nothing, and above the 40 variables of the lift it checks nothing that depth 40 does not (Zhao, Theorem 4.3).

```

The conjecture is about quartics, so a lift of a quadratic source is refused,
although it verifies as a lift:

```python
>>> square = over_field(PolynomialMap((x1, x2), (x1 + x2**2, x2)))
>>> quadratic = SymmetricLiftStep.build(square)
>>> quadratic.verify() is None
True
>>> points = Collision(((0, 0, 0, 0), (1, 0, 0, 0)), (0, 0, 0, 0))
>>> VanishingWitness(quadratic, points).verify()
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [VAN-1] The source of the lift has degree 2, so the form has degree 3. Part 4 of Theorem 3 and Zhao's conjecture are about the quartic a cubic source gives.

```

The two points are not a collision of anything, and they need not be: VAN-1 is
checked before VAN-2.

---

## The descent

`DescentStep(source, index, left, right)` deletes a coordinate that two
elementary changes have made triangular. The conjugate is
`left . source . right`; when its `index`-th component displaces that variable
by something free of it, and no other component mentions it, the target is what
is left.

The two changes come from the caller. There is no `build` here, so the
provenance is always `SUPPLIED`, and searching for the pair is a separate
question.

```python
>>> from kellermap import DescentStep, ElementaryAutomorphism, ElementaryFactor
>>> x, y, z = sp.symbols("x y z")
>>> plain = PolynomialMap((x, y, z), (x + y**2, y, z + x * y))
>>> completion = ElementaryAutomorphism(
...     (ElementaryFactor(plain.ring, 0, -z**2),)
... )
>>> source = completion.inverse().apply_to(plain)
>>> source.components[0]
x**2*y**2 + 2*x*y*z + x + y**2 + z**2
>>> step = DescentStep(source, 2, left=completion)
>>> step.verify() is None
True
>>> step.target.components
(x + y**2, y)
>>> step.variables, step.tail()
((x, y), x*y)

```

The tail is offered because the deletion is what throws it away: the target
alone does not determine it, and rebuilding the source needs it.

Without the completion the same source fails, and the message names the
coordinate and the component that still mentions it:

```python
>>> DescentStep(source, 2).verify()
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [DSC-3] Component 0 of the conjugate mentions z, the coordinate this step deletes. Deleting it would leave a component referring to a generator the target does not have.

```

A collision goes through, with its points undone by `right` and the deleted
coordinate dropped. The points stay distinct because the deleted component is
the variable plus a tail free of it.

---

## Certificates in a file

`Certificate(chain, collisions, witness)` holds a chain, collisions attached
to its maps by position, and a witness. `dumps` writes it as the JSON text of
FMT-1 to FMT-12 in `docs/contracts.md`, and `loads` reads it back. Position
`0` is the source of the chain and position `i + 1` the target of step `i`.

```python
>>> from kellermap import Certificate
>>> from kellermap.bcw import BCWStep, Carried, Fresh
>>> x, y, u = sp.symbols("x y u")
>>> source = PolynomialMap((x, y), (x**2 + y**2, y))
>>> step = BCWStep.build(source, 0, Fresh(y, u), Carried(1), filtration_level=0)
>>> collision = Collision.at(source, ((1, 0), (-1, 0)))
>>> certificate = Certificate(
...     Reduction((step,)), ((0, collision), (1, step.transport(collision)))
... )
>>> text = certificate.dumps()
>>> back = Certificate.loads(text)
>>> back.verify() is None
True
>>> back.maps[1].components
(-u*y + x**2, y, u + y)
>>> back.maps == certificate.maps, back.dumps() == text
(True, True)

```

A step read from a file is `SUPPLIED`, whatever wrote it. Its identity then
compares a target from outside the library with the formula, so verifying a
chain read back is a check that can fail:

```python
>>> step.provenance is Provenance.CONSTRUCTED
True
>>> back.steps[0].provenance is Provenance.SUPPLIED
True

```

A file that breaks a rule of the format is refused with the obligation and the
place in the file:

```python
>>> Certificate.loads(text.replace('"version":1', '"version":2'))
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [FMT-1] in file Version 2 is not 1.

```

The text depends only on what the certificate holds, so a certificate and the
one read back from its file give the same bytes. The repository keeps such
files only under `docs/certificates/`: the maps of two chains here have no
licence, and `docs/contracts.md` says under "Files and
the licence rule" which files may stand in the tree.

### The independent checker

`kellermap_check` reads the same file without `kellermap`, CHK-1 to CHK-8 in
`docs/contracts.md`. It is installed with the library and imports nothing from
it. `check` returns a report whose verdict is `VERIFIED` when every check that
applies was made and passed:

```python
>>> import kellermap_check
>>> report = kellermap_check.check(text)
>>> report.verdict
'VERIFIED'
>>> dict(report.checked)["step 0"]
('BCW-4', 'BCW-6', 'BCW-10', 'BCW-11', 'BCW-2', 'BCW-1')
>>> report.claims[0]
'step 0 (BCWStep) takes map 0 to map 1'

```

The report also says what the file does not claim. No step of this file
checks that its first map is a Keller map, so the report says so:

```python
>>> report.not_claimed
('that map 0 is a Keller map: no step of this file checks its source for it there (RED-3)',)

```

A check left out with `skip` makes the verdict `INCOMPLETE`, which is not an
acceptance. A file the checker refuses raises `Refusal` with the obligation and
the place:

```python
>>> kellermap_check.check(text, {"BCW-1"}).verdict
'INCOMPLETE'
>>> kellermap_check.check(text.replace('"version":1', '"version":2'))
Traceback (most recent call last):
    ...
kellermap_check._report.Refusal: [FMT-1] in file version 2 is not 1

```

From the command line it is `python -m kellermap_check FILE`, with `--skip ID`
for each check to leave out. The exit status is 0 for `VERIFIED`, 1 for a
refusal, 2 for a file that cannot be opened or a wrong call, and 3 for
`INCOMPLETE`.

### A LaTeX view

`to_latex(text)` returns a LaTeX document that shows what a file holds: every
map, every step with its parameters, every collision, the witness, and what
the checker's report says. TEX-1 to TEX-6 in `docs/contracts.md` state it. It
checks the file with `kellermap_check` first and makes a view only of a file
the checker verifies:

```python
>>> from kellermap import to_latex
>>> view = to_latex(text)
>>> print("\n".join(view.splitlines()[:3]))
% A view of a kellermap certificate file that kellermap_check verified.
\documentclass{article}
\begin{document}
>>> print([line for line in view.splitlines() if line.startswith("\\noindent")][2])
\noindent$F_{0} = x^{2} - y u$

```

The document needs no package, and `pdflatex` compiles it. With
`standalone=False` the result is the body only, to be read into another
document with `\input`. A file the checker refuses has no view:

```python
>>> to_latex(text.replace('"version":1', '"version":2'))
Traceback (most recent call last):
    ...
kellermap.errors.VerificationError: [FMT-1] in file version 2 is not 1

```

The view checks nothing itself. The file is the certificate, and the view is a
way to read it. It holds the values of the maps in the file, so the repository
keeps no view, for the reason it keeps no file.

### The command line

The program `kellermap` has two commands, and CLI-1 to CLI-4 in
`docs/contracts.md` state them. `kellermap verify FILE` is the checker under
another name: the same output and the same exit status as
`python -m kellermap_check FILE`. `kellermap latex FILE` writes the view, to
the standard output or with `--output OUT` to a file, and with `--body` the
body only. `python -m kellermap` is the same program, and `main` is the
function both call:

```python
>>> import shutil, tempfile
>>> from pathlib import Path
>>> from kellermap.cli import main
>>> folder = Path(tempfile.mkdtemp())
>>> file, view = str(folder / "chain.json"), folder / "chain.tex"
>>> _ = Path(file).write_text(text)
>>> main(["latex", file, "--output", str(view)])
0
>>> view.read_text().splitlines()[0]
'% A view of a kellermap certificate file that kellermap_check verified.'
>>> main(["verify", file])  # doctest: +ELLIPSIS
VERIFIED .../chain.json
...
0
>>> shutil.rmtree(folder)

```

A refused file exits with 1 and writes no view. A file that cannot be read, an
output that cannot be written, and a wrong call exit with 2.

---

## Finding candidates

`enumerate_candidates(source, pool)` lists the steps Proposition (3.1) could
take at a map. It verifies nothing: a `Candidate` is a proposal, and it becomes
evidence only by being built and verified.

The `pool` bounds the search. It holds the polynomials a fresh coordinate may
carry, and one factor of every candidate comes from it; the other is obtained
by dividing the component and is free.

```python
>>> from kellermap import Candidate, enumerate_candidates
>>> from kellermap.bcw import Carried
>>> flat = PolynomialMap((x, y), (x + x**2 * y**3, y))
>>> found = enumerate_candidates(flat, [x * y])
>>> [(c.index, c.values(flat)) for c in found]
[(0, (x*y, x*y**2))]

```

The candidate says: remove `x**2 * y**3` from component 0, splitting it as
`(x y) * (x y^2)`. Its slots are still nameless, because by SEA-3 the names
come from outside:

```python
>>> candidate = found[0]
>>> candidate.m
2
>>> candidate.factors(sp.symbols("u v"))
(Fresh(polynomial=x*y, variable=u), Fresh(polynomial=x*y**2, variable=v))

```

The `EA` level is derived rather than chosen. `H` displaces the fresh
coordinates by the factors, so its filtration degree is one below the smallest
order among them:

```python
>>> candidate.filtration_level(flat)
1

```

A factor a coordinate already carries costs no dimension, so carriers are
offered as anchors whether or not the pool is empty, and a `Carried` slot is
preferred to a fresh one supplying the same factor:

```python
>>> carried = PolynomialMap((x, y), (x + x**2 * y**3, y + x**2))
>>> carried.carrier_indices
(1,)
>>> [(c.index, c.left, c.right, c.m) for c in enumerate_candidates(carried, [])]
[(0, Carried(index=1), y**3, 1)]

```

`Candidate.shared` asks for BCW-12's saving: two fresh slots that are to take
one coordinate between them rather than two. It is an intent and not a
consequence of the two values being equal, so `enumerate_candidates` leaves it
off — SEA-14 gives the forward space distinct fresh coordinates:

```python
>>> square = PolynomialMap((x, y), (x + x**2 * y**2, y))
>>> separate = Candidate(0, x*y, x*y)
>>> separate.shared, separate.shares_one_generator, separate.m
(False, False, 2)
>>> asked = Candidate(0, x*y, x*y, shared=True)
>>> asked.shares_one_generator, asked.m
(True, 1)

```

Whether the two slots really do carry one value is decided in the ring, by
`BCWStep` under BCW-12, and a candidate that asks to share slots which do not
agree is refused there. `untargeted_candidates` sets the flag exactly where the
saving applies, which is where the leading monomial is a square:

```python
>>> from kellermap import untargeted_candidates
>>> [(c.shared, c.m) for c in untargeted_candidates(square)]
[(False, 2), (True, 1)]

```

## Searching without a target

`enumerate_candidates` divides a displacement, so it needs a target. Without
one, Proposition (3.1) supplies the rule instead: take a monomial of top degree
and write it as a product of two proper parts. `untargeted_candidates` offers
those, and `docs/contracts.md` states what the family may claim under UNT-1 to
UNT-12.

```python
>>> from kellermap import untargeted_candidates, remaining_weight
>>> quintic = PolynomialMap((x, y), (x + 7 * x**3 * y**2, y))
>>> candidates = untargeted_candidates(quintic)
>>> [(candidate.index, candidate.coefficient, candidate.m) for candidate in candidates]
[(0, 7, 2), (0, 7, 2), (0, 7, 2)]

```

The coefficient is in the candidate because the two parts are monic and it has
to go somewhere. `enumerate_candidates` leaves it at one, which SEA-14 states.

`remaining_weight` is the measure that bounds such a search: the sum of
`3 ** (deg M - 3)` over the monomials of degree at least four. It is zero
exactly at degree three, which is the reduction target, and the enumerator
offers nothing there.

```python
>>> remaining_weight(quintic)
9
>>> from kellermap import examples
>>> remaining_weight(examples.bcw17())
0
>>> untargeted_candidates(examples.bcw17())
()

```

Every step has to lower it. For a step that introduces a generator that follows
from Proposition (3.1); for a step that introduces none it is a rule this
project states, and UNT-3 says which is which.

`reduce_to_degree3` walks that space. It takes a source and no target, stops where
the enumerator runs out, and reports what it saw:

```python
>>> from kellermap import LinearStep, over_field, reduce_to_degree3
>>> normalized = LinearStep.normalize(over_field(examples.alpoege())).target
>>> outcome = reduce_to_degree3(normalized, budget=2000)
>>> outcome.reduction.target.degree(), len(outcome.reduction.steps)
(3, 7)
>>> outcome.reduction.target.dimension
13
>>> outcome.exhausted
False

```

`exhausted` is `False` on a chain that was found, as it is for `search` and
`peel`: a walk that stops at the first chain did not see the space to the end.

Depth first, and the candidates are ordered by what a step removes, UNT-10.
Seven steps into dimension 13, where the chains computed by hand take eight
into 15 and eight into 17. What that shows and what it does not is on the
contract page; `scripts/reconstruct_alpoege13.py` recomputes the chain without
this library.

`untargeted_candidates` offers 22 candidates at that map, in the order its own
enumeration fixes. The order of UNT-10 is on the steps, because how much a step
removes is not known before the step exists:

```python
>>> from kellermap import remaining_weight, untargeted_candidates
>>> from kellermap.context import ReductionContext
>>> from kellermap.untargeted import ordered_steps
>>> len(untargeted_candidates(normalized))
22
>>> first = ordered_steps(normalized, ReductionContext())[0]
>>> remaining_weight(normalized) - remaining_weight(first.target)
102

```

An order discards nothing, UNT-11. Every candidate that lowers the measure is
still offered, and a different order would find a longer chain rather than
none. That is what separates ordering from pruning, and it is why the two are
separate packages.

A source that already has degree three is a non-answer, like equal endpoints
under REV-11:

```python
>>> outcome = reduce_to_degree3(examples.bcw17(), budget=5)
>>> outcome.reduction is None, outcome.examined, outcome.exhausted
(True, 0, True)

```

That is UNT-5, the base case of Proposition (3.1)'s induction: nothing to
reduce, so nothing to build. A caller who wants to tell it from a search that
found nothing asks the source for its degree, which is cheaper than the search.

### The multi-affine walk

`reduce_to_multi_affine` starts where `reduce_to_degree3` stops. Theorem 2.1(b)
asks for a normal form that is cubic homogeneous, linear in every variable
except `T` and quadratic only in `T`. The last two are what this walk and the
homogenization together supply, and UNT-12 states it.

`remaining_excess` is its measure: the sum of `3 ** excess(M)` over the
monomials of the displacement that square a variable, where the excess is the
total degree less the number of variables in the monomial. It is zero exactly
when the map is multi-affine, which holds at any base above zero. A base below
three is refused for the other reason: a step puts at most two squaring terms
in place of one, each with an excess one lower, so the measure falls only while
`base ** e > 2 * base ** (e - 1)`.

```python
>>> from kellermap import reduce_to_multi_affine, remaining_excess
>>> cube = over_field(PolynomialMap((x, y), (x + y**3, y)))
>>> remaining_excess(cube)
9
>>> outcome = reduce_to_multi_affine(cube)
>>> remaining_excess(outcome.reduction.target)
0
>>> outcome.reduction.target.degree(), outcome.reduction.target.determinant()
(3, 1)
>>> outcome.reduction.verify() is None
True

```

The count of squared monomials would not serve as the measure. The first step
on `y**3` replaces one squared monomial by two, so the count rises where the
measure falls:

```python
>>> from kellermap.context import ReductionContext
>>> from kellermap.untargeted import multi_affine_steps
>>> from kellermap.bcw.grading import squared_terms
>>> first = multi_affine_steps(cube, ReductionContext())[0].target
>>> len(squared_terms(cube)), len(squared_terms(first))
(1, 2)
>>> remaining_excess(cube), remaining_excess(first)
(9, 6)

```

A source that is already multi-affine is the base case, as degree three is for
`reduce_to_degree3`, and a source above degree three is refused by name rather
than reduced:

```python
>>> outcome = reduce_to_multi_affine(first.__class__(
...     (x, y), (x + x * y, y)))
>>> outcome.reduction is None, outcome.examined, outcome.exhausted
(True, 0, True)
>>> reduce_to_multi_affine(quintic)
Traceback (most recent call last):
    ...
ValueError: The source has degree 5. The normal form of Theorem 2.1(b) is cubic as well as multi-affine, and reduce_to_degree3 is the walk that lowers a degree.

```

---

## Assembling a chain

`search(source, target, pool)` looks for a chain of `BCWStep` from one map to
another. `pool` maps the name of a fresh generator to the value it carries in
the target; the search decides which step introduces which name.

```python
>>> from kellermap import search, conjugate
>>> u, v = sp.symbols("u v")
>>> start = over_field(PolynomialMap((x, y), (x + x**2 * y**3, y)))
>>> finish = BCWStep.build(start, 0, Fresh(x*y, u), Fresh(x*y**2, v), 1).target
>>> outcome = search(start, finish, {u: x * y, v: x * y**2})
>>> outcome.reduction.verify() is None
True
>>> outcome.reduction.target == finish
True

```

The search verifies nothing by itself. Its chain is `CONSTRUCTED` throughout,
so what carries weight is that the endpoint matches a map the library did not
compute, and that comparison is plain equality after reordering.

The pool bounds what it can reach. A target in other coordinates *is* reachable
in principle — the family of steps is closed under conjugation by a diagonal —
but the chain that reaches it carries other coefficients and other factor
values, and both come from the pool here:

```python
>>> flipped = conjugate(finish, (1, 1, 1, -1))
>>> search(start, flipped, {u: x * y, v: x * y**2}).reduction is None
True

```

Peeling solves for them instead, and reaches such a target exactly.

Finding nothing is not a proof that nothing exists, and `exhausted` says
whether even the space the search covers was seen to the end:

```python
>>> search(start, finish, {u: x * y, v: x * y**2}, budget=1).exhausted
False

```

### The coefficient ring

An exhausted space is worth what the space is worth. `over` names the
coefficient ring to search, and the outcome carries it either way:

```python
>>> from kellermap import peel
>>> search(start, finish, {u: x * y, v: x * y**2}, over=sp.QQ).domain
QQ
>>> peel(finish, finish.extend(1)).domain
QQ

```

Omitted, `over` is the ring of the source, which is what both functions used
before it existed. Given, an argument over another ring is a contradiction
rather than a narrower search, and it is reported where the call is made:

```python
>>> from kellermap import VerificationError
>>> try:
...     search(start, finish, {u: x * y, v: x * y**2}, over=sp.ZZ)
... except VerificationError as failure:
...     print(failure.obligation, "|", failure.message)
DOM-2 | the source lies over QQ, and the search was asked for ZZ

```

A pool value whose coefficients lie outside the ring is refused whether or not
`over` was named, because such a value describes nothing at all. Until 0.5 it
simply yielded no candidate:

```python
>>> integral = PolynomialMap((x, y), (x + x**2 * y**3, y))
>>> try:
...     enumerate_candidates(integral, [x * y / 2])
... except VerificationError as failure:
...     print(failure.obligation, "|", failure.message)
DOM-2 | the pool value has coefficients outside ZZ; got x*y/2

```

A value naming a coordinate the source does not have yet is a different case
and stays admissible. It is how the dependency between carriers falls out by
itself: such a value yields no candidate until a later step introduces the
coordinate.

```python
>>> z = sp.Symbol("z")
>>> enumerate_candidates(integral, [y * z])
()

```

## Peeling a chain off a target

`peel(source, target)` walks the other way. It is given the two maps and
nothing else -- no value pool, no names, no sign convention -- because a step
leaves its fresh coordinate in exactly two components, which says which
coordinates could have been introduced last.

```python
>>> from kellermap import peel
>>> outcome = peel(start, finish)
>>> outcome.reduction.verify() is None
True
>>> outcome.reduction.target == finish
True

```

What a peel produces is a structure. The chain is rebuilt forwards with
`BCWStep.build` and verified before it is a `Reduction`, and the endpoint is
compared against the target — as plain equality, because each step carries the
constant it was undone with:

```python
>>> [step.coefficient for step in outcome.reduction.steps]
[1]

```

A target in other coordinates is reached exactly too. The family of steps is
closed under conjugation by a diagonal, so a chain that reaches `D F D^-1` is
itself a chain:

```python
>>> other = peel(start, conjugate(finish, (1, 1, 1, -1))).reduction
>>> other.target == conjugate(finish, (1, 1, 1, -1))
True
>>> [step.coefficient for step in other.steps]
[-1]

```

Finding nothing means the same as it does forwards, and no more:

```python
>>> peel(start, finish, budget=1).exhausted
False

```

---

## Naming across a reduction

A reduction extends its ring many times, and the answers have to fit together.
`ReductionContext` holds a `VariableFactory` to that, and is otherwise thin: it
names generators, extends rings and maps, and knows nothing about steps.

```python
>>> from kellermap import ReductionContext
>>> context = ReductionContext()
>>> identity = PolynomialMap((x1, x2, x3), (x1, x2, x3))
>>> context.variables(identity.ring, 2)
(x4, x5)
>>> context.extend(identity, 2).variables
(x1, x2, x3, x4, x5)

```

Extending twice lands where extending once lands, with the same names:

```python
>>> context.extend(context.extend(identity, 2), 2) == context.extend(identity, 4)
True

```

Both properties a factory promises are rechecked on every call, because
neither failure raises anywhere downstream — each produces a perfectly valid
map that is simply not the one the identity needs. A factory that counts:

```python
>>> class Counting:
...     def __init__(self):
...         self.calls = 0
...     def __call__(self, ring, count):
...         self.calls += 1
...         return tuple(sp.Symbol(f"g{self.calls}_{i}") for i in range(count))
>>> ReductionContext(factory=Counting()).variables(identity.ring, 2)
Traceback (most recent call last):
    ...
ValueError: The variable factory is not a pure function of its arguments: it returned (g1_0, g1_1) and then (g2_0, g2_1).

```

And one that names its output after the size of the ring it was handed, which
is pure and never collides and still breaks `(F^[2])^[2] = F^[4]`:

```python
>>> class Sized:
...     def __call__(self, ring, count):
...         return tuple(sp.Symbol(f"g{ring.ngens}_{i}") for i in range(count))
>>> ReductionContext(factory=Sized()).variables(identity.ring, 2)
Traceback (most recent call last):
    ...
ValueError: The variable factory does not compose: allocating 2 names at once gave (g3_0, g3_1), one at a time (g3_0, g4_0).

```

`FixedVariableFactory` pins an extension to names decided elsewhere — what a
supplied certificate needs, since it records the generators it used. It answers
only one count and therefore does not compose, so it belongs in
`PolynomialMap.extend` rather than in a context.

---

## Guarantees

**Value semantics.** `PolynomialMap`, `ElementaryFactor` and
`ElementaryAutomorphism` are immutable. Nothing they hand out shares mutable
state with them.

```python
>>> before = F.displacement().components
>>> F.ring.gens[0].clear()
>>> F.to_polynomials()[0].ring.gens[0].clear()
>>> F.displacement().components == before
True

```

This costs something worth knowing: `F.ring` is a *clone* of the ring the map
computes in, not that ring. It is value-equal, so it composes, compares and
coerces interchangeably, and remains a valid argument to `from_ring()`,
`ElementaryFactor` and a factory — but it is not the same object.

```python
>>> F.ring == F.ring
True
>>> PolynomialMap.from_ring(F.ring, F.to_polynomials()) == F
True

```

`matrix` and `jacobian()` are `ImmutableMatrix`. Use `sp.Matrix(...)` for a
mutable copy.

**Equality** compares variables, coefficient domain and components, not object
identity or construction history:

```python
>>> PolynomialMap((x, y), (x + y**3, y)) == F
True

```

---

## Errors

| Situation | Raised |
| --- | --- |
| no variables, or count mismatch | `ValueError` |
| variables sharing a name | `ValueError` |
| non-polynomial component | `ValueError` |
| component from another ring | `ValueError` |
| composing maps with different variables | `ValueError` |
| a factory returning a colliding, duplicate or miscounted name | `ValueError` |
| an elementary polynomial involving its own variable | `ValueError` |
| a transvection or transposition on one coordinate | `ValueError` |
| a dilation by zero or by a non-unit | `ValueError` |
| factorizing a singular matrix, or one of the wrong shape | `ValueError` |
| a reduction with no steps, or with a non-step in it | `ValueError`, `TypeError` |
| a factory that is impure, miscounts, collides or does not compose | `ValueError` |
| a linear step changing the dimension | `ValueError` |
| a BCW step whose fresh variables share a name, or take a reserved one | `ValueError` |
| `P` or `Q` that is not a polynomial over the source's ring | `ValueError` |
| fewer than two collision points, or two equal ones | `ValueError` |
| a collision whose points and image differ in length | `ValueError` |
| a witness depth below one or above the number of variables | `ValueError` |
| an obligation of `contracts.md` failing | `VerificationError` |
| an invariant of the constructor of a step, a collision, a reduction or a witness | `InvariantError`, a `ValueError` |
| variables or components of the wrong type | `TypeError` |
| a source or target of a search that is not a `PolynomialMap` | `TypeError` |
| a value pool that is not a mapping, or a pool name that is not a symbol | `TypeError` |
| pool names sharing a name, or taking one reserved by the source's ring | `ValueError` |
| a source, target or pool value over a ring other than `over` | `VerificationError` |

The last four are checked before anything else a search does, so that they do
not depend on whether REV-11 answers the pair from its endpoints.

```python
>>> PolynomialMap((x, y), (sp.sin(x), y))
Traceback (most recent call last):
    ...
ValueError: Components must be polynomials in the specified variables.

>>> ElementaryFactor(R, 0, X1 * X2)
Traceback (most recent call last):
    ...
ValueError: The polynomial must not involve X1; otherwise the factor is not invertible by the elementary formula.

```
