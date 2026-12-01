"""Human-readable numerical evidence using the shared case definitions."""

from collections.abc import Mapping

from bilt import Implementation

from examples.conservation_cases import CASES, blending_case, combustion_case
from verification.composition import Composition
from verification.conservation import ConservationResult


def combustion_balance(
    model: Implementation,
    fuel_mass: float,
    compositions: Mapping[str, Composition | None],
) -> ConservationResult:
    case = combustion_case(model, compositions)
    return case.check(case.evaluate(fuel_mass))


def fuel_blend_balance(model: Implementation, fossil_mass: float) -> ConservationResult:
    case = blending_case(model, fossil_mass)
    return case.check(case.evaluate(fossil_mass))


def main() -> None:
    print("\nNumerical conservation checks (residuals in kg)")
    for model, variants in CASES.items():
        for variant, case in variants.items():
            result = case.check(case.evaluate(case.input_mass))
            print(f"{model}: {variant}")
            for name, balance in {"total_mass": result.mass, **result.constituents}.items():
                residual = "unknown" if balance.residual is None else f"{balance.residual:.6g} kg"
                print(f"  {name}: {balance.status} ({residual})")
            for name, issue in result.composition_issues.items():
                print(f"  {name}: {issue}")


if __name__ == "__main__":
    main()
