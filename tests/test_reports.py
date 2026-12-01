import json
import subprocess
import sys
from fractions import Fraction

import pytest

from examples.conservation_cases import CASES
from verification.report import build_report, report_json


def test_symbolic_report_has_lossless_evidence() -> None:
    report = json.loads(report_json(build_report("combustion", "elemental-error")))
    assert report["schema_version"] == 1
    assert report["scientific_validity"] == "not_established"
    assert report["properties"]["total_mass"]["status"] == "verified"
    carbon = report["properties"]["carbon"]
    assert carbon["status"] == "violated"
    assert carbon["counterexample"]
    values = {name: Fraction(value) for name, value in carbon["counterexample"].items()}
    for relationship in report["inspection"]["relationships"]:
        row = relationship["affine"]
        residual = Fraction(row["constant"]) + sum(
            Fraction(value) * values[name] for name, value in row["coefficients"]
        )
        assert residual == 0
    assert Fraction(report["compositions"]["fuel"]["carbon"]) == Fraction(3, 4)
    assert "absolute_tolerance" not in report


def test_numerical_report_has_evaluated_values_and_tolerance() -> None:
    report = build_report("combustion", "mass-error", method="numerical", input_mass=16.0, atol=0.01)
    assert report["inputs"] == {"fuel": 16.0}
    assert report["boundary_values"] == {"fuel": 16.0, "oxygen": 64.0, "carbon_dioxide": 44.0, "water": 30.0}
    assert report["absolute_tolerance"] == 0.01
    assert report["properties"]["total_mass"] == {"status": "violated", "residual": 6.0}


@pytest.mark.parametrize("method", ["numerical", "symbolic"])
def test_unknown_metadata_report(method: str) -> None:
    report = build_report("combustion", "unknown-fuel", method=method)
    assert report["properties"]["carbon"]["status"] == "unknown"
    assert report["properties"]["carbon"]["residual"] is None
    assert report["compositions"]["fuel"] is None


def test_inspection_only_does_not_claim_verification() -> None:
    report = build_report("combustion", method="inspection")
    assert "properties" not in report
    assert len(report["inspection"]["relationships"]) == 3


@pytest.mark.parametrize(
    "model,variant", [(model, variant) for model, variants in CASES.items() for variant in variants]
)
@pytest.mark.parametrize("method", ["inspection", "numerical", "symbolic"])
def test_all_cases_are_json_serialisable(model: str, variant: str, method: str) -> None:
    report = json.loads(report_json(build_report(model, variant, method=method)))
    assert report["method"] == method
    assert report["variant"] == variant


def test_cli_emits_json() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "verification", "combustion", "--variant", "elemental-error"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert json.loads(result.stdout)["properties"]["carbon"]["status"] == "violated"


def test_cli_rejects_unknown_variant() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "verification", "combustion", "--variant", "absent"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert not result.stdout


def test_symbolic_mode_rejects_numerical_options() -> None:
    with pytest.raises(ValueError, match="only to numerical"):
        build_report("combustion", input_mass=1.0)


def test_nonfinite_input_rejected() -> None:
    with pytest.raises(ValueError, match="finite"):
        build_report("combustion", method="numerical", input_mass=float("nan"))


def test_correct_blend_symbolic_report() -> None:
    report = build_report("fuel-blending")
    assert all(property_["status"] == "verified" for property_ in report["properties"].values())
