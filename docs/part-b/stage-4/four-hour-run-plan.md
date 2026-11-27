# Focused Stage 4 completion session

The owner requested a four-hour target on 27 November 2026. This is an execution budget, not evidence that any unsolved case has passed. Use the established Citrix solver and Linux review workflow; secondary-file collection remains deferred to final ZIP archives.

The brief requires a cryogenic baseline and **at least two modifications**, comparison of thermal movement, peak surge displacement, support force and nominal stress, structural mesh and hydraulic-resolution checks, damping sensitivity and a longer preferred-design run. Interpret the results against relevant design guidance. These required items remain in scope.

| Budget | Work | Result to obtain |
| --- | --- | --- |
| First 45 minutes | Prepare/run PH32, OL32 and OX32; check superposition and balance | Accepted scoped linear cold reference, or a specific issue to fix |
| Next 45 minutes | Define the illustrative network and export local histories and a consistent modal/structural handoff | Common-clock pressures, explicit assumptions and a usable structural model |
| Next 60 minutes | Calculate baseline transient and perform structural/hydraulic/timestep and damping comparisons | Time histories, extrema and quantified numerical sensitivity |
| Next 45 minutes | Run two feasible modifications and a longer preferred-case record | Like-for-like comparison with the baseline |
| Final 45 minutes | Interpret results, prepare figures and concise evidence for slides | A traceable account of what passed, assumptions and remaining limitations |

These windows can overlap between source preparation and owner execution. Solver/transfer delays or a failed required check may move completion beyond the target. Do not change a criterion to fit the clock or mark an unperformed required check complete.

## Decisions adopted for preparation

- Uniform initial teaching pressure: 700000 Pa internal absolute and 101325 Pa external absolute.
- Horizontal XY loop, gravity −Z, unloaded stress-free 293 K reference and cooldown to 111 K; the reviewed constant properties and fixed terminal restraints remain.
- OL32 retains native terminal caps as an explicit reference convention; OX32 exposes the alternative support-force bookkeeping. Neither is a validated surrounding-network traction model.
- The owner authorised an illustrative network: 100 m reservoir-to-valve, loop centred by ideal centreline length. This is not a claim that the actual group network has these dimensions.
- The acoustic reference uses the supplied bulk speed 1100 m/s as an assumed rigid-wall wave speed. Pipe-wall compliance is omitted and must be stated. The single-phase model must flag nonpositive absolute pressure rather than silently clipping the history.
- Candidate damping is 1% with 0.5% and 2% sensitivities; these are assumptions, not measured LNG-line damping.

## Candidate modifications

Use a slower linear velocity closure (0.20 s versus the 0.02 s baseline) and a geometric modification (8 m straight legs versus 6 m, with the same 1.4 m bends and 4 m top straight). Recompute hydraulic stations for the geometry change. These are proposed comparisons, not selected improvements: the response determines whether either helps. Keep changes one at a time before considering a combination.

Further ovalisation studies and animation polishing are extensions outside this focused session. Prestress/model-form limitations must still be discussed when interpreting the chosen transient approximation. Actual report acceptance follows the owner results; the final ZIP closes supporting-file coverage separately.
