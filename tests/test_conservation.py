from fractions import Fraction

import pytest

from examples import combustion, fuel_blending
from examples.conservation_demo import combustion_balance, fuel_blend_balance
from verification.composition import Composition
from verification.conservation import Balance, check_conservation


@pytest.mark.parametrize("fuel_mass", [4.0, 16.0, 32.0])
def test_combustion_conservation(fuel_mass: float) -> None:
    correct = combustion_balance(combustion.correct_model, fuel_mass, combustion.compositions)
    assert correct.mass.status == "satisfied"
    assert all(balance.status == "satisfied" for balance in correct.constituents.values())

    missing_water = combustion_balance(combustion.mass_error_model, fuel_mass, combustion.compositions)
    assert missing_water.mass.status == "violated"
    assert missing_water.mass.residual == pytest.approx(6 / 16 * fuel_mass)
    assert missing_water.constituents["carbon"].status == "satisfied"
    assert missing_water.constituents["hydrogen"].status == "violated"
    assert missing_water.constituents["oxygen"].status == "violated"

    wrong_products = combustion_balance(combustion.elemental_error_model, fuel_mass, combustion.compositions)
    assert wrong_products.mass.status == "satisfied"
    assert all(balance.status == "violated" for balance in wrong_products.constituents.values())
    scale = fuel_mass / 16
    assert wrong_products.constituents["carbon"].residual == pytest.approx(12 / 11 * scale)
    assert wrong_products.constituents["hydrogen"].residual == pytest.approx(-4 / 9 * scale)
    assert wrong_products.constituents["oxygen"].residual == pytest.approx(-64 / 99 * scale)


def test_unknown_fuel_composition() -> None:
    result = combustion_balance(combustion.correct_model, 16.0, combustion.unknown_fuel_compositions)
    assert result.mass.status == "satisfied"
    assert result.constituents == dict.fromkeys(("carbon", "hydrogen", "oxygen"), Balance("unknown", None))
    assert result.composition_issues == {"fuel": "missing_composition"}


def test_missing_composition_does_not_hide_mass_error() -> None:
    result = combustion_balance(combustion.mass_error_model, 16.0, combustion.unknown_fuel_compositions)
    assert result.mass == Balance("violated", 6.0)
    assert all(balance.status == "unknown" for balance in result.constituents.values())


def test_provenance_conservation() -> None:
    correct = fuel_blend_balance(fuel_blending.model, 7.0)
    assert correct.mass.status == "satisfied"
    assert all(balance.status == "satisfied" for balance in correct.constituents.values())

    wrong = fuel_blend_balance(fuel_blending.incorrect_model, 6.0)
    assert wrong.mass.status == "satisfied"
    assert wrong.constituents["fossil"].status == "violated"
    assert wrong.constituents["fossil"].residual == pytest.approx(-1.0)
    assert wrong.constituents["biogenic"].status == "violated"
    assert wrong.constituents["biogenic"].residual == pytest.approx(1.0)


@pytest.mark.parametrize(
    "composition,issue",
    [
        (None, "missing_composition"),
        (Composition("different", a=1), "incompatible_basis"),
        (Composition("example", b=1), "undeclared_constituent"),
    ],
)
def test_incomplete_semantic_information(composition: Composition | None, issue: str) -> None:
    result = check_conservation(
        {"in": 1.0},
        {"out": 1.0},
        {"in": Composition("example", a=1), "out": composition},
        basis="example",
        constituents=("a",),
    )
    assert result.mass == Balance("satisfied", 0.0)
    assert result.constituents == {"a": Balance("unknown", None)}
    assert result.composition_issues == {"out": issue}


def test_missing_metadata_key() -> None:
    result = check_conservation({"in": 1.0}, {}, {}, basis="example", constituents=("a",))
    assert result.mass == Balance("violated", 1.0)
    assert result.composition_issues == {"in": "missing_composition"}


def test_explicit_tolerance_and_absent_constituent() -> None:
    composition = Composition("example", a=Fraction(1))
    result = check_conservation(
        {"in": 1.0},
        {"out": 0.995},
        {"in": composition, "out": composition},
        basis="example",
        constituents=("a", "b"),
        atol=0.01,
    )
    assert result.mass.status == "satisfied"
    assert result.mass.residual == pytest.approx(0.005)
    assert result.constituents["a"].status == "satisfied"
    assert result.constituents["b"] == Balance("satisfied", 0.0)
    assert result.atol == 0.01


@pytest.mark.parametrize("mass", [-1.0, float("nan"), float("inf")])
def test_invalid_mass(mass: float) -> None:
    with pytest.raises(ValueError, match="Boundary masses"):
        check_conservation({"in": mass}, {}, {}, basis="example", constituents=("a",))


@pytest.mark.parametrize("atol", [-1.0, float("nan"), float("inf")])
def test_invalid_tolerance(atol: float) -> None:
    with pytest.raises(ValueError, match="Tolerance"):
        check_conservation({"in": 1.0}, {}, {}, basis="example", constituents=("a",), atol=atol)


@pytest.mark.parametrize("constituents", [(), ("a", "a"), ("",)])
def test_invalid_constituents(constituents: tuple[str, ...]) -> None:
    with pytest.raises(ValueError):
        check_conservation({"in": 1.0}, {}, {}, basis="example", constituents=constituents)


def test_empty_boundary() -> None:
    with pytest.raises(ValueError, match="boundary"):
        check_conservation({}, {}, {}, basis="example", constituents=("a",))


def test_overlapping_boundary_is_rejected() -> None:
    with pytest.raises(ValueError, match="distinct"):
        check_conservation({"x": 1.0}, {"x": 1.0}, {}, basis="example", constituents=("a",))


def test_reserved_constituent_is_rejected() -> None:
    with pytest.raises(ValueError, match="total_mass"):
        check_conservation({"x": 1.0}, {}, {}, basis="example", constituents=("total_mass",))
