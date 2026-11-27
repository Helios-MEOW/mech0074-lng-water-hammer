# Dynamic-model handoff

This prepared batch builds three models, each with a combined linear cold solve followed by an unprestressed, consistent-mass PIPE288 modal solve. No dynamic results are yet accepted.

| Model | Legs | Quarter-bend chords | Straight mesh | Purpose |
| --- | ---: | ---: | ---: | --- |
| D32 | 6 m | 32 | 0.25 m | Baseline |
| D64 | 6 m | 64 | 0.125 m | Structural mesh comparison |
| L832 | 8 m | 32 | 0.25 m | Proposed geometry modification |

Each produces a `C` cold job and an `M` modal job, e.g. D32C and D32M. Forty mass-normalized modes are requested for each model. The checker identifies the first six predominantly in-plane modes and correlates D32/D64 shapes before assessing frequency changes. It does not compare mode numbers blindly.

Use [the run guide](../../../docs/part-b/stage-4/modal-handoff-run.md) and [the derivation](../../../docs/part-b/stage-4/modal-handoff.tex). Keep the complete native run folder for the subsequent transient work. Secondary files remain deferred to the final ZIP.

The cold builder derives from the reviewed cold macro with mesh/straight-length inputs moved to the driver. The modal pass removes temperature and net pressure loads while retaining native fluid mass and the reviewed head correction. It explicitly omits preload-dependent stiffness. Modal shapes are not physical displacement amplitudes, and modal reactions must not be reported as full dynamic support reactions.
