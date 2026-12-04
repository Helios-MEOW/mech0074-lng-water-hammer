# Stage 4 completion analysis

**Current status — 29 November 2026:** [HANDOVER.md](HANDOVER.md) is the final runbook. The completed one-second results are retained; the longer preferred-design run is uncompleted. The instructions and next-action wording below are historical. The analysis commands remain usable on the consolidated B4 branch; the proposed long-run replacement slot is no longer a recording dependency.

Update: the owner has supplied completed TH6/TH8 exports. Their
[thermal review](thermal-results-review.md) fills the isolated-cooling result
in the presentation draft. The existing-load analysis commands below remain
independent of those controls.

All commands below run on the owner's Arch computer. They read acquired or
previously prepared data; they do not launch ANSYS. The evidence is pinned to
`a095c4264eee5e1af3639da7507e2cee14b89d54`. Keep the existing evidence worktree.

## Current action: finalise the presentation from existing results

The owner has prioritised finishing the slides before Sunday's recording.
Complete the existing-results narrative, captions, reference notes and model
appendix now. Keep one replaceable slot for the preferred design's longer
physical record. The [four-slide content](presentation-draft.md) reflects this
priority. No optional run blocks slide preparation.

Version 5 of the coursework brief, p. 3, explicitly requests a longer run for
the preferred design and comparison of modal forcing with natural frequencies.
The latter can use the existing local post-processing script below; it does
not require another ANSYS run. The brief does not specify T125 or a 1% waveform
tolerance. Retain the measured waveform limitation when presenting the existing
results. Defer nonlinear closure variants, new external-load physics and solver
acceleration work until the required presentation content is complete.

## Deferred additional timestep refinement

The owner has supplied the six focused figures and their metrics/provenance.
The [history review](timestep-histories-review.md) records the result: close
peaks, with later force/displacement differences still exceeding the waveform
screen. The worst reported anchor differences occur at 0.7910 and 0.9555 s.
An early-time check would miss them.

One isolated T125 case remains prepared at 0.125 ms over the same complete 1 s.
Its [native instructions and input ZIP](t125-run.md) remain available, but it is
not the immediate next action. It has 8000 dynamic steps and retains the full
solver and original load tables. It does not satisfy the separate request for
a longer physical record of the preferred design. A longer preferred-case run
can be reported with its actual timestep and the unresolved numerical limits;
do not call it fully waveform-converged without evidence. No solver was launched
or stopped by the assistant.

## Reproducing the completed focused figures

Use the existing comparison data to locate the discrepancy before scheduling
another long transient solve. This command produces six figures while retaining
metrics for all 56 timestep channels. The new `max_difference_time_s` field and
the signed values at that instant distinguish the worst waveform discrepancy
from the times of the response peaks. No tolerances are relaxed.

```sh
cd "$HOME/Projects/mech0074-lng-water-hammer"
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
.venv/bin/python -m unittest discover -s tests -p 'test_stage4_response_suite.py'
.venv/bin/python scripts/stage4/compare_responses.py \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --comparisons timestep \
  --channels global.du global.sigma_min global.sigma_max \
    bend1.du_y anchor1.df_y anchor2.df_y \
  --formats pdf png
```

Run the comparison only after the tests pass. Exit status 1 with a completed
output and `review_required` remains the expected numerical-screen outcome,
not a failure to create the figures. These figures, `metrics.json` and
`provenance.json` have now been returned and reviewed; they need not be sent
again. Keep the generated PDFs for the presentation.

The six channels cover the well-matched displacement envelope, tensile and
compressive stress envelopes, a sensitive bend displacement and both anchor
Y-force increments. Inspect their differences near the newly reported maximum
error times. This can guide a further refinement but cannot establish timestep
convergence without evidence. The 0.125 ms full-record check is prepared,
but has not been launched by the assistant. No fast modal solver is substituted without its own
accuracy check against the completed full-transient reference.

## Independent presentation analysis

The following commands may run while the timestep plots are being reviewed:

```sh
cd "$HOME/Projects/mech0074-lng-water-hammer"
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
.venv/bin/python -m unittest discover -s tests -p 'test_stage4_modal_forcing.py'
.venv/bin/python scripts/stage4/analyse_modal_forcing.py \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4
.venv/bin/python scripts/stage4/compare_responses.py \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --groups design damping --formats pdf png
```

Use the same virtual environment as the successful 36-figure run. Dependencies
are already declared in `requirements-visualisation.txt`. If the new numerical
tests fail, retain their output and stop before interpreting the modal plots.
The test source was prepared without execution in the assistant environment.

The modal command produces 18 paired history/spectrum figures: six modes each
for B32, S200 and L8, with `modal_metrics.csv`, `modal_metrics.json` and provenance.
The second command produces the four design/damping comparisons, evaluates all
56 channels per pair and draws the principal response histories. These are
descriptive comparisons; neither command declares design acceptance.

## What the modal figure means

