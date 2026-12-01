# Scientific model inspection

A technical demonstrator for investigating whether compiler-backed mathematical
evidence helps AI coding agents understand, reuse and verify scientific models.

The models use [Bilt](https://github.com/bilt-framework/bilt), an open-source
Python modelling framework. Scientific properties are declared independently
of the model equations. A small experimental verifier then checks whether
those properties follow from the model.

## Quick start

Requires Python 3.15, uv and Rust. Bilt is pinned to its 0.4.1 source revision.

```sh
uv sync
uv run python -m verification combustion --variant elemental-error --method symbolic
uv run python -m verification combustion --variant elemental-error --method numerical
uv run pytest
```

Both reports concern the same model, which conserves total mass but not
carbon, hydrogen or oxygen. The symbolic report establishes exact affine
implication or provides an algebraic counterexample. The numerical report
checks the evaluated state within a stated tolerance. Neither establishes
the scientific validity of the whole model.

Use `--method inspection` to obtain local equations and affine coefficients
without evaluating conservation. All CLI reports are JSON.

## Conservation demonstrator

For a complete methane combustion boundary with 16 kg of fuel and 64 kg of
oxygen, rounded atomic masses (C=12, H=1, O=16), and no accumulation:

| Variant | CO₂ (kg) | H₂O (kg) | Mass | Carbon | Hydrogen | Oxygen |
| --- | ---: | ---: | --- | --- | --- | --- |
| `correct` | 44 | 36 | Verified | Verified | Verified | Verified |
| `mass-error` | 44 | 30 | Violated | Verified | Violated | Violated |
| `elemental-error` | 40 | 40 | Verified | Violated | Violated | Violated |
| `unknown-fuel` | 44 | 36 | Verified | Unknown | Unknown | Unknown |

The statuses describe symbolic identities over the scalar affine equations,
not physical admissibility or universal scientific correctness. The unknown
fuel case reuses the same equations but removes the fuel composition metadata;
it does not represent a new physical reaction model.

A second application, `fuel-blending`, uses the same generic composition and
verification machinery to check declared fossil and biogenic mass provenance.
The `correct` variant approximates a 70:30 blend; `provenance-error` models a
60:40 blend against the same declared target. Both conserve total mass.
The nominally correct blend passes numerical tolerance checks but its
stored binary coefficient for 3/7 is not an exact rational identity for
the declared 70:30 split. This is intentionally reported, not rounded away.

No chemistry library or LLM is needed. Composition metadata is supplied by
the researcher, not inferred from names or scientific knowledge embedded
in the verifier.

## Other modelling examples

| Example | Problem demonstrated |
| --- | --- |
| [Redundant constraints](examples/redundant_constraints.py) | Composition introduces competing definitions. |
| [Missed calculation route](examples/missed_calculation_route.py) | Existing equations already support a requested output. |
| [Incorrect physics](examples/incorrect_physics.py) | Dimensionally valid equations can represent incorrect physics. |
| [Shared relationships](examples/shared_relationships.py) | Duplicated assumptions cause inconsistent downstream results. |
| [Coupled systems](examples/coupled_systems.py) | An inverse calculation requires coupled equations. |
| [Missing inputs](examples/missing_inputs.py) | A calculation requires information not supplied. |
| [Unsupported inverse](examples/unsupported_inverse.py) | Structural possibility does not imply numerical solvability. |

These examples motivate broader research into structural inspection and
mathematical reuse. Their [illustrative reports](inspection_reports/README.md)
are design sketches, not generated compiler evidence.

## Repository organisation

- [examples/](examples/) — Bilt models, independently declared compositions,
  reproducible cases and human-readable demonstrations.
- [verification/](verification/) — composition metadata, numerical balances,
  a Bilt symbolic adapter, exact affine implication and JSON reporting.
- [tests/](tests/) — independent scientific acceptance criteria, verifier
  unit tests and end-to-end CLI checks.
- [PROVENANCE.md](PROVENANCE.md) — scientific assumptions and example origins.

See the [verification documentation](verification/README.md) for the
mathematical scope and report contract.

## Research opportunity

We propose to investigate whether structured mathematical information and
independently verifiable evidence help existing AI coding agents:

- Understand existing scientific relationships, assumptions and dependencies.
- Reuse available mathematics instead of duplicating calculations.
- Identify modelling problems, avoid scientific regressions and recognise
  when a claim cannot be established.

A future evaluation would compare conventional coding tools, structured
inspection, and inspection plus deterministic verification. Independent
acceptance criteria would assess scientific correctness, reuse, regressions,
false assurance and recognition of missing information.

This repository demonstrates technical feasibility only. It contains
synthetic examples, not proprietary source code or data, and provides no
evidence yet that AI agent performance improves.

## Limitations and development checks

The verifier supports complete mass partitions and local scalar affine
equalities; nonlinear, hierarchical and tensor semantics, physical
inequalities and execution behaviour are outside its proof scope.
The Bilt adapter accesses private interfaces at a pinned revision.
A stable public interface, wider scientific domains and controlled agent
evaluation are proposed research, not completed work.

```sh
uv run ruff check .
uv run ruff format --check .
uv run bilt check examples
uv run pytest
uv run python -m examples.demo
```
