# Partial thermal verification exports: Zero and linear mesh series

Twenty CSV files supplied by the owner on 27 November 2026 are retained byte-for-byte. [received-manifest.json](received-manifest.json) records filenames, SHA-256 hashes, sizes, row counts and the remaining evidence gaps. This is a partial export review; no full-suite pass is recorded.

Read [linear-mesh-review.tex](../../../../docs/part-b/stage-4/linear-mesh-review.tex) for the scientific observations and response comparisons, and [verification.md](../../../../docs/part-b/stage-4/verification.md) for the owner-run workflow and criteria.

| Case | Displacement rows | Rotation rows | Anchor rows | Beam/end-slot rows | Metadata rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero | 97 | 97 | 2 | 192 | 29 |
| L16 | 97 | 97 | 2 | 192 | 29 |
| L32 | 193 | 193 | 2 | 384 | 29 |
| L64 | 385 | 385 | 2 | 768 | 29 |

All files have the expected data-row counts. File inspection confirms zero printed response fields for Zero, zero terminal motions for the cooled linear cases and zero out-of-plane displacement/rotation components. The metadata identify the requested mesh/temperature values and corrected saved-result fields. This review does not substitute for the complete checker, solver logs or native-file checks.

The scientific note reports top-midpoint displacement and anchor reactions from their corresponding rows and first-element nominal stresses. It does not label that selected element's stresses as a verified global maximum/minimum or assert an uninspected maximum nodal displacement. The full checker must evaluate those quantities.

The four L16 response CSVs exactly match the earlier selected B4Cool response bytes; the manifest records this comparison. Matching values do not independently establish that a fresh run was performed. The anticipated source revision is `e7916ebefe437d59a0dcdfb04ca4583711037fa2`, but the executed input snapshots were not supplied and their hashes have not been verified.

Still required for the complete review:

- Five CSVs each for BFree, BFixed, C16, C32 and C64.
- The current run's `*_solver.out` and `.err` files.
- Executed `run_verification.mac`, `b4_verify_case.mac` and `cases.json`.
- `verification_report.json` and `verification_comparisons.csv`, if the owner has run the checker.

Keep the native files in the owner's full run directory. The older BFree logs in verification-01 belong to the earlier stopped attempt and are not reused as current completion evidence. No assistant solver run, numerical checker, regression test, plot/render or document build was executed for this record.
