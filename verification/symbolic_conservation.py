"""Construct declared material balances and check exact affine implication."""

from collections.abc import Mapping
from fractions import Fraction

from verification.bilt_adapter import AffineRelation, ModelInspection
from verification.composition import Composition, balance_requirements
from verification.implication import AffineSystem, Implication


def check_symbolic_conservation(
    inspection: ModelInspection,
    incoming: tuple[str, ...],
    outgoing: tuple[str, ...],
    compositions: Mapping[str, Composition | None],
    *,
    basis: str,
    constituents: tuple[str, ...],
) -> dict[str, Implication]:
    """Check balance identities over the extracted real scalar model equations.

    The caller declares a complete, accumulation-free boundary of masses in
    the same coherent unit. Composition metadata and physical assumptions
    are supplied independently of the model equations.
    """
    if set(incoming + outgoing) - set(inspection.variables):
        raise ValueError("Declare known boundary variables")
    requirements, issues = balance_requirements(
        incoming, outgoing, compositions, basis=basis, constituents=constituents
    )
    system = AffineSystem(inspection)
    results = {
        name: system.check(AffineRelation(tuple(sorted(coefficients.items())), Fraction(0)))
        for name, coefficients in requirements.items()
    }
    if issues:
        reason = "; ".join(f"{name}: {issue}" for name, issue in issues.items())
        results.update({part: Implication("unknown", reason=reason) for part in constituents})
    return results
