# Full-loop pressure formulation controls

All 40 owner CSVs, the passing owner numerical report and four completed solver transcripts are [retained with the review](../../../results/selected/stage4/loop-pressure-01/README.md). The declared static response screens are accepted with the documented zero-gravity warnings. Secondary evidence will arrive in final ZIP archives; no repeat solve is requested.

Read [the run guide](../../../docs/part-b/stage-4/loop-pressure.md) and [the derivation](../../../docs/part-b/stage-4/loop-pressure.tex) before running.

Copy `run_loop_pressure.mac`, `b4_loop_case.mac` and `cases.json` into one fresh owner-run directory. Set that directory as MAPDL's working directory and issue:

```apdl
/INPUT,run_loop_pressure,mac
```

The driver clears the active database four times. The shared macro must be beside it. PT32, PG32, PP32 and PX32 have separate job names and solver transcripts. A sequence-finished marker does not establish that the comparisons passed.

This suite is prepared but has not been executed or numerically checked by the assistant. The JSON file records the contract; MAPDL does not read or enforce it. It is not a configuration for the existing thermal or gravity Python checker.

The pressure field is a uniform diagnostic increment from common ambient pressure. This does not select the actual network's initial pressure profile or terminal traction. The completed thermal, gravity and straight-pipe macros are unchanged.
