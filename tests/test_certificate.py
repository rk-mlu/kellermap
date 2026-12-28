"""The certificate file, FMT-1 to FMT-12 of ``docs/contracts.md``.

Three kinds of test. Round trips write a certificate and read it back, and
require the maps, the collisions and the text to come back unchanged and every
step to come back ``SUPPLIED``. Controls change one thing in a text that reads,
and require the refusal to cite the obligation and the location the change
breaks. The chains of the reconstruction scripts are read back and verified,
which is the first control of the format that FMT-10 names.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
import sympy as sp

import kellermap_check
from kellermap import (
    Certificate,
    Collision,
    CompressionStep,
    Dilation,
    ElementaryAutomorphism,
    ElementaryFactor,
    InvariantError,
    LinearAutomorphism,
    LinearStep,
    PolynomialMap,
    Provenance,
    Reduction,
    SymmetricLiftStep,
    TranslationStep,
    Transposition,
    Transvection,
    VanishingWitness,
    VerificationError,
    examples,
    over_field,
)
from kellermap.bcw import BCWStep, HomogenizationStep, UnipotentStep
from kellermap.bcw.step import Carried, Fresh
from kellermap.canonical import agree
from kellermap.certificate import DIGITS, RADICAND_DIGITS
from kellermap.descent import DescentStep
from kellermap.errors import TOO_LONG

from . import chains
from .roots import kept

x, y, z, u, T = sp.symbols("x y z u T")

ROOT = Path(__file__).resolve().parent.parent

Edit = Callable[[Any], None]


# --------------------------------------------------------------------------
# Certificates to write
# --------------------------------------------------------------------------


def small_chain() -> Certificate:
    """A translation, a BCW step with both kinds of slot, and a linear step.

    Over ``QQ``, so that the linear step can carry a dilation by two. The
    linear factors are given by hand and are not a normalization, so that all
    three kinds occur.
    """
    source = over_field(PolynomialMap((x, y), (x + y**2 + 1, y + 2)))
    translation = TranslationStep.normalize(source)
    bcw = BCWStep.build(
        translation.target,
        0,
        Fresh(y**2, u),
        Carried(1),
        filtration_level=1,
        coefficient=3,
    )
    ring = bcw.target.ring
    linear = LinearStep.build(
        bcw.target,
        LinearAutomorphism(
            (
                Transvection(ring, 0, 1, sp.Rational(1, 3)),
                Transposition(ring, 0, 2),
                Dilation(ring, 1, 2),
            )
        ),
    )

    return Certificate(Reduction((translation, bcw, linear)))


def pipeline() -> Certificate:
    """The unipotent step, the homogenization and the lift, from ``QQ`` to ``QQ_I``."""
    source = over_field(PolynomialMap((x, y), (x + y**3, y)))
    unipotent = UnipotentStep.build(source)
    homogenized = HomogenizationStep.build(unipotent.target)
    lift = SymmetricLiftStep.build(homogenized.target)

    return Certificate(Reduction((unipotent, homogenized, lift)))


def descent() -> Certificate:
    """A descent whose triangularity is hidden behind a completion."""
    plain = PolynomialMap((x, y, z), (x + y**2, y, z + x * y))
    change = ElementaryAutomorphism((ElementaryFactor(plain.ring, 0, -(z**2)),))
    source = change.inverse().apply_to(plain)

    return Certificate(Reduction((DescentStep(source, 2, left=change),)))


def parametric() -> Certificate:
    """A BCW step over ``ZZ[T]``, whose factor and coefficient involve ``T``."""
    source = PolynomialMap((x, y), (x + T * y**2, y))
    step = BCWStep.build(source, 0, Fresh(T * y**2, u), Carried(1), coefficient=T)

    return Certificate(Reduction((step,)))


FOLD = PolynomialMap((x, y), (x**2 + T * y, y))
"""A map over ``ZZ[T]`` that identifies a point with its mirror image."""


def folded(*points: tuple[sp.Expr, ...]) -> Certificate:
    """A certificate of ``FOLD`` alone with one collision at the given points."""
    return Certificate(FOLD, ((0, Collision.at(FOLD, points)),))


SQUARE = PolynomialMap((x, y), (x**2, y))
"""A map over ``ZZ`` that identifies ``(a, b)`` with ``(-a, b)``."""


def squared(*points: tuple[sp.Expr, ...]) -> Certificate:
    return Certificate(SQUARE, ((0, Collision.at(SQUARE, points)),))


def gao() -> Certificate:
    """Gao's map, whose collision lies over ``QQ(sqrt(-23))``."""
    quartic = examples.gao_quartic()

    return Certificate(quartic, ((0, examples.gao_quartic_collision()),))


QUOTIENT = PolynomialMap((x, y), (x**2 + y / T, y))
"""A map over the field of fractions ``ZZ(T)``."""


SMALL: dict[str, Callable[[], Certificate]] = {
    "small chain": small_chain,
    "pipeline": pipeline,
    "descent": descent,
    "parametric": parametric,
    "gao": gao,
    "fold over ZZ[T]": lambda: folded((T, 0), (-T, 0)),
    "gaussian points": lambda: squared((sp.I, 0), (-sp.I, 0)),
    "a map over ZZ(T)": lambda: Certificate(
        QUOTIENT, ((0, Collision.at(QUOTIENT, ((T, 0), (-T, 0)))),)
    ),
}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def edited(text: str, edit: Edit) -> str:
    """Return ``text`` with ``edit`` applied to its parsed form."""
    document = json.loads(text)
    edit(document)

    return json.dumps(document, sort_keys=True, separators=(",", ":")) + "\n"


def refused(text: str, obligation: str, location: str) -> VerificationError:
    """Read ``text`` and require a refusal with this identifier and place."""
    with pytest.raises(VerificationError) as refusal:
        Certificate.loads(text)

    assert (refusal.value.obligation, refusal.value.location) == (
        obligation,
        location,
    ), str(refusal.value)

    return refusal.value


def round_trip(certificate: Certificate) -> Certificate:
    """Write and read back, and check what FMT-12 promises of the two."""
    text = certificate.dumps()
    back = Certificate.loads(text)

    assert back.maps == certificate.maps
    assert back.collisions == certificate.collisions
    assert all(step.provenance is Provenance.SUPPLIED for step in back.steps)
    assert back.dumps() == text

    return back


# --------------------------------------------------------------------------
# Round trips
# --------------------------------------------------------------------------


@pytest.mark.parametrize("name", list(SMALL))
def test_a_certificate_reads_back_as_it_was_written(name: str) -> None:
    back = round_trip(SMALL[name]())

    assert back.verify() is None


@pytest.mark.parametrize("name", chains.NAMES)
def test_the_chain_of_a_reconstruction_script_reads_back_and_verifies(
    name: str,
) -> None:
    """FMT-10: the first control of the format, on the chains of the scripts.

    The chain is built by the library from the script's data, so it is
    ``CONSTRUCTED``. Read back it is ``SUPPLIED``, and every identity now
    compares a target from the file with the formula. The end of the chain is
    also compared with what the script computes, which is the agreement CHK-8
    will ask of the checker.
    """
    certificate = chains.certificate(name)
    assert all(step.provenance is Provenance.CONSTRUCTED for step in certificate.steps)

    back = round_trip(certificate)

    assert back.verify() is None
    end = back.maps[-1].components
    expected = chains.script_target(name)
    assert len(end) == len(expected)
    assert all(sp.expand(a - b) == 0 for a, b in zip(end, expected, strict=True))


def test_the_compression_lift_and_witness_of_thompson_read_back(
    thompson_compressed: CompressionStep, thompson_lift: SymmetricLiftStep
) -> None:
    """The ninth chain, ``reconstruct_prellberg40.py``, with its witness."""
    collision = examples.thompson24_homogeneous_collision()
    pair = thompson_compressed.transport(collision)
    lifted = thompson_lift.transport(pair)
    certificate = Certificate(
        Reduction((thompson_compressed, thompson_lift)),
        ((0, collision), (1, pair), (2, lifted)),
        VanishingWitness(thompson_lift, lifted),
    )

    back = round_trip(certificate)

    assert back.witness is not None
    assert back.witness.lift is back.steps[1]
    assert back.witness.collision == lifted
    assert back.verify() is None


def test_a_step_read_back_is_the_supplied_step_of_the_same_arguments() -> None:
    """FMT-12: equal to the step the public constructor gives, not to the original."""
    original = small_chain()
    back = Certificate.loads(original.dumps())
    bcw = original.steps[1]
    assert isinstance(bcw, BCWStep)

    supplied = BCWStep(
        bcw.source,
        bcw.target,
        bcw.index,
        bcw.left,
        bcw.right,
        bcw.filtration_level,
        bcw.coefficient,
    )

    assert back.steps[1] == supplied
    assert back.steps[1] != bcw


def test_the_provenance_of_a_step_does_not_reach_the_file() -> None:
    """A constructed chain and the supplied chain read from it give one text."""
    constructed = chains.certificate("bcw17")
    supplied = Certificate.loads(constructed.dumps())

    assert supplied.dumps() == constructed.dumps()


