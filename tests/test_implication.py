from fractions import Fraction

from verification.bilt_adapter import AffineRelation, ModelInspection, Relationship
from verification.implication import AffineSystem


def relation(**coefficients: int) -> AffineRelation:
    return AffineRelation(tuple(sorted((name, Fraction(value)) for name, value in coefficients.items())), Fraction(0))


def inspection(*rows: AffineRelation) -> ModelInspection:
    return ModelInspection(
        ("x", "y", "z"),
        ("x",),
        ("y", "z"),
        tuple(Relationship(str(i), ("x", "y", "z"), None, "affine", row) for i, row in enumerate(rows)),
    )


def evaluate(row: AffineRelation, values: dict[str, Fraction]) -> Fraction:
    return row.constant + sum((coefficient * values[name] for name, coefficient in row.coefficients), Fraction(0))


def test_linear_combination_implied_without_solving_all_variables() -> None:
    system = AffineSystem(inspection(relation(x=1, y=-1), relation(y=1, z=-1)))
    result = system.check(relation(x=1, z=-1))
    assert result.status == "verified"
    assert result.residual == relation()
    assert result.counterexample is None


def test_non_implied_property_has_exact_counterexample() -> None:
    row = relation(x=2, y=-1)
    property_ = relation(x=1, y=-1)
    result = AffineSystem(inspection(row)).check(property_)
    assert result.status == "violated"
    assert result.counterexample is not None
    assert evaluate(row, result.counterexample) == 0
    assert evaluate(property_, result.counterexample) != 0


def test_affine_constant_violation() -> None:
    row = AffineRelation((("x", Fraction(1)),), Fraction(-2))
    result = AffineSystem(inspection(row)).check(relation(x=1))
    assert result.status == "violated"
    assert result.counterexample is not None
    assert result.counterexample["x"] == 2


def test_inconsistent_equations_do_not_verify_vacuously() -> None:
    row = AffineRelation((("x", Fraction(1)),), Fraction(-1))
    result = AffineSystem(inspection(row, relation(x=1))).check(relation(y=1))
    assert result.status == "unsupported"
    assert result.reason is not None
    assert "Inconsistent" in result.reason


def test_unsupported_constraint_prevents_claims() -> None:
    model = ModelInspection(("x",), (), ("x",), (Relationship("nonlinear", ("x",), None, "unsupported"),))
    result = AffineSystem(model).check(relation(x=1))
    assert result.status == "unsupported"
    assert result.counterexample is None
