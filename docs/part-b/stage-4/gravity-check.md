# G32/G64: horizontal-loop gravity check

The owner selected a horizontal XY loop with gravity in negative Z on 27 November 2026. The first new run is a gravity-only diagnostic on the provisional C32 mesh. It audits steel plus contained-LNG weight before combining operating loads. The owner has supplied all eight CSVs for each of G32 and G64, both solver outputs and worker error files. Both logs confirm completed static steps and exports in ANSYS 2024 R1; no error or warning markers were found in the supplied logs. Both exported balance screens pass. The tracked sag changes from 20.07397 mm to 20.07620 mm (about 0.0111%). Read [the result review](gravity-result-review.tex), [G32 evidence](../../../results/selected/stage4/gravity-01/README.md) and [G64 evidence](../../../results/selected/stage4/gravity-02/README.md). The owner-local report now passes all 1,397 G32 checks, 2,741 G64 checks and six comparisons. The largest change is nominal normal stress at 0.366618%, below the 1% limit. All 24 report input hashes match the retained files. The declared gravity screen is accepted; another gravity run is not requested.

Read [the derivation](gravity-check.tex) before running [stage4_gravity.mac](../../../models/ansys/stage4_gravity.mac).

## What the macro does

1. Builds the same nominal loop using 192 cubic BEAM188 elements and 193 external nodes. Both terminal anchors remain fixed in all six degrees of freedom; there are no intermediate guides.
2. Keeps the constant coursework modulus and sets temperature equal to its reference, so this component has zero thermal strain. It adds no pressure loading.
3. Retains steel density and one LNG added-mass contribution. It predicts weight independently from actual chord lengths and the reported FE section area.
4. Applies physical gravity in negative Z using positive Z reference-frame acceleration: `ACEL,0,0,9.81`. Full 3D beam freedoms remain active.
5. Solves one linear static load step, reads its saved result set, and exports signed responses and global balance quantities. The saved-set guard follows the corrected thermal workflow; a raw CNVG value of zero is not used alone to reject a readable completed static step.
6. Exports torsion and shear separately from the existing axial/bending normal-stress estimates. Those estimates are not von Mises stress.

The gravity magnitude 9.81 m/s² is an explicit rounded modelling assumption. Temperature 293 K in this component suppresses thermal strain while retaining the same constant cold modulus; it does not model a warm material state. No extra nodal weight is added on top of the density/added-mass gravity load.

This standalone source copies the existing geometry and output conventions so the earlier thermal input hashes remain unchanged. It has no macro dependency and does not read or modify b4verify02. The extra element-mass table supports an independent review of weight and centroid.

## Original G32 launch instructions (reference; no repeat requested)

1. Save `stage4_gravity.mac` in a **new, empty** Citrix-accessible folder, for example `b4gravity01` on the Windows desktop. Retain the macro beside its outputs. Expected source SHA-256: `e456e2b92f6b06dbc0ad99a1f61542a83ee0a799b37a279b90a06ea79e5022d9`.
2. Start a fresh Mechanical APDL session with that folder as its working directory and a distinct initial job name, such as `b4gravity01`. The macro clears the active model and then uses job name `G32`. Do not load it into an unsaved working model or reuse the thermal folder.
3. In the MAPDL command field, run:

~~~text
/INPUT,stage4_gravity,mac
~~~

The successful export-path marker is:

~~~text
B4_GRAVITY_EXPORTS_COMPLETE_REVIEW_CHECKS
~~~

This marker means the export path was reached, not that the model or all checks passed. If an error occurs, preserve the complete output and supply the first error. Do not override another active job's lock.

Keep all native `G32.db`, `G32.rst`, `G32_Model.cdb`, process logs and input files locally. Record the actual solver release and source commit with the run. Do not save a changed model over its completed database during inspection.

## G32 output inventory (received; G64 has the same file types)

| File | Expected content |
| --- | --- |
| `G32_NodeDisplacements.csv` | 193 rows: coordinates and all three translations |
| `G32_NodalRotations.csv` | 193 rows: all three global rotations |
| `G32_AnchorReactions.csv` | 2 rows: signed global forces and couples |
| `G32_BeamEndResults.csv` | 384 rows: axial force, bending moments and nominal normal-stress extrema |
| `G32_BeamShearTorsion.csv` | 384 rows: local torque and both transverse shear forces |
| `G32_ElementMass.csv` | 192 rows: connectivity, chord length, predicted mass and midpoint |
| `G32_GravityBalance.csv` | Predicted weight, centroid, resultants, residuals and declared screen limits |
| `G32_Metadata.csv` | Geometry, material and saved-result-set identity |
| `G32_solver.out` and current `*.err` files | Solver completion, warnings and errors |

