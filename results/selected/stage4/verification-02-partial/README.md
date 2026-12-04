# Thermal verification exports: all nine cases

All 45 CSV files supplied by the owner on 27 November 2026 are retained byte-for-byte. [received-manifest.json](received-manifest.json) records filenames, SHA-256 hashes, sizes, row counts and the remaining evidence gaps. CSV coverage is complete. The owner checker report is now received. The directory retains its historical `partial` name. The owner has since confirmed use of the supplied macro; raw solver/native identity review remains open. The original report is not relabelled as passed.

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

All files have the expected data-row counts. The bar responses agree with their analytical limits at the documented precision; the restrained-bar comparison accounts for the difference between the ideal annulus area used in nominal CSV stresses and the discretised FE section area. Zero has zero printed response fields. Both anchors have zero motions in every loop case, with zero out-of-plane displacement/rotation components. The metadata identify the requested mesh/temperature values and corrected saved-result fields. The owner report now supplies the complete numerical screens; raw logs and native database/result identity still require review.

The [owner checker report](verification_report_20261127T174348.json), created at 17:43:48 UTC on 27 November 2026, is preserved without modification. Its hashes match all 45 retained CSVs. It records **308 passing case checks and 42 passing comparisons**, with no case-level errors or warnings reported. These include sampled global displacement/stress extrema, whole-field symmetry and global force/moment balance. The raw current-run logs have not been independently read here.

The only reported failure is `Input snapshot hash mismatch: b4_verify_case.mac`. The [owner's directory listing](input_inventory_20261127T174159.txt) shows that macro is missing from the transferred folder; the message does not demonstrate that an existing macro was modified. The reported driver hash matches the expected contract. `cases.json` was restored from the repository after the run for postprocessing and must not be described as an original retained input. The source commit remains explicitly unknown. Preserve the `cases_recovery.txt` note in the local run directory.

The owner has confirmed that the executed shared macro was the file downloaded from this conversation. The retained repository copy matches the contract's expected SHA-256. Its absence from the transferred run folder is a recoverable packaging omission; it does not block operating-baseline preparation. This records owner-confirmed source identity, without claiming an independently retained execution-time snapshot. The macro is already retained at `models/ansys/verification/b4_verify_case.mac`, with SHA-256 `b7477209d4664cdfcd5447f3b95506b10df4c6a8e3f7393f54e64cd859af924e`. No further upload of that macro or repeat thermal solve is required. If it is restored to the run folder, record that restoration and keep any regenerated checker report separate.

All 30 required comparisons and 12 coarser interpolation diagnostics pass the 1% screen. The largest change across the comparisons is about 0.08837%. C32 is a provisional candidate for the next operating-baseline preparation: 192 cubic elements, 32 chords per bend and maximum straight length 0.25 m. All six C32-to-C64 changes are below 0.01%. Final selection remains conditional on raw-log and native-file identity review; thermal convergence does not settle the dynamic mesh.

The owner also reported seven checker regression tests passing on Arch (`Ran 7 tests ... OK`). That terminal evidence is distinct from this numerical report; the exact test checkout SHA was not supplied. The four L16 response CSVs still match the earlier selected B4Cool response bytes, which alone does not establish fresh-run provenance.

Still required for complete review:

- Retain the owner-confirmation record and the known source macro; optionally restore its run-folder copy with a restoration note. This housekeeping does not block baseline preparation.
- Supply the current run's `*_solver.out` and `.err` files for raw-log review.
- Preserve `C64.dbb` and supply `C64_0.log`: the directory listing shows a later save of `C64.db`. The checker only confirms native file presence, not database/result consistency.

No more result CSVs or a separate comparison CSV are needed to interpret this report: its JSON contains all 42 comparisons. A future regenerated report should be retained separately from this incomplete-provenance snapshot.

Keep the native files in the owner's full run directory. The older BFree logs in verification-01 belong to the earlier stopped attempt and are not reused as current completion evidence. No assistant solver run, numerical checker, regression test, plot/render or document build was executed for this record.
