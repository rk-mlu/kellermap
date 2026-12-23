"""Reconstruction of a chain from Alpoege's map to securityqq10, in SymPy.

This file does not depend on ``kellermap``. It stands to the ten-variable map
of keller-zero as ``reconstruct_spacerat11.py`` stands to the eleven-variable
one: the map came from outside, a backward search found a chain of this
library's steps that reaches it, and this script recomputes both without the
library.

Where the chain comes from
--------------------------

``peel`` was run at the pair in work package 4 of milestone 0.10 and returned
six steps, examining seven maps. The steps are transcribed below. ``peel`` is
given its target, so nothing here was found: the map is the one keller-zero
published, and what the six steps show is that it lies in the space of
Bass-Connell-Wright chains from Alpoege's map.

None of the six steps matches a candidate that ``untargeted_candidates``
produces at the map before it. The section of milestone 0.10 records the
comparison and the control it was validated against.

The chain runs from Alpoege's map and not from its normalization, for the
reason ``reconstruct_spacerat11.py`` gives: a ``BCWStep`` preserves the
Jacobian determinant, and both ends have determinant ``-2``. Alpoege's map is
written here in the generators ``x``, ``y`` and ``z`` of the published map,
since a step keeps the generators of its source.

Three shapes of step appear:

- step 1 buys both factors, which is Proposition (3.1) as written;
- step 3 buys one coordinate and uses it for both factors, so it subtracts a
  square. That is an extension of the paper, marked as one wherever this
  project uses it;
- steps 2, 4, 5 and 6 take one factor from a coordinate an earlier step bought.

What it establishes, and what it does not
-----------------------------------------

Six steps into dimension 10 at degree three, with determinant ``-2``. Alpoege's
three points arrive at three points. Two of them are the two the source
publishes. The third is this project's: it is what the chain carries, and the
source does not print it.

It establishes no priority and no minimality. ``docs/references.md`` says
where the map comes from and what a comparison with it does and does not
settle.

Run with::

    python scripts/reconstruct_securityqq10.py

The exit status is 0 if every check passes and 1 otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass

import sympy as sp

X = sp.symbols("x y z t1:8")
x, y, z, t1, t2, t3, t4, t5, t6, t7 = X

R = sp.Rational


# --------------------------------------------------------------------------
# Alpoege's map, in the generators of the published map
# --------------------------------------------------------------------------

ALPOEGE = (
    (1 + x * y) ** 3 * z + y**2 * (1 + x * y) * (4 + 3 * x * y),
    y + 3 * x * (1 + x * y) ** 2 * z + 3 * x * y**2 * (4 + 3 * x * y),
    2 * x - 3 * x**2 * y - x**3 * z,
)

ALPOEGE_COLLISION = (
    (sp.Integer(0), sp.Integer(0), R(-1, 4)),
    (sp.Integer(1), R(-3, 2), R(13, 2)),
    (sp.Integer(-1), R(3, 2), R(13, 2)),
)


# --------------------------------------------------------------------------
# The step
#
# The shape of ``reconstruct_spacerat11.py``: one step with two slots. A slot
# is either a polynomial the step buys a coordinate for, or a coordinate an
# earlier step already bought. A step whose two bought slots name the same
# coordinate subtracts a square and appends one component.
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Bought:
    """A factor the step buys, with the coordinate that carries it."""

    value: sp.Expr
    fresh: sp.Symbol


@dataclass(frozen=True)
class Carried:
    """A factor an earlier step bought, named by its zero-based component."""

    index: int


Slot = Bought | Carried


@dataclass(frozen=True)
class Step:
    """One application of Proposition (3.1)."""

    target: int
    left: Slot
    right: Slot
    coefficient: sp.Expr = sp.Integer(1)

    def _factor(self, slot: Slot, components: tuple[sp.Expr, ...]) -> sp.Expr:
        """Return the polynomial the slot contributes to the product."""
        if isinstance(slot, Carried):
            return components[slot.index]

        return sp.expand(slot.fresh + slot.value)

    def apply(self, components: tuple[sp.Expr, ...]) -> tuple[sp.Expr, ...]:
        """Return the target of the step.

        The product is formed from the components before the step, and the
        bought coordinates are appended after it. Where both slots name one
        coordinate, one component is appended and not two.
        """
        product = self._factor(self.left, components) * self._factor(
            self.right, components
        )

        head = list(components)
        head[self.target] = sp.expand(head[self.target] - self.coefficient * product)

        appended: list[sp.Expr] = []
        for slot in (self.left, self.right):
            if isinstance(slot, Bought):
                component = sp.expand(slot.fresh + slot.value)
                if component not in appended:
                    appended.append(component)

        return tuple(head) + tuple(appended)

    def appended(self, point: dict[sp.Symbol, sp.Expr]) -> tuple[sp.Expr, ...]:
        """Return the coordinates a preimage gains, one per bought coordinate."""
        values: list[sp.Expr] = []
        names: list[sp.Symbol] = []
        for slot in (self.left, self.right):
            if isinstance(slot, Bought) and slot.fresh not in names:
                names.append(slot.fresh)
                values.append(-sp.expand(slot.value.xreplace(point)))

        return tuple(values)


# The six steps, as ``peel`` returned them. The chain introduces t2, t3, t5,
# t1, t4, t6 and t7 in that order, so component 3 is t2 and component 6 is t1.
STEPS: tuple[Step, ...] = (
    Step(1, Bought(-x * z - 3 * y, t2), Bought(x**2 * y**2, t3), sp.Integer(-3)),
    # Component 4 is t3 + x**2*y**2 since step 1.
    Step(0, Carried(4), Bought(-x * y * z - 3 * y**2 - z, t5), sp.Integer(-1)),
    # One coordinate in both slots: the square of t1 - x*y.
    Step(4, Bought(-x * y, t1), Bought(-x * y, t1)),
    # Component 3 is t2 - x*z - 3*y since step 1.
    Step(2, Carried(3), Bought(-(x**2), t4), sp.Integer(-1)),
    # Component 6 is t1 - x*y since step 3.
    Step(1, Carried(6), Bought(-3 * t1 * t2 - 3 * t2 * x * y - 6 * x * z, t6)),
    Step(
        0,
        Carried(6),
        Bought(
            -t1 * t5 - 2 * t1 * z + t3 * z - t5 * x * y - 2 * x * y * z - 7 * y**2,
            t7,
        ),
    ),
)


def variables() -> tuple[sp.Symbol, ...]:
    """Return the coordinates in the order the chain introduces them.

    Not the order of the published map. Deriving it from the steps rather than
    writing it down keeps the two from drifting apart, and the reordering in
    ``main`` is where the difference is settled.
    """
    names = list(X[:3])
    for step in STEPS:
        for slot in (step.left, step.right):
            if isinstance(slot, Bought) and slot.fresh not in names:
                names.append(slot.fresh)

    return tuple(names)


def reduce_alpoege() -> tuple[sp.Expr, ...]:
    """Run the six steps on Alpoege's map."""
    components = ALPOEGE
    for step in STEPS:
        components = step.apply(components)

    return components


