# Scientific model inspection

Can compiler-backed mathematical evidence help AI coding agents understand,
reuse and verify scientific models? This repository demonstrates technical
feasibility using [Bilt](https://github.com/bilt-framework/bilt), an open-source
Python modelling framework.

## Demonstration

Consider a model of complete methane combustion, supplied with 16 kg of
methane and 64 kg of oxygen. All three models are dimensionally consistent,
but only one satisfies every declared conservation requirement.

| Model variant | CO₂ (kg) | H₂O (kg) | Mass | Carbon | Hydrogen | Oxygen |
| --- | ---: | ---: | --- | --- | --- | --- |
| `correct` | 44 | 36 | Verified | Verified | Verified | Verified |
| `mass-error` | 44 | 30 | Violated | Verified | Violated | Violated |
| `elemental-error` | 40 | 40 | Verified | Violated | Violated | Violated |
| `unknown-fuel` | 44 | 36 | Verified | Unknown | Unknown | Unknown |

The last case removes the fuel composition metadata, not the model equations.
Assumptions include rounded atomic masses, stoichiometric oxygen and no
accumulation or other streams.

The verifier extracts actual Bilt equations, constructs independent balance
requirements from researcher-declared compositions, and checks their
mathematical implication by exact rational row reduction. A violated identity
comes with an algebraic counterexample. The same machinery checks fossil
and biogenic mass provenance in a [fuel-blending model](examples/fuel_blending.py).
No chemistry library or LLM is required.

## Reproduce

Requires Python 3.15, uv and Rust (Bilt is pinned to its 0.4.1 source revision).

```sh
uv sync
uv run python -m verification combustion --variant elemental-error --method symbolic
uv run python -m verification combustion --variant elemental-error --method numerical
uv run python -m verification fuel-blending --method symbolic
uv run pytest
```

JSON reports contain the equations, boundary, compositions, assumptions and
evidence. Numerical checks concern one evaluated state and a stated tolerance;
symbolic checks concern exact affine identities. Use `--method inspection`
for equation information alone, or `--help` for options.

## Research opportunity

The funded research would investigate whether access to mathematical
inspection and deterministic verification improves scientific correctness,
reuse of existing mathematics, detection of regressions and recognition
of missing information. A controlled comparison with conventional coding
tools remains future work.

Other examples illustrate [redundant constraints](examples/redundant_constraints.py),
[missed calculation routes](examples/missed_calculation_route.py),
[incorrect physics](examples/incorrect_physics.py),
[shared relationships](examples/shared_relationships.py),
[coupled systems](examples/coupled_systems.py),
[missing inputs](examples/missing_inputs.py) and
[unsupported inverses](examples/unsupported_inverse.py).
Their [illustrative reports](inspection_reports/README.md) are design sketches,
not generated evidence.

## Scope and implementation

- [examples/](examples/) — models, metadata and reproducible cases.
- [verification/](verification/) — shared balance requirements, numerical checks,
  Bilt adapter, affine implication and reporting.
- [tests/](tests/) — independent scientific acceptance criteria and verifier tests.
- [Technical notes](verification/README.md) and [provenance](PROVENANCE.md).

The prototype supports complete mass partitions and local scalar affine
equalities, not general nonlinear, hierarchical or tensor verification.
Counterexamples need not be physically admissible. The adapter uses pinned
private Bilt interfaces. Scientific validity of the entire model and improved
AI performance are not established.
