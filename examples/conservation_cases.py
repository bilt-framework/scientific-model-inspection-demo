"""Declared scientific boundaries and reproducible inputs for the evidence demo."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from bilt import Implementation
from bilt.units import kilogram

from examples import combustion, fuel_blending
from verification.composition import Composition
from verification.conservation import ConservationResult, check_conservation


@dataclass(frozen=True)
class ConservationCase:
    model: Implementation
    input_name: str
    input_mass: float
    incoming: tuple[str, ...]
    outgoing: tuple[str, ...]
    compositions: Mapping[str, Composition | None]
    basis: str
    constituents: tuple[str, ...]
    evaluate: Callable[[float], dict[str, float]]

    def check(self, values: Mapping[str, float], *, atol: float = 1e-9) -> ConservationResult:
        return check_conservation(
            {name: values[name] for name in self.incoming},
            {name: values[name] for name in self.outgoing},
            self.compositions,
            basis=self.basis,
            constituents=self.constituents,
            atol=atol,
        )


def combustion_case(model: Implementation, compositions: Mapping[str, Composition | None]) -> ConservationCase:
    def evaluate(mass: float) -> dict[str, float]:
        with model:
            result = combustion.Combustion(fuel=mass * kilogram)
            return {
                "fuel": mass,
                "oxygen": float(result.oxygen.convert_to(kilogram).value),
                "carbon_dioxide": float(result.carbon_dioxide.convert_to(kilogram).value),
                "water": float(result.water.convert_to(kilogram).value),
            }

    return ConservationCase(
        model,
        "fuel",
        16.0,
        ("fuel", "oxygen"),
        ("carbon_dioxide", "water"),
        compositions,
        "elements",
        ("carbon", "hydrogen", "oxygen"),
        evaluate,
    )


def blending_case(model: Implementation, input_mass: float) -> ConservationCase:
    def evaluate(mass: float) -> dict[str, float]:
        with model:
            result = fuel_blending.FuelBlend(fossil_fuel=mass * kilogram)
            return {
                "fossil_fuel": mass,
                "biofuel": float(result.biofuel.convert_to(kilogram).value),
                "blended_fuel": float(result.blended_fuel.convert_to(kilogram).value),
            }

    return ConservationCase(
        model,
        "fossil_fuel",
        input_mass,
        ("fossil_fuel", "biofuel"),
        ("blended_fuel",),
        fuel_blending.compositions,
        "provenance",
        ("fossil", "biogenic"),
        evaluate,
    )


CASES = {
    "combustion": {
        "correct": combustion_case(combustion.correct_model, combustion.compositions),
        "mass-error": combustion_case(combustion.mass_error_model, combustion.compositions),
        "elemental-error": combustion_case(combustion.elemental_error_model, combustion.compositions),
        "unknown-fuel": combustion_case(combustion.correct_model, combustion.unknown_fuel_compositions),
    },
    "fuel-blending": {
        "correct": blending_case(fuel_blending.model, 7.0),
        "provenance-error": blending_case(fuel_blending.incorrect_model, 6.0),
    },
}
