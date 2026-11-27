# MECH0074 — LNG water hammer and expansion-loop dynamics

Reproducible coursework models for pressure waves, liquid-filled pipe vibration, cryogenic contraction and transient structural response.

## Status

Part B is being developed stage by stage. Read the [branch map and local-execution agreement](docs/part-b/WORKFLOW.md) before working. The current B1 increment documents the model and analytical predictions; it does not supply newly executed simulation results. B2/B3 are prepared as work branches. Existing B4 prototype work is retained on its own branch and must be assessed on its recorded evidence.

The owner runs all simulations, tests and document builds locally. Presentation preparation remains deferred until results exist.

Current B4 preparation: [reading guide](docs/part-b/stage-4/README.md), [LaTeX formulation](docs/part-b/stage-4/formulation.tex), and [input contract](docs/part-b/stage-4/input-contract.md). These define pressure-to-force transfer and the physical handoff following the supplied Stage 3 report. The preparation manifest is not runnable; no new numerical or compiled results accompany this increment.

## Layout

| Path | Purpose |
| --- | --- |
| `configs/` | Supplied parameters and explicitly unresolved inputs |
| `src/hydraulics/` | One-dimensional pressure-wave solver |
| `src/coupling/` | Hydraulic-station mapping and pressure-to-force transfer |
| `src/postprocessing/` | Modal, convergence and design comparisons |
| `models/abaqus/` | Model generation, job control and output extraction |
| `notebooks/` | Optional local Jupyter entry points |
| `tests/` | Analytical benchmarks and numerical checks |
| `docs/` | Setup, assumptions, verification and provenance |
| `results/selected/` | Small, reviewed outputs with run metadata |
| `runs/` | Local generated jobs and large results; ignored by Git |

Start with [setup](docs/setup.md), [assumptions](docs/assumptions.md) and [verification](docs/verification.md).

## Development

Use task branches and review changes before merging into `main`. Record the model inputs, software versions and commit for each run. Do not commit credentials or licence files. Do not delete branches or rewrite shared history without explicit agreement.

## Submission

GitHub is the development record. The brief also requires a reproducible ZIP uploaded to Moodle; see [submission](docs/submission.md). No open-source licence has been assigned to this coursework repository.
