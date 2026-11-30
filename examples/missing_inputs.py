from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import AREA, POWER, TEMPERATURE

Area = Annotated[Quantity, AREA]
Power = Annotated[Quantity, POWER]
TemperatureDifference = Annotated[Quantity, TEMPERATURE]
HeatTransferCoefficient = Annotated[Quantity, POWER / AREA / TEMPERATURE]


@system
class HeatTransfer(metaclass=Interface):
    area: Area = field()
    temperature_difference: TemperatureDifference = field()
    heat_transfer_coefficient: HeatTransferCoefficient = field()
    heat_transfer_rate: Power = field()


@equation
def convection(
    heat_transfer_rate: Power,
    heat_transfer_coefficient: HeatTransferCoefficient,
    area: Area,
    temperature_difference: TemperatureDifference,
) -> bool:
    return heat_transfer_rate == heat_transfer_coefficient * area * temperature_difference


model = Implementation(HeatTransfer, [convection])
