# Owner-run transient study

Prepare from the repository root with `python3 -m scripts.stage4.prepare_transient_study --modal-dir PATH --run-dir NEW_PATH`.
The preparer reads completed modal exports, generates illustrative hydraulic histories and stages the native batch. It never starts ANSYS.

Follow [the run guide](../../../docs/part-b/stage-4/transient-study-run.md) and [the mathematical specification](../../../docs/part-b/stage-4/transient-study.tex).

`b4_full_transient.mac` retains the cold model's steady loads, establishes zero initial velocity and performs full direct integration. `b4_transient_export.mac` exports displacement, full-transient anchor reactions and nominal longitudinal stress. `b4_thermal_summary.mac` supplies separate thermal-only movement comparisons. The initial zero-surge control gates the remaining batch.

Status: source prepared; native execution and numerical acceptance pending. The assistant has not executed numerical scripts, tests, ANSYS jobs or document builds. Keep all native outputs locally and return the compact archive made by `pack_exports.ps1`.
