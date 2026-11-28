# Z0-only retry after the interrupted four-process run

The [received b4trans03 record](../../../results/selected/stage4/transient-03-interrupted/README.md) reaches transient substep 166/200. The table guard passes; the cold solve completes. Main and worker logs contain no recorded error but end before transient completion, so there is no zero-control acceptance. The owner reported closing the application while workers remained active. The exact event that first halted progress is not established.

Retry the same 200-step Z0 control in a fresh local-profile directory with **one core and shared-memory mode**, using a batch launch. This changes execution conditions, not physics, mesh, output cadence or acceptance tolerances. It is a diagnostic comparison, not proof that either distributed processing or storage caused the interruption. Keep the earlier run unchanged.

The solver reports 3,450 equations, a sparse in-core solve and about 4.79 MB of solver-specific in-core requirement. This does not measure total application RAM. It provides no basis for diagnosing an out-of-core memory failure. Ansys notes that small models with many time steps can obtain little benefit from parallel processing, and that distributed processes maintain separate files, increasing I/O demands. Sources: [parallel troubleshooting](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/Hlp_G_ADVPARA_4.html), [I/O guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_per/perioansys.html), [Product Launcher](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_ope/launcherhelp.html).

## Prepare without recomputing hydraulics

The supplied [stage_z0_retry.ps1](../../../models/ansys/transient/stage_z0_retry.ps1) runs in Windows PowerShell. Copy that script into the Citrix desktop, then run:

```powershell
& 'N:\Desktop\stage_z0_retry.ps1'
```

It defaults to source `N:\Desktop\b4trans03` and destination `$env:LOCALAPPDATA\MECH0074\b4z004`. Override `-SourceDirectory` or `-OutputDirectory` only if those locations differ. It verifies each input against the original preparation manifest, copies prepared inputs only, checks the copies, preserves the original manifest and writes a separate retry record. It rejects an existing destination. It does not copy partial result files or lock files, modify the source run, start ANSYS or repeat modal/hydraulic calculations.

The new `run_z0_only.mac` calls the existing `run_Z0.mac`, prints `B4_Z0_ONLY_PASS` or `B4_Z0_ONLY_REVIEW_REQUIRED`, and exits normally. It never calls `run_remaining.mac`.

## Launch in the UCL Windows session

Open **Mechanical APDL Product Launcher 2024 R1** and select the same licensed mechanical product as before. Configure:

| Setting | Value |
| --- | --- |
| Simulation environment | Ansys Batch |
| Working directory | Exact destination printed by the staging script |
| Job name | B4z004 |
| Input file | run_z0_only.mac in that directory |
| Output file | retry_launcher.out in that directory |
| Parallel mode | Shared-memory (SMP); distributed computing disabled |
| CPU cores | 1 |
| GPU acceleration | Disabled |

Record the wall-clock start and finish times. Use the Product Launcher's Run button. Watch `Z0T_solver.out` for step progress; an unresponsive graphical window alone is not evidence of a frozen solver. Keep the application/session open while the job is running. If progress stops again, collect the latest log text and process activity before closing it. A generic worker-completed footer is not the acceptance criterion.

The normal end must include the native transient export marker and a `Z0T_RunStatus.csv`. Inspect its `zero_surge_control_pass` value and the logs. If the case finishes, native closing is handled by the wrapper. If a fatal interruption prevents the wrapper from reaching its end, do not assume handles have closed.

## Return evidence and retain native files

After normal job termination, package the local-profile folder using its copied exporter. Replace the path below with the path printed earlier if different:

```powershell
$b4Retry = Join-Path $env:LOCALAPPDATA 'MECH0074\b4z004'
& (Join-Path $b4Retry 'pack_exports.ps1')
```

Upload the archive named in its `Prepared` message. Preserve the **entire** retry directory, including native `.rst` files, on `N:` before logging off, because local session storage may not persist. For a new destination:

```powershell
if (Test-Path -LiteralPath 'N:\Desktop\b4z004') { throw 'Preserve the existing destination; choose a new name.' }
Copy-Item -LiteralPath $b4Retry -Destination 'N:\Desktop\b4z004' -Recurse
```

Only after inspecting the zero-control outputs and observed wall time should the main response batch be scheduled. No performance speedup, zero-control pass or corrected export is claimed in advance. This staging helper was source-reviewed only; the assistant has not executed PowerShell preparation, tests or solver jobs.
