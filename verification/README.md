# Verification prototype

## Mathematics

A [composition](composition.py) is a complete named partition of mass with
exact non-negative fractions summing to one. An absent constituent is zero
within that partition; missing or incompatible composition is unknown.

Both checkers use the same independently declared signed balance coefficients.
The numerical checker evaluates them against actual Bilt outputs in a common
mass unit. The symbolic checker tests whether each affine balance follows
from the model equations using exact rational row reduction. A zero reduced
residual establishes implication; a nonzero residual produces an algebraic
counterexample. Inconsistent equations and unsupported relationships prevent
symbolic verification.

The [Bilt adapter](bilt_adapter.py) reuses Bilt's affine decomposition and
isolates private API access at the pinned 0.4.1 revision. Input roles are
declared by the caller, not inferred; residuals may be expressed in other free
variables. Stored binary floats are interpreted exactly, not rationalised.
For example, a regression test distinguishes a floating-point approximation
to 3/7 from an exact ratio.

## Evidence contract (schema version 1)

Run `uv run python -m verification --help`. The six registered cases support:

| Method | Property statuses | Evidence |
| --- | --- | --- |
| inspection | No property results | Local equations and affine coefficients |
| numerical | satisfied, violated, unknown | Input, boundary values, absolute tolerance, residuals in kg |
| symbolic | verified, violated, unknown, unsupported | Reduced affine residuals, exact algebraic witnesses or reasons |

JSON encodes rational numbers as lossless strings, such as "3/4".
Reports include the variant, equations, declared boundary, composition
basis, metadata and assumptions. Only numerical mode accepts
`--input-mass` and `--atol`. Successful report generation exits zero even
when a property is violated; invalid arguments are rejected.

## Limits

The proof applies to real scalar affine equalities with a complete,
accumulation-free mass boundary. Dimensionful constants, nonlinear
expressions, conditionals, transforms, tensor operations and unresolved
children are unsupported. No physical inequalities, input ranges,
floating-point execution or full hierarchical semantics are proved.
A witness is algebraic, not necessarily physically admissible.
No report establishes overall scientific validity.

## Development checks

```sh
uv run ruff check .
uv run ruff format --check .
uv run bilt check examples
uv run pytest
uv run python -m examples.demo
```
