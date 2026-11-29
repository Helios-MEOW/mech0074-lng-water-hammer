# Local response comparison suite

The suite reads the completed native CSV exports and produces pairwise numerical
metrics, a figure gallery and provenance. It does not launch ANSYS or regenerate
the hydraulic loading. The owner-run comparisons and focused histories have been received and reviewed.
See [the final handover](HANDOVER.md) for the remaining timestep limits and recording scope.

## Obtain code and keep evidence separate

The code is consolidated on `Helios-MEOW/b4-coupled-response`. The inputs are pinned to evidence
commit `a095c4264eee5e1af3639da7507e2cee14b89d54` on
`Helios-MEOW/b4-run-evidence`. Changing branches in a single checkout removes
the other branch's tracked files from that checkout. A second working folder
keeps the evidence available without merging branches or copying 23 run folders.

From the repository terminal, with local changes committed or safely retained:

```sh
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
git worktree add --detach ../mech0074-stage4-evidence a095c4264eee5e1af3639da7507e2cee14b89d54
```

If the worktree already exists, reuse it; do not repeat the add command. The
evidence-root argument is the folder containing `b4b3201`, `b4ref01`,
`t250_parallel01`, `S200`, `L8`, `D005` and `D020`, not the repository root.
The suite checks exact input hashes and stops on a different revision.

## Local environment and launch

Use the existing Python environment if it already contains the plotting
dependencies. Otherwise, on Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-visualisation.txt
.venv/bin/python -m unittest discover -s tests -p 'test_stage4_response_suite.py'
.venv/bin/python scripts/stage4/compare_responses.py --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4
```

On Windows, the equivalent is:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-visualisation.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_stage4_response_suite.py
.\.venv\Scripts\python.exe scripts/stage4/compare_responses.py --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4
```

Each run creates a new timestamped folder under `runs/visualisation/`; existing
output folders are never overwritten. An explicit `--output` must name a new
folder outside the evidence directory. No data are downloaded by the suite.

- Default: three convergence comparisons and 12 principal response figures per
  pair, each in PDF, SVG and 600-dpi PNG (36 figures, 108 image files).
- `--figures none`: numerical tables and provenance only.
- `--figures all`: also plot every signed component and total/incremental
  resultant; all 56 channels per pair are assessed regardless of plot selection.
- `--groups convergence design damping`: include all seven comparisons.
- `--formats pdf png` or `--dpi 300`: change export formats or raster resolution.
- `--comparisons timestep`: select only that comparison within the chosen groups.
- `--channels anchor1.df_y global.sigma_max`: plot only the named channels,
  overriding the key-figure subset unless `--figures none` is set. All 56
  channels still receive numerical metrics and retain their existing screens.

Exit code 0 means generation completed and selected convergence channels were
within the declared screens. It is not final engineering acceptance. Code 1
means generation completed with channels requiring review. Code 2 denotes an
input/configuration or filesystem failure. A rendering failure retains a
provenance record and any already written outputs rather than claiming completion.

An unexecuted walkthrough is provided in
[the comparison notebook](../../../notebooks/stage4_response_comparisons.ipynb).

## Comparisons and evidence contract

| Study | Baseline | Comparison | What changes |
| --- | --- | --- | --- |
| Structural mesh | B32 | M64 | 32 to 64 chords per bend; straight size halved |
| Hydraulic grid | B32 | H800 | 400 to 800 hydraulic cells |
| Structural time step | B32 | T250 | 0.5 to 0.25 ms |
| Closure sensitivity | B32 | S200 | Longer closure |
| Geometry sensitivity | B32 | L8 | Longer legs, changed hydraulic stations and damping calibration |
| Damping sensitivity | B32 | D005/D020 | Changed Rayleigh targets |

The configuration records the reviewed run folders, expected file identities,
bend/anchor node mappings and screening tolerances. Coordinate matching checks
the six physical stations for convergence and damping pairs. Geometry comparisons use the
corresponding bend/anchor roles, explicitly allowing changed coordinates.

Required inputs per case are History, BendMotion, Anchors and RunStatus CSVs,
plus the cold NodeDisplacements CSV containing coordinates. The reader checks
hashes, headers, finite values, node IDs, unique ordered time/entity samples,
expected duration/step and result-set counts. It rejects incomplete or modified
inputs; it does not sort away a bad time sequence or fill missing values.

The recorded H800 driver warning and D020 late post-export crash remain part of
the source evidence. Their reviewed CSV identities are pinned here. This suite
does not assess native RST/DB integrity or silently certify normal solver exit.

## Mathematical definitions

For a scalar response $q$, the baseline and comparison histories are $q_b(t)$
and $q_r(t)$. In convergence pairs, $r$ is the refined run, not an exact solution.
Use native coincident times $t_i$ for differences:

