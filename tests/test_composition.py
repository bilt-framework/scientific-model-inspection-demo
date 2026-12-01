from fractions import Fraction

import pytest
from bilt.units import kilogram

from examples import combustion, fuel_blending
from verification.composition import Composition, decompose_mass


def test_complete_partition() -> None:
    composition = Composition("example", a=Fraction(1, 3), b=Fraction(2, 3))
    assert composition.basis == "example"
    assert composition.fraction("a") == Fraction(1, 3)
    assert composition.fraction("absent") == 0
    assert decompose_mass(12.0, composition) == pytest.approx({"a": 4.0, "b": 8.0})


def test_unknown_is_not_zero() -> None:
    assert decompose_mass(16.0, None) is None
    assert decompose_mass(0.0, None) is None
    assert decompose_mass(0.0, Composition("example", a=1)) == {"a": 0.0}


@pytest.mark.parametrize("fractions", [{}, {"a": Fraction(1, 2)}, {"a": 2, "b": -1}, {"": 1}])
def test_invalid_partitions(fractions: dict[str, int | Fraction]) -> None:
    with pytest.raises(ValueError):
        Composition("example", **fractions)


def test_invalid_basis() -> None:
    with pytest.raises(ValueError):
        Composition("", a=1)


def test_inexact_fractions_rejected() -> None:
    with pytest.raises(TypeError):
        Composition("example", a=0.1, b=0.9)


def test_combustion_metadata() -> None:
    with combustion.correct_model:
        result = combustion.Combustion(fuel=16.0 * kilogram)
        masses = {
            "fuel": 16.0,
            "oxygen": float(result.oxygen.convert_to(kilogram).value),
            "carbon_dioxide": float(result.carbon_dioxide.convert_to(kilogram).value),
            "water": float(result.water.convert_to(kilogram).value),
        }

    expected = {
        "fuel": {"carbon": 12.0, "hydrogen": 4.0},
        "oxygen": {"oxygen": 64.0},
        "carbon_dioxide": {"carbon": 12.0, "oxygen": 32.0},
        "water": {"hydrogen": 4.0, "oxygen": 32.0},
    }
    for name, mass in masses.items():
        assert decompose_mass(mass, combustion.compositions[name]) == pytest.approx(expected[name])
    assert decompose_mass(masses["fuel"], combustion.unknown_fuel_compositions["fuel"]) is None


@pytest.mark.parametrize("fossil_mass,expected_biofuel", [(7.0, 3.0), (14.0, 6.0)])
def test_fuel_blend_metadata(fossil_mass: float, expected_biofuel: float) -> None:
    with fuel_blending.model:
        result = fuel_blending.FuelBlend(fossil_fuel=fossil_mass * kilogram)
        biofuel = float(result.biofuel.convert_to(kilogram).value)
        blended = float(result.blended_fuel.convert_to(kilogram).value)

    assert biofuel == pytest.approx(expected_biofuel)
    assert blended == pytest.approx(fossil_mass + expected_biofuel)
    assert decompose_mass(blended, fuel_blending.compositions["blended_fuel"]) == pytest.approx(
        {"fossil": fossil_mass, "biogenic": expected_biofuel}
    )
