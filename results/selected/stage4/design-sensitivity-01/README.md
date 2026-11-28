# Design and damping cases: native completion review

Status: all four owner-executed cases reached the final native export marker and their independent wrapper's export marker. This record preserves reported summary metrics and evidence hashes. It is not final numerical or physical acceptance.

## Reported results

Independent maxima over the complete 1 s record are shown below; they need not occur at the same time or location. Stress is the exported nominal longitudinal tensile maximum, not von Mises stress. Total quantities include the combined cold operating state.

| Case | Declared change | Peak incremental displacement (mm) | Peak total displacement (mm) | Maximum tensile stress (MPa) | Peak total anchor force (kN) |
| --- | --- | ---: | ---: | ---: | ---: |
| B32 | Reference: 6 m legs, 0.02 s closure, 1% damping targets | 20.230 | 41.208 | 231.559 | 615.169 |
| S200 | Closure time 0.20 s | 4.437 | 33.110 | 90.059 | 274.061 |
| L8 | 8 m legs with updated hydraulic stationing and modal damping calibration | 13.294 | 52.910 | 240.174 | 700.509 |
| D005 | Rayleigh damping targets 0.5% | 21.216 | 41.698 | 244.874 | 669.558 |
| D020 | Rayleigh damping targets 2% | 18.519 | 40.483 | 209.017 | 600.632 |

Values are rounded unit conversions of the native `RunStatus.csv` exports; no solver or numerical comparison script was run to create this review. The exact native values are retained alongside this file. B32 remains in [its original selected-results folder](../transient-b32-01/README.md). Declared case definitions come from the preparation source; runtime input identity remains to be confirmed from the owner's manifests and input snapshot.

## Interpretation supported by these summaries

S200 reduces all listed response maxima substantially in this model and is the stronger candidate from these summary quantities. This supports further review of the slower closure strategy; it does not establish a safe operating prescription for a real LNG system.

L8 reduces peak surge displacement but increases peak total displacement, tensile stress and total anchor force. The longer legs therefore cannot be described as an overall improvement from this evidence. At physical time zero, its total displacement maximum is already 48.932 mm, versus 32.041 mm for B32, S200, D005 and D020. This initial state combines thermal contraction, gravity and steady pressure. It cannot be labelled thermal movement alone; the separate TH6/TH8 controls are needed for that comparison.

L8 also changes bend stationing and recalibrates Rayleigh coefficients using its own frequencies. The observed changes cannot be assigned solely to increased structural flexibility from these summaries. Compare corresponding physical locations rather than copying baseline node IDs: L8's terminal anchor is node 209, whereas the other cases use node 193.

The damping cases demonstrate sensitivity of the reported maxima: reducing the two target ratios from 1% to 0.5% increases all listed peaks, while increasing them to 2% decreases them. These are uncertainty/sensitivity cases. The chosen damping values are assumptions, and a change of damping input is not evidence of an implemented damping device. Rayleigh damping varies with frequency away from the calibration points.

## Completion and file inspection

All cases report 2000 transient steps, 0.0005 s structural step, 1 s physical duration, a 0.001 s initialization offset and 2002 native result sets. Each history file has 2001 rows, each anchor file 4002, and each bend file 8004, spanning 0 to 1 s. Structural inspection found no duplicate string keys or malformed/blank fields. These checks do not independently establish every time increment, finite numeric content, spatial correspondence or waveform accuracy.

All four supplied transient logs contain `B4_FULL_TRANSIENT_EXPORTS_COMPLETE_REVIEW_CHECKS`, with no `*** ERROR`, `*** WARNING` or `*** FATAL` markers found. Their four cold `.err` files contain only the solver release banner. The supplied `CASE_only_progress.txt` files contain each case's `B4_CASE_EXPORTS_READY_FOR_REVIEW` marker. Missing transient `.err` files, cold solver outputs and startup transcripts are still part of the final evidence review.

| Case | Dynamic solve start | Dynamic solve end | Elapsed solve time |
| --- | --- | --- | --- |
| S200 | 18:50:38 | 19:53:52 | 1 h 03 min 14 s |
| L8 | 18:51:24 | 19:59:14 | 1 h 07 min 50 s |
| D005 | 18:52:35 | 19:55:23 | 1 h 02 min 48 s |
| D020 | 18:53:23 | 19:55:34 | 1 h 02 min 11 s |

These are native log wall-clock times on 28 November 2026, excluding export. The solves overlap. Their timings are not a controlled speedup benchmark and do not prove the exact launch allocation.

## Remaining acceptance work

- Confirm the actual computational input hashes, case settings, startup settings, cold equilibrium evidence and remaining error logs from the owner's final ZIP.
- Complete corresponding-history and peak-time comparisons for B32/M64/H800/T250; reported peak agreement alone is insufficient. The largest previously reviewed time-step summary change was approximately 0.971%, close to the declared 1% screen.
- Review TH6/TH8 thermal-only controls and the geometry-specific cold state before making a thermal accommodation claim.
- Review design/damping histories and any targeted numerical sensitivity needed for changed geometry or forcing.
- State the single-phase limitation beside complete-record comparisons. Positive pressure alone does not prove phase stability, and the baseline's continuation beyond its pressure breakdown must not be presented as validated LNG behaviour.

The four prepared design/sensitivity transient solves are complete. Further solves should be justified by these reviews or an explicitly chosen extension, rather than started automatically.

## Provenance

`provenance.json` records SHA-256 hashes of all 28 supplied files and the B32 native summary used here. The compact selected files in this directory are exact copies of the supplied `RunStatus.csv`, cold `.err` and progress files. Full histories and solver logs remain in the owner's retained outputs and supplied attachments. Preserve native `.rst`/`.db` files for later animations.