def test_a_single_map_is_read_back_as_a_map() -> None:
    """FMT-2: no step, one map, and no empty ``Reduction``."""
    back = round_trip(Certificate(SQUARE))

    assert back.chain == SQUARE
    assert back.steps == ()
    assert back.maps == (SQUARE,)


# --------------------------------------------------------------------------
# The text, FMT-12
# --------------------------------------------------------------------------


def test_the_text_has_sorted_keys_no_whitespace_and_one_final_newline() -> None:
    text = small_chain().dumps()
    document = json.loads(text)

    assert text == json.dumps(document, sort_keys=True, separators=(",", ":")) + "\n"
    assert text.isascii()
    assert text.count("\n") == 1
    assert not text.startswith('{"format"')


def test_terms_are_written_in_descending_lexicographic_order() -> None:
    """Whatever the monomial order of the ring, which is ``grlex`` here."""
    ring, gx, gy = sp.ring("x y", sp.QQ, "grlex")
    graded = PolynomialMap.from_ring(ring, [gx + gy**3, gy])
    document = json.loads(Certificate(graded).dumps())
    exponents = [term[0] for term in document["maps"][0]["components"][0]]

    assert document["maps"][0]["ring"]["order"] == "grlex"
    assert exponents == sorted(exponents, reverse=True) == [[1, 0], [0, 3]]


def test_the_points_of_a_collision_are_written_in_one_order() -> None:
    """COL-6 makes a collision a set, so its text does not depend on the order."""
    first = squared((1, 0), (-1, 0)).dumps()
    second = squared((-1, 0), (1, 0)).dumps()

    assert first == second


@pytest.mark.parametrize(
    ("certificate", "domain"),
    [
        (lambda: squared((1, 0), (-1, 0)), "ZZ"),
        (lambda: squared((sp.Rational(1, 2), 0), (-sp.Rational(1, 2), 0)), "QQ"),
        (lambda: squared((sp.I, 0), (-sp.I, 0)), "ZZ_I"),
        (lambda: squared((sp.I / 2, 0), (-sp.I / 2, 0)), "QQ_I"),
        (lambda: squared((sp.sqrt(2), 0), (-sp.sqrt(2), 0)), {"quadratic": "2"}),
        (gao, {"quadratic": "-23"}),
        (
            lambda: folded((T, 0), (-T, 0)),
            {"polynomial": "ZZ", "parameters": ["T"], "order": "lex"},
        ),
        (
            lambda: folded((T / 2, 0), (-T / 2, 0)),
            {"polynomial": "QQ", "parameters": ["T"], "order": "lex"},
        ),
        (
            lambda: folded((sp.I * T, 0), (-sp.I * T, 0)),
            {"polynomial": "ZZ_I", "parameters": ["T"], "order": "lex"},
        ),
        (
            lambda: folded((1 / T, 0), (-1 / T, 0)),
            {"fraction": "ZZ", "parameters": ["T"], "order": "lex"},
        ),
    ],
    ids=[
        "ZZ",
        "QQ",
        "ZZ_I",
        "QQ_I",
        "sqrt 2",
        "sqrt -23",
        "ZZ[T]",
        "QQ[T] before ZZ(T)",
        "ZZ_I[T]",
        "ZZ(T)",
    ],
)
def test_the_domain_of_a_collision_is_the_first_that_holds_it(
    certificate: Callable[[], Certificate], domain: Any
) -> None:
    """FMT-8: the order in which ``dumps`` tries the domains."""
    made = certificate()
    document = json.loads(made.dumps())

    assert document["collisions"][0]["domain"] == domain
    assert round_trip(made).verify() is None


def test_a_collision_over_a_field_of_fractions_is_written_over_it() -> None:
    """No polynomial ring contains ``ZZ(T)``, so the first candidates are passed."""
    certificate = SMALL["a map over ZZ(T)"]()
    domain = json.loads(certificate.dumps())["collisions"][0]["domain"]

    assert domain == {"fraction": "ZZ", "parameters": ["T"], "order": "lex"}


def test_a_reader_accepts_a_domain_that_dumps_would_not_choose() -> None:
    """FMT-8: a base lies in a polynomial ring over it, and a reader allows that."""

    def widen(document: Any) -> None:
        entry = collision(document)
        entry["domain"] = {"polynomial": "ZZ", "parameters": ["T"], "order": "lex"}
        for coordinates in [*entry["points"], entry["image"]]:
            for position, value in enumerate(coordinates):
                coordinates[position] = [] if value == "0" else [[[0], value]]

    text = squared((1, 0), (-1, 0)).dumps()
    widened = Certificate.loads(edited(text, widen))

    assert widened.collisions == Certificate.loads(text).collisions
    assert widened.dumps() == text


t1, t_1 = sp.symbols("t1 t_1")


@pytest.mark.parametrize(
    ("points", "domain"),
    [
        pytest.param(
            ((T, 0), (-T, 0)),
            {"polynomial": "ZZ", "parameters": ["T"], "order": "lex"},
            id="T and -T",
        ),
        pytest.param(
            ((1 / T, 0), (-1 / T, 0)),
            {"fraction": "ZZ", "parameters": ["T"], "order": "lex"},
            id="1/T and -1/T",
        ),
        pytest.param(
            ((t1 + t_1 / 2, 0), (-t1 - t_1 / 2, 0)),
            {"polynomial": "QQ", "parameters": ["t1", "t_1"], "order": "lex"},
            id="two names, one with an underscore",
        ),
    ],
)
def test_a_parametric_collision_of_a_map_over_a_base_is_written(
    points: tuple[tuple[sp.Expr, ...], ...], domain: Any
) -> None:
    """FMT-8 since work package 6.4 of milestone 0.10, finding 4 of an audit.

    The map is over ``ZZ`` and the points hold parameters. The readers
    accepted such a file before, and ``dumps`` refused it under FMT-5. Now it
    writes the domain in the free symbols, sorted by name, and the file reads
    back to the certificate it was written from.
    """
    made = squared(*points)
    text = made.dumps()

    assert json.loads(text)["collisions"][0]["domain"] == domain
    assert round_trip(made).collisions == made.collisions
    assert Certificate.loads(text).dumps() == text
    assert kellermap_check.check(text).verdict == kellermap_check.VERIFIED


def test_the_file_of_the_audit_is_written_back() -> None:
    """The file of finding 4: ``x^2`` over ``ZZ`` and ``t, -t`` over ``ZZ[t]``."""
    document = {
        "format": "kellermap-certificate",
        "version": 1,
        "steps": [],
        "maps": [
            {
                "ring": {"domain": "ZZ", "generators": ["x"], "order": "lex"},
                "components": [[[[2], "1"]]],
            }
        ],
        "collisions": [
            {
                "map": 0,
                "domain": {"polynomial": "ZZ", "order": "lex", "parameters": ["t"]},
                "points": [[[[[1], "1"]]], [[[[1], "-1"]]]],
                "image": [[[[2], "1"]]],
            }
        ],
    }
    text = json.dumps(document)
    written = Certificate.loads(text).dumps()

    assert json.loads(written)["collisions"][0]["domain"] == {
        "polynomial": "ZZ",
        "parameters": ["t"],
        "order": "lex",
    }
    assert Certificate.loads(written).collisions == Certificate.loads(text).collisions


def test_a_parameter_with_assumptions_is_refused_when_written() -> None:
    """FMT-7 for the parameters of a collision, as for those of a map."""
    s = sp.Symbol("s", positive=True)
    made = squared((s, 0), (-s, 0))

    with pytest.raises(VerificationError) as refusal:
        made.dumps()

    assert (refusal.value.obligation, refusal.value.location) == (
        "FMT-7",
        "collision 0",
    )


def test_a_polynomial_ring_does_not_contain_a_field_of_fractions() -> None:
    def narrow(document: Any) -> None:
        collision(document)["domain"]["polynomial"] = collision(document)["domain"].pop(
            "fraction"
        )

    text = SMALL["a map over ZZ(T)"]().dumps()

    refused(edited(text, narrow), "FMT-8", "collision 0")


def test_a_collision_over_a_map_over_qq_i_stays_there() -> None:
    lifted = over_field(PolynomialMap((x, y), (x**2, y + sp.I * x**2)))
    certificate = Certificate(lifted, ((0, Collision.at(lifted, ((1, 0), (-1, 0)))),))

    assert json.loads(certificate.dumps())["collisions"][0]["domain"] == "QQ_I"


# --------------------------------------------------------------------------
# What dumps refuses
# --------------------------------------------------------------------------


def unwritable(certificate: Certificate, obligation: str, location: str) -> None:
    with pytest.raises(VerificationError) as refusal:
        certificate.dumps()

    assert (refusal.value.obligation, refusal.value.location) == (
        obligation,
        location,
    ), str(refusal.value)


