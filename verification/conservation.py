"""Numerical conservation checks at a declared material boundary."""

from collections.abc import Mapping
from dataclasses import dataclass
from math import fsum, isfinite
from typing import Literal

from verification.composition import Composition, decompose_mass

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


def _balance(incoming: float, outgoing: float, atol: float) -> Balance:
    residual = incoming - outgoing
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
    if not incoming and not outgoing:
        raise ValueError("Declare at least one boundary quantity")
    if not basis.strip() or not constituents or any(not name.strip() for name in constituents):
        raise ValueError("Declare a named composition basis and its constituents")
    if len(set(constituents)) != len(constituents):
        raise ValueError("Constituent names must be unique")
    if not isfinite(atol) or atol < 0:
        raise ValueError("Tolerance must be finite and non-negative")
    if any(not isfinite(mass) or mass < 0 for side in (incoming, outgoing) for mass in side.values()):
        raise ValueError("Boundary masses must be finite and non-negative")

    total = _balance(fsum(incoming.values()), fsum(outgoing.values()), atol)
    issues: dict[str, str] = {}
    for name in sorted(incoming.keys() | outgoing.keys()):
        composition = compositions.get(name)
        if composition is None:
            issues[name] = "missing_composition"
        elif composition.basis != basis:
            issues[name] = "incompatible_basis"
        elif any(constituent not in constituents for constituent, fraction in composition.fractions if fraction):
            issues[name] = "undeclared_constituent"

    if issues:
        balances = {name: Balance("unknown", None) for name in constituents}
    else:

        def project(side: Mapping[str, float]) -> list[dict[str, float]]:
            projected = []
            for name, mass in side.items():
                parts = decompose_mass(mass, compositions[name])
                assert parts is not None  # Validated above.
                projected.append(parts)
            return projected

        projected_in = project(incoming)
        projected_out = project(outgoing)
        balances = {
            name: _balance(
                fsum(parts.get(name, 0.0) for parts in projected_in),
                fsum(parts.get(name, 0.0) for parts in projected_out),
                atol,
            )
            for name in constituents
        }

    return ConservationResult(total, balances, issues, basis, atol)
