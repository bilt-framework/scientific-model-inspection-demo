"""Evaluate Bilt models and pass their actual boundary masses to the checker."""

from collections.abc import Mapping

from bilt import Implementation
from bilt.units import kilogram

from examples import combustion, fuel_blending
from verification.composition import Composition
from verification.conservation import ConservationResult, check_conservation


def combustion_balance(
    model: Implementation,
    fuel_mass: float,
    compositions: Mapping[str, Composition | None],
) -> ConservationResult:
    with model:
        result = combustion.Combustion(fuel=fuel_mass * kilogram)
        incoming = {
            "fuel": fuel_mass,
            "oxygen": float(result.oxygen.convert_to(kilogram).value),
        }
        outgoing = {
            "carbon_dioxide": float(result.carbon_dioxide.convert_to(kilogram).value),
            "water": float(result.water.convert_to(kilogram).value),
        }
    return check_conservation(
        incoming, outgoing, compositions, basis="elements", constituents=("carbon", "hydrogen", "oxygen")
    )


def fuel_blend_balance(model: Implementation, fossil_mass: float) -> ConservationResult:
    with model:
        result = fuel_blending.FuelBlend(fossil_fuel=fossil_mass * kilogram)
        incoming = {
            "fossil_fuel": fossil_mass,
            "biofuel": float(result.biofuel.convert_to(kilogram).value),
        }
        outgoing = {"blended_fuel": float(result.blended_fuel.convert_to(kilogram).value)}
    return check_conservation(
        incoming,
        outgoing,
        fuel_blending.compositions,
        basis="provenance",
        constituents=("fossil", "biogenic"),
    )


def main() -> None:
    print("\nNumerical conservation checks (residuals in kg)")
    cases = {
        "Correct combustion": combustion_balance(combustion.correct_model, 16.0, combustion.compositions),
        "Mass error": combustion_balance(combustion.mass_error_model, 16.0, combustion.compositions),
        "Elemental error": combustion_balance(combustion.elemental_error_model, 16.0, combustion.compositions),
        "Unknown fuel": combustion_balance(combustion.correct_model, 16.0, combustion.unknown_fuel_compositions),
        "Correct blending": fuel_blend_balance(fuel_blending.model, 7.0),
        "Provenance error": fuel_blend_balance(fuel_blending.incorrect_model, 6.0),
    }
    for label, result in cases.items():
        print(label)
        for name, balance in {"total_mass": result.mass, **result.constituents}.items():
            residual = "unknown" if balance.residual is None else f"{balance.residual:.6g} kg"
            print(f"  {name}: {balance.status} ({residual})")
        for name, issue in result.composition_issues.items():
            print(f"  {name}: {issue}")


if __name__ == "__main__":
    main()