def test_a_finite_field_is_not_written() -> None:
    ring, gx = sp.ring("x", sp.GF(5))

    unwritable(Certificate(PolynomialMap.from_ring(ring, [gx])), "FMT-5", "map 0")


def test_an_algebraic_field_is_not_written_for_a_map() -> None:
    field = sp.QQ.algebraic_field(sp.sqrt(2))
    ring, gx = sp.ring("x", field)

    unwritable(Certificate(PolynomialMap.from_ring(ring, [gx])), "FMT-5", "map 0")


def test_a_polynomial_ring_over_a_polynomial_ring_is_not_written() -> None:
    domain = sp.QQ.poly_ring(T).poly_ring(sp.Symbol("S"))
    ring, gx = sp.ring("x", domain)

    unwritable(Certificate(PolynomialMap.from_ring(ring, [gx])), "FMT-5", "map 0")


def test_a_symbol_with_assumptions_is_not_written() -> None:
    positive = sp.Symbol("x", positive=True)

    unwritable(Certificate(PolynomialMap((positive,), (positive,))), "FMT-7", "map 0")


def test_a_name_outside_the_pattern_is_not_written() -> None:
    odd = sp.Symbol("x'")

    unwritable(Certificate(PolynomialMap((odd,), (odd,))), "FMT-7", "map 0")


def test_a_monomial_order_outside_the_list_is_not_written() -> None:
    ring, gx = sp.ring("x", sp.QQ, "ilex")

    unwritable(Certificate(PolynomialMap.from_ring(ring, [gx])), "FMT-1", "map 0")


def test_a_collision_that_needs_two_roots_is_not_written() -> None:
    points = ((sp.sqrt(2) + sp.I, 0), (-sp.sqrt(2) - sp.I, 0))

    unwritable(squared(*points), "FMT-5", "collision 0")


def test_a_step_type_the_format_does_not_know_is_not_written() -> None:
    """FMT-3. A ``Step`` written outside this library has no form in a file."""

    class Identity:
        provenance = Provenance.SUPPLIED
        filtration_level = float("inf")

        def __init__(self, source: PolynomialMap) -> None:
            self.source = source
            self.target = source

        def verify(self) -> None:
            return None

        def transport(self, collision: Collision) -> Collision:
            return collision

    unwritable(Certificate(Reduction((Identity(SQUARE),))), "FMT-3", "step 0")


# --------------------------------------------------------------------------
# What loads refuses: the file as a whole, FMT-1 and FMT-2
# --------------------------------------------------------------------------


SMALL_TEXT = small_chain().dumps()
FOLD_TEXT = folded((1 / T, 0), (-1 / T, 0)).dumps()
PARAMETRIC_TEXT = parametric().dumps()
QUOTIENT_TEXT = SMALL["a map over ZZ(T)"]().dumps()
SQUARE_TEXT = squared((sp.I / 2, 0), (-sp.I / 2, 0)).dumps()


TEXTS = [
    pytest.param("not json", "FMT-1", id="not JSON"),
    pytest.param("[]", "FMT-1", id="not an object"),
    pytest.param('{"a": 1, "a": 2}', "FMT-1", id="a key twice"),
    pytest.param('{"a": NaN}', "FMT-1", id="NaN"),
    pytest.param('{"a": 1.5}', "FMT-6", id="a float"),
]


@pytest.mark.parametrize(("text", "obligation"), TEXTS)
def test_text_that_is_no_file_is_refused(text: str, obligation: str) -> None:
    refused(text, obligation, "file")


FRAME_EDITS = [
    pytest.param(lambda d: d.update(format="other"), "FMT-1", id="format"),
    pytest.param(lambda d: d.update(version=2), "FMT-1", id="version"),
    pytest.param(lambda d: d.update(version=True), "FMT-1", id="a boolean version"),
    pytest.param(lambda d: d.update(extra=1), "FMT-1", id="an unknown key"),
    pytest.param(lambda d: d.pop("steps"), "FMT-1", id="a missing key"),
    pytest.param(lambda d: d.update(maps={}), "FMT-1", id="maps not a list"),
    pytest.param(lambda d: d["maps"].pop(), "FMT-2", id="a map short"),
]


@pytest.mark.parametrize(("edit", "obligation"), FRAME_EDITS)
def test_the_frame_of_a_file_is_checked(edit: Edit, obligation: str) -> None:
    refused(edited(SMALL_TEXT, edit), obligation, "file")


# --------------------------------------------------------------------------
# Maps, names and numbers: FMT-5, FMT-6 and FMT-7
# --------------------------------------------------------------------------


def ring_of(document: Any) -> Any:
    return document["maps"][0]["ring"]


def first_term(document: Any) -> Any:
    return document["maps"][0]["components"][0][0]


MAP_EDITS = [
    pytest.param(
        lambda d: ring_of(d).update(generators=["x", "1y"]),
        "FMT-7",
        id="a name outside the pattern",
    ),
    pytest.param(
        lambda d: ring_of(d).update(generators=["x", "x"]),
        "FMT-7",
        id="two equal names",
    ),
    pytest.param(
        lambda d: ring_of(d).update(generators=[]), "FMT-7", id="no generator"
    ),
    pytest.param(
        lambda d: ring_of(d).update(generators=[1, "y"]),
        "FMT-1",
        id="a name that is not a string",
    ),
    pytest.param(
        lambda d: ring_of(d).update(order="ilex"),
        "FMT-1",
        id="an order outside the list",
    ),
    pytest.param(
        lambda d: ring_of(d).update(domain="RR"), "FMT-5", id="an unknown domain"
    ),
    pytest.param(
        lambda d: ring_of(d).update(domain={"quadratic": "2"}),
        "FMT-5",
        id="a quadratic field for a map",
    ),
    pytest.param(
        lambda d: ring_of(d).update(
            domain={"polynomial": "RR", "parameters": ["T"], "order": "lex"}
        ),
        "FMT-5",
        id="an unknown base",
    ),
    pytest.param(
        lambda d: ring_of(d).update(
            domain={"polynomial": "QQ", "parameters": [], "order": "lex"}
        ),
        "FMT-7",
        id="no parameter",
    ),
    pytest.param(
        lambda d: ring_of(d).update(
            domain={"polynomial": "QQ", "parameters": ["x"], "order": "lex"}
        ),
        "FMT-7",
        id="a parameter named like a generator",
    ),
    pytest.param(
        lambda d: d["maps"][0]["components"].pop(), "FMT-1", id="a component short"
    ),
    pytest.param(
        lambda d: first_term(d).append(1), "FMT-1", id="a term of three parts"
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(0, [1]),
        "FMT-6",
        id="an exponent vector too short",
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(0, [-1, 0]),
        "FMT-6",
        id="a negative exponent",
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(0, [True, 0]),
        "FMT-1",
        id="a boolean exponent",
    ),
    pytest.param(
        lambda d: d["maps"][0]["components"][0].append([first_term(d)[0], "5"]),
        "FMT-6",
        id="two terms with one exponent vector",
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "0"), "FMT-6", id="a zero coefficient"
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "01"), "FMT-6", id="a leading zero"
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "-0"), "FMT-6", id="minus zero"
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "+1"), "FMT-6", id="a plus sign"
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "2/4"), "FMT-6", id="not in lowest terms"
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "3/1"),
        "FMT-6",
        id="a denominator of one",
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, "1/-2"),
        "FMT-6",
        id="a negative denominator",
    ),
    pytest.param(
        lambda d: first_term(d).__setitem__(1, 1),
        "FMT-1",
        id="a number that is not a string",
    ),
]


@pytest.mark.parametrize(("edit", "obligation"), MAP_EDITS)
def test_a_map_breaking_a_rule_of_the_format_is_refused(
    edit: Edit, obligation: str
) -> None:
    refused(edited(SMALL_TEXT, edit), obligation, "map 0")


def test_an_integer_domain_refuses_a_fraction() -> None:
    text = descent().dumps()

    refused(
        edited(text, lambda d: first_term(d).__setitem__(1, "1/2")), "FMT-6", "map 0"
    )


GAUSSIAN_VALUES = [
    pytest.param(["1", "2", "3"], "FMT-1", id="a triple"),
    pytest.param(["1/2", "0"], "FMT-6", id="not a Gaussian integer"),
]


@pytest.mark.parametrize(("value", "obligation"), GAUSSIAN_VALUES)
def test_a_gaussian_element_is_a_pair_of_integers(value: Any, obligation: str) -> None:
    text = squared((sp.I, 0), (-sp.I, 0)).dumps()

    refused(
        edited(text, lambda d: d["collisions"][0]["points"][0].__setitem__(0, value)),
        obligation,
        "collision 0",
    )


def test_a_denominator_of_zero_is_refused() -> None:
    def zero(document: Any) -> None:
        document["collisions"][0]["points"][0][0]["denominator"] = []

    refused(edited(FOLD_TEXT, zero), "FMT-6", "collision 0")


