# Native Stage 3 model handoff

**Current Stage 4 action:** [M64, H800 and T250 numerical refinements](../../docs/part-b/stage-4/refinement-run.md), following the completed B32 reference and accepted scoped Z06 control. The component sections below retain earlier handoff and verification history.

For the current Stage 4 increment, [stage4_pressure_checks.mac](stage4_pressure_checks.mac) provides four standalone PIPE288 pressure controls. All eight owner CSVs and the 2024 R1 solver transcript are received. [The review](../../docs/part-b/stage-4/pressure-result-review.tex) accepts the scoped response screen and confirms completed solution and exports, with no error or warning messages found in that transcript. Exact executed-input/native identity remains unconfirmed; no repeat solve is required. [The run guide](../../docs/part-b/stage-4/pressure-check.md) and [derivation](../../docs/part-b/stage-4/pressure-check.tex) remain available. This does not replace the loop formulation; the macro candidate and existing completed macro inputs remain unchanged.

The original Stage_3_ansys.zip contains a Mechanical APDL macro and usage notes. The owner subsequently supplied modal CSV exports on 27 November 2026; see the received-output record below. Native result files were not included in that upload.

## Source and reproduction

The original [ExpansionLoop_Modal_Displacements.mac](source/ExpansionLoop_Modal_Displacements.mac) is retained unchanged.

- Archive SHA-256: b8b02cd601d11bed3b7d6ff29a6db96e27010013a224eacc4a0b581224cdc19a
- Original macro SHA-256: f61526900bd18d91fe1d86dd14d18ef69abe9d9f12421d63153d5f2a58bb9c08

Use [stage3_handoff.mac](stage3_handoff.mac) for the first owner-local reproduction. Its geometry, section, steel density, added liquid mass, supports, mesh and source modulus are retained. Its changes concern explicit mass normalisation, formatted exports and the geometry/mode data needed for handoff. A different job name separates its solver files.

The reproduction retains EXX = 213.33 GPa to match the supplied source. The coursework value is 213.233 GPa; use that in a separately identified Stage 4 baseline after reviewing reproduction. The present macro performs no static cooldown, steady-pressure equilibrium or transient response.

The source selects BEAM188 with linear interpolation. BEAM188 includes Timoshenko shear deformation. The liquid enters as section added mass per unit length. See the [geometry derivation](../../docs/part-b/stage-4/native-geometry.tex).

## Why the export format is explicit

The documented *VWRITE formats support real-number fields and quoted literal text; Fortran integer I descriptors are not supported, and long A-format strings have restrictions. The handoff copy therefore uses zero-decimal real fields for IDs and literal header formats. IDs may appear as 9. rather than 9; treat them as integer-valued numbers when importing. Numeric eigenvector fields use ten digits after the decimal point in scientific notation.

MODOPT explicitly requests mass-matrix normalisation. Eigenvector components in these files are not physical displacement amplitudes and are labelled with the suffix _eig. Do not paste them into the current Python dimensionless-mode interface with an arbitrary mass. Use a consistent normalisation conversion or retain the native FE response route.

Authoritative command references:
- [BEAM188](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_elem/Hlp_E_BEAM188.html)
- [SECCONTROL](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_SECCONTROL.html)
- [MODOPT](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_MODOPT.html)
- [*VWRITE](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_VWRITE.html)

These vendor references specify software behaviour. They do not establish model accuracy.

## Owner-local run

Use a fresh Mechanical APDL session and a new, empty working directory: the macro begins with /CLEAR and writes fixed output filenames. Do not read it into an unrelated model session.

Prepare a fresh run directory from the repository root. If the named directory exists, choose a new name instead of reusing it.

~~~bash
mkdir -p runs/stage4
mkdir runs/stage4/native-01 &&
cp models/ansys/stage3_handoff.mac runs/stage4/native-01/
~~~

In the local Mechanical APDL launcher, set that directory as the working directory. Record the installed release and licence/product selected. Read stage3_handoff.mac through File > Read Input From, or use this command within the fresh MAPDL session after setting its working directory:

~~~text
/INPUT,stage3_handoff,mac
~~~

Keep the initial settings GUIDECASE = 0, NARC = 16, MAXEL = 0.5 and NMODES = 30 for the first reproduction. Preserve the solver output/error log, database, result file, source snapshot and CSV exports together. Record the repository commit and installed release with the run.

This procedure is prepared but has not been executed or runtime-validated by the assistant. Installation and licensing must be established before the owner runs it.

