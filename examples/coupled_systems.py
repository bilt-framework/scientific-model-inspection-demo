from typing import Annotated

from bilt import Implementation, Interface, Quantity, equation, field, system
from bilt.units.dimensions import FORCE, LENGTH

Stiffness = Annotated[Quantity, FORCE / LENGTH]
Length = Annotated[Quantity, LENGTH]
Force = Annotated[Quantity, FORCE]


@system
class Spring(metaclass=Interface):
    stiffness: Stiffness = field()
    extension: Length = field()
    force: Force = field()


@equation
def hookes_law(stiffness: Stiffness, extension: Length, force: Force) -> bool:
    return force == stiffness * extension


spring_model = Implementation(Spring, [hookes_law])


@system
class DoubleSpring(metaclass=Interface):
    first_stiffness: Stiffness = field()
    second_stiffness: Stiffness = field()
    first_extension: Length = field()
    second_extension: Length = field()
    total_extension: Length = field()
    force: Force = field()


@equation
def first_stiffness_connection(first_stiffness: Stiffness, first: Spring) -> bool:
    return first_stiffness == first.stiffness


@equation
def second_stiffness_connection(second_stiffness: Stiffness, second: Spring) -> bool:
    return second_stiffness == second.stiffness


@equation
def first_extension_connection(first_extension: Length, first: Spring) -> bool:
    return first_extension == first.extension


@equation
def second_extension_connection(second_extension: Length, second: Spring) -> bool:
    return second_extension == second.extension


@equation
def first_force_connection(force: Force, first: Spring) -> bool:
    return force == first.force


@equation
def second_force_connection(force: Force, second: Spring) -> bool:
    return force == second.force


@equation
def extension_balance(total_extension: Length, first_extension: Length, second_extension: Length) -> bool:
    return total_extension == first_extension + second_extension


model = Implementation(
    DoubleSpring,
    [
        first_stiffness_connection,
        second_stiffness_connection,
        first_extension_connection,
        second_extension_connection,
        first_force_connection,
        second_force_connection,
        extension_balance,
    ],
    internal_implementations={"first": spring_model, "second": spring_model},
)