def test_a_fraction_needs_both_parts() -> None:
    def half(document: Any) -> None:
        del document["collisions"][0]["points"][0][0]["denominator"]

    refused(edited(FOLD_TEXT, half), "FMT-1", "collision 0")


@pytest.mark.parametrize("value", ["4", "1", "0", "-1", "1/2", "8"])
def test_a_quadratic_field_names_a_square_free_integer(value: str) -> None:
    text = gao().dumps()

    def domain(document: Any) -> None:
        document["collisions"][0]["domain"] = {"quadratic": value}

    refused(edited(text, domain), "FMT-5", "collision 0")


# --------------------------------------------------------------------------
# Steps: FMT-1, FMT-3, FMT-4, and the invariants of the constructors
# --------------------------------------------------------------------------


def step(document: Any, index: int) -> Any:
    return document["steps"][index]


STEP_EDITS = [
    pytest.param(
        lambda d: d["steps"].__setitem__(0, []),
        "FMT-1",
        "step 0",
        id="a step that is not an object",
    ),
    pytest.param(
        lambda d: step(d, 0).update(type="Unknown"),
        "FMT-1",
        "step 0",
        id="an unknown type",
    ),
    pytest.param(lambda d: step(d, 0).pop("type"), "FMT-1", "step 0", id="no type"),
    pytest.param(
        lambda d: step(d, 0).update(type=1),
        "FMT-1",
        "step 0",
        id="a type that is not a string",
    ),
    pytest.param(
        lambda d: step(d, 0).pop("normalizing"), "FMT-1", "step 0", id="a missing field"
    ),
    pytest.param(
        lambda d: step(d, 0).update(normalizing=1),
        "FMT-1",
        "step 0",
        id="an integer where a boolean belongs",
    ),
    pytest.param(
        lambda d: step(d, 0).update(shift=["0"]),
        "TRA-1",
        "step 0",
        id="a shift of the wrong length",
    ),
    pytest.param(
        lambda d: step(d, 1).update(left={"carried": 0}),
        "BCW-10",
        "step 1",
        id="a carried slot on the target component",
    ),
    pytest.param(
        lambda d: step(d, 1).update(left={"carried": -1}),
        "BCW-10",
        "step 1",
        id="a negative carried slot",
    ),
    pytest.param(
        lambda d: step(d, 1).update(left={"other": 0}),
        "FMT-1",
        "step 1",
        id="a slot of neither kind",
    ),
    pytest.param(
        lambda d: step(d, 1).update(filtration_level=2),
        "BCW-6",
        "step 1",
        id="a level outside zero and one",
    ),
    pytest.param(
        lambda d: step(d, 1).update(coefficient="0"),
        "BCW-11",
        "step 1",
        id="a coefficient of zero",
    ),
    pytest.param(
        lambda d: step(d, 1)["left"]["fresh"].update(variable="x"),
        "BCW-2",
        "step 1",
        id="a fresh variable already taken",
    ),
    pytest.param(
        lambda d: step(d, 2)["transformation"].append({}),
        "FMT-1",
        "step 2",
        id="a linear factor of no kind",
    ),
    pytest.param(
        lambda d: step(d, 2)["transformation"][0]["transvection"].update(source=0),
        "LIN-2",
        "step 2",
        id="a transvection on one coordinate",
    ),
    pytest.param(
        lambda d: step(d, 2)["transformation"][1]["transposition"].update(second=0),
        "LIN-2",
        "step 2",
        id="a transposition of one coordinate",
    ),
    pytest.param(
        lambda d: step(d, 2)["transformation"][2]["dilation"].update(coefficient="0"),
        "LIN-2",
        "step 2",
        id="a dilation by zero",
    ),
]


@pytest.mark.parametrize(("edit", "obligation", "location"), STEP_EDITS)
def test_a_step_breaking_its_constructor_is_refused_with_its_identifier(
    edit: Edit, obligation: str, location: str
) -> None:
    """FMT-10: a constructor invariant cites the identifier it carries.

    The cause is the constructor's own exception, a ``ValueError``.
    """
    failure = refused(edited(SMALL_TEXT, edit), obligation, location)

    if obligation not in ("FMT-1",):
        assert isinstance(failure.__cause__, ValueError)


def test_a_factor_of_a_descent_on_its_own_variable_cites_dsc_4() -> None:
    def own(document: Any) -> None:
        step(document, 0)["left"][0]["polynomial"] = [[[1, 0, 0], "1"]]

    refused(edited(descent().dumps(), own), "DSC-4", "step 0")


def test_a_written_target_that_the_descent_does_not_derive_cites_dsc_1() -> None:
    """FMT-4: the one comparison ``loads`` makes."""

    def moved(document: Any) -> None:
        document["maps"][1]["components"][0].append([[0, 0], "1"])

    refused(edited(descent().dumps(), moved), "DSC-1", "step 0")


def test_a_descent_that_is_not_triangular_is_refused_where_it_stands() -> None:
    """The derived target cannot be formed, and DSC-3 says so with the step."""

    def untouched(document: Any) -> None:
        step(document, 0)["left"] = []

    refused(edited(descent().dumps(), untouched), "DSC-3", "step 0")


def test_a_step_of_every_other_type_breaking_its_constructor_is_refused() -> None:
    """One invariant each for the unipotent step, the homogenization and the lift."""
    text = pipeline().dumps()

    refused(edited(text, lambda d: step(d, 0)["variables"].pop()), "UNI-5", "step 0")
    refused(edited(text, lambda d: step(d, 1).update(variable="x")), "HOM-4", "step 1")
    refused(edited(text, lambda d: step(d, 2)["variables"].pop()), "SYM-5", "step 2")


def test_a_basis_breaking_its_constructor_is_refused(
    thompson_compressed: CompressionStep,
) -> None:
    text = Certificate(Reduction((thompson_compressed,))).dumps()

    refused(edited(text, lambda d: step(d, 0)["basis"].pop()), "CHC-5", "step 0")


# --------------------------------------------------------------------------
# Collisions and the witness: FMT-7, FMT-8 and FMT-9
# --------------------------------------------------------------------------


def collision(document: Any) -> Any:
    return document["collisions"][0]


COLLISION_EDITS = [
    pytest.param(
        SQUARE_TEXT,
        lambda d: collision(d).update(map=1),
        "FMT-8",
        id="a position past the maps",
    ),
    pytest.param(
        SQUARE_TEXT,
        lambda d: collision(d).update(domain="ZZ_I"),
        "FMT-6",
        id="an element outside the stated domain",
    ),
    pytest.param(
        FOLD_TEXT,
        lambda d: collision(d).update(domain="QQ_I"),
        "FMT-8",
        id="a domain without the map's",
    ),
    pytest.param(
        FOLD_TEXT,
        lambda d: collision(d).update(
            domain={"fraction": "ZZ", "parameters": ["x"], "order": "lex"}
        ),
        "FMT-7",
        id="a parameter named like a generator",
    ),
    pytest.param(
        FOLD_TEXT,
        lambda d: collision(d).update(
            domain={"fraction": "ZZ", "parameters": ["S"], "order": "lex"}
        ),
        "FMT-8",
        id="fractions in another parameter",
    ),
    pytest.param(
        FOLD_TEXT,
        lambda d: collision(d)["points"].__setitem__(1, collision(d)["points"][0]),
        "COL-4",
        id="two equal points",
    ),
    pytest.param(
        FOLD_TEXT, lambda d: collision(d)["points"].pop(), "COL-4", id="one point"
    ),
]


@pytest.mark.parametrize(("text", "edit", "obligation"), COLLISION_EDITS)
def test_a_collision_breaking_a_rule_is_refused(
    text: str, edit: Edit, obligation: str
) -> None:
    refused(edited(text, edit), obligation, "collision 0")


# --------------------------------------------------------------------------
# A value of the wrong type where a string is read: FMT-1
#
# The audit of 0.9.0rc1 found the checker's reader testing a value for
# membership in a table before testing that it is a string, so a list or an
# object raised TypeError there. Two places, the base of a domain and the type
# of a step. The library's reader refused both under FMT-1. The table runs
# through both readers: here, and in tests/test_checker.py.
# --------------------------------------------------------------------------


def _base(document: Any, value: Any) -> None:
    document["maps"][0]["ring"]["domain"]["polynomial"] = value


def _fraction_base(document: Any, value: Any) -> None:
    document["maps"][0]["ring"]["domain"]["fraction"] = value


def _collision_base(document: Any, value: Any) -> None:
    document["collisions"][0]["domain"] = {
        "polynomial": value,
        "parameters": ["T"],
        "order": "lex",
    }


def _step_type(document: Any, value: Any) -> None:
    document["steps"][0]["type"] = value


WRONG_TYPES = [
    pytest.param([], id="an array"),
    pytest.param({}, id="an object"),
    pytest.param(0, id="a number"),
    pytest.param(True, id="a boolean"),
    pytest.param(None, id="null"),
]