## Expected checks after execution

These are source-derived expectations, not observed results:

| Check | Expected for unchanged supplied parameters |
| --- | --- |
| Nodes/elements | 97 nodes, 96 BEAM188 elements |
| Terminal nodes | 1 at (0,0,0), 97 at (9.6,0,0); all six DOFs fixed |
| Bend midpoint nodes | B1: 9; B2: 37; B3: 61; B4: 89 |
| Potential guide nodes | Left leg: 23; top: 49; right leg: 75; inactive in GUIDECASE 0 |
| Frequency/summary exports | 30 rows each, excluding headers |
| Translation and rotation exports | 2910 rows each, excluding headers |
| Geometry export | 97 rows, with separate analytical arc and FE chord stations |
| Bend-node export | Four rows for even NARC |
| Reference state | Unprestressed; no imposed temperature or static pressure |

Review the actual solver log for errors and verify the contents and row counts. The presence of a CSV filename alone does not establish successful execution.

Mid-arc node numbers depend on the mesh. The export recalculates them for even NARC. With odd NARC it deliberately writes no bend data rows and reports the missing exact midpoints. For mesh changes, confirm that guide nodes still lie at the intended midpoint: the supplied NINT-based selection can shift a guide when the straight-element count is odd.

## Handoff files

| Output | Purpose |
| --- | --- |
| ExpansionLoop_Frequencies.csv | Mode number and frequency |
| ExpansionLoop_ModeSummary.csv | Plane classification using weighted squared translations |
| ExpansionLoop_NodalDisplacements.csv | Signed translational eigenvectors at every node |
| ExpansionLoop_NodalRotations.csv | Signed rotational eigenvectors at every node |
| B3Handoff_NodeCoordinates.csv | Coordinates plus local analytical-arc and FE-chord distances |
| B3Handoff_BendNodes.csv | Mid-arc node mapping; station origin is the first bend inlet |
| B3Handoff_Conventions.txt | Normalisation request, parameters, node identities and state |
| ExpansionLoop_ModelSummary.txt | Section/analytical geometry quantities from the source |
| ExpansionLoop.CDB and B3Handoff solver files | Native model and solver evidence; retain locally |

Local stations must be shifted by the reservoir-to-first-bend distance before matching physical pressure histories. Neither that offset nor the complete hydraulic network length is present in the macro.

An analytical line-mass calculation and an analytical arc-length total are not a verification of the assembled FE mass matrix. The straight beam chords approximate the curved route, and formulation/mass/mesh checks remain separate from this handoff.

## Received owner outputs — 27 November 2026

Archive: `OneDrive_1_27-11-2026.zip`.
SHA-256: `11dd5d759c6318bea1efe2700544a64c21a88fafb7ccf7af141eab477d357f13`.
The supplied `B3Handoff0.err` identifies ANSYS 2024 R1. It contains one LTOP naming warning and no errors. File inspection found 30 frequencies and matching summary frequencies, 97 unique coordinate nodes, four expected bend nodes, and 2,910 unique finite records in each translation/rotation file. All six modal components at nodes 1 and 97 are zero. These are supplied-data checks, not an assistant solver run or independent FE validation.

The first six modes classified by the exported translation weighting as in-plane are 2, 5, 6, 7, 10 and 11, at 7.390489008, 28.63258308, 33.91262343, 36.63216751, 57.32398377 and 79.21904244 Hz. The lowest overall mode is out of plane at 3.958178485 Hz. Classification is not effective modal mass or a proof that a mode is excited by the actual bend loads.

`B3Handoff_Conventions.txt`, complete solver output, the executed macro snapshot, `ExpansionLoop.CDB` and native database/result files were not supplied. Their omission from the ZIP does not establish a run failure. Preserve the full owner run folder; do not rerun solely because these files were omitted from the upload. Complete solver-termination and mass-normalisation verification remain pending.

## Thermal diagnostic and animation

[animate_mode.mac](animate_mode.mac) animates an existing modal result in an interactive graphics session. [stage4_cooldown.mac](stage4_cooldown.mac) builds a separate thermal-only diagnostic from the same source geometry. Its source modulus is explicitly replaced by the coursework value, and its LTOP parameter is renamed WTOP. The original modal source and reproduced handoff copy remain unchanged.

