# Thermal diagnostic and animations

Current next step: [thermal verification and mesh refinement](verification.md). Animation work is deferred until the numerical results are accepted; the existing commands below remain available for later use.

Read [cooldown.tex](cooldown.tex) for the derivation, data, assumptions and interpretation. The owner runs the commands below. The owner has executed the native thermal macro; [the selected outputs and review](../../../results/selected/stage4/cooldown-01/README.md) record the evidence and remaining verification. The Python runner and animation helpers remain unexecuted by the assistant. Documentation cited here is vendor documentation for software behaviour, not peer-reviewed evidence of physical accuracy.

## Animate the existing modal result now

In the interactive MAPDL session that still holds the solved Stage 3 model and its results, enter one line at a time:

```text
/POST1
SET,1,2
/ESHAPE,1
/DSCALE,1,AUTO
PLDISP,2
ANMODE,30,0.05,5,1
```

In the supplied 27 November dataset, mode 2 is the first in-plane mode at 7.390489008 Hz. Change the final number in `SET,1,2` to 5, 6, 7, 10 or 11 to inspect the next in-plane modes, repeating the plot and animation commands. Mode 1 at 3.958178485 Hz is predominantly out of plane. Mode numbers can change after design or mesh changes.

The equivalent helper is [animate_mode.mac](../../../models/ansys/animate_mode.mac). It reads the current result file; it does not solve or clear the model. ANMODE needs an interactive graphics platform supporting `/SEG`. Its menu route is **PlotCtrls > Animate > Mode Shape**. `ANIM` replays the captured sequence. The cycle-count argument is only used in non-UI mode; interactive playback is controlled by the animation window.

Automatic deformation scale and the animation delay are illustrative. Label recordings “mode shape; amplitude exaggerated; playback slowed”. A modal shape is not an actual surge displacement. The animation uses existing owner-generated results; no cloud rendering is required.

## What the next solve answers

How does the nominal anchored loop deform when its material wants to contract uniformly from 293 K to 111 K, and what reactions and nominal stresses enforce compatibility?

This first case deliberately isolates the thermal contribution. It assumes stress-free geometry at 293 K, two fully fixed ends, no intermediate guides, constant teaching material properties, small displacements and elastic response. It applies no gravity, steady pressure or transient force. It is not yet the full operating equilibrium for surge. The source dimensions remain 6 m vertical straights, 4 m upper straight and four 1.4 m radius bends.

The new self-contained macro preserves the source geometry-building commands and initial mesh. It uses the brief's E = 213.233 GPa (the reproduced modal source used 213.33 GPa), adds thermal expansion, and renames LTOP to WTOP to avoid the observed naming warning. The original source and reproduced handoff macro remain unchanged.

## Native MAPDL first-run route

1. Preserve the complete modal run folder, including its `.db`, `.rst`, `.cdb`, macro and logs.
2. Download [stage4_cooldown.mac](../../../models/ansys/stage4_cooldown.mac). Create a new empty working folder, for example `N:\Desktop\B4_cooldown01`, and copy this macro into it.
3. Launch a fresh interactive MAPDL session with that working directory and job name `B4Cool`. The macro begins with `/CLEAR` and writes fixed filenames.
4. Enter:

```text
/INPUT,stage4_cooldown,mac
```

5. Inspect the output and every `.err` file before interpreting results. Completion should include `B4_COOLDOWN_EXPORTS_COMPLETE`. Preserve the full folder and the exact macro used.

If the named directory already exists, choose another new directory. Do not override a job lock or rerun into the modal-results folder.

## PyMAPDL route

[run_cooldown.py](../../../scripts/stage4/run_cooldown.py) runs the same macro through Python. It launches a new solver on the machine hosting Python, creates a new run folder, preserves the input snapshot and hashes, records versions, and checks export completeness. It does not connect from Arch to the Citrix desktop automatically. For the current arrangement, Python and MAPDL must both be usable inside the UCL Windows session; availability and licensing of this route remain to be checked.

From the repository root in Windows PowerShell, with Python 3.11 or newer installed:

```powershell
py -3 -m venv .venv-ansys
.\.venv-ansys\Scripts\python.exe -m pip install -r requirements-stage4-ansys.txt
.\.venv-ansys\Scripts\python.exe scripts/stage4/run_cooldown.py --run-dir runs/stage4/cooldown-01
```