TYPE_EDITS = [
    pytest.param(
        text, lambda d, change=change, value=value: change(d, value), location, id=id_
    )
    for text, change, location, kind in (
        (PARAMETRIC_TEXT, _base, "map 0", "the base of a polynomial domain"),
        (QUOTIENT_TEXT, _fraction_base, "map 0", "the base of a fraction domain"),
        (FOLD_TEXT, _collision_base, "collision 0", "the base of a collision domain"),
        (SMALL_TEXT, _step_type, "step 0", "the type of a step"),
    )
    for value, id_ in (
        (param.values[0], f"{kind}, {param.id}") for param in WRONG_TYPES
    )
]


@pytest.mark.parametrize(("text", "edit", "location"), TYPE_EDITS)
def test_a_value_of_another_type_where_a_string_is_read_is_refused(
    text: str, edit: Edit, location: str
) -> None:
    refused(edited(text, edit), "FMT-1", location)


WITNESS_EDITS = [
    pytest.param(
        lambda d: d["witness"].update(step=0), "FMT-9", id="a step that is not a lift"
    ),
    pytest.param(
        lambda d: d["witness"].update(step=0, collision=0),
        "FMT-9",
        id="a step that is not a lift, with a collision at its target",
    ),
    pytest.param(
        lambda d: d["witness"].update(step=2), "FMT-9", id="a step past the steps"
    ),
    pytest.param(
        lambda d: d["witness"].update(collision=0),
        "FMT-9",
        id="a collision at another position",
    ),
    pytest.param(
        lambda d: d["witness"].update(collision=5),
        "FMT-9",
        id="a collision past the collisions",
    ),
    pytest.param(lambda d: d["witness"].update(depth=0), "VAN-3", id="a depth of zero"),
    pytest.param(
        lambda d: d["witness"].update(depth=True), "FMT-1", id="a boolean depth"
    ),
    pytest.param(lambda d: d["witness"].update(extra=1), "FMT-1", id="an unknown key"),
]


@pytest.mark.parametrize(("edit", "obligation"), WITNESS_EDITS)
def test_a_witness_breaking_a_rule_is_refused(
    witness_text: str, edit: Edit, obligation: str
) -> None:
    refused(edited(witness_text, edit), obligation, "witness")


# --------------------------------------------------------------------------
# The positive controls of CHK-8, read here by the library
# --------------------------------------------------------------------------


def test_the_points_of_a_collision_in_another_order_are_accepted() -> None:
    def reorder(document: Any) -> None:
        collision(document)["points"].reverse()

    original = Certificate.loads(FOLD_TEXT)
    reordered = Certificate.loads(edited(FOLD_TEXT, reorder))

    assert reordered.collisions == original.collisions
    assert reordered.dumps() == FOLD_TEXT
    assert reordered.verify() is None


def test_a_fraction_scaled_by_a_constant_is_the_same_element() -> None:
    """FMT-6: the one value with more than one spelling, compared by value."""

    def scale(document: Any) -> None:
        for entry in collision(document)["points"][0]:
            for part in ("numerator", "denominator"):
                for term in entry[part]:
                    term[1] = str(2 * int(term[1]))

    scaled = edited(FOLD_TEXT, scale)

    assert scaled != FOLD_TEXT
    assert (
        Certificate.loads(scaled).collisions == Certificate.loads(FOLD_TEXT).collisions
    )
    assert Certificate.loads(scaled).dumps() == FOLD_TEXT


# --------------------------------------------------------------------------
# The certificate itself: FMT-8, FMT-9 and FMT-11
# --------------------------------------------------------------------------


def test_a_position_outside_the_maps_is_refused_by_the_constructor() -> None:
    with pytest.raises(InvariantError) as refusal:
        Certificate(SQUARE, ((1, Collision.at(SQUARE, ((1, 0), (-1, 0)))),))

    assert refusal.value.obligation == "FMT-8"


def test_a_witness_outside_the_certificate_is_refused_by_the_constructor(
    thompson_lift: SymmetricLiftStep, thompson_compressed: CompressionStep
) -> None:
    pair = thompson_compressed.transport(examples.thompson24_homogeneous_collision())
    lifted = thompson_lift.transport(pair)
    witness = VanishingWitness(thompson_lift, lifted)

    with pytest.raises(InvariantError) as refusal:
        Certificate(Reduction((thompson_lift,)), (), witness)

    assert refusal.value.obligation == "FMT-9"


@pytest.mark.parametrize(
    "arguments",
    [
        ("not a chain",),
        (SQUARE, ((0, "not a collision"),)),
        (SQUARE, ((True, Collision.at(SQUARE, ((1, 0), (-1, 0)))),)),
        (SQUARE, (), "not a witness"),
    ],
    ids=["chain", "collision", "position", "witness"],
)
def test_arguments_of_the_wrong_type_are_refused(arguments: tuple[Any, ...]) -> None:
    with pytest.raises(TypeError):
        Certificate(*arguments)


def test_a_collision_that_fails_names_its_place() -> None:
    """FMT-11: the obligation of the part, and the collision it failed in."""
    wrong = Collision(((1, 0), (-1, 0)), (2, 0))

    with pytest.raises(VerificationError) as failure:
        Certificate(SQUARE, ((0, wrong),)).verify()

    assert (failure.value.obligation, failure.value.location) == (
        "COL-3",
        "collision 0",
    )


def test_a_map_with_a_float_is_refused_in_memory() -> None:
    """COL-8 at the collision. The checker refused the file of this map, and
    until ``0.10.0rc3`` ``Certificate.verify`` accepted it: both points of
    ``x + 10^20`` round to the image ``10^20``."""
    rounded = PolynomialMap((x,), (x + sp.Float(10**20),))
    claimed = Collision(((0,), (1,)), (10**20,))

    with pytest.raises(VerificationError) as failure:
        Certificate(rounded, ((0, claimed),)).verify()

    assert (failure.value.obligation, failure.value.location) == (
        "COL-8",
        "collision 0",
    )


def test_a_step_that_fails_names_its_step() -> None:
    def changed(document: Any) -> None:
        document["maps"][2]["components"][1].append([[0, 0, 0], "7"])

    failure_text = edited(SMALL_TEXT, changed)

    with pytest.raises(VerificationError) as failure:
        Certificate.loads(failure_text).verify()

    assert failure.value.location == "step 1"


def test_a_witness_that_fails_names_the_witness(
    witness_text: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The witness of Thompson's map verifies, so its failure is simulated.

    What is checked is only that ``Certificate.verify`` attaches the place.
    """
    certificate = Certificate.loads(witness_text)

    def fail(self: VanishingWitness) -> None:
        raise VerificationError("VAN-4", "simulated")

    monkeypatch.setattr(VanishingWitness, "verify", fail)

    with pytest.raises(VerificationError) as failure:
        certificate.verify()

    assert (failure.value.obligation, failure.value.location) == ("VAN-4", "witness")


# --------------------------------------------------------------------------
# The licence rule
# --------------------------------------------------------------------------

SKIPPED = {
    ".git",
    ".venv",
    "dist",
    "build_env",
    "min_env",
    "sdist_env",
    "sdist_tree",
    "sdist_build",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}
"""Directories at the top of the tree that a build or a tool creates.

No distribution ships them. Only the top of the tree is meant: a directory or
a file of one of these names further down is searched like any other. Until
work package 6.2 of milestone 0.10 a part of that name anywhere in the path,
the file name included, left the path out, and the source archive shipped a
file ``docs/dist`` that the search did not read.
"""


def tree_files(root: Path) -> Iterator[tuple[str, bytes]]:
    """Yield every file under ``root`` with its path in POSIX form and its bytes.

    The directories of ``SKIPPED`` are left out at the top and nowhere else.
    """
    for top in sorted(root.iterdir()):
        if top.name in SKIPPED:
            continue
        for path in [top] if top.is_file() else sorted(top.rglob("*")):
            if not path.is_file():
                continue
            try:
                data = path.read_bytes()
            except OSError:  # pragma: no cover - a file that vanished meanwhile
                continue
            yield path.relative_to(root).as_posix(), data


def is_certificate(data: bytes) -> bool:
    """Return whether ``data`` is a certificate of this format.

    By content and not by name, since a file can be called anything. A text
    that is a JSON object whose ``format`` is the one of FMT-1 is one.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    if not text.lstrip().startswith("{"):
        return False
    try:
        document = json.loads(text)
    except ValueError:
        return False

    return (
        isinstance(document, dict) and document.get("format") == "kellermap-certificate"
    )


def certificate_files(root: Path) -> list[str]:
    """Return every file under ``root`` that is a certificate of this format."""
    return [name for name, data in tree_files(root) if is_certificate(data)]


CERTIFICATES = {
    "docs/certificates/securityqq10.json": "securityqq10",
    "docs/certificates/alpoege12.json": "alpoege12",
    "docs/certificates/spacerat11.json": "spacerat11",
}
"""The certificate files the tree may hold, each with its chain in ``chains``.

``docs/contracts.md`` under "Files and the licence rule" says what a file has
to meet to be on this list, and ``docs/certificates/README.md`` carries the
notices of the listed files.
"""


def unlisted(root: Path) -> list[str]:
    """Return the certificate files under ``root`` that the list does not name."""
    return [name for name in certificate_files(root) if name not in CERTIFICATES]


def test_the_repository_holds_only_the_listed_certificate_files() -> None:
    """``docs/contracts.md`` under "Files and the licence rule".

    A file of a chain carries the values of its maps, and some maps of these
    chains have no licence. So a file stands in the tree only where the list
    names it. The tests write their own files in memory or into a temporary
    directory.
    """
    assert unlisted(ROOT) == []
    assert sorted(certificate_files(ROOT)) == sorted(CERTIFICATES)


def test_a_file_not_on_the_list_is_found(tmp_path: Path) -> None:
    """The control: the list lets its own file through and nothing else."""
    listed = tmp_path / "docs" / "certificates" / "securityqq10.json"
    listed.parent.mkdir(parents=True)
    listed.write_text(SMALL_TEXT, encoding="utf-8")
    (tmp_path / "docs" / "other.json").write_text(SMALL_TEXT, encoding="utf-8")

    assert unlisted(tmp_path) == ["docs/other.json"]


def test_a_file_named_like_a_build_directory_is_found(tmp_path: Path) -> None:
    """The control of finding 2 of the audit of ``0.10.0rc1``.

    A file called ``dist`` below the top, and a directory of that name below
    the top, are searched. A directory ``dist`` at the top is not.
    """
    (tmp_path / "docs" / "dist").mkdir(parents=True)
    (tmp_path / "docs" / "dist" / "chain.json").write_text(SMALL_TEXT, "utf-8")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "dist").write_text(SMALL_TEXT, encoding="utf-8")
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist" / "chain.json").write_text(SMALL_TEXT, encoding="utf-8")

    assert certificate_files(tmp_path) == ["docs/dist/chain.json", "scripts/dist"]


