"""Construct declared material balances and check exact affine implication."""

from collections.abc import Mapping
from fractions import Fraction

from verification.bilt_adapter import AffineRelation, ModelInspection
from verification.composition import Composition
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
    names = incoming + outgoing
    if not names or len(set(names)) != len(names) or set(names) - set(inspection.variables):
        raise ValueError("Declare distinct, known boundary variables")
    if not basis.strip() or not constituents or any(not name.strip() for name in constituents):
        raise ValueError("Declare a named basis and its constituents")
    if len(set(constituents)) != len(constituents) or "total_mass" in constituents:
        raise ValueError("Constituent names must be unique and cannot include total_mass")

    system = AffineSystem(inspection)
    signs = {name: Fraction(1) for name in incoming} | {name: Fraction(-1) for name in outgoing}
    total = system.check(AffineRelation(tuple(sorted(signs.items())), Fraction(0)))
    results = {"total_mass": total}
    for name in names:
        composition = compositions.get(name)
        if composition is None:
            reason = f"Missing composition: {name}"
        elif composition.basis != basis:
            reason = f"Incompatible composition basis: {name}"
        elif any(part not in constituents for part, fraction in composition.fractions if fraction):
            reason = f"Undeclared constituent: {name}"
        else:
            continue
        results.update({part: Implication("unknown", reason=reason) for part in constituents})
        return results

    for part in constituents:
        coefficients = []
        for name, sign in signs.items():
            composition = compositions[name]
            assert composition is not None
            if coefficient := sign * composition.fraction(part):
                coefficients.append((name, coefficient))
        results[part] = system.check(AffineRelation(tuple(sorted(coefficients)), Fraction(0)))
    return results
