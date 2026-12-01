"""Researcher-declared complete mass partitions, independent of domain and units."""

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