def written_today(name: str) -> bytes:
    """Return the bytes ``dumps`` writes for one chain of ``tests/chains.py``."""
    return chains.certificate(name).dumps().encode("ascii")


@pytest.mark.parametrize("path", sorted(CERTIFICATES))
def test_a_listed_file_is_the_one_the_library_writes_today(path: str) -> None:
    """The file in the tree and the chain it records cannot drift apart.

    It is compared byte for byte with what ``dumps`` writes for the chain
    ``tests/chains.py`` builds, since FMT-12 makes the bytes what a hash of the
    file cites. A change of the format or of the chain fails here until the
    file is written again. The checker has to verify it, which is what a
    reader outside the project will run.
    """
    data = (ROOT / path).read_bytes()

    assert data == written_today(CERTIFICATES[path]), (
        f"{path} is stale: write chains.certificate("
        f"{CERTIFICATES[path]!r}).dumps() to it"
    )
    assert kellermap_check.check(data.decode("ascii")).verdict == (
        kellermap_check.VERIFIED
    )


def test_a_listed_file_with_other_line_ends_is_stale() -> None:
    """The control: CRLF at the end is a change of the bytes.

    Read as text, the two are equal, and that is what the test compared until
    work package 6.2. The checker still accepts the file, which is why the
    comparison of bytes has to be made by the test.
    """
    data = written_today("securityqq10")
    changed = data.replace(b"\n", b"\r\n")

    assert changed != data
    assert changed.decode("ascii").splitlines() == data.decode("ascii").splitlines()
    assert kellermap_check.check(changed.decode("ascii")).verdict == (
        kellermap_check.VERIFIED
    )


def test_the_line_ends_of_the_listed_files_are_fixed() -> None:
    """``.gitattributes`` keeps a checkout from writing CRLF into the files."""
    rules = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()

    assert "docs/certificates/*.json text eol=lf" in rules


def test_the_notices_of_the_listed_files_stand_beside_them() -> None:
    """The licences ask for their notices to go with the values.

    FMT-1 allows no key for a notice, so they stand in a file beside the
    certificates. The MIT notice of keller-zero, and the CC BY attribution
    of the paper that prints Alpoege's map.
    """
    notices = " ".join(
        (ROOT / "docs" / "certificates" / "README.md")
        .read_text(encoding="utf-8")
        .split()
    )

    assert "Copyright (c) 2026 Open Challenge List contributors" in notices
    assert (
        "The above copyright notice and this permission notice shall be included "
        "in all copies or substantial portions of the Software."
    ) in notices
    assert "arXiv:2608.05392v1" in notices
    assert "https://creativecommons.org/licenses/by/4.0/" in notices


def test_the_search_finds_a_certificate_file(tmp_path: Path) -> None:
    """The control: a file ``dumps`` wrote is found, under any name."""
    (tmp_path / "notes.txt").write_text("not a certificate", encoding="utf-8")
    (tmp_path / "other.json").write_text('{"format": "other"}', encoding="utf-8")
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")
    (tmp_path / "chain.data").write_text(SMALL_TEXT, encoding="utf-8")
    (tmp_path / "binary").write_bytes(bytes([0xFF, 0xFE, 0x00]))

    assert certificate_files(tmp_path) == ["chain.data"]


# --------------------------------------------------------------------------
# The number of digits: FMT-6 since work package 6.5 of milestone 0.10
# --------------------------------------------------------------------------


NINES = 10**DIGITS - 1
"""The largest integer a file holds. It has 4300 digits."""


def long_map(coefficient: Any) -> Certificate:
    return Certificate(PolynomialMap((x, y), (x + coefficient * y**2, y)))


def with_exponent(spelling: str) -> str:
    """Return the small chain with its first exponent written as ``spelling``."""
    text = edited(SMALL_TEXT, lambda d: first_term(d)[0].__setitem__(0, 271828))
    assert text.count("271828") == 1

    return text.replace("271828", spelling)


def quadratic(spelling: str) -> str:
    """Return Gao's file with the radicand of its field written as ``spelling``."""

    def domain(document: Any) -> None:
        document["collisions"][0]["domain"] = {"quadratic": spelling}

    return edited(gao().dumps(), domain)


WIDEST_TEXT = long_map(NINES).dumps()
NARROWEST_TEXT = long_map(sp.Rational(1, NINES)).dumps()

LONG_TEXTS = [
    pytest.param(
        WIDEST_TEXT.replace(str(NINES), f"1{NINES}"), "map 0", id="a coefficient"
    ),
    pytest.param(
        WIDEST_TEXT.replace(str(NINES), f"-1{NINES}"),
        "map 0",
        id="a negative coefficient",
    ),
    pytest.param(
        NARROWEST_TEXT.replace(f"/{NINES}", f"/1{NINES}"), "map 0", id="a denominator"
    ),
    pytest.param(
        SMALL_TEXT.replace('"version":1', '"version":1' + "0" * DIGITS),
        "file",
        id="the version",
    ),
    pytest.param(with_exponent("1" + "0" * DIGITS), "file", id="an exponent"),
    pytest.param(quadratic("1" * (DIGITS + 1)), "collision 0", id="a radicand"),
]
"""Files with one value of 4301 digits, and where the readers refuse them.

A JSON integer is refused while the text is parsed, before its place is known.
"""

WITHIN_TEXTS = [
    pytest.param(WIDEST_TEXT, id="a coefficient"),
    pytest.param(WIDEST_TEXT.replace(str(NINES), f"-{NINES}"), id="a negative one"),
    pytest.param(NARROWEST_TEXT, id="a denominator"),
]
"""The controls: files with a value of 4300 digits, which a file holds."""


def test_the_limit_is_the_default_of_python() -> None:
    """FMT-6 names 4300, and both readers hold the same number."""
    assert DIGITS == 4300
    assert kellermap_check._reading.DIGITS == DIGITS
    # Python before 3.10.7 has no limit and no default to compare with.
    assert getattr(sys.int_info, "default_max_str_digits", DIGITS) == DIGITS


@pytest.mark.parametrize(("text", "location"), LONG_TEXTS)
def test_a_value_with_more_digits_than_fmt6_allows_is_refused(
    text: str, location: str
) -> None:
    """Finding 5 of the audit of ``0.10.0rc1``.

    Before, each of them made ``loads`` fail with a ``ValueError`` from the
    conversion, which names no obligation.
    """
    refused(text, "FMT-6", location)


@pytest.mark.parametrize(("text", "location"), LONG_TEXTS)
def test_the_limit_of_the_process_does_not_move_the_limit_of_a_file(
    process_limit: int, text: str, location: str
) -> None:
    """With the limit of the process lifted or raised, the same files are refused.

    Before, a process with the limit lifted read each of them. The radicand was
    then factored, and the run of the old code was stopped after ten minutes.
    """
    refused(text, "FMT-6", location)


@pytest.mark.parametrize("text", WITHIN_TEXTS)
def test_a_value_of_4300_digits_is_read_and_written_back(text: str) -> None:
    """The control: the limit is not lower than FMT-6 says, nor the sign counted."""
    read = Certificate.loads(text)
    read.verify()

    assert read.dumps() == text