For signed, mass-normalised eigenvectors, $\phi_i^T M\phi_i=1$, the prepared
modal load is

$$Q_i(t)=\phi_i^T\Delta\mathbf f(t)
=\sum_{j=1}^{4}\phi_i(\mathbf r_j)^T\Delta\mathbf F_j(t).$$

Opposite global bend forces can reinforce a flexible mode. Their net resultant
alone is therefore insufficient to assess vibration. The saved CSV already
contains this projection; the new script does not regenerate pressures or
rerun the structure. It pairs each mode with its own natural frequency in the
appropriate geometry's frequency table. L8 mode numbers are not assumed to
identify the same shapes as B32.

For $N$ uniform native samples with step $h$, remove the signed mean only for
the spectrum and apply the symmetric Hann window:

$$w_n=\tfrac12\left[1-\cos\left(\frac{2\pi n}{N-1}\right)\right],
\quad X_k=\sum_{n=0}^{N-1}w_n(Q_n-\bar Q)e^{-2\pi i kn/N}.$$

The plotted one-sided amplitude is $A_k=2|X_k|/\sum_n w_n$, except at DC and
the even-length Nyquist bin, where the factor two is omitted. Frequencies are
$f_k=k/(Nh)$. This compensates coherent window gain for a sinusoid; a finite
nonstationary transient remains dependent on window and record length. It is
an amplitude spectrum, not a power spectral density or a Fourier transform in
continuous-time units. No zero-padding, resampling or smoothing is used.

The recorded bin spacing is $1/(Nh)$, while the first-to-last sample span is
$(N-1)h$. Bin spacing does not equal the resolution of two nearby spectral
features; the window broadens peaks. The main CSV reports the nearest spectral
bin to each natural frequency, not an interpolated value exactly at it. The
full spectrum is calculated; the figure displays up to the larger of 50 Hz and
$1.5f_i$, limited by the sampled bandwidth.

Frequency overlap is evidence of potential excitation, not proof of resonance
or modal response participation. Under the existing linear model, a modal
response would also depend on

$$\hat\eta_i(\omega)=
\frac{\hat Q_i(\omega)}{\omega_i^2-\omega^2+2\mathrm i\zeta_i\omega_i\omega}.$$

This transfer relation explains the role of natural frequency and damping; the
new script does not use it to replace the full transient response. It does not
FFT the time-varying global stress maximum, whose material location can change.

Primary implementation references, accessed 28 November 2026:
[NumPy FFT conventions](https://numpy.org/doc/stable/reference/routines.fft.html)
and [Hann-window definition](https://numpy.org/doc/stable/reference/generated/numpy.hanning.html).

## Preserve the physical interpretation

The default analysis covers the full saved one-second load record. For B32/L8,
this includes the formal single-phase continuation after the recorded
nonpositive-pressure event. A positive-pressure interval is not automatically
phase-valid for LNG. Keep this qualification in the presentation caption or
speaker notes, as requested, rather than adding overlays to the animation.

An explicit `--end-time 0.2` creates a separate shortened-record analysis using
only native samples at or before that time. It neither clips pressure nor
certifies phase stability. A shorter record gives coarser frequency bins and
cannot replace the complete-record comparison without explanation.

## The timestep files are separate from the animation data

The owner has now supplied the detailed files. Their
[review](timestep-metrics-review.md) distinguishes sub-1% peak differences from
larger force/stress waveform differences. The full-history status remains open.
The paths below are retained for reproduction; the files need not be sent again.

`b32a01` contains the animation export. The 36-figure comparison reported the
following output directory on the owner's Arch machine:

```text
/home/helios/Projects/mech0074-lng-water-hammer/runs/visualisation/stage4-20261128T212309999402Z
```

The files needed are **`metrics.json` and `provenance.json`** in that directory.
No native RST, DB or animation frames are needed. `metrics.csv` is an alternative
for the detailed metrics, but provenance should accompany it. If the directory
was moved, locate candidates without rerunning the solver:

```sh
rg --files --hidden --no-ignore runs/visualisation -g 'metrics.json' -g 'metrics.csv' -g 'provenance.json'
```

Thirty of the 56 timestep channels were flagged. Review the actual waveform
error, peak error, RMS difference, signed extrema and peak times together. Do
not infer that 0.25 ms is accepted simply because it is finer, or change the
screen after observing the results. A pairwise difference does not establish
convergence order. This review controls the settings for further transient
profile cases and the longer preferred-case run; it does not block thermal
controls, existing-load spectra, or draft slides.

## Presentation handoff

The ready-to-edit four-slide content and speaker notes are in
[presentation-draft.md](presentation-draft.md). Existing numerical statements
are attributed to retained native summaries. Thermal and timestep findings now
have separate reviews. Modal findings await the owner-local spectral output,
and full-history timestep acceptance remains open.
The UCL template/current editable deck must be supplied before these contents
can be placed into its actual slide masters. The teammate's reference deck is
not the source of the model values used here.

