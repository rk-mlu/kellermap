"""The exceptions a failing certificate and a refused construction raise.

Verification returns nothing and raises on failure. A boolean would collapse
several distinct obligations into one bit, and the first question anyone asks
of a failed certificate is *which* obligation failed -- see ``contracts.md``,
STEP-1.

Every obligation in ``contracts.md`` carries a stable identifier, and the
exception carries it too. A review can then address a finding to a numbered
obligation rather than to a line of code.

A constructor that refuses its arguments raises ``InvariantError``, a
``ValueError`` that carries the identifier as well. Since work package 2.2 of
milestone 0.9 every constructor invariant of a step, a collision, a reduction
and a witness does. ``PolynomialMap`` has one, MAP-5 on its coefficients, and
refuses everything else with a plain ``ValueError``. The factor types have no
obligations of their own and raise a plain ``ValueError``, but they refuse a
ring that breaks MAP-5 under that name.
"""

from __future__ import annotations

from collections.abc import Callable


class VerificationError(Exception):
    """An obligation from ``docs/contracts.md`` was not met.

    Parameters
    ----------
    obligation
        The identifier of the obligation, such as ``"COL-3"``.
    message
        What went wrong, in a form that names the offending object.
    step
        The index of the failing step within a reduction, where there is one.
    location
        Where the failure stands, as ``"step 4"``, ``"map 0"``,
        ``"collision 1"``, ``"witness"`` or ``"file"``. These are the strings
        the checker of milestone 0.9 uses for the same places. Given a step and
        no location, the location is ``"step i"``, so that a failure located in
        a reduction carries both.

    Attributes carry the same names. They are part of the public surface: a
    caller is expected to branch on ``obligation``, not to parse ``str(...)``.
    """

    def __init__(
        self,
        obligation: str,
        message: str,
        step: int | None = None,
        location: str | None = None,
    ) -> None:
        self.obligation = obligation
        self.message = message
        self.step = step
        self.location = (
            location if location is not None or step is None else f"step {step}"
        )

        super().__init__(self._format())

    def _format(self) -> str:
        where = "" if self.location is None else f" in {self.location}"

        return f"[{self.obligation}]{where} {self.message}"

    def located_at(self, step: int) -> VerificationError:
        """Return the same failure, attributed to a step of a reduction.

        A step verifies itself without knowing where in a chain it sits, so
        the index is attached by the reduction that catches the failure. The
        original is left untouched, since it may be held elsewhere.
        """
        return VerificationError(self.obligation, self.message, step)


class InvariantError(ValueError):
    """A constructor refused its arguments, and says which obligation it enforces.

    A subclass of ``ValueError``, so that every caller who caught a
    ``ValueError`` from a constructor still catches this one. What it adds is
    ``obligation``. A certificate read from a file cites an obligation for
    every refusal, FMT-10 in ``docs/contracts.md``, and it can only cite the
    one a constructor enforced if the constructor says which. Until milestone
    0.9 none of them did, and the identifier could only have been guessed from
    the message.

    Parameters
    ----------
    obligation
        The identifier of the obligation the invariant belongs to, such as
        ``"BCW-10"``.
    message
        What was refused, in a form that names the offending argument.
    """

    def __init__(self, obligation: str, message: str) -> None:
        self.obligation = obligation
        self.message = message

        super().__init__(f"[{obligation}] {message}")


TOO_LONG = "(a value with more digits than Python writes)"
NOT_WRITTEN = "(a value that SymPy cannot write)"
"""What a message writes in place of a value it cannot write, STEP-1."""


def shown(value: object, write: Callable[[object], str] = str) -> str:
    """Return ``write(value)``, or a note where it cannot be written.

    Python limits the conversion of an integer to decimal text and raises
    ``ValueError`` beyond the limit. A message of this package
    that writes a computed value, such as a determinant or an image, passes
    it through here. A failure then keeps its obligation and its place, which
    STEP-1 asks. Before work package 7.2 of milestone 0.10 the message itself
    raised, and the failure named no obligation. An audit of ``0.10.0rc2``
    found it at COL-3.

    SymPy sorts the terms of a sum when it writes one, and it computes them for
    that. It stops at ``log(1/log(sin(1)**2 + cos(1)**2)) + t`` with a
    ``ZeroDivisionError``. Whatever it raises, the note takes its place.
    """
    try:
        return write(value)
    except ValueError:
        return TOO_LONG
    except Exception:  # noqa: BLE001 - a message must not replace the failure
        return NOT_WRITTEN
