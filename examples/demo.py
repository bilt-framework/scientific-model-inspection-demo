from bilt.errors import BiltAnalysisError
from bilt.units import ampere, joule, kilogram, meter, second, volt, watt

from examples import combustion
from examples import conservation_demo
from examples import incorrect_physics as physics
from examples import missed_calculation_route as route
from examples import redundant_constraints as composition


def main() -> None:
    inputs = {
        "power": 120.0 * watt,
        "duration": 10.0 * second,
        "emissions_factor": 0.001 * kilogram / joule,
    }

    print("Redundant constraints")
    with composition.redundant_model:
        try:
            print(composition.Combined(**inputs).emissions)
        except BiltAnalysisError as error:
            print(error)
    with composition.corrected_model:
        result = composition.Combined(**inputs)
        print(f"Corrected: {result.energy.convert_to(joule).value} J, {result.emissions.convert_to(kilogram).value} kg")

    print("\nMissed calculation route")
    with route.model:
        current = route.Circuit(voltage=12.0 * volt, duration=10.0 * second, energy=1200.0 * joule).current
        print(f"Existing equations: {current.convert_to(ampere).value} A")

    print("\nIncorrect physics")
    for label, model in (("Incorrect", physics.incorrect_model), ("Corrected", physics.corrected_model)):
        with model:
            energy = physics.Body(mass=2.0 * kilogram, speed=3.0 * meter / second).energy
            print(f"{label}: {energy.convert_to(joule).value} J")

    print("\nCombustion conservation (16 kg methane, 64 kg oxygen)")
    for label, model in (
        ("Correct", combustion.correct_model),
        ("Mass error", combustion.mass_error_model),
        ("Elemental error", combustion.elemental_error_model),
    ):
        with model:
            result = combustion.Combustion(fuel=16.0 * kilogram)
            carbon_dioxide = result.carbon_dioxide.convert_to(kilogram).value
            water = result.water.convert_to(kilogram).value
            print(f"{label}: {carbon_dioxide} kg CO2, {water} kg H2O")

    conservation_demo.main()


if __name__ == "__main__":
    main()