Use [the thermal and animation guide](../../docs/part-b/stage-4/cooldown.md) for the derivation, fresh-directory launch instructions, optional Python runner and expected checks. The new calculation excludes steady pressure and gravity and is not yet the full cold operating baseline. The owner supplied the native thermal outputs; [the selected result record](../../results/selected/stage4/cooldown-01/README.md) documents basic consistency checks and outstanding full-log/convergence verification. The Python runner and animation helpers remain unverified in the owner environment.

## Thermal numerical verification and gravity comparison

Animations are deferred. Use [the verification suite](verification/README.md) for three thermal controls and separate linear/cubic mesh ladders. [The run guide](../../docs/part-b/stage-4/verification.md) provides native Citrix instructions and an optional PyMAPDL route; [verification.tex](../../docs/part-b/stage-4/verification.tex) defines the mathematical checks and declared criteria. The owner report now records 308 passing thermal case checks and 42 passing mesh/interpolation comparisons. The supplied shared-macro source is owner-confirmed; raw current-run logs/native identity remain under review.

[stage4_gravity.mac](stage4_gravity.mac) is the completed owner-run G32 diagnostic. It builds the provisional C32 representation as G32, applies negative-Z gravity to the adopted horizontal XY loop, and exports independent weight predictions, complete reaction balance, displacements, rotations, bending, torsion and shear. Use [the G32 guide](../../docs/part-b/stage-4/gravity-check.md). All eight CSVs for both G32 and the [G64 refinement](stage4_gravity_refinement.mac) have been supplied, together with both solver outputs and worker error files. The logs confirm completed 2024 R1 static steps and exports; no error or warning markers were found in the supplied files. [G32](../../results/selected/stage4/gravity-01/README.md) and [G64](../../results/selected/stage4/gravity-02/README.md) report passing force/moment balance screens and tracked sag of 20.07397 and 20.07620 mm. The [owner-local comparison](../../docs/part-b/stage-4/gravity-check.md) now passes all 1,397 G32 checks, 2,741 G64 checks and six response quantities; the largest change is 0.366618%, below the 1% limit. Its 24 input hashes match the retained files. The gravity response screen is accepted and steady-pressure definition is next. The checker was executed by the owner, not the assistant; regression-test output was not supplied. No repeat gravity solve is requested. Existing completed macro sources remain unchanged.

## Full-loop pressure formulation controls

The [four-case suite](loop-pressure/README.md) now has all 40 owner CSVs received: PT32 thermal reproduction, PG32 gravity with native LNG mass, PP32 uniform pressure with native caps, and PX32 with only terminal cap resultants cancelled. Use [the run guide](../../docs/part-b/stage-4/loop-pressure.md) and [the LaTeX derivation](../../docs/part-b/stage-4/loop-pressure.tex). The shared macro preserves the 192-element chord geometry, exports the actual endpoint tangent directions and checks complete force/moment balance. Paired response checks are declared before execution.

The [completed response review](../../docs/part-b/stage-4/loop-pressure-result-review.tex) records the passing owner checker report and all four completed solver transcripts. The declared static response screens are accepted with four zero-gravity/free-surface warnings each in PT32, PP32 and PX32. No error markers were found in these transcripts; the release banner is absent. Exact executed-input/native identity and remaining secondary evidence will be reviewed from the owner's final ZIP archives. No repeat solve is requested. They do not replace the completed thermal/gravity/straight-pressure inputs, adopt the initial network pressure, define the real terminal traction, or establish a production bend formulation. The driver and shared macro must be in the same fresh owner-run directory.

## Combined linear cold state

The [PH32/OL32/OX32 batch](cold-baseline/README.md) reuses the reviewed component controls to verify combined cooldown, gravity and full absolute pressure. [Prepare and run it](../../docs/part-b/stage-4/cold-state-run.md) in a fresh owner folder; the optional PyMAPDL launcher drives the same macros. [The derivation](../../docs/part-b/stage-4/cold-state-superposition.tex) explains the common-ambient component, signed superposition and terminal sensitivity. The batch is prepared, not executed or accepted. Original completed macros remain unchanged.

## Baseline, refined and modified dynamic models

The [modal handoff batch](dynamics/README.md) prepares D32, D64 and L832 cold/modal pairs with 40 mass-normalized modes each. [The run guide](../../docs/part-b/stage-4/modal-handoff-run.md) and [derivation](../../docs/part-b/stage-4/modal-handoff.tex) describe classification and shape-matched frequency checks. The basis excludes prestress explicitly. Actual dynamic support reactions will be recovered from a native transient solution rather than summed modal static reactions. No modal batch result has yet been received.
