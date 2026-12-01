"""Idealised complete methane combustion and deliberately incorrect variants.

All variants use rounded molar masses (CH4=16, O2=32, CO2=44, H2O=18).
Fuel is the only independent input; oxygen is supplied stoichiometrically.
The models contain no other material streams or accumulation.
"""

from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import MASS

Mass = Annotated[Quantity, MASS]


@system
class Combustion(metaclass=Interface):
    fuel: Mass = field()
    oxygen: Mass = field()
    carbon_dioxide: Mass = field()
    water: Mass = field()


@equation
def oxygen_supply(oxygen: Mass, fuel: Mass) -> bool:
    return oxygen == 4.0 * fuel


@equation
def carbon_dioxide_production(carbon_dioxide: Mass, fuel: Mass) -> bool:
    return carbon_dioxide == 2.75 * fuel


@equation
def water_production(water: Mass, fuel: Mass) -> bool:
    return water == 2.25 * fuel


@equation
def missing_water(water: Mass, fuel: Mass) -> bool:
    return water == 1.875 * fuel


@equation
def incorrect_carbon_dioxide(carbon_dioxide: Mass, fuel: Mass) -> bool:
    return carbon_dioxide == 2.5 * fuel


@equation
def incorrect_water(water: Mass, fuel: Mass) -> bool:
    return water == 2.5 * fuel


correct_model = Implementation(Combustion, [oxygen_supply, carbon_dioxide_production, water_production])
mass_error_model = Implementation(Combustion, [oxygen_supply, carbon_dioxide_production, missing_water])
elemental_error_model = Implementation(Combustion, [oxygen_supply, incorrect_carbon_dioxide, incorrect_water])
