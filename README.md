# Scientific model inspection

A few small examples of problems that can arise when developing scientific models. The question is whether exposing information already held by [Bilt](https://github.com/bilt-framework/bilt) helps AI coding agents understand, reuse and check existing models.

## Examples

| Example | Problem |
| --- | --- |
| [Redundant constraints](examples/redundant_constraints.py) | Two working models define the same quantity. Connecting them introduces a redundant constraint. |
| [Missed calculation route](examples/missed_calculation_route.py) | A new calculation can be performed using existing equations, without writing more mathematics. |
| [Incorrect physics](examples/incorrect_physics.py) | A dimensionally consistent, executable equation can still be scientifically wrong. |

## Run

Requires Python 3.15, uv and Rust (Bilt is pinned to the source commit for 0.4.1).

```sh
uv sync
uv run pytest
uv run bilt check examples
uv run python -m examples.demo
```

The tests check the intended behaviour, including the expected failure and the intentionally incorrect physics. The demo prints actual evaluation results and errors.

## What might inspection give us?

For the first example we would like to know which equations cause the structural conflict. For the second we would like to know whether a calculation is already supported and which equations it uses. For the third we would like to know what has and has not been checked.

[Example reports](inspection_reports/README.md) illustrate the information an inspection interface might provide. They are not output from an existing Bilt API.

The examples are synthetic, not extracts from private models. They demonstrate the problems and capabilities, not that AI agents necessarily make these mistakes or that inspection improves their performance. That is what we would like to investigate.
