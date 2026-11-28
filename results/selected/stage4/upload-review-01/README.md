# Stage 4 bulk-upload review

The uploaded evidence supports completion of the nine selected transient cases.
The 36 core CSVs match the earlier supplied files byte for byte. Numerical
convergence acceptance remains pending; this receipt records evidence intake,
completion and file integrity.

- Evidence branch: `Helios-MEOW/b4-run-evidence`.
- Immutable evidence commit: `a095c4264eee5e1af3639da7507e2cee14b89d54`.
- Reviewed on 28 November 2026.
- Received: 1,358 run files in 23 folders, plus three intake configuration files.
- Raw uploads are retained unchanged. No ANSYS solve or numerical checker was run
  during this review.

## Completed run folders

Paths are relative to `results/incoming/stage4/` on the evidence commit above.
These locations distinguish the completed runs from earlier interrupted attempts.

| Case | Folder | Transient steps | Physical duration | History rows |
| --- | --- | ---: | ---: | ---: |
| Zero-surge control, Z06 | `b4z007` | 200 | 0.1 s | 201 |
| Baseline, B32 | `b4b3201` | 2,000 | 1 s | 2,001 |
| Structural mesh, M64 | `b4ref01` | 2,000 | 1 s | 2,001 |
| Hydraulic resolution, H800 | `b4ref01` | 2,000 | 1 s | 2,001 |
| Structural timestep, T250 | `t250_parallel01` | 4,000 | 1 s | 4,001 |
| Slower closure, S200 | `S200` | 2,000 | 1 s | 2,001 |
| Longer loop legs, L8 | `L8` | 2,000 | 1 s | 2,001 |
| Lower target damping, D005 | `D005` | 2,000 | 1 s | 2,001 |
| Higher target damping, D020 | `D020` | 2,000 | 1 s | 2,001 |

Each selected solver log contains `DYNOK = 1` and
`B4_FULL_TRANSIENT_EXPORTS_COMPLETE_REVIEW_CHECKS`. The final load-step
completion records agree with the exported step counts. Each case also has ten
cold-state CSV exports present; this is an inventory statement, not a new
cold-equilibrium numerical acceptance.

`History`, `Anchors`, `BendMotion` and `RunStatus` for all nine cases have
identical Git blob hashes to the earlier attachments. The CSV inspection found
no malformed row widths, blank fields or duplicate string keys. Row counts and
first/last time labels are recorded in [receipt.json](receipt.json). This
structural inspection does not test finite values, uniform sampling, balance
residuals or convergence.

## Log dispositions

### H800: subsequent T250 driver missing

`b4ref01/H800T.err` records a missing `run_T250.mac` at 17:33:51. H800's
last substep completed and its solution-done note appears at 17:32:52; its
export marker and database save follow. The missing driver concerns the
attempt to continue to T250 after H800, consistent with running T250 separately.
`b4ref01/refinement_progress.txt` therefore says `INCOMPLETE_T250`.

The completed T250 evidence is in `t250_parallel01`, where its solver log,
progress file and 4,001-row history establish export completion. Do not use
`b4t250` merely because its folder name resembles the case.

### D020: crash after completed exports

`D020/D020T.err` records `SIG$BREAK` and `SIG$SEGV` at 20:28:12. The solution
finished at 19:55:34. Its log subsequently records the export marker, routine
completion at CPU time 3753.797 and a database save; the first error occurs
at CPU time 3766.688. All four core D020 CSVs match the earlier attachments
byte for byte.

This supports retaining those completed CSVs for numerical review. It does
not establish a normal session exit, and the crash must remain in the evidence.
A rerun is not indicated solely by this late error. Native RST/DB integrity
has not been checked and must be assessed before using them for animations.

## Input provenance

The uploaded `b4_dynamic_cold.mac`, `b4_full_transient.mac` and
`b4_transient_export.mac` are identical across all eight nonzero transient
cases and match the repository source blobs at the evidence commit. The
standalone `b4z007/run_z0_fresh.mac` also matches its repository source blob.
Exact paths and blob hashes are in the receipt.

The supplied preparation manifest retains `status: prepared_not_executed`
and source commit `22ec6d6d9f0adbd4e2433eebea3214669b4b34ce`.
That is preparation metadata; completion is established separately by the
native run outputs. Do not overwrite the old manifest to imply it captures
all subsequent launcher or solver-source revisions. Full force-table and
driver hash reconciliation remains to be completed.

## Remaining acceptance work

1. Compare full corresponding response histories for B32 versus M64, H800
   and T250. Map physical bend/anchor locations across meshes and align time
   samples explicitly. Peak-summary agreement alone does not settle this.
2. Resolve the thermal-only controls: `run_TH6.mac` and `run_TH8.mac` exist
   in the earlier transient preparation folders, but this upload contains no
   TH6/TH8 solver outputs. The earlier cooldown and combined cold operating
   states are not interchangeable with these geometry-matched controls.
3. Finish input-provenance reconciliation and retain launcher settings where
   available. The selected redirected solver logs do not contain launch
   argument records establishing core counts; do not infer speedup from them.

The earlier verification, gravity, pressure, cold and modal folders are now
available on the evidence branch. They were inventoried here; this receipt
does not replace their existing reviews or silently accept all archived attempts.

The uploaded manifest still identifies an illustrative, lossless, single-phase
hydraulic model and an unprestressed linear structure. LNG phase stability
has not been established. Completion and file integrity do not establish
physical validity or design-code compliance.
