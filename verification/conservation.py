"""Numerical conservation checks at a declared material boundary."""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from math import fsum, isfinite
from typing import Literal

from verification.composition import Composition, balance_requirements

Status = Literal["satisfied", "violated", "unknown"]


@dataclass(frozen=True)
class Balance:
    status: Status
    residual: float | None


@dataclass(frozen=True)
class ConservationResult:
    mass: Balance
    constituents: dict[str, Balance]
    composition_issues: dict[str, str]
    basis: str
    atol: float


def _balance(values: Mapping[str, float], coefficients: Mapping[str, Fraction], atol: float) -> Balance:
    residual = fsum(values[name] * float(coefficient) for name, coefficient in coefficients.items())
    return Balance("satisfied" if abs(residual) <= atol else "violated", residual)


def check_conservation(
    incoming: Mapping[str, float],
    outgoing: Mapping[str, float],
    compositions: Mapping[str, Composition | None],
    *,
    basis: str,
    constituents: tuple[str, ...],
    atol: float = 1e-9,
) -> ConservationResult:
    """Check scalar, non-negative masses at one evaluated model state.

    The caller declares a complete boundary with no accumulation or additional
    sources or sinks, and converts all masses to a common unit. Residuals
    (incoming minus outgoing) and the absolute tolerance use that unit.

    Missing or incompatible composition makes constituent balances unknown,
    not zero. Total mass can still be assessed. This is numerical evidence
    only, conditional on the supplied boundary and metadata.
    """
    if not isfinite(atol) or atol < 0:
        raise ValueError("Tolerance must be finite and non-negative")
    if any(not isfinite(mass) or mass < 0 for side in (incoming, outgoing) for mass in side.values()):
        raise ValueError("Boundary masses must be finite and non-negative")

    requirements, issues = balance_requirements(
        tuple(incoming), tuple(outgoing), compositions, basis=basis, constituents=constituents
    )
    values = dict(incoming) | dict(outgoing)
    total = _balance(values, requirements["total_mass"], atol)
    balances = {
        name: _balance(values, requirements[name], atol) if name in requirements else Balance("unknown", None)
        for name in constituents
    }
    return ConservationResult(total, balances, issues, basis, atol)
