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