def test_a_version_of_4300_digits_is_a_wrong_version() -> None:
    """The control for a JSON integer: it is parsed, and then refused as a version."""
    refused(
        SMALL_TEXT.replace('"version":1', '"version":1' + "0" * (DIGITS - 1)),
        "FMT-1",
        "file",
    )


@pytest.mark.parametrize(
    ("make", "location"),
    [
        pytest.param(lambda: long_map(NINES + 1), "map 0", id="a coefficient"),
        pytest.param(lambda: long_map(-NINES - 1), "map 0", id="a negative one"),
        pytest.param(
            lambda: long_map(sp.Rational(1, NINES + 1)), "map 0", id="a denominator"
        ),
        pytest.param(
            lambda: Certificate(PolynomialMap((x, y), (x + y ** (NINES + 1), y))),
            "map 0",
            id="an exponent",
        ),
        pytest.param(
            lambda: squared((NINES + 1, 0), (-NINES - 1, 0)),
            "collision 0",
            id="a point",
        ),
    ],
)
def test_dumps_refuses_a_value_with_more_digits_than_fmt6_allows(
    make: Callable[[], Certificate], location: str
) -> None:
    """Before, ``dumps`` failed with a ``ValueError`` that names no obligation."""
    with pytest.raises(VerificationError) as refusal:
        make().dumps()

    assert (refusal.value.obligation, refusal.value.location) == ("FMT-6", location)


# --------------------------------------------------------------------------
# The radicand: FMT-5 since work package 6.6 of milestone 0.10
# --------------------------------------------------------------------------


WIDEST_RADICAND = sp.nextprime(10 ** (RADICAND_DIGITS - 1))
"""A prime of 20 digits, so square-free, and as long as FMT-5 allows."""

LONG_RADICAND = sp.nextprime(10**RADICAND_DIGITS)
"""A prime of 21 digits."""


def test_the_radicand_is_limited_to_twenty_digits() -> None:
    assert RADICAND_DIGITS == 20
    assert kellermap_check._reading.RADICAND_DIGITS == RADICAND_DIGITS
    assert len(str(WIDEST_RADICAND)) == RADICAND_DIGITS
    assert len(str(LONG_RADICAND)) == RADICAND_DIGITS + 1


@pytest.mark.parametrize("sign", [1, -1], ids=["positive", "negative"])
def test_a_radicand_of_more_than_twenty_digits_is_refused(sign: int) -> None:
    """Before, both readers factored it, and a long one did not come back.

    A prime of 21 digits is factored at once, so this file was accepted
    before. A product of two primes of 31 digits kept each reader busy for
    more than a minute; such a file is refused now by the same check.
    """
    refused(quadratic(str(sign * LONG_RADICAND)), "FMT-5", "collision 0")


def square_root_collision(radicand: int) -> Certificate:
    root = sp.sqrt(radicand)

    return squared((root, 0), (-root, 0))


def test_a_radicand_of_twenty_digits_is_written_read_and_verified() -> None:
    """The control: the limit is not lower than FMT-5 says."""
    text = square_root_collision(WIDEST_RADICAND).dumps()
    domain = json.loads(text)["collisions"][0]["domain"]
    read = Certificate.loads(text)
    read.verify()

    assert domain == {"quadratic": str(WIDEST_RADICAND)}
    assert read.dumps() == text


def test_dumps_does_not_factor_a_radicand_of_more_than_twenty_digits() -> None:
    """No domain is tried for it, and the collision is refused under FMT-5."""
    with pytest.raises(VerificationError) as refusal:
        square_root_collision(LONG_RADICAND).dumps()

    assert (refusal.value.obligation, refusal.value.location) == (
        "FMT-5",
        "collision 0",
    )


# --------------------------------------------------------------------------
# A large element of a quadratic field: work package 7.1 of milestone 0.10
# --------------------------------------------------------------------------


LARGE = 10**100
"""A factor far above ``10**76``.

From there on, ``from_sympy`` of SymPy 1.14 does not find ``10**k sqrt(2)`` in
``QQ(sqrt(2))``. Every number of a file with it is within FMT-6, and the
radicand is within FMT-5.
"""


def conjugate_pair(d: int, a: sp.Rational, b: sp.Expr) -> Certificate:
    """``x^2 - 2 a x`` at ``a + b sqrt(d)`` and at ``a - b sqrt(d)``.

    The two points share the image ``b^2 d - a^2``. An audit of
    ``0.10.0rc2`` sampled this family.
    """
    shifted = PolynomialMap((x,), (x**2 - 2 * a * x,))
    root = sp.sqrt(d)
    points = ((a + b * root,), (a - b * root,))

    return Certificate(shifted, ((0, Collision.at(shifted, points)),))


@pytest.mark.parametrize("d", [2, -23], ids=["sqrt 2", "sqrt -23"])
@pytest.mark.parametrize("a", [sp.Integer(0), sp.Rational(1, 3)], ids=["0", "1/3"])
@pytest.mark.parametrize("b", [LARGE, sp.Rational(LARGE, 7)], ids=["10^100", "/7"])
def test_a_large_element_of_a_quadratic_field_is_written_and_read(
    d: int, a: sp.Rational, b: sp.Expr
) -> None:
    """FMT-5 gives the basis of the field, and neither direction needs more.

    Before work package 7.1 of milestone 0.10, ``dumps`` refused the four
    cases over ``sqrt 2`` under FMT-5. The four over ``sqrt -23`` passed.
    """
    made = conjugate_pair(d, a, b)
    document = json.loads(made.dumps())

    assert document["collisions"][0]["domain"] == {"quadratic": str(d)}
    assert round_trip(made).verify() is None


def test_a_root_in_a_denominator_is_written_over_the_quadratic_field() -> None:
    """``10**100 / (1 + sqrt(2))`` is ``10**100 (sqrt(2) - 1)``.

    ``from_sympy`` does not find this one. ``kellermap.canonical`` clears the
    root from the denominator since work package 7.3 of milestone 0.10, and
    the collision read back compares equal, as FMT-12 asks. Before, it did not.
    """
    point = LARGE / (1 + sp.sqrt(2))
    made = squared((point, 0), (-point, 0))
    text = made.dumps()
    read = round_trip(made)
    read.verify()

    assert json.loads(text)["collisions"][0]["domain"] == {"quadratic": "2"}
    assert any(agree(entry[0], point) for entry in read.collisions[0][1].points)


def test_a_cube_root_in_a_quadratic_field_reads_back_equal() -> None:
    """The cube root of ``7 + 5 sqrt(2)`` is ``1 + sqrt(2)``.

    Until work package 7.3 of milestone 0.10 ``kellermap.canonical`` kept the
    cube root, ``from_sympy`` found the element, and the collision read back
    compared unequal. The normal form is ``1 + sqrt(2)`` now.
    """
    point = sp.cbrt(7 + 5 * sp.sqrt(2))
    made = squared((point, 0), (-point, 0))
    text = made.dumps()
    read = round_trip(made)
    read.verify()

    assert json.loads(text)["collisions"][0]["domain"] == {"quadratic": "2"}
    assert set(read.collisions[0][1].points) == {
        (1 + sp.sqrt(2), sp.Integer(0)),
        (-1 - sp.sqrt(2), sp.Integer(0)),
    }


def large_quadratic(image: int) -> str:
    """The file of ``(x^2, y)`` at ``(+-10**100 sqrt(2), 0)``, written by hand.

    By hand, so that a reader is tested without the writer. ``image`` is the
    first coordinate of the image, and ``2 * 10**200`` is the right one.
    """

    def collision(document: Any) -> None:
        entry = document["collisions"][0]
        entry["points"] = [
            [["0", f"-{LARGE}"], ["0", "0"]],
            [["0", f"{LARGE}"], ["0", "0"]],
        ]
        entry["image"] = [[str(image), "0"], ["0", "0"]]

    return edited(squared((sp.sqrt(2), 0), (-sp.sqrt(2), 0)).dumps(), collision)


LARGE_QUADRATIC_TEXT = large_quadratic(2 * LARGE**2)
"""Before work package 7.1, both readers failed on it with ``CoercionFailed``."""

WRONG_LARGE_QUADRATIC_TEXT = large_quadratic(2 * LARGE**2 + 1)
"""The control: the same file with an image that is off by one."""


def test_a_large_element_of_a_quadratic_field_is_read() -> None:
    read = Certificate.loads(LARGE_QUADRATIC_TEXT)
    read.verify()

    assert set(read.collisions[0][1].points) == {
        (LARGE * sp.sqrt(2), sp.Integer(0)),
        (-LARGE * sp.sqrt(2), sp.Integer(0)),
    }
    assert read.dumps() == LARGE_QUADRATIC_TEXT


def test_a_wrong_image_over_a_quadratic_field_is_refused() -> None:
    """The control: the reader that now accepts the file does not accept all."""
    with pytest.raises(VerificationError) as failure:
        Certificate.loads(WRONG_LARGE_QUADRATIC_TEXT).verify()

    assert (failure.value.obligation, failure.value.location) == (
        "COL-3",
        "collision 0",
    )


