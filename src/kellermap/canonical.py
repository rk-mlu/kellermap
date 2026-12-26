"""What "the same value" means for expressions outside a polynomial ring.

Almost everything in this package is compared inside a ``PolyRing``, where the
question does not arise: the domain canonicalizes on the way in, so
``(T^2 - 1)/(T - 1)`` is already ``T + 1`` by the time anything looks at it,
and two equal elements are the same object in the same normal form.

``Collision`` is the exception, and it is the exception on purpose. Its
coordinates are points, not polynomials; they belong to the coefficient field
rather than to the ring, and forcing them through a domain would tie a
collision to one map, which COL-5 exists to prevent. So they arrive as SymPy
expressions and are compared as expressions -- and ``expand`` is the wrong tool
for that, because it does not clear a denominator. Over ``k(T)`` it reports two
spellings of one point as two points, which is COL-4 read backwards.

``cancel(together(...))`` decides equality for rational functions, which is
what most of the coefficient domains of this project are: ``QQ``, ``QQ[T]``,
``QQ(T)`` and their nestings. Milestone 0.6 added ``QQ_I``, where a point of a
collision carries ``I`` because the symmetric lift puts it there; ``cancel``
handles that, since ``I`` is a coefficient and not a radical it treats as an
atom.

It is not enough for a point over a number field, and that was measured rather
than foreseen. ``sqrt(2) + sqrt(3)`` and ``sqrt(5 + 2*sqrt(6))`` are the same
number, and ``cancel`` treats a radical as an atom and reports them as two.
Both directions of that are serious. COL-4 says a ``Collision`` whose points
coincide cannot be built, and one could be: two spellings of one point passed
the constructor, so the counterexample it certifies would have had two
"distinct" preimages that are one. And COL-3 rejected a correct image written
as a nested radical, which is the false negative its own wording warns about
one class of number earlier.

``sqrtdenest(expand(...))`` runs first since 0.5 and closes that case.

Since work package 7.3 of milestone 0.10 two further steps follow, and they
make the normal form of a number in a quadratic field its form
``a + b*sqrt(d)``. FMT-12 asks that a collision read back from its file is the
collision that was written, and the readers give every coordinate in that
form. The audit of ``0.10.0rc2`` led to the case: ``1/(1 + sqrt(2))`` was
written and read back as ``sqrt(2) - 1``, and the two collisions compared
unequal.

* A number written with a radical of higher index, or with a function such as
  ``cos``, is replaced by a root of a factor of degree one or two of its
  minimal polynomial. The root is taken only when the minimal polynomial of
  the difference is ``z``, which proves the two equal. SymPy does not always
  return an irreducible polynomial: for ``-(-1)**(1/3)`` it returned
  ``z**3 - 1``. The test does not depend on that. Over ``k(T)`` the
  coefficients are treated one by one.
* A square root in a denominator is cleared by ``radsimp``. The denominator is
  then rational, and ``cancel`` gives the one of least degree.

Both steps run only where the expression holds such a radical, a function or
a square root in its denominator. Everything else takes the path of 0.5,
unchanged.

What the normal form claims is therefore:

* rational functions, decided by ``cancel`` as before;
* square roots, including nested ones, denested by ``sqrtdenest``;
* a number of degree one or two in any spelling whose minimal polynomial
  SymPy computes, and rational functions with such numbers as coefficients.

What it does not claim, and this is the honest boundary rather than a defect:

* a number of degree above two. Two spellings of one such number keep two
  normal forms. ``agree`` may still find them equal, since their difference
  is zero, and Ramanujan's identity of cube roots is such a case. A file
  cannot hold such a number;
* a number whose minimal polynomial SymPy cannot compute.

Gao's map, which is why this was measured, has a collision over ``Q(sqrt(-23))``
-- a quadratic extension, inside what is claimed. A later example over a cubic
extension would need this decided again, and the answer would be a measurement
and not this sentence. ``sp.minimal_polynomial`` is a decision procedure for
algebraic numbers and was measured in 0.5: it costs twenty times ``cancel`` and
does not answer for ``k(T)`` at all, so it would have to sit behind a case
distinction. That was the reason not to use it then. Work package 7.3 uses it
behind one, on the numbers that are not plain, and FMT-12 is the reason: a
normal form that leaves ``cbrt(7 + 5*sqrt(2))`` as it is reads back unequal to
itself.

The cost of ``sqrtdenest`` in 0.5, measured by alternating the two on the path
that transports a collision through the eight steps of the BCW17 chain, three
pairs taken back to back: 0.032/0.034, 0.027/0.043, 0.025/0.033 seconds.
Between a quarter and a half more on that path, which is the only one where it
shows; over the whole suite the difference is not measurable. A single
absolute number would not reproduce here, so the pairs stand rather than an
average.
"""

