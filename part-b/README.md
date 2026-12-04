# Part B — computational work and evidence

This is the combined received-package index on the Stage 4 branch. The repository covers the coding and numerical work for Part B. The Stage 4 handover retains the completed coupled-response study; the received earlier stages are preserved alongside it for review and submission preparation.

| Stage | Main code / guide | Inputs → outputs | Current evidence |
| --- | --- | --- | --- |
| 1 — pressure waves | [MATLAB package](stage-1/README.md); `run_stage1.m` | Reservoir/pipe/valve data → absolute pressure, bend-pressure interface, verification and spectra | Source, one-/five-second outputs and full pressure field received |
| 2 — cantilever verification | [MATLAB/Workbench package](stage-2/README.md); `Stage2_EB_Analytical.m`, `Stage2_Mesh_Convergence.m` | Section/material and received FEA tables → analytical frequencies, comparison and mesh figures | Scripts, tables and figures received; native Workbench project dependencies incomplete |
| 3 — expansion-loop modes | [APDL package](stage-3/README.md); `ExpansionLoop_Modal_Displacements.mac` | Loop/material/restraint/mesh definition → expected frequencies, orientation summaries and eigenvectors | Source received; no new results in this archive. Exact source match to the earlier Stage 4 handoff |
| 4 — coupled response | [Final handover](../docs/part-b/stage-4/HANDOVER.md) and [source catalogue](../docs/part-b/stage-4/CODE_GUIDE.md) | Cold/modal model and travelling bend loads → transient motion, stress, reactions, comparisons and animations | Completed one-second study; documented waveform/physical limits and missing longer preferred-design record |

## Read and run in order

1. Read each stage's assumptions, software requirements and evidence status before using its outputs.
2. Stage 1 establishes the pressure benchmark. Its station mapper requires actual developed reservoir-to-bend distances and preserves the original time axis.
3. Stage 2 informs the fluid-filled beam formulation. Mesh sensitivity and agreement with Euler–Bernoulli theory are separate questions.
4. Stage 3 establishes loop geometry, restraints and mode classification. Preserve signs and normalization for modal forcing, and match shapes across variants.
5. Stage 4 establishes the cold operating state, load transfer, full transient response and separate response refinements before interpreting modifications.

This is a documented sequence of model handoffs. Importing the files does not rerun or automatically connect those stages. The completed Stage 4 inputs/results remain pinned to their original identities. See the [cross-stage interface and import review](../docs/part-b/RECEIVED_STAGES_20261129.md).

## Verify the received files

From the repository root:

```bash
python3 scripts/partb/verify_received.py
```

Expected for the combined snapshot: three receipts, 63 unique original/derived files checked, 14 duplicate archive aliases, no hash failures. This is an integrity check, not a numerical test or a solver run. Original package attribution, source paths and hashes are in each receipt. The source archive contained 70 original entries; exact duplicates are mapped to the same retained files. Two MATLAB text scripts and five CSV views were additionally extracted without numerical recalculation.

Numerical commands are supplied separately in the stage guides and should write into fresh `runs/` folders. The Stage 2 scripts reproduce postprocessing from received tables; full native ANSYS reproduction still needs the missing project data.

## Submission navigation

Use the [code-file map](../docs/part-b/SUBMISSION_FILE_MAP.md) for the appendix and ZIP contents, and the [branch guide](../docs/BRANCHES.md) for the stage working locations. The combined source snapshot does not replace raw evidence worktrees or native RST/DB archives required by the Stage 4 handover. Repository finalisation does not close the explicitly listed scientific or provenance gaps.
