# Historical formulation and checkpoint guide

Archived on 29 November 2026. The dated next-action statements below are historical; use [HANDOVER.md](HANDOVER.md) for current status.

# Stage 4: first formulation and input handoff

**Next owner action:** [run the M64, H800 and T250 refinements](refinement-run.md) sequentially in a fresh local folder using the unchanged prepared `b4trans03` inputs. Preserve completed B32 and Z06; neither is rerun by this entry point.

**Current checkpoint:** [B32 is a completed forced-response reference](../../../results/selected/stage4/transient-b32-01/README.md): 2000 transient steps, 2002 result sets and all four response exports. Its eight force tables pass the native sampled value/interpolation guards, and neither supplied main transcript contains error/warning/fatal markers. [The LaTeX review](b32-result-review.tex) records the reported responses and physical limits. Response convergence is not yet accepted. The transient error file, full startup banner, executed-input copies and native identities remain secondary evidence for the final ZIP. The full-record peaks follow the illustrative model's nonpositive-pressure event and remain formal single-phase results.

**Accepted preceding control:** [Z06](../../../results/selected/stage4/transient-z06-pass/README.md) completed its 200 steps and passed the three declared native zero-surge screens. [Its separate review](zero-surge-result-review.tex) retains its own provenance limits. B32 now exercises nonzero CSV transfer at the declared sampled checks; this does not verify every force-table value or replace full file-identity review.

**Prepared-input basis:** [the earlier b4trans03 record](../../../results/selected/stage4/transient-03-interrupted/README.md) verifies all 119 prepared inputs and supplies the passing six-pair modal preflight. Those inputs are reused for B32 without recomputing hydraulics or modal matching. Its interrupted Z0 solve is historical and is superseded by the scoped Z06 acceptance. The [study specification](transient-study.tex) retains the illustrative-network assumptions, derivations and physical-validity limits. The agent CLI route on the ANSYS host remains unestablished; owner execution continues through Citrix.

Completed component verification: [four full-loop PIPE288 controls](loop-pressure.md), supported by [the pressure/thermal and terminal-force derivation](loop-pressure.tex). PT32 and PG32 reproduce the accepted thermal/gravity components; PP32 tests uniform pressure against an analytical scaling prediction; PX32 tests terminal-force accounting. All 40 owner CSVs are now [retained](../../../results/selected/stage4/loop-pressure-01/README.md). The owner checker passes all four cases and 29 paired comparison groups; all four solver transcripts confirm completed static steps and exports. [The review](loop-pressure-result-review.tex) accepts the declared static response screens with four zero-gravity/free-surface warnings each in PT32, PP32 and PX32. The run-specific release banner and secondary evidence remain unconfirmed and will be collected in final ZIP archives. No repeat solve is requested. The uniform pressure is a diagnostic assumption and does not adopt the unresolved network profile or physical terminal traction.

[The straight-pipe pressure controls](pressure-check.md) remain accepted within [their recorded scope](pressure-result-review.tex): the eight CSVs and 2024 R1 solver transcript support the response screen. No repeat straight-pipe solve is required. The accepted thermal/gravity screen scope remains unchanged.

Start with [formulation.tex](formulation.tex). It contains the scientific derivation, givens, assumptions and analytical expectations. This guide contains the learning sequence and local workflow.

The owner supplied modal exports on 27 November 2026 from ANSYS 2024 R1. The inspected files contain 30 modes, 97 node coordinates and 2,910 records in each eigenvector export; the supplied error file contains one LTOP naming warning and no errors. The full solver output, native databases and conventions file were not included, so complete-run verification remains open. The existing synthetic examples remain examples.

Continue with [thermal verification and mesh refinement](verification.md), supported by [its mathematical specification](verification.tex). Animations are deferred until accepted results are available. The earlier [thermal-diagnostic guide](cooldown.md) and [its LaTeX derivation](cooldown.tex) remain references. The diagnostic isolates thermal contraction before the full operating equilibrium. The owner has now supplied a native thermal-only run; [its selected exports and review](../../../results/selected/stage4/cooldown-01/README.md) record the evidence. The [first verification attempt](../../../results/selected/stage4/verification-01/README.md) completed the BFree solve but exposed an unsuitable completion-flag guard before export. All [45 case CSVs](../../../results/selected/stage4/verification-02-partial/README.md) are now received. [The bar and interpolation review](thermal-verification-review.tex) records analytical consistency and small changes in tracked loop responses; the earlier [linear-mesh note](linear-mesh-review.tex) remains available. The owner checker report now records all 308 case checks and 42 comparisons passing. The report predates the owner's confirmation that the supplied shared macro was used. Its retained source matches the expected hash; the missing run-folder copy does not block the next preparation step. Raw solver/native identity review remains open. C32 is the provisional mesh candidate for operating-baseline preparation. The PyMAPDL launch route remains unverified. No solver job, numerical script, test, animation render or document build was executed by the assistant for this increment.

