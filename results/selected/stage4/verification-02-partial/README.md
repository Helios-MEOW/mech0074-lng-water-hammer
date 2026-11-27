# Thermal verification exports: all nine cases

All 45 CSV files supplied by the owner on 27 November 2026 are retained byte-for-byte. [received-manifest.json](received-manifest.json) records filenames, SHA-256 hashes, sizes, row counts and the remaining evidence gaps. CSV coverage is complete. The directory retains its `partial` name because current-run logs, executed input snapshots and the full checker report remain outstanding; no full-suite pass is recorded.

Read [thermal-verification-review.tex](../../../../docs/part-b/stage-4/thermal-verification-review.tex) for the analytical bar comparisons and linear/cubic loop observations. The earlier [linear-mesh-review.tex](../../../../docs/part-b/stage-4/linear-mesh-review.tex) records the initial four-case review. [verification.md](../../../../docs/part-b/stage-4/verification.md) provides the owner-run workflow and criteria.

| Case | Displacement rows | Rotation rows | Anchor rows | Beam/end-slot rows | Metadata rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| BFree | 13 | 13 | 1 | 24 | 29 |
| BFixed | 13 | 13 | 2 | 24 | 29 |
| Zero | 97 | 97 | 2 | 192 | 29 |
| L16 | 97 | 97 | 2 | 192 | 29 |
| L32 | 193 | 193 | 2 | 384 | 29 |
| L64 | 385 | 385 | 2 | 768 | 29 |
| C16 | 97 | 97 | 2 | 192 | 29 |
| C32 | 193 | 193 | 2 | 384 | 29 |
| C64 | 385 | 385 | 2 | 768 | 29 |

All files have the expected data-row counts. The bar responses agree with their analytical limits at the documented precision; the restrained-bar comparison accounts for the difference between the ideal annulus area used in nominal CSV stresses and the discretised FE section area. Zero has zero printed response fields. Both anchors have zero motions in every loop case, with zero out-of-plane displacement/rotation components. The metadata identify the requested mesh/temperature values and corrected saved-result fields. This review does not substitute for the complete checker, solver logs or native-file checks.

The scientific notes report top-midpoint displacement and anchor reactions from their corresponding rows and first-element nominal stresses. The tracked displacement and anchor force/moment satisfy the declared mesh-change screen in both interpolation families and in the finest linear/cubic comparison. These observations do not label the selected element's stresses as a verified global maximum/minimum or assert an uninspected maximum nodal displacement. The full checker must evaluate those quantities together with whole-field symmetry and force/moment residuals.

The four L16 response CSVs exactly match the earlier selected B4Cool response bytes; the manifest records this comparison. Matching values do not independently establish that a fresh run was performed. The anticipated source revision is `e7916ebefe437d59a0dcdfb04ca4583711037fa2`, but the executed input snapshots were not supplied and their hashes have not been verified.

Still required for the complete review:

- The current run's `*_solver.out` and `.err` files.
- Executed `run_verification.mac`, `b4_verify_case.mac` and `cases.json`.
- `verification_report.json` and `verification_comparisons.csv`, if the owner has run the checker.

Keep the native files in the owner's full run directory. The older BFree logs in verification-01 belong to the earlier stopped attempt and are not reused as current completion evidence. No assistant solver run, numerical checker, regression test, plot/render or document build was executed for this record.
