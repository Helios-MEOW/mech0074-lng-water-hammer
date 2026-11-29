# Part B, Stage 3 — expansion-loop modes

The received `Stage_3_ansys.zip` contains [ExpansionLoop_Modal_Displacements.mac](ansys/ExpansionLoop_Modal_Displacements.mac) and [usage instructions](received-instructions.txt). Both are retained exactly; [receipt.json](receipt.json) records their identities. The macro's Git blob SHA is `08ccb5a859c14937c440eee40c2b781a73033686`, identical to the source already retained at `models/ansys/source/ExpansionLoop_Modal_Displacements.mac` on the Stage 4 branch.

The archive contains **source only**: no newly supplied Stage 3 solver log, frequency CSV, mesh study or support-comparison results. Earlier Stage 4 handoff evidence remains separately identified and is not relabelled as a new run of this upload.

## Inputs and purpose

The macro builds a three-dimensional BEAM188 centreline model of a four-bend loop in the global XY plane. It uses fixed terminal anchors, steel density 8000 kg/m³ and one LNG added-mass contribution of density 455 kg/m³. Default straight legs are 6 m, top straight 4 m, bend radius 1.4 m, maximum straight-element target 0.5 m and 16 chords per quarter bend. E = 213.33 GPa and Poisson ratio 0.30 are the source values.

`GUIDECASE=0` means anchors only; 1 adds sliding guides at both leg midpoints; 2 also adds a sliding top guide. Each guide restrains transverse translations while leaving axial sliding and rotations free. `NMODES=30`, `DOMTHRESH=80` and `MODEPLOT=1` control extraction, plane classification and the displayed mode. These controls define possible studies; their presence is not evidence those variants have been run.

## Run order

1. Copy the macro into a new disposable MAPDL working folder on the licensed ANSYS host. Retain the original source and separately identify any edited variant.
2. Review geometry, material, mesh, guide and mode settings at the top of the macro. Use a unique folder for each variant.
3. Launch Mechanical APDL, set that working directory and execute:

```apdl
/INPUT,ExpansionLoop_Modal_Displacements,mac
```

4. Preserve the solver transcript, warning/error files, exact macro, native database/results and exports. Review the solve/export messages before interpreting frequencies.
5. Compare corresponding mode shapes across mesh/support variants; do not assume the same mode number identifies the same deformation pattern.

The macro begins with `/CLEAR,START` and sets the job name to `ExpansionLoop`. It replaces the active model and reuses output basenames; use a fresh disposable session and folder. The source was inspected but not executed during this import. Solver release for a new run must be recorded from its actual banner; the package itself does not establish one.

## Expected outputs and meaning

| File | Contents and interpretation |
| --- | --- |
| `ExpansionLoop_ModelSummary.txt` | Four unlabelled rows: diameters/wall thickness; areas and mass per length; bend/leg/top lengths, total length and mass; guide/mesh controls. Interpret using the source's `*VWRITE` order |
| `ExpansionLoop_Frequencies.csv` | `Mode,Frequency_Hz`; default 30 extracted frequencies |
| `ExpansionLoop_ModeSummary.csv` | `Mode,Freq_Hz,RMS_UX,RMS_UY,RMS_UZ,XY_pct,Z_pct,Code` |
| `ExpansionLoop_NodalDisplacements.csv` | `Mode,Node,UX_m,UY_m,UZ_m` for each node and mode; default geometry generates 97 nodes, so 2910 data rows for 30 modes |
| `ExpansionLoop.CDB`, database and result files | Native model/result preservation and possible later transfer; keep the complete run folder |
| Graphics-window mode plot | Selected eigenmode shape, not a forced displacement prediction |

`XY_pct` and `Z_pct` use tributary-length-weighted sums of squared translations. They classify spatial orientation; they are not modal participation factors or effective modal mass. Code 1 means predominantly XY, 2 predominantly Z, and 3 mixed at the chosen threshold. The two columns marked `***` in the original instructions are the mode number and this classification code.

The CSV eigenvector components are solver modal coordinates with arbitrary scaling for visual interpretation, not actual vibration amplitudes in service. For signed generalized forcing, preserve the normalization convention and the compatible structural mass basis. Stage 4's separate modal-handoff workflow establishes its own exported conventions and checks.

## Relationship to Stage 4

The identical source macro establishes geometry/source continuity. Stage 4 adds native cold-equilibrium and pressure controls, a derived modal handoff, full transient response and separate numerical screens. BEAM188 modes from this source are not silently substituted for the later PIPE288 dynamic model. The Stage 4 handover remains the authority for the completed one-second response and its limitations.
