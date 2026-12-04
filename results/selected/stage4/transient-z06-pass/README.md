# Accepted Z06 zero-surge control

The owner supplied these files on 28 November 2026 from a **new run after changing launcher settings**, distinct from the earlier four-process run in `N:\Desktop\z0`. The initial job error-file name is `B4z007.err`; the macro uses `Z06C` and `Z06T` for its cold and transient jobs.

**Decision:** accept the three declared native zero-surge response screens and the completed transient export sequence. Continue to [B32 only](../../../../docs/part-b/stage-4/b32-only-run.md). This does not accept nonzero-response convergence, the hydraulic CSV transfer, physical LNG phase validity, or any design improvement.

## Direct evidence

- `Z06C_solver.out` contains the completed cold solve and cold export marker.
- `Z06T_solver.out` completes load step 2, substep 200 at solver time 0.101 s, then enters POST1, reads the last set, obtains 202 saved sets, passes the result-count/time checks, writes all four response CSVs, and saves `Z06T.db`.
- The final transient solution-done note is at 12:54:23 in the supplied transcript. Earlier solution-done notes belong to earlier solves, not the completed export sequence.
- `Z06_progress.txt` contains `B4_Z06_PASS`.
- `Z06T_RunStatus.csv` reports maximum incremental displacement 2.4097403089441e-11 m (limit 1e-7 m), peak incremental anchor force 7.1335310324803e-4 N (limit 1 N), stress-extrema drift 0 Pa at native output precision (limit 100 Pa), and `zero_surge_control_pass = 1`.
- CSV format inspection finds 201 history rows, 402 anchor rows, 804 bend-motion rows and 16 status metrics, with consistent column counts, no blank fields and no duplicate time/entity keys. Each response file spans physical time 0 to 0.1 s; the nodal files contain two anchors and four bends per time label.
- No error, warning or fatal markers occur in the two received solver transcripts. The supplied `Z06C.err` and `B4z007.err` contain only release banners confirming ANSYS 2024 R1, build 24.1, UP20231106.

The [LaTeX review](../../../../docs/part-b/stage-4/zero-surge-result-review.tex) explains the scope and interpretation. The assistant read logs, CSV structure and native-reported metrics, and recorded file hashes; no numerical checker, solver, test, plot or document build was executed here.

## Identity and outstanding secondary evidence

The intended source is [run_z0_fresh.mac at 5a039533](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/5a039533cdb1f0b6d767ce72251684f2d7f17424/models/ansys/transient/run_z0_fresh.mac), SHA256 `a58e596c87587bc3d7a7cb39b1007463239a93cf84aa49bb786c8492ffbebf01`. A hash of the owner's executed copy and the complete startup banner were not supplied. The changed launcher settings are owner-confirmed; exact process count and working directory are not independently established from these selected files.

`Z06T.err`, native results/database identity and the paired cold CSVs from this new run remain outstanding secondary evidence for the later ZIP. The earlier cold CSVs and earlier partial transcripts are deliberately not included in this new-run record. The missing secondary files do not require another solve or prevent the scoped zero-control acceptance.

The two transcripts retain their original bytes, with upload suffixes removed only from filenames. [review-receipt.json](review-receipt.json) records the upload-to-retained names and SHA256 identities. No cause of the earlier stall or effect of dismissing a GUI note is established by this successful run.

The standalone zero-force macro defines zero tables natively. The existing B32 loader must still exercise the original owner-generated nonzero force CSVs and its sample/interpolation checks. Preserve all native owner files for later response review and animations.

