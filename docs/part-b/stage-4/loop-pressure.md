# Stage 4: full-loop pressure formulation check

This suite tests PIPE288 on the complete loop before combining cooldown, gravity and pressure. The four straight-pipe controls are accepted within their recorded scope. They do not establish the response of bends or the treatment of pressure at the loop terminals.

Read [loop-pressure.tex](loop-pressure.tex) for the givens, assumptions, derivations, force signs and declared tolerances. All 40 owner CSVs are now [retained with their receipt and local review commands](../../../results/selected/stage4/loop-pressure-01/README.md). Reported balance screens pass and all five PP32/PX32 response-file pairs are byte-identical. **Full numerical acceptance and solver-log review remain pending.** No repeat solve is requested; continue with the existing-run checks below. The assistant has not run a solver, numerical checker, test or document build.

## What you are solving

| Case | Applied load | What it establishes if the checks pass |
| --- | --- | --- |
| PT32 | Cooldown only, using PIPE288 | Whether the candidate formulation reproduces the existing C32 thermal response |
| PG32 | Gravity only, using PIPE288 and native LNG mass | Whether weight is included once and the G32 gravity response is reproduced |
| PP32 | Uniform 598,675 Pa internal pressure increment; native caps | Whether loop motion, wall force and reactions follow the derived pressure–thermal relation |
| PX32 | PP32 plus forces cancelling only the two terminal cap resultants | Whether motion stays unchanged and anchor reactions shift by the predicted forces |

All four retain the same 193 explicit nodes, 192 cubic elements, horizontal XY geometry and two fully fixed endpoints. The section uses the straight-control settings: 32 circumferential cells, 5 wall cells and thick-pipe treatment. The former CTUBE and the new PIPE section integrations are not identical; their differences are part of this formulation check.

The pressure is a **diagnostic increment from common ambient pressure**, chosen to make an independent prediction possible. The actual initial hydraulic profile and the real terminal traction are still unresolved. This suite does not silently populate those production inputs.

## Why the code is arranged this way

- [run_loop_pressure.mac](../../../models/ansys/loop-pressure/run_loop_pressure.mac) specifies only the four case loads. Each case clears the disposable database and uses a different job name.
- [b4_loop_case.mac](../../../models/ansys/loop-pressure/b4_loop_case.mac) builds identical geometry, section and supports for every case, then applies loads, solves and exports. It reuses the established gravity geometry and export pattern; the completed original macros stay unchanged.
- [cases.json](../../../models/ansys/loop-pressure/cases.json) records inputs, expected rows and comparison criteria. MAPDL does not read it. The existing thermal/gravity Python checkers do not accept this new contract unchanged.

The pressure derivation predicts signed nodal motions and reactions from PT32. Wall axial force additionally contains the cap thrust; it cannot be obtained by scaling the thermal wall force alone. The LaTeX document derives this distinction before any result is available.

PX32 changes forces only at constrained DOFs. Its deformation and element results should therefore match PP32, while each anchor reaction changes by the negative of its added force. This is a strong implementation check, but it does not decide which terminal traction belongs to the real installation.

Two implementation details are deliberately exposed:

- The first and last mesh chords differ slightly from the smooth curve's +X tangents. Their actual directions determine the cancellation forces and their global moment. The resulting transverse force in PX32 is a discretisation effect, not a new physical load inferred for the ideal loop.
- Native internal-fluid mass requires a numerical free-surface datum. Its artificial hydrostatic contribution is cancelled in the pressure input so PG32 remains gravity-only. The datum is not a reservoir elevation. The derivation explains the negative face-1 input in PG32; the intended net internal pressure increment is zero.

The suite suppresses pressure load stiffness and uses small-displacement, unprestressed static solves to isolate these identities. Those settings are not the final prestress prescription. No separate bend thrust, fluid added mass, manual liquid weight or flexibility factor is superimposed.

## Review the completed exports first

