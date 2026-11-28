# MAPDL runtime and multicore execution

## Why one core was selected

One-core SMP was a recovery baseline after interrupted four-process distributed runs. Those attempts also used a different working location, so their failure did not isolate MPI, storage, core count or GUI interaction as the cause. [The interrupted-run record](../../../results/selected/stage4/transient-03-interrupted/README.md) explicitly leaves the cause unknown. Subsequent successful runs establish completion, not that one core is optimal.

**SMP can use more than one core.** SMP shares one process's memory across threads; DMP uses separate processes. A four-core SMP trial is not a return to the earlier four-process INTELMPI configuration. The current recommendation is to compare 1, 2 and 4 SMP cores on identical short inputs, then use the fastest reliable setting for future cases.

Do not interrupt or modify the current solve merely to test this. A launch setting is not a live acceleration switch for a running SOLVE. Preserve completed work and change settings at a clean case/session boundary. Do not run the benchmark concurrently with the production job on the same host; contention would invalidate timing and could slow both.

## What the available log establishes

The received [B32 transcript](../../../results/selected/stage4/transient-b32-01/B32T_solver.out) reports:

| Native record | Observation |
| --- | --- |
| Structural model | 192 PIPE288 elements; 3,450 equations including cubic internal nodes |
| Sparse solver | In-core; solver-specific requirement 4.019 MB (not total process RAM) |
| Static initialization completion | CP 13.547, clock 13:17:53 |
| Dynamic completion | CP 3311.641, clock 14:13:05 |
| End of POST1 export | CP 3366.422 |

The roughly 55-minute interval is mostly inside the transient SOLVE, rather than the final CSV export. CPU counters rise by approximately the elapsed interval, so this record does not point to a simple disk-wait-only explanation. A current host profile is still needed to identify the dominant cost.

The macros store nodal solution, reactions, nodal loads, element miscellaneous results, velocity and acceleration at every step. PIPE288 uses 32 circumferential and 5 through-wall section points. Repeated element-result work and output are plausible costs; this is a hypothesis, not a measured timing breakdown. Ansys warns that small systems with many time steps can scale poorly even when their total runtime is long [1,2]. More memory is unlikely to accelerate an already in-core 4 MB matrix solve.

## Prepare a controlled short trial

The owner can stage three copies from the original prepared B32 inputs:

```bash
python -m scripts.stage4.prepare_smp_benchmark --prepared-dir /absolute/path/to/b4trans03 --output-dir /absolute/path/to/new-smp-benchmark
```

This new staging utility only copies files and adjusts the benchmark duration/step count. It does not calculate pressure, launch ANSYS or run a numerical checker. It verifies all 13 computational source hashes against the existing B32 input contract, refuses an existing destination, and creates `smp1`, `smp2`, `smp4`. All three have identical computational inputs: 0.1 s, 200 steps, original forces, mesh, damping and output settings. Their manifests record the deliberate difference from the one-second production case. This utility is source-reviewed, not owner-executed yet.

Run each sequentially in a fresh MAPDL 2024 R1 session on the same host, with its own working folder and a unique initial job name:

1. Mechanical APDL Product Launcher → **High Performance Computing Setup**.
2. Select **Shared-Memory Parallel (SMP)**.
3. Set **1**, **2** or **4** cores to match the folder, within the host allocation and available licence.
4. Enter `/INPUT,run_benchmark,mac`.
5. Wait for complete exports and normal return; record wall time separately for cold setup, dynamic SOLVE and export. Retain startup output, native outputs, errors and the benchmark manifest.
6. Exit normally before the next trial.

The equivalent launch flags are `-smp -np 4`, not DMP/INTELMPI. The nearby 2024 R2 official documentation describes these controls [3]; confirm the actual 2024 R1 startup banner. Do not infer this host's available cores from the physical laptop: Citrix runs the solver on the UCL Windows host. Extra-core licence/host availability must be established there.

Do not use benchmark files as replacement production results, even though their native prefixes remain B32C/B32T within isolated folders. Review completion, equal result counts and response agreement over the common 0.1 s interval. State a small absolute scale for quantities near zero. Do not accept a speedup by silently relaxing numerical tolerances.

Measure wall-clock speedup as `S(p)=T(1)/T(p)`. If 4 cores are no faster than 2, use 2. A short result is indicative; confirm the next full case. If changing launch mode has no useful effect, inspect element-result/output time and host CPU/disk activity rather than requesting ever more cores. The benchmark is expected to take minutes, not instantaneously finish; no measured speedup is available yet.

## Other changes, in priority order

| Change | Benefit to investigate | Required care |
| --- | --- | --- |
| Solver-host local working disk | Avoid network/redirection overhead | Keep current folder unchanged during solve; back up complete results afterwards |
| SMP 2–4 cores | Parallel element/solver work | Benchmark with unchanged mathematical inputs |
| Native batch mode | Avoid interactive interruptions | Separate launch-route validation; PyMAPDL alone does not accelerate the solver |
| Output reduction | Less result calculation/storage | Audit exporters and animation needs first; keep every-step accuracy checks and compare results |
| Section quadrature reduction | Less PIPE288 section work | Separate formulation/quadrature study; never silently reduce NCIRC/NWALL |
| Modal superposition / reduced model | Potential large speed gain for linear systems | New verified implementation, modal truncation/residual treatment and reaction/stress recovery checks |
| Independent case concurrency | Better batch throughput | Only with spare host resources/licences, isolated folders and no oversubscription |

The production source, refinement wrapper and input hashes remain unchanged by this documentation increment. Do not increase the structural step, coarsen M64 or shorten T250 to obtain a faster result: that would remove the checks they were designed to provide.

## Sources and applicability

These are official implementation references, rather than peer-reviewed performance guarantees. Our solver is 2024 R1; accessible command documentation below is 2024 R2. Host-specific timings come from the retained native B32 record.

1. Ansys. Using Shared-Memory Parallel Processing, 2024 R2. https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/advpara.html
2. Ansys. SMP troubleshooting: small systems, unsupported parallel operations and I/O. https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/smptrouble.html
3. Ansys. Activating SMP and specifying CPU cores. https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_dan/Hlp_G_ADVPARA_1.html
4. PyMAPDL. Launching MAPDL locally or connecting to a running instance. https://mapdl.docs.pyansys.com/version/stable/getting_started/launcher.html
