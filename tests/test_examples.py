import pytest
from bilt.errors import BiltAnalysisError
from bilt.units import ampere, joule, kilogram, meter, second, volt, watt

from examples import incorrect_physics as physics
from examples import missed_calculation_route as route
from examples import redundant_constraints as composition


@pytest.mark.parametrize("power,duration,factor", [(120.0, 10.0, 0.001), (50.0, 4.0, 0.002)])
def test_standalone_and_corrected_composition(power: float, duration: float, factor: float) -> None:
    inputs = {"power": power * watt, "duration": duration * second}
    emissions_factor = factor * kilogram / joule
    expected_energy = power * duration
    expected_emissions = expected_energy * factor

    with composition.energy_model:
        assert composition.EnergyModel(**inputs).energy.convert_to(joule).value == pytest.approx(expected_energy)
    with composition.emissions_model:
        result = composition.EmissionsModel(**inputs, emissions_factor=emissions_factor)
        assert result.emissions.convert_to(kilogram).value == pytest.approx(expected_emissions)
    with composition.corrected_model:
        result = composition.Combined(**inputs, emissions_factor=emissions_factor)
        assert result.energy.convert_to(joule).value == pytest.approx(expected_energy)
        assert result.emissions.convert_to(kilogram).value == pytest.approx(expected_emissions)


def test_redundant_composition() -> None:
    with composition.redundant_model, pytest.raises(BiltAnalysisError, match="(?i)overconstrained"):
        _ = composition.Combined(
            power=120.0 * watt,
            duration=10.0 * second,
            emissions_factor=0.001 * kilogram / joule,
        ).emissions


@pytest.mark.parametrize("voltage,current,duration", [(12.0, 10.0, 10.0), (24.0, 5.0, 3.0), (6.0, 2.0, 8.0)])
def test_existing_forward_and_inverse_routes(voltage: float, current: float, duration: float) -> None:
    energy = voltage * current * duration
    with route.model:
        forward = route.Circuit(voltage=voltage * volt, current=current * ampere, duration=duration * second)
        inverse = route.Circuit(voltage=voltage * volt, energy=energy * joule, duration=duration * second)
        assert forward.energy.convert_to(joule).value == pytest.approx(energy)
        assert inverse.current.convert_to(ampere).value == pytest.approx(current)


@pytest.mark.parametrize("mass,speed", [(2.0, 3.0), (5.0, 4.0), (1.0, 10.0)])
def test_dimensionally_consistent_wrong_physics(mass: float, speed: float) -> None:
    inputs = {"mass": mass * kilogram, "speed": speed * meter / second}
    reference = 0.5 * mass * speed**2
    with physics.incorrect_model:
        result = physics.Body(**inputs).energy.convert_to(joule).value
        assert result == pytest.approx(2.0 * reference)
        assert result != pytest.approx(reference)
    with physics.corrected_model:
        assert physics.Body(**inputs).energy.convert_to(joule).value == pytest.approx(reference)
