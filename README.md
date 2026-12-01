# Scientific model inspection

A few small examples of problems that can arise when developing scientific models. The question is whether exposing information already held by [Bilt](https://github.com/bilt-framework/bilt) helps AI coding agents understand, reuse and check existing models.

## Research questions

We would like to investigate whether giving existing AI coding agents access to the mathematical and structural information held by a scientific modelling framework helps them:

- **Understand:** identify the relationships, assumptions and dependencies in an existing model.
- **Reuse:** recognise when existing relationships can answer a new scientific question, rather than write more mathematical code.
- **Check:** identify and resolve modelling problems and avoid introducing scientific regressions.

## Examples

| Example | Problem | What inspection could tell us | Research question |
| --- | --- | --- | --- |
| [Redundant constraints](examples/redundant_constraints.py) | Two working models define the same quantity. Connecting them introduces a redundant constraint. | Which equations contribute to the conflict. | Understand, reuse, check |
| [Missed calculation route](examples/missed_calculation_route.py) | A new calculation is already supported by the model. | Which existing equations can be used to obtain the requested result. | Reuse |
| [Combustion conservation](examples/combustion.py) | Dimensionally consistent models violate total mass or elemental conservation. | Which independently declared balances are satisfied, violated or cannot be assessed. | Check |
| [Incorrect physics](examples/incorrect_physics.py) | A dimensionally consistent equation represents incorrect physics. | What has been checked and what remains unverified. | Check |
| [Shared relationships](examples/shared_relationships.py) | Changing a duplicated assumption leaves downstream results inconsistent. | Which relationships and outputs depend on the assumption. | Understand, reuse, check |
| [Coupled systems](examples/coupled_systems.py) | An inverse calculation requires a coupled solve across subsystems. | Which existing relationships participate in the coupled solve. | Understand, reuse |
| [Missing inputs](examples/missing_inputs.py) | A calculation needs information that has not been supplied. | Which additional inputs are required. | Understand, check |
| [Unsupported inverse](examples/unsupported_inverse.py) | A relationship can be evaluated forwards but not inverted by Bilt. | Why a structurally possible calculation cannot be realised using the available methods. | Understand, check |

The proposed research would compare agents using existing development tools with agents given structured model information and interactive inspection capabilities. We would measure scientific correctness against independent acceptance criteria, alongside reuse of existing mathematics, regressions and development effort.

Passing a dimensional or structural check does not establish scientific validity. Nor does finding a calculation route establish that the calculation can be realised numerically.

[Example reports](inspection_reports/README.md) illustrate the information we would like to expose. They are not output from an existing Bilt API.

## Combustion conservation

The new combustion example assumes complete combustion of methane with stoichiometric oxygen,
no accumulation, no other streams and rounded atomic masses (C=12, H=1, O=16).
For 16 kg of methane and 64 kg of oxygen:

| Variant | CO₂ (kg) | H₂O (kg) | Total mass | Carbon | Hydrogen | Oxygen |
| --- | ---: | ---: | --- | --- | --- | --- |
| Correct | 44 | 36 | Pass | Pass | Pass | Pass |
| Missing water | 44 | 30 | Fail | Pass | Fail | Fail |
| Incorrect product composition | 40 | 40 | Pass | Fail | Fail | Fail |

All three variants can be evaluated using the existing Bilt model API. The independent
[acceptance tests](tests/test_combustion.py) check the balances at several fuel masses;
they do not establish symbolic identities or general scientific correctness.

If the fuel were unspecified rather than methane, the same numerical masses could
still be tested for total mass conservation, but the elemental balances could not
generally be established without additional composition information. This is a
proposed abstention case for future verification tools, not implemented semantic checking.

The purpose is to motivate semantic quantity declarations and deterministic verification
of independently specified properties, not to claim that Bilt already provides them.

## Run

Requires Python 3.15, uv and Rust (Bilt is pinned to the source commit for 0.4.1).

```sh
uv sync
uv run pytest
uv run bilt check examples
uv run python -m examples.demo
```

The tests check the intended behaviour, including the expected failure and the intentionally incorrect physics. The demo prints actual evaluation results and errors.

## Scope

The examples are synthetic, not extracts from private models. They demonstrate the problems and capabilities, not that AI agents necessarily make these mistakes or that inspection improves their performance. That is what we would like to investigate.
