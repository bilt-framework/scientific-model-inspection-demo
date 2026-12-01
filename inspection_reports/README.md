# Example inspection reports

These are **illustrative sketches**, not recorded Bilt output. For actual generated conservation reports, use the [JSON CLI](../README.md#quick-start). The sketches below describe additional inspection capabilities proposed for future work.

## Redundant constraints

```yaml
request: emissions
status: overconstrained
relationships:
  - source.energy_balance
  - sink.energy_balance
  - shared_energy
numerical_evaluation: not_run
scientific_validity: not_assessed
```

## Missed calculation route

```yaml
request: current
inputs: [voltage, duration, energy]
route:
  - relationship: energy_balance
    output: power
  - relationship: electrical_power
    output: current
numerical_evaluation: not_run
scientific_validity: not_assessed
```

## Incorrect physics

```yaml
request: energy
definition_checks: passed
dimensional_consistency: passed
scientific_validity: not_assessed
```

An independent kinetic energy reference is still needed.

## Shared relationships

```yaml
changed_relationship: logistic_rollout
dependent_outputs: [energy_savings, emissions_savings]
scientific_validity: not_assessed
```

## Coupled systems

```yaml
request: force
inputs: [first_stiffness, second_stiffness, total_extension]
coupled_relationships:
  - first.hookes_law
  - second.hookes_law
  - extension_balance
numerical_evaluation: not_run
```

Connection equations are omitted here for brevity.

## Missing inputs

```yaml
request: heat_transfer_rate
status: underdetermined
missing_information: [heat_transfer_coefficient]
scientific_validity: not_assessed
```

The coefficient should not be invented to make the model run.

## Unsupported inverse

```yaml
request: requested_flow
inputs: [delivered_flow, capacity]
relationship: limited_flow
mathematical_realisability: unsupported_conditional_inversion
numerical_evaluation: not_run
scientific_validity: not_assessed
```

Below capacity the inverse is unique. At capacity it is not. Bilt does not currently invert the conditional in either case.