All eight CSVs for each of G32 and G64, both solver outputs and worker error files are now received. [The result review](gravity-result-review.tex) records completed 2024 R1 static steps and exports, passing reported balance screens, and a tracked-sag change of about 0.0111%. No error or warning markers were found in the supplied logs. The [owner-local Python comparison](gravity-check.md) now passes all 1,397 G32 checks, 2,741 G64 checks and six paired quantities; the maximum change is 0.366618% in nominal normal stress. All 24 input hashes match the retained evidence. The declared gravity response screen is accepted, while the five regression-test outcomes remain unconfirmed. Steady-pressure representation is the next decision. No repeat ANSYS run is requested. The horizontal XY orientation with gravity in negative Z is now adopted explicitly. The [b4verify02 review instructions](review-existing-run.md) retain the outstanding thermal log review. The next physical model is specified in [the cold operating baseline guide](cold-operating-baseline.md) and [its LaTeX derivation](cold-operating-baseline.tex). That specification records the adopted gravity orientation and leaves the pressure representation unresolved; it is not a new solver result.

## Work through the first calculation

1. Define one bend with flow entering along +X and leaving along +Y. Draw pressure acting into the fluid at both cut faces.
2. Write the fluid momentum balance, then reverse the wall-on-fluid force to obtain the fluid-on-pipe force.
3. Under the compact, pressure-only approximation, obtain F = A dp (tin - tout). Explain why the outlet component is negative and why the bore area is used.
4. Substitute the brief's Joukowsky pressure scale. Each signed component has magnitude about 371.67 kN; the resultant is about 525.62 kN. This is a local bend-load scale, not a support reaction.
5. Locate the force's line of action. If transferring to an offset FE node, include the equivalent moment. Static equivalence does not by itself prove identical modal work on a flexible arc.
6. Check a uniform-pressure free body, including the declared end contributions. Then explain why zero net force does not imply zero modal force.
7. Read the compactness and inertia estimates before adopting the pressure-only approximation for a production run.

These equations also clarify the existing code. In [stage4.py](../../../src/coupling/stage4.py), the map_pressures function forms the bore area and multiplies each local increment by tin - tout. It preserves the supplied clock and does not interpolate hydraulic stations. It returns forces only. It does not implement arc-resolved loading, a general offset-moment adapter, thermal equilibrium, or stress/reaction recovery.

## Inputs that can be specified now

[The input contract](input-contract.md) defines geometry, pressure, structural model and output handoffs. [The preparation manifest](../../../configs/stage4/preparation.json) records reported choices and leaves unknowns as null. It is documentation, not a runnable configuration and not a new schema consumed by the existing Python runner.

The proposed first reference is the nominal loop with anchored ends and no intermediate guides, corresponding to Stage 3 arrangement A. The native source confirms its exact geometry and default GUIDECASE = 0; the cold operating baseline is still to be established. Other support arrangements remain available for comparison.

Do not copy a frequency from the report into the synthetic modes file and treat the example as the physical model. A native structural model or numerical modes with consistent masses and recovery data are needed.

## What comes next

| Work | Can proceed now? | Input required before a physical run |
| --- | --- | --- |
| Force signs, moment transfer and analytical balance derivation | Yes | Exact geometry to apply the derivation |
| Source and interface specification | Yes | Model and hydraulic exports |
| Review the Stage 3 reproduction | Modal CSV checks completed | Full solver output and retained native files for complete verification |
| Establish cold equilibrium | Initial thermal-only exports inspected | Thermal verification; steady-load conventions and support-state review |
| Map local pressure histories | Interface ready | Bend stations in the agreed network and simultaneous pressure histories |
| Calculate displacement, reactions and stress | Wait for numerical handoff | Cold model, loads, damping and output definitions |
| Compare feasible modifications | Define cases now | Valid baseline and verified modified cases |

The 100 m B1 benchmark is a verification case, not automatically the Stage 4 network. Changed loop dimensions can change both stiffness and hydraulic stationing.

## Local review

From your existing checkout, first inspect git status. Preserve any uncommitted work before switching branches.

~~~bash
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
~~~

Read the LaTeX source in VS Code. If a local TeX installation is available, build into an ignored run folder from the repository root:

~~~bash
mkdir -p runs/stage4/formulation
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=runs/stage4/formulation docs/part-b/stage-4/formulation.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=runs/stage4/formulation docs/part-b/stage-4/formulation.tex
~~~

These are owner-executed commands; compilation has not been checked here. The bibliography is included in the source, so no separate bibliography processor is needed.

## Native model received

Continue with [the native-model run guide](../../../models/ansys/README.md) and [native-geometry.tex](native-geometry.tex). The macro confirms the straight-length convention, endpoint anchors and mid-arc node mapping. The owner has supplied unprestressed modal exports from the derived handoff copy. The source and that reproduction macro are retained unchanged.

For the supplied mesh, the bend midpoint nodes are 9, 37, 61 and 89. Their local arc stations are approximately 1.09956, 9.29867, 15.49779 and 23.69690 m. The reservoir offset and full hydraulic network remain unknown. No physical bend-pressure CSV is generated from these local coordinates alone.

The native handoff guide specifies expected output counts and source-derived checks. The owner-generated modal and initial thermal exports were inspected; full operating equilibrium and transient response remain outstanding. No assistant solver run, test, animation rendering or LaTeX build has been performed for this increment.

