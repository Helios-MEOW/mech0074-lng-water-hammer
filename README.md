# MECH0074 Part B — numerical models and evidence

UCL MECH0074, Engineering in Extreme Environments, 2026/27. This repository contains the coding, native models, numerical evidence and reproduction documentation for **Part B**.

## This branch: Stage 2 — Cantilever verification

**[Start with the Stage 2 code and run guide](part-b/stage-2/README.md).** Received Live Scripts, readable MATLAB copies, frequency tables and figures. Workbench descriptors are preserved; their companion project data were not supplied. The 29 November 2026 team upload is preserved with original attribution and per-file identities in [receipt.json](part-b/stage-2/receipt.json).

The guide explains why each file is needed, execution order, inputs, expected outputs, units and limitations. Original supplied results and newly prepared documentation are distinguished. No MATLAB or ANSYS calculation was rerun during import.

```bash
python3 scripts/partb/verify_received.py --stage 2
```

This checks source/evidence hashes only. Numerical reproduction commands are in the stage guide. Use fresh run folders to protect received outputs.

## Part B stages

| Stage | Working branch |
| --- | --- |
| 1 — Pressure waves | [Helios-MEOW/b1-pressure-waves](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b1-pressure-waves) |
| 2 — Cantilever verification | [Helios-MEOW/b2-cantilever-verification](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b2-cantilever-verification) |
| 3 — Expansion-loop modes | [Helios-MEOW/b3-expansion-loop-modes](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b3-expansion-loop-modes) |
| 4 — Coupled response | [Helios-MEOW/b4-coupled-response](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b4-coupled-response) |

The Stage 4 branch retains a combined snapshot of the received Stage 1–3 packages alongside its existing cold/transient implementation. Each stage branch remains the working location for changes to that stage. The combined snapshot is documented and versioned; branches do not update one another automatically.

## Existing work and preservation

Earlier source, derivations and development records remain in their existing paths and Git history. The received package is under `part-b/stage-2/`; it does not overwrite another stage's model. Read the [working agreement](docs/part-b/WORKFLOW.md) and root [AGENTS.md](AGENTS.md) before changes. Main integration is separate from these stage-branch updates.

Keep source/configuration, received results, new outputs and validation claims distinct. Generated jobs belong under ignored `runs/`. Keep complete native run folders for the assessed ZIP; the stage guide identifies any missing native dependencies. The repository is a development/evidence record, not a piping-code compliance assessment.
