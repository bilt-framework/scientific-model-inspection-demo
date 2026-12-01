"""Independent acceptance criteria for the combustion examples.

These tests evaluate particular inputs; they are not a symbolic verifier.
Elemental mass fractions are derived from molecular formulae and rounded
atomic masses (C=12, H=1, O=16), not from the model equations.
"""

import pytest
from bilt import Implementation
from bilt.units import kilogram

from examples import combustion


@pytest.mark.parametrize("fuel_mass", [4.0, 16.0, 32.0])
@pytest.mark.parametrize(
    "model,expected",
    [
        (combustion.correct_model, (True, True, True, True)),
        (combustion.mass_error_model, (False, True, False, False)),
        (combustion.elemental_error_model, (True, False, False, False)),
    ],
    ids=["correct", "mass-error", "elemental-error"],
)
def test_combustion_balances(model: Implementation, expected: tuple[bool, ...], fuel_mass: float) -> None:
    with model:
        result = combustion.Combustion(fuel=fuel_mass * kilogram)
        oxygen = float(result.oxygen.convert_to(kilogram).value)
        carbon_dioxide = float(result.carbon_dioxide.convert_to(kilogram).value)
        water = float(result.water.convert_to(kilogram).value)

    # Check the specified stoichiometric oxygen supply independently.
    assert oxygen == pytest.approx(2 * 32 / 16 * fuel_mass)

    # Incoming minus outgoing mass, in kg, for the stated system boundary.
    residuals = (
        fuel_mass + oxygen - carbon_dioxide - water,
        fuel_mass * 12 / 16 - carbon_dioxide * 12 / 44,
        fuel_mass * 4 / 16 - water * 2 / 18,
        oxygen - carbon_dioxide * 32 / 44 - water * 16 / 18,
    )
    assert tuple(abs(residual) <= 1e-10 for residual in residuals) == expected


@pytest.mark.parametrize(
    "model,expected",
    [
        (combustion.correct_model, (44.0, 36.0)),
        (combustion.mass_error_model, (44.0, 30.0)),
        (combustion.elemental_error_model, (40.0, 40.0)),
    ],
    ids=["correct", "mass-error", "elemental-error"],
)
def test_reference_outputs(model: Implementation, expected: tuple[float, float]) -> None:
    with model:
        result = combustion.Combustion(fuel=16.0 * kilogram)
        assert result.oxygen.convert_to(kilogram).value == pytest.approx(64.0)
        assert result.carbon_dioxide.convert_to(kilogram).value == pytest.approx(expected[0])
        assert result.water.convert_to(kilogram).value == pytest.approx(expected[1])
