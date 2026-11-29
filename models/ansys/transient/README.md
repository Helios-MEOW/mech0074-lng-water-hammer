# Owner-run transient study

**Current entry point:** [the final Stage 4 handover](../../../docs/part-b/stage-4/HANDOVER.md). B32, refinements and design/damping exports are received; the one-second study is frozen for reporting. Do not restart a completed batch to reproduce figures. The instructions below retain the earlier launch checkpoint.

**Historical action (superseded):** review [the completed design and damping cases](../../../results/selected/stage4/design-sensitivity-01/README.md). Native completion and summary metrics are recorded for S200, L8, D005 and D020; M64, H800 and T250 exports have also been received. Complete the history, input-provenance and cold/thermal-state reviews before final acceptance. Preserve all native results. The [four-case parallel guide](../../../docs/part-b/stage-4/parallel-sensitivity-cases.md) documents the executed workflow.

Prepare from the repository root with `python3 -m scripts.stage4.prepare_transient_study --modal-dir PATH --run-dir NEW_PATH`.
The preparer reads completed modal exports, generates illustrative hydraulic histories and stages the native batch. It never starts ANSYS.

Follow [the run guide](../../../docs/part-b/stage-4/transient-study-run.md) and [the mathematical specification](../../../docs/part-b/stage-4/transient-study.tex).

`b4_full_transient.mac` retains the cold model's steady loads, establishes zero initial velocity and performs full direct integration. `b4_transient_export.mac` exports displacement, full-transient anchor reactions and nominal longitudinal stress. `b4_thermal_summary.mac` supplies separate thermal-only movement comparisons. The initial zero-surge control gates the remaining batch.

Status: [B32 completion and sampled load-transfer checks are reviewed](../../../results/selected/stage4/transient-b32-01/README.md); response convergence, sensitivity and modification comparisons remain pending. The refinement wrapper was source-reviewed only. The assistant has not executed numerical scripts, tests, ANSYS jobs or document builds. Keep native outputs locally and return small evidence files in a ZIP after normal solver exit.

