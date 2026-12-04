# Three numerical refinements after B32

**Current status — 29 November 2026:** [HANDOVER.md](HANDOVER.md) is the final runbook. The completed one-second results are retained; the longer preferred-design run is uncompleted. The instructions and next-action wording below are historical. No repeat solve is required for finalisation.

B32 has completed its 2000 transient steps and response exports. Its received main logs contain no error, warning or fatal markers; the sampled force-table guards and final result-set guard pass. [The result record](../../../results/selected/stage4/transient-b32-01/README.md) states the remaining limits. Preserve B32 and Z06; neither needs another solve for this increment.

The next entry point is [run_refinements.mac](../../../models/ansys/transient/run_refinements.mac). It runs **M64, then H800, then T250**, with separate cold initialization and outputs for each. Each comparison changes one discretisation relative to B32.

| Case | Structural mesh | Hydraulic cells | Structural step | Transient steps |
| --- | --- | --- | --- | --- |
| B32, already complete | 32 chords/bend; straight target 0.25 m | 400 | 0.0005 s | 2000 |
| M64 | 64 chords/bend; straight target 0.125 m | 400 | 0.0005 s | 2000 |
| H800 | Same as B32 | 800 | 0.0005 s | 2000 |
| T250 | Same as B32 | 400 | 0.00025 s | 4000 |

All three use the original 1 s record, geometry, closure and baseline Rayleigh coefficients. M64 keeps the same coefficients rather than recalibrating them, to isolate the mesh change. These are the brief's numerical checks; optional closure-profile experiments follow them.

Historical update: M64 was already running when [the separate H800/T250 launch route](remaining-refinements.md) was supplied with four-core SMP where allocated resources permitted. The one-core sequence below records the original recovery route, not a later performance recommendation.

## Prepare the folder in Citrix

1. Preserve the completed B32 folder. In Windows File Explorer, open `%LOCALAPPDATA%` and create a **new empty folder**, for example `MECH0074\b4ref01`.
2. From the existing `N:\Desktop\b4trans03` preparation, copy the three shared macros: `b4_dynamic_cold.mac`, `b4_full_transient.mac`, `b4_transient_export.mac`.
3. Copy `run_M64.mac`, `run_H800.mac`, `run_T250.mac`.
4. Copy each case's table macro and eight force files: `M64T_tables.mac` and `M64T_B1X.csv` through `M64T_B4Y.csv`; repeat for prefixes `H800T` and `T250T`. There are **33 computational inputs** in total. The exact list and expected identities are in [refinement-input-contract.json](../../../models/ansys/transient/refinement-input-contract.json).
5. Also copy `study_manifest.json`, `modal_preflight.json`, and the three cases' `*_Pressure.csv` and `*_ModalForcing.csv` for provenance. Put the new `run_refinements.mac` alongside them. Do not copy previous solver outputs, databases, result files or lock files into this fresh folder.

Reuse the prepared files unchanged: no new hydraulic preparation is needed. The earlier received archive matched all 119 prepared hashes. That historical comparison does not establish the identity of newly copied files; retain these copies for the final ZIP. The entry macro checks existence, not hashes.

## Run once through MAPDL

Use Mechanical APDL Product Launcher 2024 R1 with the new folder as working directory, a unique initial job name such as `B4ref01`, **SMP and 1 core**, following the successful run route. Keep the full startup output. Use a fresh disposable session because each original case driver clears the model.

```apdl
/INPUT,run_refinements,mac
```

The wrapper cannot change an already-running process's parallel mode. Do not start concurrent copies or launch from the completed B32 folder.

`refinement_progress.txt` names the active case. The wrapper proceeds to the next case only after the preceding case has returned and all four response CSVs exist. It reports `B4_REFINEMENT_EXPORTS_READY_FOR_REVIEW` after all three cases. An early solution-done note is not completion of the complete input sequence. The MAPDL session remains open at the end.

If a case returns without its exports, later cases are not launched and the progress file names the incomplete case. Preserve that folder for review; do not rerun the complete wrapper over partial outputs. Its fresh-folder guard deliberately rejects that. Any restart should be limited to the uncompleted cases after identifying the problem.

B32's main log spans approximately 55 minutes between initialization completion and final dynamic completion, followed by export work. H800 has the same structural step count; M64 has a larger structural mesh and T250 twice as many steps. Treat this as a several-hour batch; completion within four hours is not assured.

## Evidence to return

For each of `M64T`, `H800T`, `T250T`, retain `*_RunStatus.csv`, `*_History.csv`, `*_Anchors.csv`, `*_BendMotion.csv`, `*_solver.out`, and all error files. Also retain the cold-case CSVs/logs, startup output, inputs and progress file. After normal exit, return these small files in one ZIP; keep `.rst` and `.db` on durable owner storage for later animations. Never pack active solver files.

M64/H800 should report 2002 result sets and 2001 history rows; T250 should report 4002 sets and 4001 rows. These expected counts include the static initialization convention. All are forced cases, so `zero_surge_control_pass = 0` is expected.

Compare each case separately with B32 using the existing 1% screen for materially nonzero response maxima, while inspecting histories and peak times. Near-zero comparisons need a stated absolute scale. Two meshes or time steps provide a pairwise sensitivity check, not an observed convergence order. A failed comparison triggers targeted refinement, rather than acceptance by averaging results. The formulation and comparison definitions are in [transient-study.tex](transient-study.tex).

The illustrative single-phase hydraulic model reaches nonpositive absolute pressure at about 0.201364 s (0.20125 s for H800). Numerical refinement does not repair this physical limitation; positive pressure alone also does not prove LNG phase stability. Keep the full-record results labelled as formal model responses. No design-safety or code-compliance claim follows from these checks.

This increment was source-reviewed only. The assistant ran no simulation, numerical checker, test, plot or document build.

