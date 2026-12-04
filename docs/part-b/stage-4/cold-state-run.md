# Run the combined cold state

**Checkpoint:** the owner reports PH32, OL32 and OX32 numerical screens passing. [The received PH32 evidence](../../../results/selected/stage4/cold-01/README.md) confirms the previously scoped zero-gravity warnings and identifies 2024 R1. Detailed OL32/OX32 data and the full JSON remain deferred. Continue to [the modal handoff](modal-handoff-run.md); these instructions remain for reproducibility, not a request to repeat the completed batch.

This is the next owner run: three small static cases, with the existing PT32, PG32 and PP32 exports reused as references. It supplies a fixed-stiffness operating reference and checks load accounting before dynamic implementation. The original run is completed according to the owner checker summary; detailed acceptance remains scoped to the received evidence.

The teaching baseline adopts uniform internal absolute pressure 700000 Pa, external absolute pressure 101325 Pa, the unloaded stress-free geometry at 293 K, cooldown to 111 K, horizontal XY orientation and physical gravity −Z. Geometry, material properties and fixed terminal restraints remain those already reviewed. Native pressure caps define the OL32 reference convention; OX32 cancels only the endpoint resultants as a separate sensitivity. Neither convention is asserted to reproduce an unspecified real network continuation.

Read [cold-state-superposition.tex](cold-state-superposition.tex) for the derivation. The additional PH32 case matters because `(700000, 101325) = (598675, 0) + (101325, 101325)` in pressure-load space. Equal internal and external pressures still cause hydrostatic wall stress and elastic strain. The common-ambient component is included once.

## Prepare on Linux

From the existing Stage 4 checkout:

```bash
cd "$HOME/Projects/mech0074-lng-water-hammer"
git pull --ff-only
python3 -m scripts.stage4.prepare_cold_baseline --run-dir "$HOME/Desktop/b4cold01"
```

The script creates a new folder containing the driver, shared macro, frozen case contract and source records. It launches no solver without `--execute`. If the folder exists, it stops rather than overwriting results; use a new name. Preserve local changes if Git cannot fast-forward.

Copy the complete `b4cold01` folder into the Windows desktop visible inside Citrix. Use a fresh disposable MAPDL session: the driver clears its active database between cases. If its Windows location is `N:\Desktop\b4cold01`, enter:

```apdl
/CWD,'N:\Desktop\b4cold01'
/INPUT,run_cold_baseline,mac
```

Use the actual Windows path if different. Do not run in a directory with another active ANSYS job or override its lock. There is no need to rerun the earlier four controls.

## Expected outputs

PH32, OL32 and OX32 each export the same ten CSV types as the previous loop suite, plus a solver transcript, database and native results. Each successful case ends with `B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS`; the final driver marker `B4_COLD_SEQUENCE_FINISHED_REVIEW_LOGS` means only that the driver reached its end.

PH32 retains the fluid definition with zero gravity, so the previously reviewed free-surface/zero-acceleration warning may recur. Retain it. OL32/OX32 use positive reference-frame Z acceleration and the same numerical-head correction as PG32. A missing release banner remains unconfirmed version information, not a solver-error diagnosis.

Copy the completed folder back to Linux. Then run:

```bash
python3 -m scripts.stage4.check_cold_baseline --run-dir "$HOME/Desktop/b4cold01"
```

The default reference folder is the three retained loop cases in the repository. This checks all signed displacement, rotation, reaction and section-resultant fields against their component sums, matches coordinates/section properties, checks ambient-pressure scaling, verifies terminal-force identities and independently reconstructs global balance. Native equivalent-stress extrema are recorded, not summed. Tolerances are frozen before execution in `models/ansys/cold-baseline/cases.json`.

Return the terminal summary or generated `cold_report_*.json` first. Keep supporting files for the final ZIP as agreed. A numerical pass still requires interpretation of warnings and the explicit model limitations.

For later owner validation of the changed checker and new checks:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_loop_pressure.py'
python3 -m unittest discover -s tests -p 'test_stage4_cold_baseline.py'
```

No assistant test, numerical checker, solver, render or LaTeX build was run. Source review and AST syntax parsing are the present validation.

## Optional PyMAPDL launch

On a host that has Python, `ansys-mapdl-core` and a locally accessible licensed ANSYS executable, the same preparation command can launch the same driver:

```bash
python3 -m scripts.stage4.prepare_cold_baseline --run-dir /path/to/new/b4cold01 --execute --ansys-exe /actual/path/to/ansys/executable
```

Use a new folder and the executable path appropriate to that host. A Citrix display session does not itself provide an ANSYS executable to Python on the Linux client. The optional launcher records the PyMAPDL and solver versions, preserves files and does not treat a returned driver as numerical acceptance. This route is prepared but untested on the owner host. API references: [launch_mapdl](https://mapdl.docs.pyansys.com/version/stable/api/_autosummary/ansys.mapdl.core.launcher.launch_mapdl.html) and [input](https://mapdl.docs.pyansys.com/version/stable/mapdl_commands/session/_autosummary/ansys.mapdl.core._commands.session.run_controls.RunControls.input.html). Vendor documentation describes the software interface; it is not physical validation of the model.
