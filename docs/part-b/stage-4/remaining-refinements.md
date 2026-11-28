# Run H800 and T250 independently after M64

The owner is letting M64 finish. This route changes the launch configuration to four-core shared-memory parallelism (SMP), with separate entry macros for the two remaining cases. It does not change the numerical solver formulation. It is a proposed acceleration route: no multicore speedup has yet been measured.

## Leave M64 undisturbed

If the current run uses `run_refinements.mac`, it will attempt H800 immediately after all four M64 response CSVs exist. **Only while M64 is still the active case**, rename the unused `run_H800.mac` and `run_T250.mac` files in that folder to `run_H800.mac.hold` and `run_T250.mac.hold`, using File Explorer with filename extensions visible. Do not rename files if that next case has already started. Do not edit the running wrapper, M64 files or shared macros.

The expected later missing-H800-input message prevents the next case being opened. The existing wrapper then records H800 incomplete because its exports are absent. `STARTED_H800` in the progress file means an attempted call, not proof that H800 ran. This deliberate stop does not invalidate M64: verify `M64T_History.csv`, `M64T_Anchors.csv`, `M64T_BendMotion.csv` and `M64T_RunStatus.csv`, and review M64 logs separately. Wait for complete return from input processing, then exit normally. Preserve the entire M64 folder and native results.

## Stage two fresh folders

In Citrix File Explorer, open `%LOCALAPPDATA%` and create `MECH0074\h800_smp4_01` and `MECH0074\t250_smp4_01`. These are local to the Windows solver host, not your Arch computer or the redirected N: drive. Keep durable copies after each case completes, because the Citrix profile may be temporary.

Each folder needs **13 unchanged computational inputs**, copied from the original prepared run:

| Inputs | H800 folder | T250 folder |
| --- | --- | --- |
| Three shared macros | `b4_dynamic_cold.mac`, `b4_full_transient.mac`, `b4_transient_export.mac` | Same three |
| Original driver | `run_H800.mac` | `run_T250.mac` |
| Force table macro | `H800T_tables.mac` | `T250T_tables.mac` |
| Eight force CSVs | `H800T_B1X.csv` through `H800T_B4Y.csv` (B1–B4, X and Y) | Corresponding `T250T_` files |

If copying a held driver, restore its original `.mac` filename in the **new folder only**. Do not copy old outputs, databases, result files or locks. Also retain `study_manifest.json`, `modal_preflight.json`, and the matching `*_Pressure.csv` and `*_ModalForcing.csv` as audit files. The expected computational hashes remain those in [refinement-input-contract.json](../../../models/ansys/transient/refinement-input-contract.json).

Add [run_H800_only.mac](../../../models/ansys/transient/run_H800_only.mac) to the H800 folder and [run_T250_only.mac](../../../models/ansys/transient/run_T250_only.mac) to the T250 folder. These wrappers check required file presence and common existing output names, then call the original driver unchanged. They do not compute hashes or assert scientific acceptance.

## Launch each through the 2024 R1 Product Launcher

After M64 has finished, launch **one case at a time**:

1. Select a fresh working folder from the two above.
2. Use a unique initial job name such as `H8S401` or `T25S401`, not the case's reserved `H800C/H800T/T250C/T250T` names.
3. On **High Performance Computing Setup**, select **Shared-Memory Parallel (SMP)** and **4 cores**, within the allocated host resources and available licence. If the host allows fewer, use that allocation. Keep the startup transcript to establish the effective setting.
4. For H800 enter:

```apdl
/INPUT,run_H800_only,mac
```

For T250, in its own fresh session/folder, enter:

```apdl
/INPUT,run_T250_only,mac
```

The corresponding command-line flags are `-smp -np 4`. Setting these is a launch operation; the wrapper cannot convert an already running one-core session. Four-core SMP uses threads in one process, unlike the earlier four-process INTELMPI attempts [1]. Do not switch back to DMP as part of this change.

No separate benchmark is required before these full cases. During each production run, note wall-clock time over a block of 100 completed dynamic steps, after initialization, and compare with later blocks. This provides an evolving estimate without another simulation. Cold setup, export time and shared-host contention still affect completion time. Do not infer a fourfold gain from selecting four cores. B32 has only 3,450 equations; Ansys explicitly warns that small models with many steps may scale poorly [2].

Keep the session open until `B4_H800_EXPORTS_READY_FOR_REVIEW` or `B4_T250_EXPORTS_READY_FOR_REVIEW` and full input return. An early solution-complete dialog is not the final export marker. Each wrapper runs only its named case. Exit normally before packaging files.

## What remains comparable

| Setting | H800 | T250 |
| --- | --- | --- |
| Structural mesh | B32 mesh | B32 mesh |
| Hydraulic cells | 800 | 400 |
| Structural step | 0.0005 s | 0.00025 s |
| Duration / dynamic steps | 1 s / 2000 | 1 s / 4000 |
| Expected result sets / history rows | 2002 / 2001 | 4002 / 4001 |

The original full transient Newmark integration, material properties, pressure tables, supports, damping, PIPE288 section quadrature and every-step result output are preserved. The two cases are independent once the common prepared inputs exist. Running them simultaneously is an optional throughput change only when separate solver licences and sufficient allocated cores/RAM are confirmed; two four-core jobs need capacity for both. Sequential SMP4 is the default.

Modal superposition could reduce future linear transient costs, but adopting it here would require modal truncation and stress/reaction recovery checks against the full transient reference. Changing algorithms now would mix solver approximation with the hydraulic/time-step comparisons. No such solver replacement is included.

Return the same compact CSV/log/error/input evidence requested in [refinement-run.md](refinement-run.md), including the startup transcript and each `*_only_progress.txt`. Keep `.rst` and `.db` for later animations. Treat all response values as formal single-phase model results; refinement does not resolve the previously recorded nonpositive-pressure limitation.

## Verification and sources

These wrappers were inspected as source only. The assistant has run no ANSYS job, numerical analysis, test or benchmark. Their successful execution and any speed gain remain to be established on the owner's host.

1. Ansys, *Activating Parallel Processing in a Shared-Memory Architecture*, 2024 R2: https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/Hlp_G_ADVPARA_1.html
2. Ansys, *SMP Troubleshooting*, 2024 R2: https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/smptrouble.html

The accessible official reference is 2024 R2; the observed installed solver is 2024 R1. Retain its startup output to confirm the actual mode and core count.
