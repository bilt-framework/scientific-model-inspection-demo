from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import ENERGY, LENGTH, MASS, TIME

Energy = Annotated[Quantity, ENERGY]
Mass = Annotated[Quantity, MASS]
Speed = Annotated[Quantity, LENGTH / TIME]


@system
class Body(metaclass=Interface):
    mass: Mass = field()
    speed: Speed = field()
    energy: Energy = field()


@equation
def incorrect_energy(energy: Energy, mass: Mass, speed: Speed) -> bool:
    return energy == mass * speed**2


@equation
def kinetic_energy(energy: Energy, mass: Mass, speed: Speed) -> bool:
    return energy == 0.5 * mass * speed**2


incorrect_model = Implementation(Body, [incorrect_energy])
corrected_model = Implementation(Body, [kinetic_energy])
