"""Exact implication of affine equalities over real scalar variables."""

from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from verification.bilt_adapter import AffineRelation, ModelInspection

Status = Literal["verified", "violated", "unknown", "unsupported"]


@dataclass(frozen=True)
class Implication:
    status: Status
    residual: AffineRelation | None = None
    counterexample: dict[str, Fraction] | None = None
    reason: str | None = None


class AffineSystem:
    """Reduce the model equations once, then check independent properties.

    This is exact linear algebra on Bilt's extracted affine rows. Constants
    occupy the final column; each row represents an expression equal to zero.
    No physical inequalities, input ranges or execution-domain constraints
    are imposed. An algebraic witness is not necessarily a physical state.
    """

    def __init__(self, inspection: ModelInspection) -> None:
        self.variables = inspection.variables
        self.reason: str | None = None
        self.rows: list[list[Fraction]] = []
        self.pivots: list[int] = []
        for relationship in inspection.relationships:
            if relationship.affine is None:
                self.reason = f"Unsupported relationship: {relationship.name}"
                return
            self.rows.append(self._row(relationship.affine))

        for column in range(len(self.variables)):
            index = len(self.pivots)
            pivot = next((i for i in range(index, len(self.rows)) if self.rows[i][column]), None)
            if pivot is None:
                continue
            self.rows[index], self.rows[pivot] = self.rows[pivot], self.rows[index]
            row = self.rows[index]
            factor = row[column]
            row[:] = [value / factor for value in row]
            for i, other in enumerate(self.rows):
                if i != index and other[column]:
                    self.rows[i] = self._subtract(other, row, other[column])
            self.pivots.append(column)

        if any(not any(row[:-1]) and row[-1] for row in self.rows):
            self.reason = "Inconsistent model equations; implication would be vacuous"

    def _row(self, relation: AffineRelation) -> list[Fraction]:
        coefficients = dict(relation.coefficients)
        if coefficients.keys() - set(self.variables):
            raise ValueError("Property or equation references an unknown variable")
        return [coefficients.get(name, Fraction(0)) for name in self.variables] + [relation.constant]

    @staticmethod
    def _subtract(left: list[Fraction], right: list[Fraction], factor: Fraction) -> list[Fraction]:
        return [a - factor * b for a, b in zip(left, right, strict=True)]

    def check(self, property_: AffineRelation) -> Implication:
        residual = self._row(property_)
        if self.reason is not None:
            return Implication("unsupported", reason=self.reason)
        for index, column in enumerate(self.pivots):
            residual = self._subtract(residual, self.rows[index], residual[column])

        reduced = AffineRelation(
            tuple((name, value) for name, value in zip(self.variables, residual[:-1], strict=True) if value),
            residual[-1],
        )
        if not any(residual):
            return Implication("verified", residual=reduced)

        # Choose free variables so the reduced property is nonzero, then
        # recover pivot variables from the reduced model equations.
        values = [Fraction(0)] * len(self.variables)
        if not residual[-1]:
            column = next(i for i, value in enumerate(residual[:-1]) if value)
            values[column] = Fraction(1)
        for index, column in enumerate(self.pivots):
            row = self.rows[index]
            values[column] = -row[-1] - sum(
                (a * b for a, b in zip(row[:-1], values, strict=True)), Fraction(0)
            )
        return Implication(
            "violated",
            residual=reduced,
            counterexample=dict(zip(self.variables, values, strict=True)),
        )
