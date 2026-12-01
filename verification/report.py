"""Versioned, machine-readable evidence for the registered demonstrator cases."""

import json
from dataclasses import asdict
from fractions import Fraction
from math import isfinite
from typing import Literal

from examples.conservation_cases import CASES
from verification.bilt_adapter import inspect_model
from verification.conservation import check_conservation
from verification.symbolic_conservation import check_symbolic_conservation

Method = Literal["inspection", "numerical", "symbolic"]


def build_report(
    model: str,
    variant: str = "correct",
    *,
    method: Method = "symbolic",
    input_mass: float | None = None,
    atol: float | None = None,
) -> dict[str, object]:
    """Return evidence, not a scientific-validity or physical-admissibility claim."""
    case = CASES[model][variant]
    if method not in ("inspection", "numerical", "symbolic"):
        raise ValueError("Unknown method")
    if method != "numerical" and (input_mass is not None or atol is not None):
        raise ValueError("Input mass and tolerance apply only to numerical reports")

    inspection = inspect_model(case.model, inputs=(case.input_name,))
    report: dict[str, object] = {
        "schema_version": 1,
        "model": model,
        "variant": variant,
        "method": method,
        "inspection": asdict(inspection),
        "boundary": {"incoming": case.incoming, "outgoing": case.outgoing, "unit": "kg"},
        "composition_basis": case.basis,
        "declared_constituents": case.constituents,
        "compositions": {
            name: None if composition is None else dict(composition.fractions)
            for name, composition in case.compositions.items()
        },
        "assumptions": [
            "Scalar masses in a common coherent unit",
            "Complete declared boundary with no accumulation or other sources or sinks",
            "Researcher-declared composition partitions",
        ],
        "scientific_validity": "not_established",
    }
    if method == "inspection":
        report["evidence_scope"] = "Local equations only; no property assessment"
        return report

    if method == "symbolic":
        report["evidence_scope"] = (
            "Exact affine implication over real scalar magnitudes; "
            "no physical inequalities, execution-domain or floating-point guarantees"
        )
        report["counterexample_scope"] = "Algebraic, not necessarily physically admissible"
        report["properties"] = {
            name: asdict(result)
            for name, result in check_symbolic_conservation(
                inspection,
                case.incoming,
                case.outgoing,
                case.compositions,
                basis=case.basis,
                constituents=case.constituents,
            ).items()
        }
        return report

    mass = case.input_mass if input_mass is None else input_mass
    tolerance = 1e-9 if atol is None else atol
    if not isfinite(mass) or mass < 0 or not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Input mass and tolerance must be finite and non-negative")
    values = case.evaluate(mass)
    result = check_conservation(
        {name: values[name] for name in case.incoming},
        {name: values[name] for name in case.outgoing},
        case.compositions,
        basis=case.basis,
        constituents=case.constituents,
        atol=tolerance,
    )
    report["evidence_scope"] = "One evaluated input; satisfied means within absolute tolerance, not a proof"
    report["inputs"] = {case.input_name: mass}
    report["boundary_values"] = values
    report["absolute_tolerance"] = result.atol
    report["composition_issues"] = result.composition_issues
    report["properties"] = {
        "total_mass": asdict(result.mass),
        **{name: asdict(balance) for name, balance in result.constituents.items()},
    }
    return report


def _encode(value: object) -> str:
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(f"Unsupported report value: {type(value).__name__}")


def report_json(report: dict[str, object]) -> str:
    """Encode exact rationals as lossless strings and reject non-finite numbers."""
    return json.dumps(report, default=_encode, allow_nan=False, indent=2, sort_keys=True)
