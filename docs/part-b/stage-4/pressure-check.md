# Stage 4: straight-pipe pressure controls

This diagnostic asks whether our pressure formulation gives the correct wall stress, axial strain and support reactions. The completed thermal and gravity checks do not establish this. [The derivation](pressure-check.tex) specifies the controls implemented in [stage4_pressure_checks.mac](../../../models/ansys/stage4_pressure_checks.mac).

All eight owner CSVs and the solver transcript have now been received. [The review](pressure-result-review.tex) finds the inspected quantities consistent with the analytical controls and declared screens. The log confirms completed solution and exports in ANSYS 2024 R1, with no error or warning messages found in the supplied transcript. The scoped straight-pipe response screen is accepted. [The retained evidence](../../../results/selected/stage4/pressure-01/README.md) records the remaining executed-input/native identity limitations; no repeat solve is required. The reference notebook is not an input. The existing loop macros and their received results are unchanged. No solver, numerical checker, test or document build was executed by the assistant.

## What the model does

Four disconnected 6 m straight pipes share one static job. Each has 12 cubic PIPE288 elements, 32 circumferential section cells and 5 through-wall cells. The thick-pipe option retains radial stress. The cold modulus is constant, but there is no temperature load, gravity or inertia. Left section-centre nodes are fixed; only PFixed also restrains right-end axial translation.

| Case number | Name | Pressure pair, internal/external (Pa) | Expected behaviour |
| --- | --- | --- | --- |
| 1 | PFree | 598675 / 0 | Built-in cap loads; axial extension and negligible support reaction |
| 2 | PFixed | 598675 / 0 | Built-in cap loads; zero axial extension and equal/opposite axial reactions |
| 3 | PNoCap | 598675 / 0 | Cap loads excluded; axial contraction through Poisson coupling |
| 4 | PHydro | 101325 / 101325 | Built-in cap loads; uniform compressive stress, contraction and negligible von Mises stress |

PNoCap is an idealised diagnostic, not an unsealed flowing pipe. PFree is an increment relative to a common ambient state, not the full absolute-pressure stress field. The LaTeX derivation explains that distinction and derives each prediction. These controls do not adopt a uniform initial pressure for the actual loop.

## Why the macro is structured this way

1. **Inputs and independent specimens:** case arrays define pressure and restraints; disjoint node/element ranges prevent interaction between controls. Expected explicit totals are 52 nodes and 48 elements. Cubic internal interpolation nodes are not separate user-defined nodes.
2. **Native pressure loading:** SFE applies internal and external pressure. Two element types differ only in the cap-load switch. No additional nodal pressure-thrust force is applied.
3. **One static solution:** no time history or dynamics is implied by the load-step coordinate of 1. A readable saved result set is required before response export. The raw CNVG flag is recorded but is not the sole gate, following the observed owner linear-solver behaviour.
4. **Separate exports and predictions:** nodal motion, reactions, element forces and stress recovery are exported. Analytical targets are calculated solely from input dimensions, material and pressure. An export marker is not a passing verification result.

The model is a candidate pressure formulation. Moving the loop from BEAM188 to pipe/elbow elements would need its own reproduction and sensitivity checks. This straight control does not address bend ovalisation, pressure stiffening, modal mass or transient response. The documentation uses Ansys 2024 R2 references; the received pressure transcript now confirms completion of this solve/export path in 2024 R1.

## Retrieve and preserve the input on Arch

From your checkout, inspect the working tree first. Preserve uncommitted changes before switching branches; if Git reports a conflict, stop at that message rather than resetting files.

```bash
cd /home/helios/Projects/mech0074-lng-water-hammer
git status --short
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
```

Create a new input snapshot. If `pressure-01` already exists, use a new directory name consistently.

```bash
mkdir -p runs/stage4
(
    mkdir runs/stage4/pressure-01 || exit
    cp models/ansys/stage4_pressure_checks.mac runs/stage4/pressure-01/ || exit
    git rev-parse HEAD > runs/stage4/pressure-01/source_commit.txt
    git status --short > runs/stage4/pressure-01/working_tree.txt
    cd runs/stage4/pressure-01 || exit
    sha256sum stage4_pressure_checks.mac > input.sha256
)
```

Transfer those four files to a new empty folder in the Windows Citrix session, for example `N:\Desktop\b4pressure01`. Keep the folder after execution. Citrix displays the UCL host; Arch is not automatically an ANSYS solver or a PyMAPDL server for that host.

## Run in the owner-controlled MAPDL session