def transport(point: tuple[sp.Expr, ...]) -> tuple[sp.Expr, ...]:
    """Carry one preimage through the chain."""
    carried = list(point)
    for step in STEPS:
        carried += list(step.appended(dict(zip(variables(), carried, strict=False))))

    return tuple(carried)


# --------------------------------------------------------------------------
# The published map, and what the chain has to come out as
# --------------------------------------------------------------------------

DIMENSION = 10
DEGREE = 3
DETERMINANT = -2

# ``submissions/SecurityQQ/gadget.json`` of
# https://github.com/open-challenges/keller-zero at commit
# 654a8ec202b86a9e2ae0f7a0e931fb80c0b0b296, by SecurityQQ. Changes: written in
# Python syntax. The generators keep their names and order.
#
# MIT License
#
# Copyright (c) 2026 Open Challenge List contributors
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to
# deal in the Software without restriction, including without limitation the
# rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
# sell copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
# FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
# IN THE SOFTWARE.
PUBLISHED = (
    t1**2 * t5
    - z * t1 * t3
    + 2 * z * t1**2
    - 3 * y**2 * t3
    + 7 * y**2 * t1
    + x * y * t7
    + 3 * x * y * z
    + t3 * t5
    - t1 * t7
    - z * t3
    + 4 * y**2
    + z,
    3 * t1**2 * t2
    - 3 * x * z * t3
    + 6 * x * z * t1
    + x * y * t6
    + 12 * x * y**2
    + 3 * t2 * t3
    - t1 * t6
    - 9 * y * t3
    + 3 * x * z
    + y,
    -x * z * t4 - x**2 * t2 + t2 * t4 - 3 * y * t4 + 2 * x,
    -x * y + t1,
    -x * z + t2 - 3 * y,
    2 * x * y * t1 - t1**2 + t3,
    -(x**2) + t4,
    -x * y * z - 3 * y**2 + t5 - z,
    -3 * x * y * t2 - 3 * t1 * t2 - 6 * x * z + t6,
    -x * y * t5 - 2 * x * y * z - t1 * t5 + z * t3 - 2 * z * t1 - 7 * y**2 + t7,
)

PUBLISHED_POINTS = (
    (0, 0, R(-1, 4), 0, 0, 0, 0, R(-1, 4), 0, 0),
    (1, R(-3, 2), R(13, 2), R(-3, 2), 2, R(-9, 4), 1, R(7, 2), 21, R(-153, 8)),
)

