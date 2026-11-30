from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import CURRENT, ENERGY, POWER, TIME, VOLTAGE

Current = Annotated[Quantity, CURRENT]
Energy = Annotated[Quantity, ENERGY]
Power = Annotated[Quantity, POWER]
Duration = Annotated[Quantity, TIME]
Voltage = Annotated[Quantity, VOLTAGE]


@system
class Circuit(metaclass=Interface):
    voltage: Voltage = field()
    current: Current = field()
    power: Power = field()
    energy: Energy = field()
    duration: Duration = field()


@equation
def electrical_power(power: Power, voltage: Voltage, current: Current) -> bool:
    return power == voltage * current


@equation
def energy_balance(energy: Energy, power: Power, duration: Duration) -> bool:
    return energy == power * duration


model = Implementation(Circuit, [electrical_power, energy_balance])
