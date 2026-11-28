# Owner-run transient study

**Current action:** launch S200, L8, D005 and D020 independently using [the four-case parallel guide](../../../docs/part-b/stage-4/parallel-sensitivity-cases.md). Each case has its own `run_CASE_only.mac` wrapper, working directory and MAPDL session. M64 and H800 exports have been received; the owner reports T250 still running. Numerical acceptance remains pending. Preserve B32 and Z06, and do not restart the original full batch.

Prepare from the repository root with `python3 -m scripts.stage4.prepare_transient_study --modal-dir PATH --run-dir NEW_PATH`.
The preparer reads completed modal exports, generates illustrative hydraulic histories and stages the native batch. It never starts ANSYS.

Follow [the run guide](../../../docs/part-b/stage-4/transient-study-run.md) and [the mathematical specification](../../../docs/part-b/stage-4/transient-study.tex).

`b4_full_transient.mac` retains the cold model's steady loads, establishes zero initial velocity and performs full direct integration. `b4_transient_export.mac` exports displacement, full-transient anchor reactions and nominal longitudinal stress. `b4_thermal_summary.mac` supplies separate thermal-only movement comparisons. The initial zero-surge control gates the remaining batch.

Status: [B32 completion and sampled load-transfer checks are reviewed](../../../results/selected/stage4/transient-b32-01/README.md); response convergence, sensitivity and modification comparisons remain pending. The refinement wrapper was source-reviewed only. The assistant has not executed numerical scripts, tests, ANSYS jobs or document builds. Keep native outputs locally and return small evidence files in a ZIP after normal solver exit.
