# Owner-run thermal verification suite

Start with [the run guide](../../../docs/part-b/stage-4/verification.md) and [the mathematical specification](../../../docs/part-b/stage-4/verification.tex).

Copy `run_verification.mac`, `b4_verify_case.mac` and `cases.json` together into a new run directory. Set MAPDL's working directory there, then issue `/INPUT,run_verification,mac`. The driver clears the current model, solves three controls and two three-mesh interpolation series, and saves distinct case outputs. Preserve prior work first.

The first owner BFree solve reported completion but was stopped before export by the old CNVG guard. This corrected revision checks the saved result set instead. All [45 owner-generated CSVs](../../../results/selected/stage4/verification-02-partial/README.md) are now available; the analytical bar comparisons and selected loop responses are documented in the [LaTeX review](../../../docs/part-b/stage-4/thermal-verification-review.tex). Current-run logs, executed input snapshots and the complete owner checker report remain outstanding. The sequence-finished marker is not a numerical pass. Retain logs and native files for the owner-run checker. For any future run, copy the matching macros and cases.json together, use a new directory and preserve previous attempts. Animations are deferred.
