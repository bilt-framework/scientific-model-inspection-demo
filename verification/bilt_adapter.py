"""Experimental adapter for the pinned Bilt 0.4.1 symbolic internals.

Only this module depends on private Bilt interfaces. It inspects local
constraints, not a selected evaluation route or a flattened system.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite, prod
from typing import Literal

from bilt import Implementation
from bilt.core._equation import BasicEquation
from bilt.symbolic._algebra._affine import AffineAnalysisError, as_affine
from bilt.symbolic._atoms import ADD, INV, MUL, NEG, FloatType, IntType, SymbolType
from bilt.symbolic._tree import Tree


class UnsupportedExpression(ValueError):
    """An expression falls outside the exact scalar affine subset."""


@dataclass(frozen=True)
class AffineRelation:
    """Coefficients of lhs - rhs = 0 in coherent scalar magnitudes."""

    coefficients: tuple[tuple[str, Fraction], ...]
    constant: Fraction


@dataclass(frozen=True)
class Relationship:
    name: str
    variables: tuple[str, ...]
    expression: str | None
    status: Literal["affine", "unsupported"]
    affine: AffineRelation | None = None
    reason: str | None = None


@dataclass(frozen=True)
class ModelInspection:
    variables: tuple[str, ...]
    declared_inputs: tuple[str, ...]
    remaining_variables: tuple[str, ...]
    relationships: tuple[Relationship, ...]


def _constant(tree: Tree) -> Fraction:
    """Evaluate a supported numeric coefficient without rounding binary floats."""
    if tree.is_leaf:
        value = tree.head.value
        if tree.head.atom_type is IntType and isinstance(value, int):
            return Fraction(value)
        if tree.head.atom_type is FloatType and isinstance(value, float) and isfinite(value):
            return Fraction(value)
        raise UnsupportedExpression(f"Unsupported numeric constant: {tree}")
    if tree.head is ADD:
        return sum((_constant(child) for child in tree.args), Fraction(0))
    if tree.head is MUL:
        return prod((_constant(child) for child in tree.args), start=Fraction(1))
    if tree.head is NEG:
        return -_constant(tree.args[0])
    if tree.head is INV:
        denominator = _constant(tree.args[0])
        if denominator == 0:
            raise UnsupportedExpression("Division by zero")
        return 1 / denominator
    raise UnsupportedExpression(f"Unsupported numeric operation: {tree.head}")


def _validate_expression(tree: Tree, symbols: frozenset[str]) -> None:
    """Reject unsupported operations before Bilt's algebra simplifies them."""
    if tree.is_leaf and tree.head.atom_type is SymbolType:
        if tree.head.value not in symbols:
            raise UnsupportedExpression(f"Undeclared symbol: {tree}")
    elif tree.is_leaf or tree.head is INV:
        _constant(tree)
    elif tree.head in (ADD, MUL, NEG):
        for child in tree.args:
            _validate_expression(child, symbols)
    else:
        raise UnsupportedExpression(f"Unsupported operation: {tree.head}")


def _affine_relation(tree: Tree, variables: tuple[str, ...]) -> AffineRelation:
    if not tree.is_equality:
        raise UnsupportedExpression("Only equality relations are supported")
    symbols = frozenset(variables)
    _validate_expression(tree.left, symbols)
    _validate_expression(tree.right, symbols)

    # Reuse Bilt's affine decomposition. Convert each coefficient separately
    # before subtracting, so subsequent arithmetic is exact over rationals.
    left = as_affine(tree.left, symbols)
    right = as_affine(tree.right, symbols)
    coefficients = {name: _constant(value) for name, value in left.coefficients.items()}
    for name, value in right.coefficients.items():
        coefficients[name] = coefficients.get(name, Fraction(0)) - _constant(value)
    return AffineRelation(
        tuple(sorted((name, value) for name, value in coefficients.items() if value)),
        _constant(left.constant) - _constant(right.constant),
    )


def inspect_model(model: Implementation, *, inputs: tuple[str, ...] = ()) -> ModelInspection:
    """Inspect every local component, keeping unsupported constraints visible.

    Input roles are supplied by the caller, not inferred from acausal
    equations. Remaining variables are not necessarily determined outputs.
    The affine rows describe real scalar algebra, not tensor semantics or
    floating-point execution. No consistency or solvability claim is made.
    """
    relationships = []
    variables = set(model.system.__bilt_parameters__)
    for name, component in model._components.items():
        parameters = tuple(component.__bilt_parameters__)
        variables.update(parameters)
        if not isinstance(component, BasicEquation):
            relationships.append(
                Relationship(
                    name,
                    parameters,
                    None,
                    "unsupported",
                    reason=f"Non-equation component: {type(component).__name__}",
                )
            )
            continue
        tree = component.__bilt_equation_tree__
        try:
            affine = _affine_relation(tree, parameters)
        except (UnsupportedExpression, AffineAnalysisError) as error:
            relationships.append(Relationship(name, parameters, str(tree), "unsupported", reason=str(error)))
        else:
            relationships.append(Relationship(name, parameters, str(tree), "affine", affine=affine))

    if set(inputs) - variables or len(set(inputs)) != len(inputs):
        raise ValueError("Inputs must be distinct model variables")
    return ModelInspection(
        tuple(sorted(variables)),
        tuple(sorted(inputs)),
        tuple(sorted(variables - set(inputs))),
        tuple(sorted(relationships, key=lambda relationship: relationship.name)),
    )
