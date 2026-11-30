import pytest
from bilt.errors import BiltAnalysisError
from bilt.units import UNITLESS, joule, kelvin, kilogram, meter, newton, watt

from examples import coupled_systems as springs
from examples import missing_inputs as heat
from examples import shared_relationships as savings
from examples import unsupported_inverse as flow


@pytest.mark.parametrize("progress", [0.0, 0.25, 0.5, 0.75, 1.0])
def test_shared_rollout(progress: float) -> None:
    inputs = {
        "progress": progress * UNITLESS,
        "maximum_energy_savings": 100.0 * joule,
        "maximum_emissions_savings": 20.0 * kilogram,
    }
    logistic = 1 / (1 + 99 ** (1 - 2 * progress))

    for model in (savings.duplicated_model, savings.shared_linear_model):
        with model:
            result = savings.Savings(**inputs)
            assert result.energy_savings.convert_to(joule).value == pytest.approx(100 * progress)
            assert result.emissions_savings.convert_to(kilogram).value == pytest.approx(20 * progress)

    with savings.partial_update:
        result = savings.Savings(**inputs)
        assert result.energy_savings.convert_to(joule).value == pytest.approx(100 * logistic)
        assert result.emissions_savings.convert_to(kilogram).value == pytest.approx(20 * progress)

    with savings.shared_logistic_model:
        result = savings.Savings(**inputs)
        assert result.energy_savings.convert_to(joule).value == pytest.approx(100 * logistic)
        assert result.emissions_savings.convert_to(kilogram).value == pytest.approx(20 * logistic)


@pytest.mark.parametrize("first,second,extension", [(100.0, 300.0, 0.1), (50.0, 200.0, 0.2)])
def test_coupled_springs(first: float, second: float, extension: float) -> None:
    inputs = {"first_stiffness": first * newton / meter, "second_stiffness": second * newton / meter}
    force = extension / (1 / first + 1 / second)

    with springs.model:
        forward = springs.DoubleSpring(**inputs, force=force * newton)
        inverse = springs.DoubleSpring(**inputs, total_extension=extension * meter)
        assert forward.total_extension.convert_to(meter).value == pytest.approx(extension)
        assert inverse.force.convert_to(newton).value == pytest.approx(force)
        assert inverse.first_extension.convert_to(meter).value == pytest.approx(force / first)
        assert inverse.second_extension.convert_to(meter).value == pytest.approx(force / second)


def test_missing_heat_transfer_coefficient() -> None:
    inputs = {"area": 2.0 * meter**2, "temperature_difference": 10.0 * kelvin}
    with heat.model, pytest.raises(BiltAnalysisError, match="(?i)underconstrained"):
        _ = heat.HeatTransfer(**inputs).heat_transfer_rate


@pytest.mark.parametrize("coefficient", [5.0, 20.0])
def test_heat_transfer_with_coefficient(coefficient: float) -> None:
    with heat.model:
        result = heat.HeatTransfer(
            area=2.0 * meter**2,
            temperature_difference=10.0 * kelvin,
            heat_transfer_coefficient=coefficient * watt / meter**2 / kelvin,
        )
        assert result.heat_transfer_rate.convert_to(watt).value == pytest.approx(20 * coefficient)


@pytest.mark.parametrize("requested,capacity", [(2.0, 5.0), (8.0, 5.0), (5.0, 5.0)])
def test_flow_control_forward(requested: float, capacity: float) -> None:
    with flow.model:
        assert flow.FlowControl(requested_flow=requested, capacity=capacity).delivered_flow == pytest.approx(
            min(requested, capacity)
        )


@pytest.mark.parametrize("delivered", [2.0, 5.0])
def test_flow_control_inverse(delivered: float) -> None:
    with flow.model, pytest.raises(BiltAnalysisError, match="Cannot compute requested_flow"):
        _ = flow.FlowControl(delivered_flow=delivered, capacity=5.0).requested_flow
