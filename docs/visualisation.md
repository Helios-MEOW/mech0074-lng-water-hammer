# Stage 4 visualisation specification

Consume immutable owner-generated exports; keep plotting separate from solving.

The [native loop animation workflow](part-b/stage-4/native-animation.md) now
prepares a compact POST1 export in Citrix and local PyVista movies on Arch.
The large RST stays in Citrix. It includes fixed colour ranges, explicit
deformation scale, actual physical time, reference geometry and provisional
labels. Two compact B32 clips have now been rendered and placed beside the
recording explanations; see the [receipt](../results/selected/stage4/presentation-animations-01/README.md)
and [current handover](part-b/stage-4/HANDOVER.md). The original solver was owner-run.

The [response comparison suite](part-b/stage-4/response-comparisons.md) now
provides a local CLI and [walkthrough notebook](../notebooks/stage4_response_comparisons.ipynb)
for B32/M64/H800/T250 comparisons, with optional design and damping comparisons.
It binds to the reviewed evidence upload by file hashes, writes numerical
metrics and paired overlay/difference figures, and records provenance. Source
is prepared. The owner has now reported 36 figures: mesh and hydraulic screens
passed, while 30 of 56 timestep channels require review. The focused history review retains the timestep waveform discrepancy;
no full convergence claim is made.

Figure styling uses centred titles, mathematical units, clear legends, and
case-specific colours, markers and line styles. Plain-text labels are sanitised
for identifier underscores while mathematical subscripts remain intentional.
Static exports include vector PDF/SVG and 600-dpi PNG. No solver is invoked.

| Figure | Input | Purpose and conventions |
| --- | --- | --- |
| Loop/cold state | Native geometry and cold displacement | Axes, restraints, negative-Z gravity, warm/cold reference and deformation scale |
| Bend pressures/forces | `*_Pressure.csv`, eight force tables | Hydraulic stations, local arrival times; Pa/MPa versus N/kN; absolute versus incremental pressure |
| Baseline response | `*_History.csv`, `*_BendMotion.csv` | Total versus cold-relative motion, mm, physical peak time and location where recoverable |
| Anchor demand | `*_Anchors.csv` | Signed components and resultant; anchor identity; total versus initial-state increment |
| Nominal stress | `*_History.csv` | Signed longitudinal extrema in MPa; not von Mises or code stress |
| Numerical comparisons | B32 versus M64, H800, T250 | Separate mesh, hydraulic and structural-step effects; histories and peak changes |
| Damping/design | B32, D005/D020, S200/L8, TH6/TH8 | Sensitivity and thermal-only metrics remain distinct; ranking follows reviewed evidence |
| Modal forcing | `*_ModalForcing.csv`, matching modes | Signed projections, normalisation, natural frequencies and declared spectral convention |
| Animation | Native `.rst` and geometry | Physical time, source case, units, deformation scale; total or incremental motion explicitly stated |

Native response `Time_s` already excludes the 0.001 s initialization offset. Force-table `Solver_time_s` includes it. Never subtract twice. Native mass-normalised modal-force columns use `N_per_sqrt_kg`; earlier prototype CSVs use a different modal convention.

For spectra state sample spacing, sample count, detrending, window, one/two-sided scaling and bins. Exact DFT bin spacing is `1/(N*dt)`; last-minus-first time is `(N-1)*dt`. Distinguish forcing spectra from response spectra; frequency coincidence alone does not establish resonance.

Prefer vector PDF/SVG for static charts and labelled PNGs for slides. Use line styles as well as colour, consistent comparison axes and restrained precision. Show unsmoothed traces first; document filtering/resampling, and retain raw data for peak/convergence checks.

Record source revision, input hashes, software versions, units, case, baseline, time origin and processing for each selected figure. Keep unreviewed outputs under `runs/visualisation/`. The baseline nonpositive-pressure event near 0.201 s is a model-breakdown indicator, not a calculated LNG saturation boundary. Retain this qualification when showing full-record formal responses.
