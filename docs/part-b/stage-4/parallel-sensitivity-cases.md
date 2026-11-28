# Four independent Stage 4 cases

This kit starts S200, L8, D005 and D020 in four separate owner-operated MAPDL sessions. The same original full-transient solver and prepared force tables are used. Each case first builds its own cold equilibrium and then performs 2000 dynamic steps over 1 s. No case reads T250 outputs or another sensitivity case's results.

## Prepare the four folders

Extract the supplied `stage4_parallel_cases.zip` in Citrix under `%LOCALAPPDATA%\MECH0074`. It contains `stage4_parallel01` with subfolders `S200`, `L8`, `D005`, and `D020`. Use a fresh extraction path if that folder already contains run outputs.

Each subfolder already contains its independent `run_CASE_only.mac` wrapper and an exact `FILES_TO_COPY.txt` list. The ZIP contains launchers and instructions, not your owner-generated computational inputs. Copy the following 13 inputs per case from the original prepared study folder (the folder containing all `run_CASE.mac` drivers and force CSVs, originally `b4trans03`).

| Inputs | S200 example |
| --- | --- |
| Three common macros, copied into EVERY case folder | `b4_dynamic_cold.mac`, `b4_full_transient.mac`, `b4_transient_export.mac` |
| Original case driver | `run_S200.mac` |
| Case force-table macro | `S200T_tables.mac` |
| Eight force CSVs, bends 1-4, X and Y | `S200T_B1X.csv`, `S200T_B1Y.csv`, ..., `S200T_B4X.csv`, `S200T_B4Y.csv` |

Replace `S200` by `L8`, `D005`, or `D020` for that case's files. Keep filename extensions visible. The original driver and the new wrapper are TWO different files: for example, `run_S200.mac` and `run_S200_only.mac` must both exist. Restore `.mac` only on a copied driver if it was held as `.mac.hold` in its original folder.

Retain `study_manifest.json` and `modal_preflight.json` at the kit root, and each case's `CASE_T` pressure/modal-forcing audit CSVs using their actual names (for example `S200T_Pressure.csv`, `S200T_ModalForcing.csv`). The original manifest supplies input provenance and hashes. The wrappers check presence and common existing outputs, not hashes or the content of those inputs.

Do not copy the full live T250/H800 folder, old results, databases, locks, or a multi-case wrapper. Do not launch `run_remaining.mac`, `run_transient_study.mac`, or `run_refinements.mac` for this kit; those can repeat cases. Ensure no other batch is scheduled to start the same cases. In the present workflow the independent T250 wrapper launches no next case, and the completed refinement wrapper does not launch these four cases.

## Start four sessions

After H800 has fully returned from input processing, exit its completed session normally to release its solver checkout. Leave T250's active session unchanged.

For EACH row, open a separate **Mechanical APDL Product Launcher 2024 R1**, choose the same solver product as the successful runs, and set its working directory to that case folder's expanded absolute Windows path. Select **Shared-Memory Parallel (SMP), 1 core**. Do not select distributed processing. The initial job name below deliberately differs from the reserved cold/transient job names written by the driver.

| Case folder | Initial job name | Command in its own MAPDL window |
| --- | --- | --- |
| `S200` | `S2P01` | `/INPUT,run_S200_only,mac` |
| `L8` | `L8P01` | `/INPUT,run_L8_only,mac` |
| `D005` | `D5P01` | `/INPUT,run_D005_only,mac` |
| `D020` | `D2P01` | `/INPUT,run_D020_only,mac` |

Launch each case once, confirm that its cold initialization and transient start, then proceed to the next session without waiting for the preceding case to finish. Four one-core jobs request four CPU cores in total and four simultaneous solver checkouts. If T250 is still running, the workload is five simultaneous solves and five requested cores, assuming its observed SMP1 setting.

Use resources allocated on the Citrix Windows host, not the local Linux laptop. Keep enough RAM and local disk capacity for all jobs' native result files. Four available logical CPU graphs alone do not prove that four physical cores are allocated to this user. A second successful solve demonstrates two available checkouts at that time, not that five will be available.

If a later session cannot obtain a solver licence, keep earlier solves running and leave that case's prepared folder queued for the next free checkout. Do not change licence configuration or release an active solve's licence. Do not close a busy GUI to interrupt its solver. Starting four jobs does not guarantee a fourfold throughput gain; compare each case's elapsed time per 100 completed dynamic steps and note concurrent workloads.

## Case definitions

| Case | Change from B32 | Structural step | Duration |
| --- | --- | --- | --- |
| S200 | Closure time 0.02 to 0.20 s | 0.0005 s | 1 s |
| L8 | Legs 6 to 8 m; updated hydraulic stations and own modal damping calibration | 0.0005 s | 1 s |
| D005 | Rayleigh target damping 1% to 0.5% | 0.0005 s | 1 s |
| D020 | Rayleigh target damping 1% to 2% | 0.0005 s | 1 s |

Rayleigh targets apply at the two calibration modes; damping is not uniform across all frequencies. L8 is a combined geometry-and-load-stationing study, not a fixed-load geometry-only comparison. Each driver retains its original mesh and inputs; this kit does not generate a new time step, material model, damping law or pressure history.

T250 is not an execution prerequisite. Its time-step comparison and the remaining history checks are acceptance prerequisites: if they fail, appropriate cases may need finer resolution. Geometry/closure changes may also require their own targeted numerical checks. Starting now accepts that possible rerun cost; it does not pre-accept the results. All complete-record responses retain the illustrative single-phase model's stated physical limitations.

## Completion and return files

Each session must reach its own marker:

```text
B4_S200_EXPORTS_READY_FOR_REVIEW
B4_L8_EXPORTS_READY_FOR_REVIEW
B4_D005_EXPORTS_READY_FOR_REVIEW
B4_D020_EXPORTS_READY_FOR_REVIEW
```

These markers confirm that the four named response CSVs exist after the driver returns. They do not replace solver-log review or numerical acceptance. Expected exports per case are 2002 native result sets, 2001 history rows, 4002 anchor rows and 8004 bend-motion rows.

For each case, retain the complete input snapshot and native `.rst`/`.db` results. After normal solver exit, return the four `CASET_*.csv` response files (`History`, `Anchors`, `BendMotion`, `RunStatus`), cold-state CSVs, cold/transient solver output, all `.err` files, startup transcript and `CASE_only_progress.txt`. Zip the four completed case folders' compact evidence together, excluding large native results. Do not archive files still being written by active sessions.

Keep completed native results and evidence in durable owner storage after the local run; Citrix local profiles can be temporary. Record actual start/end times, core settings, concurrent jobs and the repository revision used for the launchers.

## Source review

Wrappers are case-name substitutions of the existing independent T250 wrapper. They require the original 13 inputs and refuse commonly named existing case outputs or a prior progress marker. A failed missing-input check does not create a progress marker; add the named missing files and retry in the same new session.

The wrappers and packaging were inspected as source. No ANSYS simulation, numerical checker, test suite, benchmark, plot or document build was executed by the assistant. Package input availability and simultaneous solver capacity must be established on the owner's host.

See [the transient derivation](transient-study.tex) and [the refinement acceptance guide](refinement-run.md) for the mathematical model and numerical checks.

Official software documentation for the launcher, SMP and concurrent licensing (accessible 2024 R2 references; observed installation is 2024 R1):

- https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_ope/launcherhelp.html
- https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/smptrouble.html
- https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/licensing/alic_wblicmethods.html
