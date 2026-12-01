from fractions import Fraction

import pytest
from bilt import Implementation, Interface, equation, field, system

from examples import combustion, coupled_systems, fuel_blending, incorrect_physics, unsupported_inverse
from verification.bilt_adapter import AffineRelation, inspect_model


def test_combustion_equations() -> None:
    result = inspect_model(combustion.correct_model, inputs=("fuel",))
    assert result.declared_inputs == ("fuel",)
    assert result.remaining_variables == ("carbon_dioxide", "oxygen", "water")
    rows = {relationship.name: relationship for relationship in result.relationships}
    assert set(rows) == {"oxygen_supply", "carbon_dioxide_production", "water_production"}
    assert rows["oxygen_supply"].variables == ("oxygen", "fuel")
    assert rows["oxygen_supply"].expression is not None
    assert rows["oxygen_supply"].affine == AffineRelation(
        (("fuel", Fraction(-4)), ("oxygen", Fraction(1))), Fraction(0)
    )
    assert rows["carbon_dioxide_production"].affine == AffineRelation(
        (("carbon_dioxide", Fraction(1)), ("fuel", Fraction(-11, 4))), Fraction(0)
    )
    assert rows["water_production"].affine == AffineRelation(
        (("fuel", Fraction(-9, 4)), ("water", Fraction(1))), Fraction(0)
    )


def test_variant_uses_actual_model_equations() -> None:
    result = inspect_model(combustion.elemental_error_model)
    rows = {relationship.name: relationship for relationship in result.relationships}
    assert "carbon_dioxide_production" not in rows
    assert rows["incorrect_carbon_dioxide"].affine == AffineRelation(
        (("carbon_dioxide", Fraction(1)), ("fuel", Fraction(-5, 2))), Fraction(0)
    )


def test_float_coefficients_are_not_rationalised() -> None:
    result = inspect_model(fuel_blending.model)
    rows = {relationship.name: relationship for relationship in result.relationships}
    coefficient = Fraction(3.0 / 7.0)
    assert coefficient != Fraction(3, 7)
    assert rows["feed_ratio"].affine == AffineRelation(
        (("biofuel", Fraction(1)), ("fossil_fuel", -coefficient)), Fraction(0)
    )
    assert rows["blending"].affine == AffineRelation(
        (("biofuel", Fraction(-1)), ("blended_fuel", Fraction(1)), ("fossil_fuel", Fraction(-1))),
        Fraction(0),
    )


@pytest.mark.parametrize("model", [incorrect_physics.corrected_model, unsupported_inverse.model])
def test_unsupported_equations_remain_visible(model: Implementation) -> None:
    result = inspect_model(model)
    assert len(result.relationships) == 1
    relationship = result.relationships[0]
    assert relationship.status == "unsupported"
    assert relationship.expression is not None
    assert relationship.affine is None
    assert relationship.reason


def test_nested_components_are_not_silently_omitted() -> None:
    result = inspect_model(coupled_systems.model)
    unsupported = {row.name for row in result.relationships if row.status == "unsupported"}
    assert unsupported == {"first", "second"}
    assert len(result.relationships) == 9
    assert "first.extension" in result.variables


@pytest.mark.parametrize("inputs", [("absent",), ("fuel", "fuel")])
def test_invalid_input_roles(inputs: tuple[str, ...]) -> None:
    with pytest.raises(ValueError, match="Inputs"):
        inspect_model(combustion.correct_model, inputs=inputs)


@system
class Offset(metaclass=Interface):
    x: float = field()
    y: float = field()


@equation
def offset(y: float, x: float) -> bool:
    return y + x == 3 * x + 2


def test_affine_constant_and_repeated_variable() -> None:
    result = inspect_model(Implementation(Offset, [offset]))
    assert result.relationships[0].affine == AffineRelation(
        (("x", Fraction(-2)), ("y", Fraction(1))), Fraction(-2)
    )
