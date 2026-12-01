"""Command-line access to reproducible model inspection and verification."""

import argparse

from examples.conservation_cases import CASES
from verification.report import build_report, report_json


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=sorted(CASES))
    parser.add_argument("--variant", default="correct")
    parser.add_argument("--method", choices=("inspection", "numerical", "symbolic"), default="symbolic")
    parser.add_argument("--input-mass", type=float, help="Numerical input mass in kg")
    parser.add_argument("--atol", type=float, help="Numerical absolute tolerance in kg")
    parser.add_argument("--format", choices=("json",), default="json")
    args = parser.parse_args()
    if args.variant not in CASES[args.model]:
        parser.error(f"Choose a variant for {args.model}: {', '.join(CASES[args.model])}")
    try:
        report = build_report(
            args.model,
            args.variant,
            method=args.method,
            input_mass=args.input_mass,
            atol=args.atol,
        )
    except ValueError as error:
        parser.error(str(error))
    print(report_json(report))


if __name__ == "__main__":
    main()