The [response review](loop-pressure-result-review.tex) records the inspected values. Update your existing Stage 4 checkout, then run:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_loop_pressure.py'
python3 -m scripts.stage4.check_loop_pressure
```

These commands use the retained CSVs by default and launch no solver. The checker and eight regression tests have been source-reviewed and syntax-parsed, but have not been executed here. The original response thresholds are unchanged. A numerical pass with the currently supplied archive is labelled `numerical_screens_pass_solver_logs_pending`; it is not complete solver acceptance. Return the report path printed by the checker, the test output and the four existing solver transcripts. Use `--logs-dir /your/path/b4loop01` if those logs are already available on Linux.

The remaining launch instructions document reproducibility; they are not a request to repeat this run.

## Get the files on Arch

From your existing checkout, inspect the current branch and working changes before updating:

```bash
cd /home/helios/Projects/mech0074-lng-water-hammer
git status --short --branch
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
```

Preserve any uncommitted work if Git reports a conflict; do not reset it. Then copy the run inputs and record their identity in a new folder. This block stops if `b4loop01` already exists; choose a new name in that case.

```bash
(
    set -e
    run_dir="$HOME/Desktop/b4loop01"
    mkdir "$run_dir"
    cp models/ansys/loop-pressure/{run_loop_pressure.mac,b4_loop_case.mac,cases.json} "$run_dir/"
    git rev-parse HEAD > "$run_dir/source_commit.txt"
    cd "$run_dir"
    sha256sum run_loop_pressure.mac b4_loop_case.mac cases.json > source_sha256.txt
)
```

Transfer this folder into your UCL Windows session using your working Citrix file-transfer route. Your Linux Desktop and the Citrix Desktop are different filesystems; verify the files are visible in Windows. Keep both macros, JSON and source-identity files together. No Python or extra package installation is required for this native launch.

## Run in Citrix

Use a fresh folder and a disposable MAPDL session. The driver clears the active database four times. Retain other work before launching, and do not reuse a directory occupied by another ANSYS job.

If the transferred Windows folder is `N:\Desktop\b4loop01`, enter:

```apdl
/CWD,'N:\Desktop\b4loop01'
/INPUT,run_loop_pressure,mac
```

Use your actual Windows path if it differs. The driver requires `b4_loop_case.mac` in that same working directory.

The last console marker should be `B4_LOOP_PRESSURE_SEQUENCE_FINISHED_REVIEW_LOGS`. Each successful case export path writes `B4_LOOP_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS` in its own solver transcript. If a result-set guard fails, that case writes `B4_LOOP_CASE_RESULT_SET_INVALID` and skips its response exports. The driver can continue to subsequent cases, so the final sequence marker alone is not a pass.

## Retain and return the evidence

Each case should produce the following ten CSV files. Counts exclude the header.

| Suffix | Rows | Meaning |
| --- | ---: | --- |
| `_ElementMass.csv` | 192 | Input-derived chord mass and centroid; not a measured solver mass |
| `_NodeDisplacements.csv` | 193 | Global coordinates and translations |
| `_NodalRotations.csv` | 193 | Global rotations |
| `_AnchorReactions.csv` | 2 | Support-on-model forces and couples |
| `_PipeEndResults.csv` | 384 | Signed wall axial force, bending and nominal axial/bending stress |
| `_PipeShearTorsion.csv` | 384 | Signed local shear and torsion |
| `_SectionStress.csv` | 768 | Four component extrema per element; see component codes below |
| `_TerminalForces.csv` | 4 | Predicted native terminal force and actual added correction at each end |
| `_LoadBalance.csv` | Metric/value rows | Independent weight prediction and full reaction balance |
| `_Metadata.csv` | Metric/value rows | Inputs, actual chord directions, result identity and analytical predictions |

SectionStress component codes are 1 axial, 2 hoop, 3 radial and 4 native equivalent stress. They describe pipe stress coordinates, not global XYZ. These extrema are sampled across the element/section and do not provide coincident tensor components for a new equivalent-stress calculation. PipeEndResults nominal stresses use analytical area/inertia and omit hoop, radial and shear components.

TerminalForces kind 1 is the predicted native terminal cap force already included by the pressure command. Kind 2 is the separately applied nodal correction, nonzero only in PX32. Do not apply both sets again as external loads.

Return **all 40 CSVs, all four `*_solver.out` transcripts, any `.err` files, the two executed macros, `cases.json`, `source_commit.txt` and `source_sha256.txt`**, preferably together in one archive. Keep the full run folder, including `.db`, `.rst` and `_Model.cdb`, locally. The CDB is a model/load snapshot written before solution options; it is not by itself the complete executed analysis input. A few input-derived CSVs may exist even if a solve fails.

## How we will decide what happens next

1. Review case definitions, command acceptance, completed static steps, result-set identity, finite values and export completeness.
2. Check force and moment balance, including the terminal corrections and their lever arms.
3. Compare PT32 with C32 and PG32 with G32 against the declared 1% static formulation screens. Check PG32 for unintended in-plane response from the pressure datum.
4. Compare PP32 with the derived scaled PT32 fields, including the additive cap thrust in wall force.
5. Compare PX32 with PP32: unchanged motion and element results, with the predicted anchor-reaction shift.

The exact quantities and tolerances are recorded before execution in the JSON and LaTeX. A failed comparison is investigated; it is not fixed by silently changing a tolerance. Passing these controls permits the next preparation step. It does not establish curved-wall flexibility, pressure mesh convergence, the complete cold equilibrium, prestressed modes or transient accuracy. Animations remain deferred.