THIRD_POINT = (
    -1,
    R(3, 2),
    R(13, 2),
    R(-3, 2),
    -2,
    R(-9, 4),
    1,
    R(7, 2),
    -21,
    R(-153, 8),
)
"""The point the chain carries and the source does not print.

In the generators of the published map. It is this project's: external to the
library, since this script computes it without the library, and internal to
the project. ``AGENTS.md`` asks for the two to be kept apart, which is why it
stands apart from the two published points.
"""

SAMPLE_POINTS = (
    tuple(R(k, 5) for k in range(1, 11)),
    tuple(R((-1) ** k * (k + 3), 2) for k in range(10)),
    (sp.Integer(0),) * 10,
)
"""Where the Jacobian determinant is evaluated. The origin is one of them."""


def determinant_at(
    components: tuple[sp.Expr, ...],
    variables: tuple[sp.Symbol, ...],
    point: dict[sp.Symbol, sp.Expr],
) -> sp.Expr:
    """Return the Jacobian determinant at one point.

    At a point and not as a polynomial, for the reason the other
    reconstructions give: the technique that makes the polynomial identity
    tractable is the implementation this script exists to be independent of.
    Any value other than ``-2`` falsifies the claim; agreement at finitely many
    points does not prove it.
    """
    jacobian = sp.Matrix(
        [
            [sp.diff(component, variable).xreplace(point) for variable in variables]
            for component in components
        ]
    )

    return sp.expand(jacobian.det())


def check(label: str, held: bool) -> bool:
    """Print one line and return what was checked."""
    print(f"  [{'ok ' if held else 'BAD'}] {label}")

    return held


def main() -> int:
    components = reduce_alpoege()
    passed = []

    print("The chain")
    passed.append(
        check(f"it lands in dimension {DIMENSION}", len(components) == DIMENSION)
    )
    degree = max(sp.Poly(c, *X).total_degree() for c in components)
    passed.append(check(f"its degree is {DEGREE}", degree == DEGREE))
    passed.append(
        check(
            "it takes six steps, one of which names a coordinate twice",
            len(STEPS) == 6
            and sum(
                1
                for step in STEPS
                if isinstance(step.left, Bought)
                and isinstance(step.right, Bought)
                and step.left.fresh == step.right.fresh
            )
            == 1,
        )
    )

    order = variables()
    for trial, seed in enumerate(SAMPLE_POINTS):
        sample = dict(zip(order, seed, strict=True))
        passed.append(
            check(
                f"its Jacobian determinant is {DETERMINANT} at sample point {trial}",
                determinant_at(components, order, sample) == DETERMINANT,
            )
        )

    print("\nAgainst the published map")
    positions = tuple(order.index(name) for name in X)
    reordered = tuple(components[position] for position in positions)
    for index, (reached, printed) in enumerate(zip(reordered, PUBLISHED, strict=True)):
        passed.append(
            check(
                f"component {index} agrees with gadget.json",
                sp.expand(reached - printed) == 0,
            )
        )

    print("\nThe collision")
    images = []
    for index, preimage in enumerate(ALPOEGE_COLLISION):
        carried = transport(preimage)
        passed.append(
            check(
                f"point {index} carries {DIMENSION} coordinates",
                len(carried) == DIMENSION,
            )
        )
        substitution = dict(zip(order, carried, strict=True))
        images.append(tuple(sp.expand(c.xreplace(substitution)) for c in components))

    passed.append(check("the three images agree", images[0] == images[1] == images[2]))
    passed.append(
        check(
            "the three preimages are distinct",
            len({tuple(transport(p)) for p in ALPOEGE_COLLISION}) == 3,
        )
    )

    carried_points = [
        tuple(transport(preimage)[position] for position in positions)
        for preimage in ALPOEGE_COLLISION
    ]
    printed_points = {tuple(sp.sympify(v) for v in point) for point in PUBLISHED_POINTS}
    passed.append(
        check(
            "the first two carried points are the two gadget.json prints",
            set(carried_points[:2]) == printed_points,
        )
    )
    passed.append(
        check(
            "the third carried point is the one this script states",
            carried_points[2] == tuple(sp.sympify(v) for v in THIRD_POINT),
        )
    )

    # A control on the source. Alpoege's three points have to collide before
    # any of this, or the agreement above would be about nothing.
    passed.append(
        check(
            "Alpoege's three points are a collision to begin with",
            len(
                {
                    tuple(
                        sp.expand(c.xreplace(dict(zip(X[:3], p, strict=True))))
                        for c in ALPOEGE
                    )
                    for p in ALPOEGE_COLLISION
                }
            )
            == 1,
        )
    )

    print(f"\n{sum(passed)} of {len(passed)} checks passed.")

    return 0 if all(passed) else 1


if __name__ == "__main__":
    raise SystemExit(main())
