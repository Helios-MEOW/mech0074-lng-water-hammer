# Run independent Stage 4 refinements concurrently

H800 and T250 are independent full-transient cases once the common baseline checks and their prepared inputs are available. Neither case reads the other's results. Use separate MAPDL sessions and separate working folders. Concurrent execution changes scheduling, not the numerical formulation.

Current owner workflow: M64 has completed, H800 is running in the original sequential session, and T250 will be launched separately if another solver licence and spare host resources are available. No concurrent performance measurement has yet been made.

## Launch T250 while H800 continues

1. Leave the running H800 session and its active inputs unchanged. If T250 has not started, enable filename extensions in Citrix File Explorer and rename the unused `run_T250.mac` in the original run folder to `run_T250.mac.hold`. Keep it held in that original folder. This prevents `run_refinements.mac` from launching a duplicate T250 after H800 finishes. Do not edit the running wrapper or shared macros. If T250 has already started there, do not launch another copy.
2. In Citrix File Explorer, enter `%LOCALAPPDATA%` and create `MECH0074\t250_parallel01`. This is a fresh folder on the Windows solver host, not the Arch machine. Copy the 13 computational inputs listed below from the prepared run. Copy the held driver and restore its name to `run_T250.mac` in this NEW folder only.
3. Add [run_T250_only.mac](../../../models/ansys/transient/run_T250_only.mac) to the new folder. Keep the original inputs unchanged; do not copy result files, databases, locks or the sequential wrapper.
4. Open a second **Mechanical APDL Product Launcher 2024 R1** in Citrix. Choose the same available solver product as the current run. Set its working directory to the new folder's expanded absolute path and initial job name to `T25P01`. Do not use the reserved `T250C` or `T250T` names for the initial session.
5. Under High Performance Computing Setup, select **Shared-Memory Parallel (SMP), 1 core** for the additional session as an initial resource budget. This is a proposed scheduling choice, not a measured optimum. Check CPU/RAM headroom in the Windows host's Task Manager and stay within the allocated host resources. An idle logical processor alone does not prove an additional physical-core allocation. Do not increase both sessions to four cores without capacity for the total. Retain the new session's startup transcript.
6. Launch the new session. A separate simultaneous solver checkout must be available. If checkout is denied, preserve the prepared folder and leave H800 running; do not release H800's licence to force concurrency. The new session is independent of the existing Workbench/MAPDL session.
7. In the NEW T250 MAPDL window, enter:

```apdl
/INPUT,run_T250_only,mac
```

The existing driver runs T250's own cold initialization and then its 4,000-step full transient. No modal approximation, coarser step or result thinning is introduced. The macro does not start H800 or any other case.

While both sessions run, compare wall-clock times for blocks of 100 completed dynamic steps, including H800's rate before and after T250 starts. CPU time is not elapsed time, especially across sessions. If resource contention reduces throughput, revise scheduling for subsequent cases instead of assuming that more simultaneous jobs must be faster. Do not close a busy GUI to stop a solve.

The expected missing-input message in the ORIGINAL session, when it eventually attempts the held T250 driver, does not invalidate H800. Its sequential progress file may say `INCOMPLETE_T250`; assess H800's own completed exports and logs separately. The new T250 session has its own `T250_only_progress.txt`.

## Exact files for the new folder

| Inputs | T250 folder |
| --- | --- |
| Three shared macros | `b4_dynamic_cold.mac`, `b4_full_transient.mac`, `b4_transient_export.mac` |
| Original driver | `run_T250.mac` (restore this name only in the new folder) |
| Force table macro | `T250T_tables.mac` |
| Eight force CSVs | `T250T_B1X.csv`, `T250T_B1Y.csv`, `T250T_B2X.csv`, `T250T_B2Y.csv`, `T250T_B3X.csv`, `T250T_B3Y.csv`, `T250T_B4X.csv`, `T250T_B4Y.csv` |

