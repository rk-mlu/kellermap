"""Fixtures shared by more than one test module.

Thompson's twenty-four-variable map is compressed to twenty variables and
lifted to forty in three modules: ``test_compression.py`` checks the
compression, ``test_lift.py`` the published form of the lift, and
``test_vanishing.py`` the witness built on it. The compression is the
expensive part, and each module built it again. The profile taken when
milestone 0.9 opened found it computed three times in the fast suite; it is
now computed once per session. The certificate tests of milestone 0.9 use it
too, through ``witness_text`` below.

The objects are values. ``PolynomialMap`` and the steps are immutable and
compare by value, so a module that receives the shared step cannot change what
another module sees. ``test_compression.py`` checks that verification is
idempotent on this very object.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator

import pytest

from kellermap import (
    Certificate,
    CompressionStep,
    Reduction,
    SymmetricLiftStep,
    VanishingWitness,
    examples,
    over_field,
)

from .roots import forget


@pytest.fixture
def sympy_forgets() -> None:
    """Clear what SymPy remembers before the test, see ``roots.py``."""
    forget()


@pytest.fixture(scope="session")
def thompson_compressed() -> CompressionStep:
    """Return Thompson's map compressed along its collision, 20 variables."""
    return CompressionStep.build(
        over_field(examples.thompson24_homogeneous()),
        examples.thompson24_homogeneous_collision(),
    )


@pytest.fixture(scope="session")
def thompson_lift(thompson_compressed: CompressionStep) -> SymmetricLiftStep:
    """Return the symmetric lift of that compression, 40 variables."""
    return SymmetricLiftStep.build(thompson_compressed.target)


@pytest.fixture(scope="session")
def witness_text(
    thompson_compressed: CompressionStep, thompson_lift: SymmetricLiftStep
) -> str:
    """Return the file of the compression, the lift and their witness.

    The collisions are attached to the compressed map and to the lift, at
    positions one and two, so collision ``1`` is the witness's. Shared by
    ``tests/test_certificate.py`` and ``tests/test_checker.py``, which refuse
    the same changes to it, the first with the library and the second with the
    checker.
    """
    collision = examples.thompson24_homogeneous_collision()
    pair = thompson_compressed.transport(collision)
    lifted = thompson_lift.transport(pair)

    return Certificate(
        Reduction((thompson_compressed, thompson_lift)),
        ((1, pair), (2, lifted)),
        VanishingWitness(thompson_lift, lifted),
    ).dumps()


@pytest.fixture(params=[0, 2 * 4300], ids=["lifted", "raised"])
def process_limit(request: pytest.FixtureRequest) -> Iterator[int]:
    """Set the limit of the process on the conversion of integers, and reset it.

    Shared by ``tests/test_certificate.py`` and ``tests/test_checker.py``,
    which check under it that FMT-6 limits a file and not the process. 4300 is
    the default of Python and the limit of FMT-6.
    """
    if not hasattr(sys, "set_int_max_str_digits"):
        pytest.skip("this Python sets no limit on the conversion of integers")
    before = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(request.param)
    try:
        yield request.param
    finally:
        sys.set_int_max_str_digits(before)