from __future__ import annotations

from typing import Any, cast

import sympy as sp
from sympy.polys.polyerrors import NotAlgebraic, PolynomialError


def canonical(value: sp.Expr | Any) -> sp.Expr:
    """Return the value in the normal form this package compares in.

    Applied when a coordinate enters, so that everything stored downstream is
    already comparable by ``==`` -- which is what keeps equality and hashing
    consistent with each other.

    A normal form and not an equality test, and that is why the module reads
    as it does. COL-6 ties the hash of a ``Collision`` to its equality as a
    set, so a procedure that decides ``a == b`` pairwise and produces no normal
    form would leave the two disagreeing. ``expr.equals`` and
    ``minimal_polynomial`` are both of that kind. Here a minimal polynomial
    only selects a root of degree one or two, and that root is the normal
    form.
    """
    expression = _rational(sp.sqrtdenest(sp.expand(sp.sympify(value))))
    if not _plain(expression):
        expression = _rational(sp.expand(_reduced(expression)))
    if _plain(expression) and _rooted(sp.fraction(expression)[1]):
        expression = _rational(sp.expand(sp.radsimp(expression)))

    return expression


def _rational(expression: sp.Expr) -> sp.Expr:
    return cast(sp.Expr, sp.cancel(sp.together(expression)))


def _plain(expression: sp.Expr) -> bool:
    """Return whether the expression holds only rationals, ``I``, symbols and
    square roots of integers, joined by sums, products and integer powers."""
    for node in sp.preorder_traversal(expression):
        if node.is_Add or node.is_Mul or node.is_Rational or node.is_Symbol:
            continue
        if node is sp.I:
            continue
        if node.is_Pow and (
            node.exp.is_Integer or (node.exp == sp.S.Half and node.base.is_Integer)
        ):
            continue
        return False

    return True


def _rooted(expression: sp.Expr) -> bool:
    """Return whether the expression holds a square root."""
    return any(
        node.is_Pow and node.exp == sp.S.Half
        for node in sp.preorder_traversal(expression)
    )


def _reduced(expression: sp.Expr) -> sp.Expr:
    """Write each number of the expression in degree two or less, where it is.

    A number stands alone, or as a coefficient of the numerator or the
    denominator over its free symbols. An expression that is not a quotient of
    polynomials in its symbols stays as it is. Every free symbol is a
    generator, so every coefficient is a number.
    """
    symbols = sorted(expression.free_symbols, key=str)
    if not symbols:
        return _number(expression)

    parts = []
    for part in sp.fraction(expression):
        try:
            polynomial = sp.Poly(part, *symbols)
        except PolynomialError:
            return expression
        parts.append(
            sp.Add(
                *(
                    _number(coefficient)
                    * sp.Mul(*(s**k for s, k in zip(symbols, m, strict=True)))
                    for m, coefficient in polynomial.terms()
                )
            )
        )

    return cast(sp.Expr, parts[0] / parts[1])


def _number(value: sp.Expr) -> sp.Expr:
    """Return the number as a root of a factor of degree one or two, if it is.

    The root is taken only when ``_vanishes`` proves the two equal, so a
    reducible polynomial from SymPy cannot lead to a wrong root.
    """
    if _plain(value):
        return value

    z = sp.Dummy("z")
    try:
        polynomial = sp.minimal_polynomial(value, z, polys=True)
    except (NotAlgebraic, NotImplementedError):
        return value

    for factor, _ in polynomial.factor_list()[1]:
        if factor.degree() > 2:
            continue
        for root in sp.roots(factor, multiple=True):
            if _vanishes(value - root):
                return cast(sp.Expr, root)

    return value


def _vanishes(value: sp.Expr) -> bool:
    """Return whether the minimal polynomial of the number is ``z``.

    SymPy returns a multiple of the minimal polynomial, so ``z`` proves that
    the number is zero. Any other answer, and a failure, count as not zero.
    """
    z = sp.Dummy("z")
    try:
        return bool(sp.minimal_polynomial(value, z) == z)
    except (NotAlgebraic, NotImplementedError):  # pragma: no cover
        # value - root is algebraic whenever value is, and minimal_polynomial
        # succeeded on value before this is called.
        return False


def is_zero(value: sp.Expr | Any) -> bool:
    """Return whether the value is zero, clearing denominators first."""
    return bool(canonical(value) == 0)


def agree(left: sp.Expr | Any, right: sp.Expr | Any) -> bool:
    """Return whether two expressions denote the same value."""
    return is_zero(sp.sympify(left) - sp.sympify(right))
