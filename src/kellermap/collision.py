"""Collisions: the evidence that a polynomial map is not injective.

A collision is several distinct points sharing one image. For a Keller map it
is the whole point of the exercise, and it is the cheapest object in the
project to check: evaluation, no polynomial arithmetic, no ring.

The type exists so that a reduction can *carry* one. A degree reduction that
loses the counterexample it started from has reduced the wrong thing, and
``Step.transport`` moves a collision from a map to its successor. That the
collision then still holds is verified, never assumed.

Every step type transports, and since milestone 0.6 not all of them transport
everything. ``CompressionStep`` refuses a collision whose points leave the
subspace it restricted to, and ``SymmetricLiftStep`` carries a pair and refuses
a wider one. A refusal is an answer and not a failure of this type.

See ``docs/contracts.md`` for the obligations ``verify`` checks.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

import sympy as sp

from .canonical import (
    agree,
    canonical,
    has_value,
    square_factors,
    unproved_pair,
    without_shown_value,
)
from .errors import InvariantError, VerificationError, shown
from .polynomial_map import PolynomialMap

# A point of affine space, coordinate by coordinate as a SymPy expression.
# Expressions and not numbers, because over k(T) a parameter may appear as
# well. What a point must not contain are the variables of the map itself.
Point = tuple[sp.Expr, ...]


@dataclass(frozen=True, eq=False)
class Collision:
    """Distinct points of ``k^n`` together with their common image.

    Parameters
    ----------
    points
        At least two points, pairwise distinct, all of the same length.
    image
        The point they are all claimed to map to.

    Distinctness is a constructor invariant rather than an obligation of
    ``verify``: a ``Collision`` whose points coincide is not a weaker
    certificate but a meaningless one, and refusing to build it is stronger
    than reporting it later. What ``verify`` checks is everything that
    involves a map, since a collision is stated against one map and carried to
    another.

    The class holds no map. The same points are a collision of every map that
    identifies them, and a reduction verifies them against several in turn.
    """

    _points: tuple[Point, ...]
    _image: Point

    def __init__(
        self,
        points: Iterable[Iterable[sp.Expr]],
        image: Iterable[sp.Expr],
    ) -> None:
        collected = tuple(_coerce_point(point) for point in points)
        target = _coerce_point(image)

        if len(collected) < 2:
            raise InvariantError(
                "COL-4", f"A collision needs at least two points; got {len(collected)}."
            )

        dimensions = {len(point) for point in collected} | {len(target)}
        if len(dimensions) != 1:
            raise InvariantError(
                "COL-1",
                "All points and the image must have the same number of "
                f"coordinates; got {sorted(dimensions)}.",
            )

        if not target:
            raise InvariantError("COL-1", "A collision needs at least one coordinate.")

        try:
            collected, target = _checked(collected, target)
        except InvariantError:
            raise
        except Exception as error:  # noqa: BLE001 - nothing is shown then
            raise InvariantError(
                "COL-4", _stopped(error, "the points were compared")
            ) from error

        object.__setattr__(self, "_points", collected)
        object.__setattr__(self, "_image", target)

    @classmethod
    def at(
        cls,
        F: PolynomialMap,
        points: Iterable[Iterable[sp.Expr]],  # noqa: N803
    ) -> Collision:
        """Build a collision of ``F`` by evaluating it at the first point.

        Convenient where the image is a consequence rather than a claim. The
        result is verified against ``F`` before it is returned, so this cannot
        manufacture a collision out of points that do not collide.
        """
        collected = tuple(_coerce_point(point) for point in points)
        if not collected:
            raise ValueError("A collision needs at least two points; got none.")

        first = collected[0]
        if len(first) != F.dimension:
            raise InvariantError(
                "COL-1",
                f"Point 0 has dimension {shown(len(first))}, "
                f"the map has dimension {shown(F.dimension)}.",
            )

        # Before the constructor, so a point without a value is not refused yet.
        try:
            image = tuple(F(*first))
        except Exception as error:  # noqa: BLE001 - there is no image then
            raise VerificationError(
                "COL-3", _stopped(error, "the image of point 0 was computed")
            ) from error

        collision = cls(collected, image)
        collision.verify(F)

        return collision

    @property
    def points(self) -> tuple[Point, ...]:
        """Return the colliding points, in the order they were given."""
        return self._points

    @property
    def image(self) -> Point:
        """Return the common image."""
        return self._image

    @property
    def dimension(self) -> int:
        """Return the number of coordinates of each point."""
        return len(self._image)

    def verify(self, F: PolynomialMap) -> None:  # noqa: N803
        """Check that this is a collision of ``F``, or raise.

        Obligations, in the numbering of ``docs/contracts.md``:

        - ``COL-7`` the coefficient domain of ``F`` has characteristic zero,
        - ``COL-8`` the domain of ``F`` is exact and no component of ``F``
          holds a ``Float``,
        - ``COL-1`` the dimensions agree,
        - ``COL-2`` no coordinate involves a variable of ``F``,
        - ``COL-9`` the coefficients of ``F`` have values where the points do,
        - ``COL-3`` ``F`` sends every point to the recorded image.

        ``COL-2`` is not pedantry. A coordinate carrying one of the map's own
        variables would be substituted into itself by the evaluation, and the
        resulting identity would say nothing about any point at all.

        ``COL-7`` runs first, so that a map outside the scope of this type is
        answered as such rather than by a dimension or an image that happens
        to differ as well.
        """
        # One clone of the ring for both checks: F.ring copies it each time.
        domain = F.ring.domain
        _characteristic_zero(domain)
        _exact(F, domain)

        if self.dimension != F.dimension:
            raise VerificationError(
                "COL-1",
                f"The collision has dimension {self.dimension}, "
                f"the map has dimension {F.dimension}.",
            )

        variables = set(F.variables)
        for position, point in enumerate(self._points):
            clashes = {
                symbol.name
                for coordinate in point
                for symbol in coordinate.free_symbols
            } & {symbol.name for symbol in variables}
            if clashes:
                raise VerificationError(
                    "COL-2",
                    f"Point {position} involves the variables "
                    f"{sorted(clashes)} of the map.",
                )

        self._coefficients_have_values(F, domain)

        for position, point in enumerate(self._points):
            try:
                value = F(*point)
                deviating = [
                    index
                    for index, (left, right) in enumerate(
                        zip(value, self._image, strict=True)
                    )
                    if not agree(left, right)
                ]
            except Exception as error:  # noqa: BLE001 - nothing is shown then
                raise VerificationError(
                    "COL-3",
                    _stopped(error, f"the image of point {position} was compared"),
                ) from error
            if deviating:
                raise VerificationError(
                    "COL-3",
                    f"The map sends point {position} to {shown(tuple(value))}, "
                    f"not to {shown(self._image)}; coordinates {deviating} "
                    "differ.",
                )

    def _coefficients_have_values(
        self,
        F: PolynomialMap,  # noqa: N803
        domain: Any,
    ) -> None:
        """Check COL-9, for a map over ``EX``.

        The choice of COL-4 is made again, with the coefficients among the
        values. In every other domain a coefficient is a number or a fraction
        of indeterminates whose denominator the domain knows not to be zero.
        """
        if domain not in (sp.EX, sp.EXRAW):
            return

        coefficients = {
            domain.to_sympy(value): None
            for component in F.to_polynomials()
            for value in component.values()
        }
        try:
            unshown = without_shown_value(coefficients)
            pair = unproved_pair(self._points, (*self._image, *coefficients))
        except Exception as error:  # noqa: BLE001 - nothing is shown then
            raise VerificationError(
                "COL-9", _stopped(error, "the coefficients of the map were evaluated")
            ) from error
        if unshown is not None:
            raise VerificationError(
                "COL-9",
                f"The coefficient {shown(unshown)} of the map is not shown to have "
                "a value. A map without a value has no collision.",
            )
        if pair is not None:
            raise VerificationError(
                "COL-9",
                "No choice of the parameters is found at which the points are "
                "distinct and every coefficient of the map has a value.",
            )

    def extended(
        self,
        coordinates: Iterable[Iterable[sp.Expr]],
        image: Iterable[sp.Expr],
    ) -> Collision:
        """Return the collision with coordinates appended to every point.

        This is what a stabilizing step needs: the points gain the fresh
        coordinates the step introduces, and the image gains its own. One
        entry of ``coordinates`` per point, in the order of ``points``.
        """
        appended = tuple(_coerce_point(entry) for entry in coordinates)
        target = _coerce_point(image)

        if len(appended) != len(self._points):
            raise ValueError(
                f"Expected coordinates for {len(self._points)} points, "
                f"got {len(appended)}."
            )

        widths = {len(entry) for entry in appended} | {len(target)}
        if len(widths) != 1:
            raise ValueError(
                "Every point and the image must gain the same number of "
                f"coordinates; got {sorted(widths)}."
            )

        return Collision(
            tuple(
                point + entry
                for point, entry in zip(self._points, appended, strict=True)
            ),
            self._image + target,
        )

    def with_image(self, image: Iterable[sp.Expr]) -> Collision:
        """Return the collision with a different image and the same points.

        A map composed on the left moves the image and leaves every preimage
        where it was. That is the whole effect of the linear normalization of
        BCW Chapter II, Proposition (1.1) on a collision.
        """
        return Collision(self._points, image)

    def __len__(self) -> int:
        """Return the number of colliding points."""
        return len(self._points)

    def __eq__(self, other: object) -> bool:
        """Compare as a set of points plus an image.

        A collision is a set: listing the same points in another order is the
        same certificate.

        Coordinates were put into normal form on the way in, so ``==`` decides
        this soundly and agrees with ``__hash__``. Canonicalizing at
        construction rather than comparing canonically here is what makes the
        two consistent: equal objects must hash equal, and
        ``(T**2 - 1)/(T - 1)`` and ``T + 1`` do not.

        A ``Float`` does not reach this comparison. COL-8 refuses it at
        construction.
        """
        if not isinstance(other, Collision):
            return NotImplemented

        return (
            frozenset(self._points) == frozenset(other._points)
            and self._image == other._image
        )

    def __hash__(self) -> int:
        return hash((frozenset(self._points), self._image))

    def __repr__(self) -> str:
        return f"Collision(points={self._points}, image={self._image})"


def _characteristic_zero(domain: Any) -> None:
    """Check COL-7: the coefficient domain of the map has characteristic zero.

    The reason is this type's own semantics and not the state of any
    conjecture. COL-5 keeps the map out of a ``Collision``, so the points are
    held as expressions and their distinctness under COL-4 is decided by
    ``kellermap.canonical``, whose normal form is built for rational functions
    and radicals and carries no characteristic. Deciding COL-3 in the
    coefficient domain while COL-4 stays in that normal form would admit
    ``0`` and ``2`` over ``GF(2)`` as two distinct points with one image,
    which is a false certificate rather than a missing one. The boundary
    removes the case instead of giving the type a second notion of equality,
    and it is the same boundary ``lift.py`` draws at SYM-4 and
    ``compression.py`` at CHC-8.

    What positive characteristic would buy is worth naming, so that the
    boundary is not mistaken for a larger claim. Non-injective Keller maps are
    cheap there and have been known since long before the characteristic-zero
    question was settled: over a field of characteristic ``p`` the
    Artin-Schreier map ``X - X**p`` has Jacobian one and sends the ``p``
    elements of the prime field to zero. The map ``X + X**2`` over ``GF(2)``
    that an audit of ``0.7.0rc6`` used to expose the evaluation defect is
    exactly that instance, since ``-1 = 1`` there. This said ``X + X**p``
    until work package 8.3 of milestone 0.10. On the prime field that map is
    ``X -> 2X``, which is injective for odd ``p``. The maps this library is
    built around are the characteristic-zero counterexamples; ``README.md``
    says what became of the conjecture there and when.

    Declined here and not in the constructor, because COL-5 keeps the map out
    of the object: the points remain a legitimate ``Collision``, and it is
    stating them against *this* map that is refused. Positive characteristic
    is therefore not a property a collision can have.

    No advice to call ``over_field()``, for the reason ``lift.py`` gives at
    SYM-4: the field of fractions of a finite field is itself, so the
    suggestion would send a caller in a circle.

    A consequence worth naming, since every ``Step.transport`` verifies:
    a reduction chain over a domain of positive characteristic carries no
    collision, at any step type.
    """
    characteristic = domain.characteristic()

    if characteristic != 0:
        raise VerificationError(
            "COL-7",
            f"The coefficient domain is {shown(domain)}, of characteristic "
            f"{shown(characteristic)}. A collision holds its points as expressions "
            "and decides their distinctness there, which is a "
            "characteristic-zero notion, so this type is stated over "
            "characteristic zero only.",
        )


def _exact(F: PolynomialMap, domain: Any) -> None:  # noqa: N803
    """Check the half of COL-8 that concerns the map.

    COL-3 compares the value of ``F`` at a point with the image. Over an
    inexact domain that value is rounded, and a rounded value proves nothing
    about the exact one. The components are searched as well, because SymPy
    puts ``x + 1.5*sqrt(2)`` in ``EX``, which counts as exact.
    """
    if not domain.is_Exact or any(
        component.has(sp.Float) for component in F.components
    ):
        raise VerificationError(
            "COL-8",
            f"The map has the coefficient domain {shown(domain)} and the components "
            f"{shown(F.components)}. A collision is a claim of exact equality, "
            "and a map with a floating-point coefficient is evaluated by "
            "rounding, so it cannot decide one.",
        )


def _coerce_point(point: Iterable[sp.Expr]) -> Point:
    """Sympify a point and put every coordinate into normal form.

    Normalizing here rather than at each comparison is deliberate. It gives
    the class one representation to store, which is what lets ``__eq__`` and
    ``__hash__`` agree; comparing canonically while storing whatever arrived
    would leave equal collisions hashing differently.

    A coordinate that holds a ``Float`` is refused under COL-8 before it is
    normalized. The image of a point is computed from it, and a rounded image
    does not show that two points collide.
    """
    if isinstance(point, sp.Basic) or isinstance(point, str):
        raise TypeError(
            f"A point must be an iterable of coordinates, not {type(point).__name__}."
        )

    coordinates: list[sp.Expr] = []
    for coordinate in point:
        try:
            value = sp.sympify(coordinate)
        except (sp.SympifyError, TypeError) as error:
            raise TypeError(
                f"Coordinate {coordinate!r} is not a SymPy expression."
            ) from error

        if not isinstance(value, sp.Expr):
            raise TypeError(f"Coordinate {coordinate!r} is not a SymPy expression.")

        if value.has(sp.Float):
            raise InvariantError(
                "COL-8",
                f"Coordinate {shown(value)} holds a floating-point number. A "
                "collision is a claim of exact equality; write the coordinate "
                "exactly, for instance as a Rational.",
            )

        try:
            coordinates.append(canonical(value))
        except Exception as error:  # noqa: BLE001 - nothing is shown then
            raise InvariantError(
                "COL-4",
                _stopped(error, f"the normal form of {shown(value)} was computed"),
            ) from error

    return tuple(coordinates)


def _stopped(error: Exception, when: str) -> str:
    """Return the message for an error in a computation.

    Every type of error is taken. SymPy has raised ``ZeroDivisionError``,
    ``RecursionError``, ``TypeError``, ``ValueError`` and ``AttributeError``
    here, and no list of them would be complete. A refusal is right in each
    case, since the proof that COL-3 or COL-4 asks for was not found.

    The message does not name SymPy. A mistake in this library would end here
    too, and the traceback of the cause says where the error comes from.
    """
    return (
        f"An error of type {type(error).__name__} occurred while {when}, so "
        "nothing is shown."
    )


def _checked(
    points: tuple[Point, ...], image: Point
) -> tuple[tuple[Point, ...], Point]:
    """Return the points and the image as they are held, or raise under COL-4
    or COL-8."""
    # One coordinate can show a square factor in the radicand of another.
    changes = square_factors(v for point in (*points, image) for v in point)
    if changes:
        points = tuple(_replaced(point, changes) for point in points)
        image = _replaced(image, changes)

    # After the last rewriting, and before the check that relies on it.
    _reject_undefined((*points, image))
    _reject_repeated_points(points, image)

    return points, image


def _replaced(point: Point, changes: dict[sp.Expr, sp.Expr]) -> Point:
    """Return the point with each square root written as ``changes`` says."""
    return tuple(canonical(coordinate.xreplace(changes)) for coordinate in point)


def _reject_undefined(points: tuple[Point, ...]) -> None:
    """Raise under COL-8 if a coordinate has no value, such as ``oo``.

    ``_reject_repeated_points`` finds two coordinates equal when their
    difference is zero. ``oo - oo`` is ``nan``, so a point at ``oo`` given
    twice passed as two points. An audit of ``0.10.0rc5`` found it. The same
    comparison is used here, and not a list of such values: ``AccumBounds``
    and ``O(t)`` do not equal themselves either.

    A coordinate such as ``1/z`` equals itself, and it has no value if ``z``
    is assumed to be zero. ``has_value`` finds that.
    """
    for point in points:
        for coordinate in point:
            if not agree(coordinate, coordinate):
                raise InvariantError(
                    "COL-8",
                    f"Coordinate {shown(coordinate)} minus itself is not zero, so "
                    "it is no number. A collision is a claim about points whose "
                    "coordinates have a value.",
                )
            if not has_value(coordinate):
                raise InvariantError(
                    "COL-8",
                    f"Coordinate {shown(coordinate)} has no value under the "
                    "assumptions of its parameters. It is undefined at every "
                    "value that was put in for them.",
                )


def _reject_repeated_points(points: tuple[Point, ...], image: Point) -> None:
    """Raise if the points are not shown to be distinct.

    Compared coordinate by coordinate and by value rather than by tuple
    equality: two points may be written differently and still be the same
    point, and a collision of a map with itself proves nothing. Over ``k(T)``
    ``(T**2 - 1)/(T - 1)`` and ``T + 1`` are one point.

    Until work package 10.3 of milestone 0.10 two points passed if they were
    not found equal, and ``sin(1)**2 + cos(1)**2`` and ``1`` passed as two.
    Until work package 13.2 a coordinate that shares no parameter with another
    one needed no proof that it has a value.
    """
    pair = unproved_pair(points, image)
    if pair is None:
        return

    first, second = pair
    if all(agree(a, b) for a, b in zip(points[first], points[second], strict=True)):
        raise InvariantError(
            "COL-4",
            f"Points {first} and {second} are equal; a collision needs "
            "distinct points.",
        )
    unshown = without_shown_value(value for row in (*points, image) for value in row)
    if unshown is not None:
        raise InvariantError(
            "COL-4",
            f"Coordinate {shown(unshown)} is not shown to have a value. A "
            "collision needs a proof that each of its coordinates has one.",
        )
    raise InvariantError(
        "COL-4",
        f"Points {first} and {second} are not shown to be distinct: "
        f"{shown(points[first])} and {shown(points[second])}. A collision "
        "needs one choice of its parameters at which every coordinate is "
        "proved to have a value and every two points are proved to differ.",
    )
