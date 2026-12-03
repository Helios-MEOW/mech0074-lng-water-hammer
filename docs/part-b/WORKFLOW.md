# Part B: staged development and local execution

## Received team package — 29 November 2026

Stage 1 source and supplied evidence are now retained under [part-b/stage-1](../../part-b/stage-1/README.md). Use that guide for the current run order, actual supplied filenames, expected outputs and evidence limits. The import preserves original bytes and adds documentation/derived text views; it does not execute MATLAB or ANSYS. The dated current-focus statements below describe earlier development checkpoints.


## Current working agreement — 23 November 2026

Develop the coursework in stages with the owner. Explain the engineering question, derivations, given values, modelling assumptions, verification evidence and limitations before advancing to the next implementation step.

The assistant prepares and reviews repository content. The owner executes all computations on their own computer. Do not run simulations, numerical scripts, tests, notebooks, parameter sweeps, solver jobs or document builds in assistant/cloud environments. Do not introduce GitHub Actions, Colab, Codespaces or remote execution as a substitute. GitHub is for source control and review. Repository reads, documentation edits and commits do not constitute simulation evidence.

Older run records describe historical work only; they do not authorize new execution. The current local-only agreement supersedes older computing advice.

## Branches

| Stage | Working branch | Scope |
| --- | --- | --- |
| B1 — Pressure waves | [Helios-MEOW/b1-pressure-waves](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b1-pressure-waves) | Derivation, 100 m benchmark, verification, limitations, pressure interface |
| B2 — Cantilever verification | [Helios-MEOW/b2-cantilever-verification](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b2-cantilever-verification) | Fluid mass, element formulation, 4/10/20 m bending frequencies |
| B3 — Expansion-loop modes | [Helios-MEOW/b3-expansion-loop-modes](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b3-expansion-loop-modes) | Geometry, restraints, bend flexibility, modes and sensitivity |
| B4 — Coupled response | [Helios-MEOW/b4-coupled-response](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b4-coupled-response) | Load transfer, cooldown, transient response and modifications |

B1–B3 start from the main-branch scaffold plus this shared workflow. B4 retains its existing history and draft PR #2. A branch is a work area, not evidence that its stage is complete.

Read the canonical [AGENTS.md on main](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/main/AGENTS.md) and this working agreement before edits. The root AGENTS.md remains identical to main. Do not merge into main without the owner's approval. This is a working rule; this document does not configure or certify GitHub branch-protection enforcement.

## Learning and implementation sequence

1. Formulate the question and define the quantities to be solved.
2. Derive the governing equations and predictions, with units and explicit assumptions.
3. Explain the numerical method and write a small, inspectable implementation.
4. Supply local commands and expected checks. The owner runs them.
5. Review the owner's logs and figures; record actual results separately from expectations.
6. Investigate a specific discrepancy or modelling limitation, then decide the next increment together.

Current focus: B1 formulation and the constrained valve-velocity boundary module. Start with [the B1 reading guide](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/Helios-MEOW/b1-pressure-waves/docs/part-b/stage-1/README.md). Boundary-law source, a local preview and local tests are prepared but unexecuted by the assistant. The hydraulic PDE solver and response optimisation remain subsequent increments.

## Dependencies

- B1 benchmark and B2 straight-cantilever verification can be developed independently.
- B3 planning can begin immediately; its structural formulation depends on B2 verification.
- B4 force derivations and interfaces can be prepared early. Actual response requires B1 pressure histories and the B3 geometry, restraints and structural model.
- The hydraulic length and bend stations for B4 come from the group's geometry. The 100 m B1 benchmark is not automatically the loop or network length.
- Update numerical interfaces through reviewed changes. Do not mix the histories, geometry or conclusions from unrelated example projects.

## Evidence and provenance

The coursework brief is the requirements source. The teammate Stage 1 MATLAB package is supplied work to inspect and attribute; it is not a new run by this project. The separate MECH0074_PartB_project.zip was inspected as a reference only and is excluded from implementation and results.

Keep given values, adopted assumptions, derived predictions, imported evidence and newly executed results distinct. Maintain scientific prose in LaTeX, and keep learning prompts, execution instructions and progress commentary in Markdown.

Store local jobs and large outputs under runs/. Record the input snapshot, commit, command, installed versions, outputs and limitations before selecting small results for Git. Do not label a check as passed until the owner's corresponding execution evidence has been inspected.