Row counts exclude headers. The element-mass table is written before solving, so its presence is not completion evidence. The two balance flags are preliminary diagnostics calculated inside MAPDL; review the exported geometry and reactions independently. Do not run the nine-case thermal checker against this folder: its contract is different.

The first review checks: correct load direction; positive total vertical reaction matching FE weight; equal vertical reactions at the symmetric anchors; zero anchor motion; near-zero in-plane translations and rotation about Z; and complete force/moment balance including each reaction's lever arm.

The mathematical specification declares residual limits of 0.001 N plus 10⁻⁶ times weight, and 0.001 N m plus 10⁻⁶ times weight times the 9.6 m reference length. It distinguishes ideal arc mass from FE chord/section mass and explains the normal-stress limitations.

## Owner-local comparison: completed; reproduction commands

The G64 mesh has 64 chords per bend and maximum straight length 0.125 m: 385 external nodes and 384 elements. All physical inputs and formulations are unchanged. Its source remains [stage4_gravity_refinement.mac](../../../models/ansys/stage4_gravity_refinement.mac), SHA-256 `de06e5e23277610ba98a8e6f6fdb7eb2d13af98eac7cba1006b3e57910852ff0`. Its completed exports came from the archive's `grav02/` subfolder; no absolute Citrix path is inferred.

The completed [owner report](../../../results/selected/stage4/gravity-02/gravity_report_20261127T185335557896.json) is retained unchanged. The commands below reproduce the check if needed; no rerun is currently requested. Regression-test output was not included with the report, so the five test outcomes remain unconfirmed. To reproduce, update the B4 checkout and run: These commands require Python 3.11 or later and only its standard library. They launch no ANSYS process. The default input folders are the retained G32 and G64 evidence already in the repository.

~~~bash
cd "$HOME/Projects/mech0074-lng-water-hammer"
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only origin Helios-MEOW/b4-coupled-response
python3 -m unittest discover -s tests -p 'test_stage4_gravity_verification.py'
python3 -m scripts.stage4.check_gravity
~~~

If Git reports conflicting local changes, preserve them and resolve the update before running the new commands. The checker writes a new timestamped JSON under `runs/stage4/gravity-review/`; it does not overwrite the supplied exports. Optional `--g32-dir`, `--g64-dir` and `--output` arguments select other folders or a new report path.

[check_gravity.py](../../../scripts/stage4/check_gravity.py) reviews completed-step evidence and saved-set identity, finite tables and unique connectivity, nominal geometry, fixed-anchor motion, in-plane response, reflection symmetry, and nominal stress recovery. It reconstructs each chord and mass from the exported coordinates and section area, then checks force and moment balance including reaction lever arms. It compares six quantities at a declared 1% relative limit: midpoint UZ, maximum sampled nodal displacement magnitude, left-anchor MX/MY, maximum sampled absolute torque, and maximum sampled absolute nominal normal stress. The midpoint is node 97 in G32 and node 193 in G64. The equations, near-zero handling and tolerances are documented in [the review](gravity-result-review.tex).

The received report's original `screens_pass_review_pending` status is preserved. Review accepts the six-quantity gravity screen and retains the 192-element representation for baseline preparation. This is not physical validation or acceptance of pressure and dynamic responses. If a check fails, inspect that discrepancy before changing a tolerance or requesting another solve.

The supplied error files cover workers 1–3; processor-zero error files are absent. The solver outputs show completed solves and exports, not an independently observed process exit. Native database/result identity and execution-time input byte identity remain outside this export check. Keep those original native files locally; no repeat macro upload or solve is requested for this omission.

## What follows

The gravity response comparison is reviewed and passes the declared screen. The steady-pressure representation is the next formulation decision. Only after that is specified can the component loads be combined into the cold operating baseline and its modal reference assessed. This increment does not add a pressure model, a physical transient, animations or a claim of code compliance.

Software semantics were checked against Ansys 2024 R2 documentation because the 2024 R1 reference was not accessible. The supplied logs now demonstrate the owner's G32 and G64 static steps and exports in 2024 R1. The owner has executed the Python checker and supplied its report. Its five regression-test outcomes were not supplied; no test-pass claim is inferred. No solver, numerical checker, regression test or document build was executed by the assistant.
