# Part B branch guide

Snapshot: 29 November 2026, after the received team-package import. The repository covers the computational work for Part B. A branch records source and evidence; its existence is not a completion certificate for the scientific study.

| Branch | Current role / source snapshot |
| --- | --- |
| `main` | Shared foundation at `21ee91b`; unchanged by the stage imports and consolidation |
| `Helios-MEOW/b1-pressure-waves` | Received MATLAB pressure benchmark and full five-second field; import commit `75d35e7d67a413695f2c18319d9b01ee4c4d9c13`. Earlier closure-profile development retained separately |
| `Helios-MEOW/b2-cantilever-verification` | Received cantilever code, tables, figures and native project descriptors; import commit `0cb457f35fbd735a4c2d08904a90b8d907706517` |
| `Helios-MEOW/b3-expansion-loop-modes` | Received original APDL source and output guide; import commit `e602857d828223249b2269c596f8c717ec185a6b` |
| `Helios-MEOW/b4-coupled-response` | Combined Part B received-source snapshot plus the existing completed one-second Stage 4 study; [start here](../part-b/README.md) |
| `Helios-MEOW/b4-run-evidence` | Immutable referenced raw CSV evidence snapshot `a095c4264eee5e1af3639da7507e2cee14b89d54`; not changed by this import |
| `Helios-MEOW/data-visualisation` | Retained development history; plotting/animation source through `dfa9558eac439ff217edcfe3df1ad992bf4a1bd3` was already incorporated into B4 |
| `Helios-MEOW/b4-modal-acceleration` | Experimental route, not the source of reported full-direct transient results |
| `setup/multisystem-assessor-foundation` | Earlier setup history |

[Browse branches](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/branches). [Draft PR #2](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/pull/2) remains the review route for the combined B4 branch; no main merge is performed here.

## Combined snapshot and working branches

The received package files under `part-b/stage-1`, `part-b/stage-2` and `part-b/stage-3` are copied into B4 from the stage commits above. [snapshot.json](../part-b/snapshot.json) and the per-stage receipts record their source identities. The exact source/evidence blobs are shared; no new numerical calculation is implied.

Keep future stage-specific edits on the corresponding branch. Branches do not synchronise automatically. Reconcile and record a new combined snapshot after reviewing changes to interfaces and results. Do not overwrite the frozen Stage 4 load histories or replace mode shapes simply because a new file has the same name.

## Interface review for future changes

| Stage | Check before integrating a changed result |
| --- | --- |
| B1 | Hydraulic length/stations, common clock, pressure convention, wave speed, closure law, phase limit and source/run identity |
| B2 | Section/material, fluid-mass treatment, element formulation, boundary conditions, mesh identity and analytical-versus-numerical error definitions |
| B3 | Exact geometry/supports, signed eigenvectors, normalization, frequencies, plane classification and corresponding-mode matching |
| B4 | Cold baseline, pressure thrust accounting, load timing, damping calibration, structural step, units, response definitions and original evidence hashes |

The current import review records a missing Stage 2 native project archive, source-only Stage 3 delivery, and unchanged Stage 4 numerical/physical limits. See [the detailed disposition](part-b/RECEIVED_STAGES_20261129.md).

## Local checkout and verification

```bash
git status --short
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
python3 scripts/partb/verify_received.py
```

Preserve uncommitted work before switching. If the local branch is absent, use `git switch --track origin/Helios-MEOW/b4-coupled-response`. Use normal GitHub authentication; never place credentials in scripts or notebooks. The integrity command reads files and hashes only; numerical execution instructions are in each stage guide.

## Canonical instructions

[main/AGENTS.md](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/main/AGENTS.md) was read before the import and remains unchanged. The branch list reported `protected: false`; owner review is a working integration rule, not a protection configuration established by these edits. No branches were deleted or force-pushed.