Also retain `study_manifest.json`, `modal_preflight.json`, `T250T_Pressure.csv` and `T250T_ModalForcing.csv` as audit files. The computational input hashes remain those in [refinement-input-contract.json](../../../models/ansys/transient/refinement-input-contract.json). The independent wrapper checks file presence and common existing outputs; it does not compute hashes or establish scientific acceptance.

Do not copy the entire live run folder: it contains growing, potentially locked outputs and the multi-case wrapper. Native results can become large. Keep adequate free space and copy the completed folder to durable owner storage after normal exit, because a Citrix local profile may be temporary.

## Completion and timing

Keep the new session open until `B4_T250_EXPORTS_READY_FOR_REVIEW` and full return from input processing. An early solution-complete dialog is not the final export marker. Exit normally before packaging the completed case. Preserve native `.rst` and `.db` files for later animations.

Return the compact CSV/log/error/input evidence described in [refinement-run.md](refinement-run.md), plus the startup transcript and `T250_only_progress.txt`. Record that the run overlapped H800 and the selected core count, working directory, start/end times and input provenance. Preserve the original folder's progress file without treating its deliberate missing-T250 message as failure of the separately executed case.

If H800 and T250 would take about one and two hours separately, concurrency could reduce the combined elapsed time towards two hours from a simultaneous start. That is a conditional estimate, not a measured runtime: shared CPU, memory, disk and licence constraints can change it.

## Numerical settings remain unchanged

| Setting | H800 | T250 |
| --- | --- | --- |
| Structural mesh | B32: 192 pipe elements | B32: 192 pipe elements |
| Hydraulic cells | 800 | 400 |
| Structural step | 0.0005 s | 0.00025 s |
| Duration / dynamic steps | 1 s / 2000 | 1 s / 4000 |
| Expected result sets / history rows | 2002 / 2001 | 4002 / 4001 |

The original full transient Newmark integration, material properties, pressure tables, supports, damping, PIPE288 section quadrature and every-step result output are preserved. All response values remain formal single-phase model results; numerical refinement does not resolve the recorded nonpositive-pressure limitation.

## Scheduling subsequent studies

After a shared prerequisite passes, prefer concurrent independent cases within the available solver checkouts and allocated CPU/RAM/I/O capacity. Use one isolated folder and one independent entry macro per case, with distinct initial job names and immutable input copies. H800 can similarly be launched with [run_H800_only.mac](../../../models/ansys/transient/run_H800_only.mac) in its own folder; choose its core count in the launcher, not from the wrapper's historical four-core comment.

Keep dependent work ordered: cold-state verification precedes dependent modal/transient acceptance, and reduced-order candidates require comparison with the full reference before substitution. A case's cold initialization and transient solve remain ordered within its own session. Running cases concurrently does not remove any numerical acceptance checks.

Do not start the complete sequential `run_refinements.mac` in a second session alongside cases it would repeat. The modal-acceleration branch is a separate, unvalidated candidate; it is not required for this concurrent full-solver workflow.

## Source review and references

Only launch documentation and a wrapper comment changed for this workflow. No ANSYS job, numerical checker, benchmark or test was executed by the assistant. Concurrent execution, licence availability and wall-clock benefit remain to be confirmed on the owner's Windows host.

Official software documentation is the appropriate source for launcher and licensing behaviour. The accessible references below are 2024 R2; the installed solver is 2024 R1, so preserve its actual startup settings.

1. Ansys, *Mechanical APDL Product Launcher*: https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_ope/launcherhelp.html
2. Ansys, *Activating Parallel Processing in a Shared-Memory Architecture*: https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/Hlp_G_ADVPARA_1.html
3. Ansys, *SMP Troubleshooting* (oversubscription, small models and I/O): https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/smptrouble.html
4. Ansys, *Ansys Workbench Licensing Methods* (concurrent solves require separate checkouts; MAPDL retains its checkout): https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/licensing/alic_wblicmethods.html
