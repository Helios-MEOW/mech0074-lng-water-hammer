# Combined owner-run Stage 4 transient study

**Current status — 29 November 2026:** [HANDOVER.md](HANDOVER.md) is the final runbook. The completed one-second results are retained; the longer preferred-design run is uncompleted. The instructions and next-action wording below are historical. No repeat solve is required for finalisation.

**Current owner checkpoint:** [Z06 has passed the declared zero-surge screens](../../../results/selected/stage4/transient-z06-pass/README.md), with completed solve/export logs. Proceed through the [B32-only guide](b32-only-run.md), reusing the already prepared `b4trans03` inputs. Do not rerun preparation or the full batch for this next case. The sections below retain the original study preparation and full-batch instructions for reference.

This package reuses the completed `b4modes01` exports. It handles the precisely identified old bend-CSV defect read-only; it neither edits the original exports nor repeats the modal solves. Preparation performs mode matching, checks the pressure calculation against an independent delayed-wave solution and generates one native batch.

The source is prepared and reviewed, but the new computations, regression tests and ANSYS commands have not been executed by the assistant. The owner runs Python on Arch and ANSYS in the UCL session. The [LaTeX specification](transient-study.tex) states the equations, inputs, scope and acceptance criteria.

## 1. Prepare on Arch

From the existing Stage 4 checkout, preserve any uncommitted work and confirm that `git branch --show-current` reports `Helios-MEOW/b4-coupled-response`. Then:

```bash
cd "$HOME/Projects/mech0074-lng-water-hammer"
git pull --ff-only
python3 -m scripts.stage4.prepare_transient_study \
  --modal-dir "$HOME/Desktop/b4modes01" \
  --run-dir "$HOME/Desktop/b4trans01"
```

Only Python's standard library is needed. Use a new output directory; existing evidence is never overwritten. If preparation stops, send the printed message and `preparation_failure.json`/`modal_preflight.json`. Do not launch an incomplete folder. A successful preparation ends with `Ready for owner ANSYS execution`.

The preflight checks input identities, the completed cold/modal logs, exported cold balance flags, fixed-anchor modes and six shape-matched in-plane modes. It does not independently reconstruct the complete cold balance or mass matrix. Modal acceptance requires MAC at least 0.95, an unambiguous match and frequency changes at most 1%. The known duplicate bend records are recognised only for the matching legacy input revision.

## 2. One batch in Citrix

Copy the **whole** `b4trans01` folder to `N:\Desktop\b4trans01` in the Windows session. Use a fresh disposable Mechanical APDL session and a unique job name. Do not override another active job's lock. Enter:

```apdl
/CWD,'N:\Desktop\b4trans01'
/INPUT,run_transient_study,mac
```

The macros clear the current model between cases. The generated force tables are checked after reading, before solving. Stored time and force columns are copied to ordinary ARRAY parameters for row-based checks; TABLE expressions are evaluated only at physical time coordinates. A 0.1 s zero-surge control runs first; the main batch proceeds only if its incremental displacement, force and nominal-stress drift satisfy the stated limits.

| Case | Purpose | Change from baseline |
| --- | --- | --- |
| Z0 | Startup control | Zero incremental bend forces; 0.1 s |
| TH6 / TH8 | Thermal movement comparison | Thermal-only statics; 6 m / 8 m legs |
| B32 | Baseline | 32 chords/bend, 0.25 m straights; 400 hydraulic cells; 0.5 ms structural step; target damping 1%; 0.02 s closure |
| M64 | Structural mesh | 64 chords/bend, 0.125 m straights; same baseline Rayleigh coefficients |
| H800 | Hydraulic resolution | 800 cells; structural timestep unchanged |
| T250 | Structural timestep | 0.25 ms; hydraulic grid unchanged |
| D005 / D020 | Damping sensitivity | Target ratios 0.5% / 2% |
| S200 | Design candidate 1 | Closure extended to 0.20 s |
| L8 | Design candidate 2 | Both straight legs extended from 6 m to 8 m; stationing and damping calibration updated |

All nonzero transient cases use a 1 s record. Each also rebuilds its cold static state using the previously prepared PIPE288 formulation. This is full direct integration, so mode count does not truncate the structural response. Exported modes support classification, damping calibration and signed forcing projection. Native results remain available for later PyMAPDL/PyVista postprocessing; animations are deferred until review.

The two zero-gravity thermal controls may repeat the previously reviewed free-surface/gravity warning; preserve and review it in context. The batch-end marker `B4_TRANSIENT_STUDY_SEQUENCE_FINISHED_REVIEW_LOGS` means the input sequence ended, not that every case passed. Check each result marker and return every case log.