Use a different new run directory if that path exists. If solver auto-discovery fails, supply `--ansys-exe` with the actual installed MAPDL executable path shown by the UCL installation. Do not guess a version-specific path. The runner leaves lock checking enabled and retains failed-run evidence. Installation, Python execution, solver execution and tests are owner actions. Native thermal outputs have been received; this Python launch route is still unverified.

The dependency file intentionally names the package without claiming a tested version. Each executed run records its resolved dependency versions. Pin a known-working environment only after the first successful owner run.

## Outputs and acceptance checks

| File | Content | Expected initial-mesh rows |
| --- | --- | ---: |
| B4Cool_NodeDisplacements.csv | Original coordinates and physical translations in metres | 97 |
| B4Cool_NodalRotations.csv | Physical rotations in radians | 97 |
| B4Cool_AnchorReactions.csv | Global support-on-model forces and moments | 2 |
| B4Cool_BeamEndResults.csv | Local section resultants and nominal stress extrema in I/J output slots; current linear elements repeat centroidal values | 192 |
| B4Cool_Conventions.txt | Applied temperatures, properties, assumptions and mesh count | — |
| B4Cool_Model.cdb, B4Cool.db, B4Cool.rst | Native model, database and solution evidence | — |

The runner's `exports_complete_physics_review_pending` status means the expected files and numeric records were found. It does not certify mesh convergence, correct reaction balance, acceptable stress, or adequacy of linear analysis. Changes to the mesh require correspondingly revised record expectations in a separately identified case.

Review zero motion at nodes 1 and 97; force and moment equilibrium of the two anchor reactions; the expected planar response; and the nominal stress definitions. A free 6 m straight would contract by 15.288 mm, but the loop's nodal movements must come from the solve. A free-bar and fully restrained-bar thermal check, mesh and interpolation-order convergence, and geometric-nonlinearity sensitivity remain verification tasks before accepting a production baseline.

For a true-scale displaced-shape plot in the interactive thermal session:

```text
/POST1
SET,LAST
/ESHAPE,1
/DSCALE,1,1
PLDISP,2
```

For an illustrative deformation ramp from the solved thermal state, use [animate_cooldown.mac](../../../models/ansys/animate_cooldown.mac) in the same session, or enter:

```text
/POST1
FILE,B4Cool,rst
SET,LAST
/VIEW,1,0,0,1
/VUP,1,Y
/ESHAPE,1
/DSCALE,1,20
PLDISP,2
ANDSCL,30,0.05,5
```

This uses a 20-times deformation scale. Label it "thermal-only static deformation; scale 20; illustrative ramp". The helper does not solve again or modify result files. This one-step result has no physical cooldown time history. Physical surge animations will require solved transient records and should display time, units and deformation scale; a GIF/MP4 exporter is not implemented in this increment.

## First received thermal result

The selected owner exports contain all expected records. The top midpoint has UY = -25.20492163 mm; the two anchors have FX = -/+41.65724110 kN and MZ = +/-212.8634978 kN m. The exported nominal axial-bending stress range extends from -42.81057651 to +46.26984771 MPa. These are thermal-only initial-mesh results. Fixed-node and planar-response checks are consistent, and the printed anchor reactions balance to negligible residuals. Full solver logs and convergence evidence remain outstanding.

With `KEYOPT(3)=0`, BEAM188 reports the same centroidal SMISC values in its two end slots. The Node/End labels in the beam CSV therefore identify connectivity/output slots rather than distinct stress-evaluation positions. The saved values are preserved as supplied; the interpretation is recorded in the result provenance and LaTeX derivation.

## Next dependency

Review the thermal diagnostic before adding the agreed steady-pressure/free-body convention and any gravity loading. Then determine whether cold-state geometric stiffness needs a prestressed modal analysis. Pressure histories, network stationing, damping and load-transfer validation are still required for the surge response.

## Software references

- [ANDSCL](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_ANDSCL.html)
- [ANMODE](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_ANMODE.html)
- [TREF](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_TREF.html)
- [BEAM188 section-result definitions](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_elem/Hlp_E_BEAM188.html)
- [PyMAPDL launch_mapdl](https://mapdl.docs.pyansys.com/version/stable/api/_autosummary/ansys.mapdl.core.launcher.launch_mapdl.html)
