# LNG water hammer and expansion-loop dynamics

UCL MECH0074 — Engineering in Extreme Environments, 2026/27.

This coursework studies how valve closure generates travelling pressure waves and how those waves excite a cold, liquid-filled expansion loop. We examine loop motion, anchor loads, nominal longitudinal stress and the effects of closure time and loop dimensions.

**Status: coursework in progress.** This branch contains the current Stage 4 implementation, selected owner-run evidence and preparation for a future release. It is not a validated LNG design tool or a piping-code compliance assessment. The repository remains private.

## Start here

| Reader | Entry point |
| --- | --- |
| Understand equations, implementation and software choices | [Stage 4 walkthrough notebook](notebooks/stage4_model_walkthrough.ipynb) |
| Find the right branch and contribution route | [Branch guide](docs/BRANCHES.md) |
| Install the local reading/plotting environment | [Setup](docs/setup.md) |
| Run or review Stage 4 | [Stage 4 guide](docs/part-b/stage-4/README.md) and [refinement instructions](docs/part-b/stage-4/refinement-run.md) |
| Prepare figures and animations | [Visualisation specification](docs/visualisation.md) |
| Animate the actual loop from native results | [Citrix export and Arch rendering](docs/part-b/stage-4/native-animation.md) |
| Compare completed response histories and export figures | [Local comparison suite](docs/part-b/stage-4/response-comparisons.md) and [notebook](notebooks/stage4_response_comparisons.ipynb) |
| Finish thermal controls and presentation analysis | [Independent thermal runs](docs/part-b/stage-4/thermal-controls.md), [acquired-data analysis](docs/part-b/stage-4/completion-analysis.md) and [four-minute slide content](docs/part-b/stage-4/presentation-draft.md) |
| Understand runtime and multicore options | [MAPDL performance](docs/part-b/stage-4/performance.md) |
| Prepare the assessed ZIP or a later public release | [Publication and packaging](docs/publishing.md) |

## Coursework structure

| Part | Purpose | Dependency |
| --- | --- | --- |
| A | Literature review and physical context | Can proceed independently; informs final interpretation |
| B1 — pressure waves | Pressure rise, propagation, reflection and forcing frequencies | Supplies pressure histories and hydraulic stations |
| B2 — cantilever verification | Verify the fluid-filled structural formulation on a simpler beam | Informs B3 |
| B3 — loop modes | Establish geometry, restraints, mode shapes and frequencies | Supplies B4 structural model and modal diagnostics |
| B4 — cold and transient response | Apply travelling bend loads and compare two modifications | Requires hydraulics and structural evidence |

B4 currently uses an **explicit illustrative 100 m hydraulic network**, not a confirmed team network. Its lossless single-phase pressure becomes nonpositive at about 0.201 s in the baseline. Full-record responses remain formal model responses; positive pressure before that event does not establish LNG phase stability.

## Active implementation and evidence

The active path is Python preparation → native ANSYS Mechanical APDL macros → native CSV/results → local review and visualisation. Python checks modal handoffs, calculates the illustrative characteristic solution, maps bend loads and records input identities. MAPDL 2024 R1 performs the full structural transient. PyMAPDL is an optional interface to the same solver; the selected evidence does not establish a production PyMAPDL transient launch.

Z06 passed its three declared zero-surge screens. B32, M64, H800, T250, S200,
L8, D005 and D020 now have completed exports on the separate evidence branch,
reviewed at [this immutable evidence review](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/4a954dec7d1a8c6cd6f536c630161d0ae7cce7a6/results/selected/stage4/upload-review-01/README.md).
The owner has run the comparison suite: mesh and hydraulic screens passed;
30 of 56 timestep channels require review. Detailed history acceptance remains
pending. Native animation postprocessing is prepared, with local execution and
visual review pending. TH6 and TH8 now have completed owner-run static exports;
the [thermal review](docs/part-b/stage-4/thermal-results-review.md) records
greater thermal movement but lower anchor restraint loads for the longer legs.
Completion is not convergence or physical validation.

## Repository map

| Path | Contents |
| --- | --- |
| `configs/` | Teaching inputs and explicit assumptions |
| `scripts/stage4/` | Preparation, checks and optional owner-run automation |
| `models/ansys/` | Current native static/modal/transient macros and guards |
| `src/coupling/`, `examples/stage4/` | Earlier modal/CSV and Abaqus-interface prototypes; not the production MAPDL response |
| `src/hydraulics/`, `src/postprocessing/` | Reserved scaffold; current B4 hydraulics is in `scripts/stage4/transient_inputs.py` |
| `notebooks/` | Explanatory notebook and local plotting entry point |
| `tests/` | Owner-run regression checks |
| `docs/` | Derivations, execution guides and evidence interpretation |
| `results/selected/` | Deliberately retained small outputs with provenance |
| `runs/` | Ignored local jobs, figures and large native results |

## Reproduction and contribution

Use Python 3.10+ for the existing source syntax; see [setup](docs/setup.md). The notebook can be read without execution. Optional cells run on the owner's machine and never launch ANSYS. Simulations, numerical analysis, tests and document builds remain owner-run; no hosted computation or automatic workflow is configured.

Read [main/AGENTS.md](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/main/AGENTS.md) and the [working agreement](docs/part-b/WORKFLOW.md). Use task branches, retain provenance and obtain owner approval before merging. GitHub currently reports `main` as unprotected; see the branch guide for the enforcement limitation.

No open-source licence has been assigned. Keep credentials, licence configuration, installers and unapproved third-party material out of a public release. GitHub does not replace the assessed Moodle ZIP; see [publication and packaging](docs/publishing.md).
