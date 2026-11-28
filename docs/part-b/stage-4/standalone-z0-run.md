# Standalone Z0 rerun

**Completed owner checkpoint — 28 November 2026:** [the received Z06 run](../../../results/selected/stage4/transient-z06-pass/README.md) completes its solve/export sequence and passes the declared native zero-surge screens. Continue to [B32 only](b32-only-run.md); no repeat Z06 solve is required. The instructions below describe the completed control.

The owner requested a fresh solve in the existing Citrix/MAPDL workflow, using one macro rather than a PowerShell launcher. [run_z0_fresh.mac](../../../models/ansys/transient/run_z0_fresh.mac) contains the cold-state builder, full transient solve and response exporter.

Save the macro to the Citrix desktop. Choose a new writable local working directory in MAPDL, then use **File > Read Input from** or `/INPUT,'run_z0_fresh','mac','N:\Desktop'`. This starts a fresh model in the current session. Earlier results are preserved by new Z06C/Z06T names and an existing-output guard. The macro does not select a CPU count or switch an already-running MAPDL process between SMP and DMP; those remain launch settings.

The original Z0 control has zero incremental forces in all eight bend components. This standalone copy defines those same zero histories directly as 441-knot time tables over the same interval. It needs no external CSVs or macros. The source model, 200 transient steps, 0.5 ms step, 0.1 s duration, initialization offset, Rayleigh coefficients, result-set checks and acceptance thresholds are retained. This is the zero control only; it does not run the nonzero response/design cases.

Wait for **B4_Z06_PASS** or **B4_Z06_REVIEW_REQUIRED**. A solver message saying the solution is done precedes postprocessing and is not the final marker. The session remains open at the end. Check `Z06T_RunStatus.csv` and both `Z06C_solver.out` and `Z06T_solver.out`; `Z06_progress.txt` records started/final status. Exit normally to release the files before packaging. Preserve native result files for later use.

The supplied macro is source-reviewed only and has not been executed by the assistant. It includes the existing exporter, whose transient CSV recovery remains to be validated by the owner run. Scientific assumptions and acceptance definitions remain in [transient-study.tex](transient-study.tex).

Sources: Ansys [input-file command](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_INPUT.html), [time-table definition](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_DIM.html).
