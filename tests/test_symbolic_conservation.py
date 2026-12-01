from fractions import Fraction

import pytest
from bilt import Implementation, equation

from examples import combustion, fuel_blending
from verification.bilt_adapter import inspect_model
from verification.composition import Composition
from verification.symbolic_conservation import check_symbolic_conservation


@pytest.mark.parametrize(
    "model,expected",
    [
        (combustion.correct_model, ("verified", "verified", "verified", "verified")),
        (combustion.mass_error_model, ("violated", "verified", "violated", "violated")),
        (combustion.elemental_error_model, ("verified", "violated", "violated", "violated")),
    ],
)
def test_combustion(model: Implementation, expected: tuple[str, ...]) -> None:
    inspection = inspect_model(model, inputs=("fuel",))
    results = check_symbolic_conservation(
        inspection,
        ("fuel", "oxygen"),
        ("carbon_dioxide", "water"),
        combustion.compositions,
        basis="elements",
        constituents=("carbon", "hydrogen", "oxygen"),
    )
    assert tuple(result.status for result in results.values()) == expected
    for result in results.values():
        if result.status == "violated":
            witness = result.counterexample
            assert witness is not None
            for relationship in inspection.relationships:
                row = relationship.affine
                assert row is not None
                assert row.constant + sum(coefficient * witness[name] for name, coefficient in row.coefficients) == 0
            assert result.residual is not None
            assert (
                result.residual.constant
                + sum(coefficient * witness[name] for name, coefficient in result.residual.coefficients)
                != 0
            )


def test_zero_input_can_hide_an_error() -> None:
    result = check_symbolic_conservation(
        inspect_model(combustion.elemental_error_model),
        ("fuel", "oxygen"),
        ("carbon_dioxide", "water"),
        combustion.compositions,
        basis="elements",
        constituents=("carbon", "hydrogen", "oxygen"),
    )
    assert result["carbon"].status == "violated"
    assert result["carbon"].counterexample is not None
    # The homogeneous equations also admit the all-zero state.
    assert result["carbon"].residual is not None
    assert result["carbon"].residual.constant == 0


def test_unknown_fuel() -> None:
    result = check_symbolic_conservation(
        inspect_model(combustion.correct_model),
        ("fuel", "oxygen"),
        ("carbon_dioxide", "water"),
        combustion.unknown_fuel_compositions,
        basis="elements",
        constituents=("carbon", "hydrogen", "oxygen"),
    )
    assert result["total_mass"].status == "verified"
    assert result["carbon"].status == "unknown"
    assert result["carbon"].counterexample is None


@pytest.mark.parametrize(
    "model,expected",
    [
        (fuel_blending.model, ("verified", "verified", "verified")),
        (fuel_blending.incorrect_model, ("verified", "violated", "violated")),
    ],
)
def test_blending(model: Implementation, expected: tuple[str, ...]) -> None:
    results = check_symbolic_conservation(
        inspect_model(model),
        ("fossil_fuel", "biofuel"),
        ("blended_fuel",),
        fuel_blending.compositions,
        basis="provenance",
        constituents=("fossil", "biogenic"),
    )
    assert tuple(result.status for result in results.values()) == expected


@equation
def approximate_ratio(biofuel: fuel_blending.Mass, fossil_fuel: fuel_blending.Mass) -> bool:
    return biofuel == (3.0 / 7.0) * fossil_fuel


def test_float_ratio_is_not_an_exact_rational_identity() -> None:
    model = Implementation(fuel_blending.FuelBlend, [approximate_ratio, fuel_blending.blending])
    inspection = inspect_model(model)
    rows = {relationship.name: relationship for relationship in inspection.relationships}
    assert rows["approximate_ratio"].affine is not None
    assert dict(rows["approximate_ratio"].affine.coefficients)["fossil_fuel"] == -Fraction(3.0 / 7.0)
    result = check_symbolic_conservation(
        inspection,
        ("fossil_fuel", "biofuel"),
        ("blended_fuel",),
        fuel_blending.compositions,
        basis="provenance",
        constituents=("fossil", "biogenic"),
    )
    assert result["total_mass"].status == "verified"
    assert result["fossil"].status == "violated"
    assert result["biogenic"].status == "violated"

    # Declare the exact composition implied by the stored binary ratio.
    ratio = Fraction(3.0 / 7.0)
    compositions = fuel_blending.compositions | {
        "blended_fuel": Composition("provenance", fossil=1 / (1 + ratio), biogenic=ratio / (1 + ratio))
    }
    result = check_symbolic_conservation(
        inspection,
        ("fossil_fuel", "biofuel"),
        ("blended_fuel",),
        compositions,
        basis="provenance",
        constituents=("fossil", "biogenic"),
    )
    assert all(item.status == "verified" for item in result.values())
