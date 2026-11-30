from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import DIMENSIONLESS, ENERGY, MASS

Ratio = Annotated[Quantity, DIMENSIONLESS]
Energy = Annotated[Quantity, ENERGY]
Emissions = Annotated[Quantity, MASS]


@system
class Savings(metaclass=Interface):
    progress: Ratio = field()
    fraction: Ratio = field()
    maximum_energy_savings: Energy = field()
    maximum_emissions_savings: Emissions = field()
    energy_savings: Energy = field()
    emissions_savings: Emissions = field()


@equation
def linear_energy_savings(progress: Ratio, maximum_energy_savings: Energy, energy_savings: Energy) -> bool:
    return energy_savings == maximum_energy_savings * progress


@equation
def linear_emissions_savings(
    progress: Ratio, maximum_emissions_savings: Emissions, emissions_savings: Emissions
) -> bool:
    return emissions_savings == maximum_emissions_savings * progress


@equation
def logistic_energy_savings(progress: Ratio, maximum_energy_savings: Energy, energy_savings: Energy) -> bool:
    return energy_savings == maximum_energy_savings / (1 + 99 ** (1 - 2 * progress))


@equation
def linear_rollout(progress: Ratio, fraction: Ratio) -> bool:
    return fraction == progress


@equation
def logistic_rollout(progress: Ratio, fraction: Ratio) -> bool:
    return fraction == 1 / (1 + 99 ** (1 - 2 * progress))


@equation
def energy_balance(fraction: Ratio, maximum_energy_savings: Energy, energy_savings: Energy) -> bool:
    return energy_savings == maximum_energy_savings * fraction


@equation
def emissions_balance(fraction: Ratio, maximum_emissions_savings: Emissions, emissions_savings: Emissions) -> bool:
    return emissions_savings == maximum_emissions_savings * fraction


duplicated_model = Implementation(Savings, [linear_energy_savings, linear_emissions_savings])
partial_update = Implementation(Savings, [logistic_energy_savings, linear_emissions_savings])
shared_linear_model = Implementation(Savings, [linear_rollout, energy_balance, emissions_balance])
shared_logistic_model = Implementation(Savings, [logistic_rollout, energy_balance, emissions_balance])