Use a fresh Mechanical APDL session with this folder as the working directory and a unique job location. The macro starts with `/CLEAR` and writes fixed `PCheck` filenames. Do not read it into an unsaved model or reuse a directory where another job is running. Do not override a live job lock.

If you used the example Windows folder, enter:

```text
/CWD,'N:\Desktop\b4pressure01'
/INPUT,stage4_pressure_checks,mac
```

Alternatively, use **File > Read Input From** and select the macro after setting the working directory. Record the actual ANSYS release/product, invocation and any messages in a `run_notes.txt` file. The intended completion marker is:

```text
B4_PRESSURE_EXPORTS_COMPLETE
```

If it stops, preserve the complete log and first error. A file-not-found message is an input-path issue, not a failed pressure calculation. Do not repeatedly run into the same output folder while diagnosing it.

## Export contract

All fields use SI units. Numeric IDs may have trailing decimal points because MAPDL exports them with zero-decimal real formatting. Counts below exclude headers and are expectations, not observed results.

| File | Expected data rows | Contents |
| --- | ---: | --- |
| `PCheck_meta.csv` | 17 | Inputs, counts and saved-result identity |
| `PCheck_cases.csv` | 4 | Pressure pairs, switches and end-node IDs |
| `PCheck_nodes.csv` | 52 | Local axial coordinate and global translations |
| `PCheck_rotations.csv` | 52 | Global rotations |
| `PCheck_reactions.csv` | 25 | Reactions at constrained DOFs only |
| `PCheck_elements.csv` | 864 | Nine quantities at each end of 48 elements |
| `PCheck_stress.csv` | 192 | Four section-stress extrema pairs per element |
| `PCheck_targets.csv` | 48 | Twelve analytical targets per case |

Reaction DOF codes are 1=FX, 2=FY, 3=FZ, 4=MX, 5=MY, 6=MZ. Values are support-on-pipe reactions in global coordinates. The unrestrained right ends have no reaction rows.

Element end codes are 1=I, 2=J. Quantity codes are:

| Code | Quantity | Units |
| --- | --- | --- |
| 1 | Axial wall force Fx | N |
| 2, 3, 4 | Local My, Mz, torsion TQ | N m |
| 5, 6 | Local transverse shear Vz, Vy | N |
| 7 | Generalised axial strain Ex | dimensionless |
| 8 | Direct axial stress SDIR | Pa |
| 9 | Reported section area | m² |

Stress component codes are 1=axial, 2=hoop, 3=radial, 4=von Mises. These are the pipe stress directions, not global Cartesian stress directions. The exported minima/maxima use averaged section-node recovery, so they require the separate recovery tolerance in the derivation.

| Target code | Analytical quantity |
| --- | --- |
| 1, 2 | Right-end axial displacement; uniform axial strain |
| 3, 4 | Axial wall stress; axial wall force |
| 5, 6 | Left; right axial reaction |
| 7, 8 | Inner; outer surface hoop stress |
| 9, 10 | Inner; outer surface radial stress |
| 11, 12 | Inner; outer surface von Mises stress |

For these cases, hoop and von Mises maxima correspond to the inner-surface target, while radial stress is most compressive there. Use signed comparisons; zero targets need absolute tolerances. The analytical targets must also be reviewed against the written derivation, rather than trusting a shared implementation automatically.

## Return the evidence and review it

For reproducibility, retain the eight CSVs, `PCheck_solver.out`, all generated error files, the exact macro snapshot, `source_commit.txt`, `working_tree.txt`, `input.sha256` and `run_notes.txt` together with `PCheck.db`, `PCheck.rst` and `PCheck_Model.cdb`. The eight CSVs and main solver transcript from the current run are already retained and reviewed; there is no request to resend them or repeat the solve. Missing execution metadata remain explicitly unconfirmed in the evidence record.

Review solver completion and warnings, input identity, row coverage, every axial displacement/strain, signed reactions, forces, stress ranges, area consistency and per-specimen force/moment balance. Use the declared tolerances in [pressure-check.tex](pressure-check.tex). No numerical checker or pass/fail summary is supplied in this first increment; the raw exports preserve the evidence for independent review. Do not infer a passing screen from filenames or the export marker.

If these controls are satisfactory, the next decision is how to represent steady pressure in the complete loop and how to define its installation reference. Then reproduce thermal and gravity components with any changed element formulation before combining the cold operating loads. The existing Python workflow can orchestrate a verified native input later; a new PyMAPDL launch route is not required to carry out this check.
