"""Idealised fixed-ratio fuel blending with mass provenance metadata."""

from fractions import Fraction
from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import MASS

from verification.composition import Composition

Mass = Annotated[Quantity, MASS]


@system
class FuelBlend(metaclass=Interface):
    fossil_fuel: Mass = field()
    biofuel: Mass = field()
    blended_fuel: Mass = field()


@equation
def feed_ratio(biofuel: Mass, fossil_fuel: Mass) -> bool:
    return biofuel == (3.0 / 7.0) * fossil_fuel


@equation
def incorrect_feed_ratio(biofuel: Mass, fossil_fuel: Mass) -> bool:
    return biofuel == (2.0 / 3.0) * fossil_fuel


@equation
def blending(blended_fuel: Mass, fossil_fuel: Mass, biofuel: Mass) -> bool:
    return blended_fuel == fossil_fuel + biofuel


model = Implementation(FuelBlend, [feed_ratio, blending])
incorrect_model = Implementation(FuelBlend, [incorrect_feed_ratio, blending])

# A declared 70:30 mass-provenance target; not inferred from the equations.
compositions: dict[str, Composition | None] = {
    "fossil_fuel": Composition("provenance", fossil=1),
    "biofuel": Composition("provenance", biogenic=1),
    "blended_fuel": Composition("provenance", fossil=Fraction(7, 10), biogenic=Fraction(3, 10)),
}
