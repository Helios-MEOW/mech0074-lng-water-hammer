# G32: horizontal-loop gravity check

The owner selected a horizontal XY loop with gravity in negative Z on 27 November 2026. The first new run is a gravity-only diagnostic on the provisional C32 mesh. It audits steel plus contained-LNG weight before combining operating loads. The macro is prepared and has not been executed or runtime-verified.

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

## Run one new case in Citrix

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

## Return these small files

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

## What follows

Use the completed G32 result to decide whether the gravity implementation is correct and whether another mesh comparison is needed for its response quantities. The thermal mesh evidence does not automatically verify gravity or dynamics.

The steady-pressure representation is the next formulation decision. Only after that is specified can the component loads be combined into the cold operating baseline and its modal reference assessed. This increment does not add a pressure model, a physical transient, animations or a claim of code compliance.

Software semantics were checked against Ansys 2024 R2 documentation because the 2024 R1 reference was not accessible. The owner's 2024 R1 execution remains the runtime check. No solver, numerical checker, regression test or document build was executed by the assistant.
