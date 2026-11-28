# One further structural timestep comparison: T125

**Priority update, 28 November 2026:** retained as an optional additional
verification run while the owner finalises the presentation. It is not a
prerequisite for drafting the existing-results slides and is not the brief's
longer-duration preferred-design run. The unresolved waveform screen remains
disclosed. See [current priorities](completion-analysis.md).

Prepared for owner execution only. No solver or numerical comparison was run
by the assistant. The [focused review](timestep-histories-review.md) explains
why the comparison retains the complete 1 s duration.

## Direct Citrix route

Download [b4t12501.zip](../../../deliverables/b4t12501.zip). Extract it into a
**new** Windows folder. The archive contains a `b4t12501` folder; select that
folder, where `run_T125_only.mac` is visible, as the MAPDL working directory.
No files need to be copied from the 50 GB result folder.

1. Open the MAPDL 2024 R1 launcher and use the working shared-memory (SMP)
   launcher settings from the completed T250 run. Choose initial job name
   **B4launch125**, distinct from the reserved output names T125C and T125T.
   The macro does not set the core allocation. No new multicore speed-up has
   been measured or assumed.
2. In that new session, run:

```apdl
/INPUT,run_T125_only,mac
```

3. Wait for `B4_T125_EXPORTS_READY_FOR_REVIEW` and return from input processing.
   An earlier solution-complete dialog is not the final export marker.
4. Exit normally before zipping the compact exports. Keep native RST/DB files
   locally. Retain all `T125T_*.csv`, `T125C_*.csv`, solver `.out`, `.err`, `.log`,
   launcher transcript, `T125_progress.txt`, `t125_manifest.json` and
   `source_contract.json`. Input files and their hashes stay in the prepared
   folder. Return the compact ZIP for review; no new animation export is needed.

The wrapper reports any missing input or existing output by name. If the folder
was already used, preserve it and extract another fresh copy. Do not delete
locks or override an active case. An exports-ready marker establishes presence
of the expected files, not that their numerical contents meet the screens.

## What changes

| Item | Completed T250 | Prepared T125 |
| --- | --- | --- |
| Structural timestep | 0.00025 s | 0.000125 s |
| Dynamic steps | 4000 | 8000 |
| Physical duration | 1 s | 1 s |
| Expected native result sets | 4002 | 8002 |
| Expected history rows | 4001 | 8001 |
| Cold/transient output names | T250C / T250T | T125C / T125T |
| Case number in exports | 20 | 125 |

The 0.001 s initialization offset is unchanged: the final solver time is
1.001 s. The same model, full Newmark solver, two-substep static initialization,
Rayleigh damping, boundary conditions, 400-cell hydraulic loads and every-step
output requests are retained. `T125T_tables.mac` is byte-identical to the
original table macro and intentionally reads the unchanged `T250T_B*.csv`
force files. Those names do not cause the T250 solver to run.

The archive is file preparation from the immutable evidence commit
`a095c4264eee5e1af3639da7507e2cee14b89d54`, folder
`results/incoming/stage4/t250_parallel01`. Every one of its 13 computational
source files is checked against the existing input contract before copying.
The original inputs remain in `source_inputs`; the preparation manifest lists
the exact assignment changes and source/runtime hashes. Optional audit files
are copied by the local preparer when available, but are not solver inputs.

This run has twice as many dynamic steps as T250. Runtime depends on the host
and output I/O; no 30-minute finish or numerical pass is promised. It does not
launch any other case. Continue presentation analysis while it runs.

## Reproduce the preparation on Arch

The supplied ZIP is sufficient for the Citrix route. To reproduce it from the
existing evidence worktree instead, run the file-only preparer:

```sh
cd "$HOME/Projects/mech0074-lng-water-hammer"
git switch Helios-MEOW/data-visualisation
git pull --ff-only
python3 scripts/stage4/prepare_t125.py \
  --prepared-dir ../mech0074-stage4-evidence/results/incoming/stage4/t250_parallel01 \
  --output-dir "$HOME/Desktop/b4t12501"
```

The destination must not already exist. Copy the prepared folder to Citrix and
follow the native instructions above. The preparer uses the Python standard
library only and does not recompute hydraulics, inspect response values or
start ANSYS. Do not edit the original T250 evidence to make a hash check pass.

## Acceptance after the owner run

Review solver completion, initialization, clocks and exported rows, then pin
the new input/output hashes and compare T250/T125 on their native common times.
Retain the declared peak, waveform and small-signal absolute screens. The T125
result is a new computed comparison, not an exact reference. Refining structural
integration does not correct the single-phase hydraulic model's pressure/phase
limitations, which remain explicit in the report and presentation captions.
