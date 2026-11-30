from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import ENERGY, MASS, POWER, TIME

Energy = Annotated[Quantity, ENERGY]
Power = Annotated[Quantity, POWER]
Duration = Annotated[Quantity, TIME]
Emissions = Annotated[Quantity, MASS]
EmissionsFactor = Annotated[Quantity, MASS / ENERGY]


@system
class EnergyModel(metaclass=Interface):
    power: Power = field()
    duration: Duration = field()
    energy: Energy = field()


@system
class EmissionsModel(metaclass=Interface):
    power: Power = field()
    duration: Duration = field()
    energy: Energy = field()
    emissions_factor: EmissionsFactor = field()
    emissions: Emissions = field()


@equation
def energy_balance(energy: Energy, power: Power, duration: Duration) -> bool:
    return energy == power * duration


@equation
def emissions_balance(emissions: Emissions, energy: Energy, emissions_factor: EmissionsFactor) -> bool:
    return emissions == energy * emissions_factor


energy_model = Implementation(EnergyModel, [energy_balance])
emissions_model = Implementation(EmissionsModel, [energy_balance, emissions_balance])
shared_emissions_model = Implementation(EmissionsModel, [emissions_balance])


@system
class Combined(metaclass=Interface):
    power: Power = field()
    duration: Duration = field()
    energy: Energy = field()
    emissions_factor: EmissionsFactor = field()
    emissions: Emissions = field()


@equation
def power_connection(power: Power, source: EnergyModel) -> bool:
    return power == source.power


@equation
def duration_connection(duration: Duration, source: EnergyModel) -> bool:
    return duration == source.duration


@equation
def energy_connection(energy: Energy, source: EnergyModel) -> bool:
    return energy == source.energy


@equation
def emissions_power_connection(power: Power, sink: EmissionsModel) -> bool:
    return power == sink.power


@equation
def emissions_duration_connection(duration: Duration, sink: EmissionsModel) -> bool:
    return duration == sink.duration


@equation
def shared_energy(source: EnergyModel, sink: EmissionsModel) -> bool:
    return source.energy == sink.energy


@equation
def factor_connection(emissions_factor: EmissionsFactor, sink: EmissionsModel) -> bool:
    return emissions_factor == sink.emissions_factor


@equation
def emissions_connection(emissions: Emissions, sink: EmissionsModel) -> bool:
    return emissions == sink.emissions


connections = [
    power_connection,
    duration_connection,
    energy_connection,
    shared_energy,
    factor_connection,
    emissions_connection,
]

redundant_model = Implementation(
    Combined,
    [*connections, emissions_power_connection, emissions_duration_connection],
    internal_implementations={"source": energy_model, "sink": emissions_model},
)

corrected_model = Implementation(
    Combined,
    connections,
    internal_implementations={"source": energy_model, "sink": shared_emissions_model},
)
