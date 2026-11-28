# B32-only owner run after the accepted Z06 control

**Completed checkpoint, 28 November:** the owner has supplied the complete B32 response and main solver logs. [The evidence record](../../../results/selected/stage4/transient-b32-01/README.md) supports proceeding to [M64, H800 and T250](refinement-run.md). This page retains the reproduction instructions; do not rerun completed B32 for the current increment.

The received Z06 control completes all 200 transient steps, exports its histories and passes its three declared native zero-surge screens. [The evidence record](../../../results/selected/stage4/transient-z06-pass/README.md) states the remaining provenance limits. No repeat zero-control solve is needed before B32.

B32 is already prepared in the owner's `b4trans03` folder. Reuse those inputs: the earlier received archive matched all 119 prepared hashes and its modal preflight passed. This increment does not regenerate pressure histories or rerun modal preparation. The additional [run_b32_only.mac](../../../models/ansys/transient/run_b32_only.mac) checks required files and pre-existing outputs, calls the original `run_B32.mac`, and reports whether all four response CSVs exist. It does not change the physical model or run the other study cases.

## Prepare through Windows File Explorer

Preserve the successful Z06 folder and native results. In the Citrix Windows session, open `%LOCALAPPDATA%` and create a fresh folder, for example `MECH0074\b4b3201`.

Copy these **13 existing inputs** from `N:\Desktop\b4trans03` into that folder, preserving their contents:

```text
run_B32.mac
b4_dynamic_cold.mac
b4_full_transient.mac
b4_transient_export.mac
B32T_tables.mac
B32T_B1X.csv
B32T_B1Y.csv
B32T_B2X.csv
B32T_B2Y.csv
B32T_B3X.csv
B32T_B3Y.csv
B32T_B4X.csv
B32T_B4Y.csv
```

Also copy `study_manifest.json`, `modal_preflight.json`, `B32T_Pressure.csv` and `B32T_ModalForcing.csv` for the review record. Put the new `run_b32_only.mac` in the same folder. No lock files, databases, result files or earlier solver outputs are required. [b32-input-contract.json](../../../models/ansys/transient/b32-input-contract.json) retains the expected SHA256 values from the already reviewed preparation; the APDL wrapper checks existence only, and the returned ZIP will be compared with those identities.

Use the successful local launch route. In **Mechanical APDL Product Launcher 2024 R1**, select the new folder as working directory, a unique job name such as `B4b3201`, **Shared-Memory Parallel (SMP)** and **1 core**. The owner confirmed changed settings for the successful Z06 run; its full startup banner was not supplied, so exact prior core count/path are not claimed independently verified. Keep this new startup output for provenance.

In the fresh disposable MAPDL session:

```apdl
/INPUT,run_b32_only,mac
```

The original case driver clears the current model. This entry point executes **B32 only**. The macro cannot change an already-running process from DMP to SMP.

## What will run

| Item | B32 setting |
| --- | --- |
| Structural mesh | 32 chords per bend; straight-element target 0.25 m |
| Initialization | Rebuild cold equilibrium; two static initialization substeps |
| Transient record | 1 s; 2000 steps of 0.0005 s |
| Hydraulic input | Existing illustrative 100 m, 400-cell histories |
| Closure | 0.02 s |
| Damping | Existing baseline Rayleigh coefficients, calibrated to 1% at modes 2 and 11 |
| Load transfer | Eight signed X/Y nodal-force histories at four bend nodes |

The engineering question is how the initialized loop responds to time-varying pressure forces: incremental displacement, support forces/moments and nominal longitudinal stress. The derivation and limitations remain in [transient-study.tex](transient-study.tex).

The owner-generated preparation reports nonpositive network absolute pressure from approximately **0.201364 s**. The later response is a formal single-phase continuation, not a physically validated LNG prediction. Earlier positive pressure also does not establish phase stability without the appropriate saturation threshold. This run does not establish design improvement or response convergence.

## Completion and return files

The cold solve and transient initialization can each produce an early solution-done note. Completion of the full input sequence is indicated by `B4_B32_EXPORTS_READY_FOR_REVIEW` and the same text in `B32_progress.txt`. This marker means four response CSVs exist; it is not a scientific pass verdict.

Expected response files are `B32T_History.csv`, `B32T_Anchors.csv`, `B32T_BendMotion.csv` and `B32T_RunStatus.csv`. Expected data-row counts are 2001, 4002 and 8004 respectively for the first three files; the native result-count check expects 2002 sets including initialization.

**B32 has `ZERORUN = 0`. Its `zero_surge_control_pass = 0` is expected and is not a failed B32 check.** The zero-control criterion applies only to Z0/Z06. Review completion, applied histories and response values separately.

After export and normal exit, ZIP the small `.mac`, `.csv`, `.json`, `.out`, `.err`, `.txt` and `.log` files from the new folder. Keep `.rst` and `.db` locally, and preserve the completed local folder on durable owner storage before ending the Citrix session. Include the remaining Z06 secondary evidence in that later archive if convenient; it does not require another Z06 solve.

The wrapper was source-reviewed only. No simulation, numerical checker, regression test or plot was executed by the assistant.