## 3. Send one compact ZIP

After the batch finishes or stops, **exit MAPDL normally** to release worker error/output files. Wait for its worker processes to close. `pack_exports.ps1` is a script file; it creates a ZIP beside the run directory, not a subfolder. In Windows PowerShell run:

```powershell
& 'N:\Desktop\b4trans01\pack_exports.ps1'
```

If local script policy prevents that, use this direct command instead:

```powershell
Get-ChildItem -LiteralPath 'N:\Desktop\b4trans01' -File |
  Where-Object { $_.Extension -in '.csv','.out','.err','.json','.mac','.txt','.log','.ps1' } |
  Compress-Archive -DestinationPath 'N:\Desktop\b4trans01_exports.zip'
```

Upload the ZIP named in the script's `Prepared` message. It normally uses `b4trans01_exports.zip`; if an archive already exists, it chooses a unique new name and preserves the old file. The script checks exclusive readability first and stops with the locked filename if MAPDL still holds a file. It never silently excludes logs and publishes the final archive only after compression succeeds. No separate Python export-check command is required before sending it. Preserve the entire original directory, including `.rst` and database files; those are excluded from the compact ZIP. The archive includes pressure histories, signed modal forces, response histories, anchor reactions, bend motions, scalar summaries, model snapshots, preparation records and error/output logs.

### Recovery from the first transient preparation

The owner's `b4trans02` attempt completed the Z0 cold static solve but stopped before transient integration at `B4_TRANSIENT_FORCE_TABLE_INVALID`. The original guard mistakenly used a TABLE expression as an integer-row lookup. For a time table, that expression returns an interpolated load, so a zero-force table was incorrectly compared against a nonzero time. The corrected preparer retains the guard and checks ARRAY copies of the stored columns. [The received startup record](../../../results/selected/stage4/transient-02-startup/README.md) records the scope and evidence.

That recovery has now been executed in `b4trans03`: the corrected table guard passes and transient integration starts. All 119 prepared inputs match the manifest, and the owner modal report passes. The run is nevertheless incomplete at substep 166/200. Retain both earlier folders and follow the [focused retry instructions](transient-retry-run.md); no new preparation or modal solve is required. The [received interrupted record](../../../results/selected/stage4/transient-03-interrupted/README.md) distinguishes completed checks from the missing zero-control acceptance.

## Interpretation and next decision

This is the explicitly authorised illustrative 100 m network, with a lossless single-phase wave model and the given bulk sound speed adopted as an acoustic reference. It is not the confirmed team hydraulic network. Nonpositive absolute pressure is flagged and never clipped. Even positive pressure alone does not establish LNG phase stability because a composition-specific saturation threshold is not supplied. Separate any physically defensible interval from the formal continuation when comparing results.

Incremental pressure is represented by compact bend forces only; the native steady internal/external pressures remain fixed. Nominal longitudinal axial-plus-bending stress is available, but transient hoop/radial pressure increments, elbow ovalisation, prestress stiffness and two-way fluid-structure coupling are excluded. Do not call this a code-compliance assessment or a complete pressure-stress prediction.

Review mesh, hydraulic and timestep differences separately before choosing a design. Compare maximum surge displacement, total and incremental anchor forces, nominal longitudinal stress and thermal-only movement. The predeclared response screen is a 1% relative difference for nonzero quantities, with full histories and peak times inspected as well; near-zero responses need an explicitly stated absolute scale, not division by numerical noise.

Only after that review, prepare the selected candidate's longer record, for example:

```bash
python3 -m scripts.stage4.prepare_transient_study \
  --modal-dir "$HOME/Desktop/b4modes01" \
  --run-dir "$HOME/Desktop/b4translong01" \
  --long-case S200
```

`S200` here is an example, not a selection. Available choices are `B32`, `S200` and `L8`. The longer package uses 5 s, 800 hydraulic cells and a 0.25 ms structural step, and retains the same physical-validity qualifications. Its chosen mesh and damping still require the preceding review. The final explanation should use the signed modal forcing and finite-record spectra, with the frequency resolution and window stated, rather than infer resonance from one nearby frequency.

Optional owner regression tests, separate from the run command:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_transient_inputs.py'
```

These tests cover zero flow, first arrival, Joukowsky amplitude, reservoir/valve reflection signs, nonpositive-pressure flags, Rayleigh calibration and uniform bend-force/moment balance. Their outcome is unconfirmed until the owner supplies it.

