# First full-loop PIPE288 exports

Received on 27 November 2026 as `PX32_LoadBalance.zip`. Despite its name, the archive contains **all 40 CSVs**: ten for each of PT32, PG32, PP32 and PX32. Every CSV is retained byte-for-byte. [The receipt](archive-receipt.json) records archive/member hashes, sizes and row counts.

The archive contains no solver transcripts, error files, executed macros, source-identity records or native databases/results. The candidate inputs were supplied at commit `988034e5dcc3c6e8c0c4816e151a66725b29d6d0`; exact execution-time input identity and this run's solver release are not independently established by the archive. No repeat solve is requested solely for these omissions.

## Observations from the supplied data

| Case | Force residual norm, N | Moment residual norm, N m | Exported screens |
| --- | ---: | ---: | --- |
| PT32 | 0.00182512 | 0.0149415 | Both report pass |
| PG32 | 0.144915 | 1.01710 | Both report pass |
| PP32 | 0.0000189298 | 0.000149475 | Both report pass |
| PX32 | 0.0000189298 | 0.000149475 | Both report pass |

All four metadata files report one readable load-step 1/substep 1 result at coordinate 1 and raw `CNVG=0`. This is consistent with the export guard used in earlier owner runs, but is not a substitute for a completed-step solver transcript.

The PP32/PX32 displacement, rotation, wall-force/bending, shear/torsion and section-stress files are **byte-identical**. Their anchor-force differences agree with the exported terminal corrections in the inspected rows; anchor couples are unchanged. This directly supports the terminal-convention prediction for these exports.

Selected thermal/gravity responses and the pressure/thermal relation are consistent in the inspected rows. [The LaTeX review](../../../../docs/part-b/stage-4/loop-pressure-result-review.tex) gives the values and scope. A full pass of every declared paired numerical screen has not yet been established.

## Complete the review locally

From the repository root, run the prepared tests and exported-data checker:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_loop_pressure.py'
python3 -m scripts.stage4.check_loop_pressure
```

No ANSYS solve is launched. The default inputs are these retained CSVs and the retained C32/G32 reference exports. Reports receive a new timestamped path under `runs/stage4/loop-pressure-review/`; the original CSVs are never edited. The checker and eight tests were source-reviewed and syntax-parsed only, not executed by the assistant.

The numerical tolerances are those declared in [the original case contract](../../../../models/ansys/loop-pressure/cases.json). Additional metadata, geometry, connectivity and export-reconstruction checks use explicit round-off floors; they do not replace or loosen the declared response tolerances. The checker verifies all corresponding pressure/thermal fields, all eleven selected formulation quantities, pressure-terminal identities and independent global balance. It separates numerical status from missing solver logs.

If the numerical screens pass with this archive alone, the status is `numerical_screens_pass_solver_logs_pending`. A zero exit status means the numerical screens passed with no supplied solver-log failure; it does not certify complete solver evidence. Return the generated JSON report and the test output, together with the four existing `PT32_solver.out`, `PG32_solver.out`, `PP32_solver.out` and `PX32_solver.out` files and any `.err` files.

If the full run folder is on Linux, point the checker at it using `--run-dir /your/path/b4loop01`. If only the logs are elsewhere, use `--logs-dir /your/path/b4loop01`; the CSV defaults remain unchanged. The checker records supplied evidence coverage and hashes, rather than interpreting absent files as clean. Preserve the complete native run folder locally.

Combined operating loads, pressure mesh sensitivity, bend ovalisation, prestressed modes and transient response remain outside this result record.
