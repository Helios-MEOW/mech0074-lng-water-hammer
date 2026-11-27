# Native Stage 3 model handoff

The supplied Stage_3_ansys.zip contains a Mechanical APDL macro and usage notes. It does not contain an executed result database or the exported modal CSV files.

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
