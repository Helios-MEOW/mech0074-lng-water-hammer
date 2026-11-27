# Owner-run thermal verification suite

Start with [the run guide](../../../docs/part-b/stage-4/verification.md) and [the mathematical specification](../../../docs/part-b/stage-4/verification.tex).

Copy `run_verification.mac`, `b4_verify_case.mac` and `cases.json` together into a new run directory. Set MAPDL's working directory there, then issue `/INPUT,run_verification,mac`. The driver clears the current model, solves three controls and two three-mesh interpolation series, and saves distinct case outputs. Preserve prior work first.

Prepared source only: owner execution and numerical review are pending. The sequence-finished marker is not a numerical pass. Retain logs and native files for the owner-run checker. Animations are deferred.
