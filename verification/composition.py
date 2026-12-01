"""Researcher-declared complete mass partitions, independent of domain and units."""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True, init=False)
class Composition:
    """A complete partition of mass on a named basis.

    Fractions are exact, non-negative and sum to one. An omitted constituent
    is zero within this declared basis, not across unrelated bases.
    Use None instead of a Composition when the partition is unknown.
    """

    basis: str
    fractions: tuple[tuple[str, Fraction], ...]

    def __init__(self, basis: str, **fractions: int | Fraction) -> None:
        if not basis.strip():
            raise ValueError("A composition needs a named basis")
        if not fractions or any(not name.strip() for name in fractions):
            raise ValueError("A composition needs named constituents")
        if any(not isinstance(value, (int, Fraction)) for value in fractions.values()):
            raise TypeError("Use integers or exact Fraction values for mass fractions")
        entries = tuple(sorted((name, Fraction(value)) for name, value in fractions.items()))
        if any(value < 0 for _, value in entries) or sum(value for _, value in entries) != 1:
            raise ValueError("Mass fractions must be non-negative and sum to one")
        object.__setattr__(self, "basis", basis)
        object.__setattr__(self, "fractions", entries)

    def fraction(self, constituent: str) -> Fraction:
        """Return the fraction of a constituent within this basis."""
        return dict(self.fractions).get(constituent, Fraction(0))


def decompose_mass(mass: float, composition: Composition | None) -> dict[str, float] | None:
    """Project a scalar mass into constituent masses, retaining its mass unit.

    This numerical operation does not prove conservation. Unknown composition
    returns None rather than an empty or zero-valued partition.
    """
    if composition is None:
        return None
    return {name: mass * float(fraction) for name, fraction in composition.fractions}


def balance_requirements(
    incoming: tuple[str, ...],
    outgoing: tuple[str, ...],
    compositions: Mapping[str, Composition | None],
    *,
    basis: str,
    constituents: tuple[str, ...],
) -> tuple[dict[str, dict[str, Fraction]], dict[str, str]]:
    """Build signed mass balance coefficients independently of the model.

    Total mass is always available; constituent requirements are omitted
    when any boundary composition is unknown or incompatible.
    """
    names = incoming + outgoing
    if not names:
        raise ValueError("Declare at least one boundary quantity")
    if len(set(names)) != len(names):
        raise ValueError("Boundary quantities must be distinct")
    if not basis.strip() or not constituents or any(not name.strip() for name in constituents):
        raise ValueError("Declare a named composition basis and its constituents")
    if len(set(constituents)) != len(constituents) or "total_mass" in constituents:
        raise ValueError("Constituent names must be unique and cannot include total_mass")

    signs = {name: Fraction(1) for name in incoming} | {name: Fraction(-1) for name in outgoing}
    requirements = {"total_mass": signs}
    issues = {}
    for name in sorted(names):
        composition = compositions.get(name)
        if composition is None:
            issues[name] = "missing_composition"
        elif composition.basis != basis:
            issues[name] = "incompatible_basis"
        elif any(part not in constituents for part, fraction in composition.fractions if fraction):
            issues[name] = "undeclared_constituent"

    if not issues:
        for part in constituents:
            coefficients = {}
            for name, sign in signs.items():
                composition = compositions[name]
                assert composition is not None
                if coefficient := sign * composition.fraction(part):
                    coefficients[name] = coefficient
            requirements[part] = coefficients
    return requirements, issues
