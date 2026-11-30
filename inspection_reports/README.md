# Example inspection reports

These are sketches of a possible interface, not recorded Bilt output.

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