# --------------------------------------------------------------------------
# A computed value too long to write: STEP-1 since work package 7.2
# --------------------------------------------------------------------------


def wrong_power(exponent: int) -> str:
    """The file of ``x^exponent`` at ``10`` and ``-10``, with the image ``0``.

    The image is wrong. Every number of the file is short, and the computed
    image ``10**exponent`` has ``exponent + 1`` digits.
    """
    power = PolynomialMap((x,), (x**exponent,))

    return Certificate(power, ((0, Collision(((10,), (-10,)), (0,))),)).dumps()


def wide_normalization() -> str:
    """A normalizing linear step over ``ZZ`` whose linear part is no unit.

    The determinant of the linear part is ``10**8598 - 1``, of 8598 digits,
    and each coefficient of the file has 4300.
    """
    wide = 10 ** (DIGITS - 1)
    source = PolynomialMap((x, y), (wide * x + y, x + wide * y))
    step = LinearStep(source, source, LinearAutomorphism.identity(), normalizing=True)

    return Certificate(Reduction((step,))).dumps()


TOO_LONG_TEXTS = [
    pytest.param(wrong_power(DIGITS), "COL-3", "collision 0", id="an image"),
    pytest.param(wide_normalization(), "LIN-6", "step 0", id="a determinant"),
]
"""Before work package 7.2, ``verify`` raised a ``ValueError`` on each."""


def verification_failure(text: str) -> VerificationError:
    with pytest.raises(VerificationError) as failure:
        Certificate.loads(text).verify()

    return failure.value


@pytest.mark.parametrize(("text", "obligation", "location"), TOO_LONG_TEXTS)
def test_a_value_too_long_to_write_keeps_the_obligation(
    text: str, obligation: str, location: str
) -> None:
    """STEP-1: the message writes a note, and the failure is the same."""
    failure = verification_failure(text)

    assert (failure.obligation, failure.location) == (obligation, location)
    assert TOO_LONG in failure.message


@pytest.mark.parametrize(("text", "obligation", "location"), TOO_LONG_TEXTS)
def test_a_value_is_written_where_the_process_can(
    process_limit: int, text: str, obligation: str, location: str
) -> None:
    """The note stands only where Python cannot write the value."""
    failure = verification_failure(text)

    assert (failure.obligation, failure.location) == (obligation, location)
    assert TOO_LONG not in failure.message


def test_a_short_wrong_image_is_written() -> None:
    """The control at the default limit: ``10**4298`` has 4299 digits."""
    failure = verification_failure(wrong_power(DIGITS - 2))

    assert (failure.obligation, failure.location) == ("COL-3", "collision 0")
    assert f"to ({10 ** (DIGITS - 2)},)" in failure.message


SQRT_2 = sp.sqrt(2)


def spread(value: sp.Expr, radicands: tuple[int, ...]) -> sp.Expr:
    """Return ``value`` as a quotient with a sum of square roots below."""
    below = sp.Add(*(sp.sqrt(d) for d in radicands))
    return sp.expand(value * below) / below


@pytest.mark.parametrize(
    ("point", "domain"),
    [
        (1 / (1 + SQRT_2), {"quadratic": "2"}),
        (3 / (2 - SQRT_2), {"quadratic": "2"}),
        ((1 + SQRT_2) ** -2, {"quadratic": "2"}),
        (1 / (1 + sp.sqrt(-23)), {"quadratic": "-23"}),
        ((1 + sp.sqrt(-23)) / (2 - sp.sqrt(-23)), {"quadratic": "-23"}),
        (sp.cbrt(7 + 5 * SQRT_2) - SQRT_2, "ZZ"),
        (-(sp.Integer(-1) ** sp.Rational(1, 3)), {"quadratic": "-3"}),
        (spread(SQRT_2, (2, 3, 5, 6, 10)), {"quadratic": "2"}),
        (
            T * sp.cbrt(7 + 5 * SQRT_2) - T * SQRT_2,
            {"order": "lex", "parameters": ["T"], "polynomial": "ZZ"},
        ),
    ],
    ids=[
        "root below",
        "three over a root",
        "negative power",
        "root of -23 below",
        "quotient over -23",
        "cube root that is one",
        "cube root of -1",
        "five roots below",
        "cube root times T",
    ],
)
def test_a_spelling_of_a_point_reads_back_to_the_same_collision(
    point: sp.Expr, domain: object
) -> None:
    """FMT-12: the collision read back is the collision written, FMT-8: the
    domain is the first that holds it. Work package 7.3 of milestone 0.10.

    Before, the first five read back unequal. The cube root that is one was
    written over ``QQ(sqrt(2))``, and its text did not read back to itself.
    The cube root of -1 and the cube root times ``T`` were refused under
    FMT-5, though FMT-8 names a domain for each. The quotient with five roots
    below read back unequal until work package 8.2, and an audit of
    ``0.10.0rc3`` found it. Longer quotients are in ``tests/test_canonical.py``
    only: with a root left in the denominator, writing one takes minutes,
    and a probe that leaves it would hold up the sweep.
    """
    made = squared((point, 0), (-point, 0))

    assert json.loads(made.dumps())["collisions"][0]["domain"] == domain
    assert round_trip(made).verify() is None


# --------------------------------------------------------------------------
# A square factor of a radicand, work package 9.1 of milestone 0.10
# --------------------------------------------------------------------------

HIDDEN_P, HIDDEN_Q = 65537, 65539
"""Two primes. SymPy keeps ``sqrt(HIDDEN_P**2 * HIDDEN_Q)`` as it is."""


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize("scale", [1, 10**100], ids=["one", "10**100"])
@pytest.mark.parametrize(
    "unit",
    [sp.Integer(1), sp.I, sp.Rational(1, 7)],
    ids=["real", "imaginary", "a seventh"],
)
def test_two_spellings_with_a_square_factor_are_one_collision(
    unit: sp.Expr, scale: int
) -> None:
    """FMT-12 and FMT-8. ``sqrt(p**2 * q)`` and ``p*sqrt(q)`` are one number.

    The collision written with the first one read back unequal, and with the
    factor ``10**100`` it was refused under FMT-5, while the second was
    written. An audit of ``0.10.0rc4`` found it.
    """
    root = unit * scale * kept(HIDDEN_P**2 * HIDDEN_Q)
    taken = unit * scale * HIDDEN_P * sp.sqrt(HIDDEN_Q)
    first, second = squared((root, 0), (-root, 0)), squared((taken, 0), (-taken, 0))

    assert round_trip(first).verify() is None
    assert first.dumps() == second.dumps()
    assert first.collisions == second.collisions


LONG_P, LONG_R = sp.nextprime(10**20), sp.nextprime(10**21)


@pytest.mark.usefixtures("sympy_forgets")
@pytest.mark.parametrize(
    "points",
    [
        (sp.sqrt(HIDDEN_Q), kept(LONG_P**2 * HIDDEN_Q)),
        (kept(LONG_R**2 * HIDDEN_Q), kept(LONG_P**2 * HIDDEN_Q)),
    ],
    ids=["beside the short root", "beside another long one"],
)
def test_a_long_radicand_is_written_where_another_shows_its_field(
    points: tuple[sp.Expr, ...],
) -> None:
    """The first case was written and read back unequal. The second was
    refused, though FMT-8 names the field ``QQ(sqrt(HIDDEN_Q))`` for it."""
    constant = PolynomialMap((x,), (sp.S.Zero,))
    collision = Collision.at(constant, [(point,) for point in points])
    made = Certificate(constant, ((0, collision),))
    domain = json.loads(made.dumps())["collisions"][0]["domain"]

    assert domain == {"quadratic": str(HIDDEN_Q)}
    assert round_trip(made).verify() is None


@pytest.mark.usefixtures("sympy_forgets")
def test_a_long_radicand_alone_is_refused() -> None:
    """The boundary FMT-5 names, and the control for the test above. The same
    collision written with the short root is written."""
    root, short = kept(LONG_P**2 * HIDDEN_Q), LONG_P * sp.sqrt(HIDDEN_Q)

    with pytest.raises(VerificationError) as failure:
        squared((root, 0), (-root, 0)).dumps()
    assert failure.value.obligation == "FMT-5"
    assert failure.value.location == "collision 0"
    assert round_trip(squared((short, 0), (-short, 0))).verify() is None


@pytest.mark.parametrize("radicand", [-23, -1, 1, 2])
def test_an_unevaluated_root_is_written_as_its_value(radicand: int) -> None:
    """The first three stopped ``Collision`` with an ``AttributeError``. An
    audit of ``0.10.0rc5`` found it. The last is the control."""
    held, root = kept(radicand), sp.sqrt(radicand)
    first, second = squared((held, 0), (-held, 0)), squared((root, 0), (-root, 0))

    assert round_trip(first).verify() is None
    assert first.dumps() == second.dumps()