$$d_i=q_b(t_i)-q_r(t_i),\qquad A_r=\max_j|q_r(t_j)|.$$

The reference amplitude and both native peaks use all original samples,
including T250 samples between B32 timestamps. No smoothing, phase shifting,
interpolation or extrapolation is applied. Non-nested time grids stop the run.

$$e_\infty=\max_i|d_i|,\quad
e_{\mathrm{RMS}}=\sqrt{\frac{1}{n}\sum_i d_i^2},\quad
e_{\mathrm{peak}}=\left|\max_i|q_b(t_i)|-\max_j|q_r(t_j)|\right|.$$

For a materially nonzero reference, percentages are $100e/A_r$. Also report
the signed minimum/maximum and the difference between the times of the absolute
peaks. Tied peaks use the first sampled occurrence. Peak timing has no automatic
acceptance threshold; it requires inspection. Agreement at coarse timestamps
does not establish the intersample waveform, even when fine-grid peaks agree.

For relative tolerance $r=0.01$ and absolute tolerance $a_q$, define

$$\tau_q=\max(a_q,rA_r).$$

Both $e_\infty\leq\tau_q$ and $e_{\mathrm{peak}}\leq\tau_q$ are needed for a
channel's numerical screen. When $A_r\leq a_q/r$, percentage errors and peak-time
differences are left blank; the absolute screen is used. The configuration's
absolute tolerances are $10^{-7}$ m, 1 N, 1 N m and 100 Pa. These are explicit
project screening choices, not material allowables. The 1 N m moment tolerance
and waveform screen extend the earlier peak-only screening protocol.

`max_difference_time_s` locates the largest absolute difference on the common
native time grid, accompanied by the two signed values at that instant. Ties
use the first occurrence. Identical histories have no distinguished error time
and these three fields are null. This time can differ from both peak times.

The unit conversion to mm, kN, kN m and MPa occurs only for plotting. Metrics
remain in SI. For anchor increments, compute the vector difference first:

$$\Delta\mathbf F(t)=\mathbf F(t)-\mathbf F(0),\qquad
F_{\mathrm{inc}}(t)=\|\Delta\mathbf F(t)\|.$$

This is not $\|\mathbf F(t)\|-\|\mathbf F(0)\|$. Moments follow the same rule.
Bend increments are the exported cold-relative displacement components. The
global stress histories are longitudinal-stress envelopes over element ends;
their controlling material location may change. They are not von Mises stress.

Pairwise screens do not estimate an observed convergence order or grid
convergence index. Design/damping comparisons are labelled descriptive and are
never assigned convergence pass/fail status. The separate owner-run TH6/TH8
controls now have a [thermal review](thermal-results-review.md). This comparison
suite does not ingest them, and its combined cold quantities do not isolate
thermal accommodation.

## Figure specification and review

All comparisons share a central two-line title, mathematical quantity/unit
labels, consistent serif typography, subdued grids and stable case-specific
colours. Each curve also has a distinct line style and sparse marker shape.
Marker spacing does not remove line samples. The lower panel shows the
baseline-minus-comparison difference; convergence pairs include a clearly
labelled tolerance band. Each figure has a legend on both panels.

Plain-language titles and legend text are sanitised: identifier underscores
become spaces, whitespace is collapsed and control characters are removed.
Dynamic text is not parsed as mathematics. Intentional mathematical subscripts
in the explicit axis definitions remain intact. Matplotlib Mathtext supplies
LaTeX-style labels without requiring a separate LaTeX installation.

PDF and SVG retain vector curves. PDF uses TrueType font embedding; SVG keeps
editable text, so use the declared fonts when editing it elsewhere. PNG defaults
to 600 dpi. All formats use the same 7.1 by 5.3 inch canvas. Final suitability
still depends on checking the rendered figures at the intended publication size;
600 dpi alone does not establish journal compliance.

Grey shading marks the earliest recorded network nonpositive-pressure event
among the compared cases. It is not an LNG saturation-pressure calculation,
and the earlier interval is not automatically phase-valid. The footer retains
the illustrative single-phase interpretation for full-record comparisons.

Review axis units, overlapping curves, legend placement, title spacing and
legibility on the first local run. Do not select figures from a failed or partial
generation. `provenance.json` records configuration, exact input/source hashes,
software versions, processing rules and figure files. `metrics.csv` and
`metrics.json` retain full numerical precision; presentation rounding is separate.

## Software references

These are primary software documentation, appropriate to rendering/API behaviour;
the error measures above are explicitly defined project methods.

- [Matplotlib mathematical text](https://matplotlib.org/stable/users/explain/text/mathtext.html)
- [Title alignment](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_title.html)
- [Figure export](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html)
- [Sparse markers](https://matplotlib.org/stable/gallery/lines_bars_and_markers/markevery_demo.html)

