# Experimental verification tools

## Symbolic inspection

The Bilt adapter reads the actual local components and traced equation trees
from a model implementation. It uses Bilt's existing affine decomposition,
rather than parsing Python or implementing a second symbolic engine.

```python
from examples import combustion
from verification.bilt_adapter import inspect_model

inspection = inspect_model(combustion.correct_model, inputs=("fuel",))
for relationship in inspection.relationships:
    print(relationship.name, relationship.affine, relationship.reason)
```

An affine row represents lhs minus rhs equal to zero. For example,
the oxygen supply equation has coefficients fuel = -4, oxygen = 1
and constant = 0. The input roles are declared by the caller; an
acausal equation has no intrinsic input/output orientation.

All arithmetic in the exported coefficients uses rational numbers. A
floating-point literal is interpreted as its exact stored binary value,
not rounded or guessed to be a simple fraction. This is a statement about
the traced equation interpreted over real scalar magnitudes, not a proof
about the behaviour of floating-point execution.

The supported subset is flat affine equalities in scalar magnitudes using
finite dimensionless numeric constants, addition, negation, multiplication
and constant reciprocals. Dimensionful constants, nonlinear expressions,
conditionals, tensor operations, transforms and unresolved child
implementations are reported as unsupported. Local constraints are never
silently dropped. Tensor-capable ports are interpreted only in a scalar
setting; the adapter does not validate an execution domain.

This is local inspection, not a solver or conservation verifier. No
claim is made about satisfiability, unique solutions, variable orientation,
scientific validity or full hierarchical model semantics.

Private Bilt access is isolated in the adapter, which is tied to the pinned
0.4.1 revision. Future work should establish a stable public inspection
interface and use these rows to check independently declared invariants.

## Exact affine conservation

The symbolic conservation prototype builds independently declared material
balance rows and tests whether they follow from the extracted Bilt equations.
It performs exact rational row reduction of the model equations once, then
reduces each property against those rows. A zero residual establishes an
identity over the real affine solution space; a nonzero residual yields an
explicit algebraic counterexample. Inconsistent or unsupported models do not
receive vacuous proofs.

```python
from examples import combustion
from verification.bilt_adapter import inspect_model
from verification.symbolic_conservation import check_symbolic_conservation

results = check_symbolic_conservation(
    inspect_model(combustion.elemental_error_model),
    ("fuel", "oxygen"),
    ("carbon_dioxide", "water"),
    combustion.compositions,
    basis="elements",
    constituents=("carbon", "hydrogen", "oxygen"),
)
assert results["total_mass"].status == "verified"
assert results["carbon"].status == "violated"
```

Missing or incompatible composition makes constituent checks unknown while
leaving the total mass check independent. The returned residual is expressed
in free variables selected by row reduction, not necessarily the caller's
declared input variables. The checker does not assume physical positivity,
input ranges, tensor behaviour or floating-point execution. Its counterexamples
satisfy the affine equations but are not necessarily admissible physical
states. Verified means an algebraic identity under the stated assumptions,
not that the model is scientifically correct or has a unique solution.

The existing fuel-blending equation uses a binary floating-point approximation
to 3/7. Its intended 70:30 provenance ratio passes numerical tolerance tests
but is not an exact rational identity of the traced equation. The symbolic
checker deliberately reports this distinction rather than rationalising the
stored coefficient. A future tolerance or interval policy should be explicit.
