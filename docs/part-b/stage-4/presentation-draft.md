# Stage 4 presentation content

**Current status — 29 November 2026:** [HANDOVER.md](HANDOVER.md) is the final runbook. The completed one-second results are retained; the longer preferred-design run is uncompleted. The instructions and next-action wording below are historical. The final seven-slide order and animations are in [recording-ready.md](recording-ready.md); this earlier four-slide draft is retained for history.

Four main slides, four minutes. This is editable slide copy and speaker notes,
not a completed PowerPoint. Place it into the team's actual UCL template once
the current template/deck is available. Do not copy results from the separate
teammate reference presentation. Timings below include time for the animation.

## Recording priority — 28 November 2026

Finalise the existing-results narrative now for recording on Sunday 29 November.
Further T125 refinement is deferred as a presentation dependency. The known
waveform discrepancy remains disclosed; it is not relabelled as a pass.
Keep one replaceable result slot for the preferred design's longer-duration
record, plus the existing modal-forcing interpretation slot. Both can be added
without rebuilding the presentation.

Brief distinction (version 5, p. 3): a longer run for the preferred design and
comparison of modal forcing with natural frequencies are explicitly required.
The T125 case, a particular 0.125 ms step and the project's 1% waveform screen
are not prescribed. T125 still spans 1 s; it is different from extending the
preferred design's physical record. Nonlinear closure profiles, extra external
pressure/temperature cases and an accelerated solver are optional extensions.

## Slide 1 — Travelling pressure loads on the cold loop

**Time: 0:00–0:45**

Visible content:

- Local pressure histories act at the four bends.
- The cold state includes cooling, gravity and steady pressure.
- Full transient integration gives motion and anchor reactions.

$$\Delta\mathbf F_j(t)=A_i\Delta p_j(t)
(\mathbf t_{in,j}-\mathbf t_{out,j})$$

$$\mathbf M\ddot{\mathbf q}+\mathbf C\dot{\mathbf q}
+\mathbf K\mathbf q=\Delta\mathbf f(t),
\qquad \mathbf u=\mathbf u_{cold}+\mathbf q$$

Visual: the native loop geometry with the four existing bend labels, pressure
arrival histories beside it if readable. Keep the geometry and force directions
consistent with the horizontal XY model. The upright animation camera changes
the view only, not the assumed gravity direction.

Visible assumption line: “Illustrative 100 m network. Horizontal XY loop.
Uniform wall temperature 111 K. Both ends fully restrained.”

Speaker notes:

> Our question is how a travelling pressure wave moves the cold pipe and loads
> its supports. We apply each bend's own pressure history, so the loads retain
> their different arrival times. The force direction follows the change in pipe
> tangent through the bend. First, we solve the cold equilibrium with cooling,
> gravity and steady pressure. We then integrate the structural motion about
> that equilibrium. The animation combines all three displacement components.
> Its upright view is a camera choice: the physical model remains a horizontal
> loop. We use an explicitly assumed hydraulic route while the team network
> remains unconfirmed.

Sources in notes: [model derivation](transient-study.tex),
[force preparation](../../../scripts/stage4/prepare_transient_study.py),
[native full transient](../../../models/ansys/transient/b4_full_transient.mac).

Required short evidence insertion: one reviewed modal-forcing/frequency
comparison. Use $Q_i=\phi_i^T\Delta\mathbf f$ for the matched modes, not the
net resultant alone. Add the observed frequency/overlap statement once the
already-prepared local post-processing output is available. Reserve roughly
10 seconds within this slide's time; do not invent a dominant mode or claim
resonance solely from nearby frequencies. Full spectra can remain in backup.

## Slide 2 — Baseline motion and stress

**Time: 0:45–1:45**

Visible content:

- Maximum surge displacement: **20.230 mm**
- Maximum total displacement: **41.208 mm**
- Maximum nominal tensile stress: **231.559 MPa**

Visual: the completed upright isometric B32 animation as the main image.
Use the combined XYZ displacement movie first. If time permits, show the stress
movie for a short interval. Retain the physical clock, colour scale and motion
amplification. Use the full native histories, not the decimated movie frames,
for the numerical callouts above.

Figure caption to add outside the animation:

> B32 formal model response over 1 s. Colours show unamplified values, while
> motion is amplified ×10 relative to the cold state. The stress display shows
> nominal longitudinal element-end envelopes. Network pressure becomes
> nonpositive at about 0.201 s, so later response is a formal single-phase
> continuation. Timestep review remains open.

Speaker notes:

> The baseline reaches about twenty millimetres of additional motion relative
> to its cold equilibrium. The total displacement is larger because it includes
> the pre-existing cold deformation. These two maxima can occur at different
> places or times, so they should not be added as scalar values. The movement
> on screen is exaggerated ten times to make its shape visible, while the
> colour scale retains the actual displacement. The stress view identifies
> where nominal longitudinal demand concentrates. It does not resolve local
> elbow ovalisation or establish a code allowable. We also keep the physical
> limitation visible in the caption: the baseline pressure model breaks down
> within the record, and the later motion represents its formal continuation.

Sources in notes: native B32 `RunStatus.csv` and full `History.csv` in
[the retained B32 review](../../../results/selected/stage4/transient-b32-01/README.md).
Movie source: owner's reviewed B32a01 export. No new simulation is needed to
update camera or captions.

## Slide 3 — Slower closure reduces the reported response peaks

**Time: 1:45–3:15**

Use this as an editable table. Each column contains an independent maximum
over the same one-second record.

| Case | Surge displacement / mm | Total displacement / mm | Tensile stress / MPa | Total anchor force / kN |
| --- | ---: | ---: | ---: | ---: |
| Baseline B32 | 20.230 | 41.208 | 231.559 | 615.169 |
| Slower closure S200 | 4.437 | 33.110 | 90.059 | 274.061 |
| Longer legs L8 | 13.294 | 52.910 | 240.174 | 700.509 |

Visible statements:

- Closure time: 0.02 s to 0.20 s. S200 lowers all four listed peaks.
- Leg length: 6 m to 8 m. L8 reduces surge movement but raises the other peaks.

Caption: “Reported native summaries. Illustrative model and full-record
phase limitations apply. Total quantities include the cold operating state.
Stress is nominal longitudinal tension.”

Visual replacement once reviewed: a compact comparison plot from the local
design suite, retaining the table's exact quantities. Add one line below it:
**Cooling alone: the 8 m loop moves more (29.591 versus 25.202 mm), with lower
anchor X-force (24.877 versus 41.619 kN).** These are the separate TH8/TH6 native
thermal exports, not the combined cold-state displacement.

Speaker notes:

> We compared two changes with the baseline. Extending the closure from twenty
> to two hundred milliseconds lowers every peak shown here, including the
> support load and tensile stress. That makes slower closure the stronger
> candidate from these results. Increasing the straight legs to eight metres
> gives a more mixed outcome. The surge increment falls, but total movement,
> stress and anchor force increase. The longer loop already has a larger cold
> deformation. It also changes the hydraulic stations and the damping
> calibration, so this is a combined design comparison. We cannot attribute
> every difference to flexibility alone. The separate thermal controls show
> greater movement but smaller anchor loads for the longer loop under cooling
> alone. That benefit does not carry over to every operating response.
> Our damping variants also show that the chosen damping assumptions influence
> peak demand. The forcing spectra will help us explain which modes the bend
> loads can excite. We will judge the design using displacement, restraint
> demand and numerical confidence together.

Sources in notes: [immutable native design/damping review](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/a095c4264eee5e1af3639da7507e2cee14b89d54/results/selected/stage4/design-sensitivity-01/README.md),
[comparison definitions](response-comparisons.md) and the
[TH6/TH8 thermal review](thermal-results-review.md).
The table transcribes reported rounded native summaries; it is not a newly
executed numerical comparison. Do not present all four peaks as simultaneous.

## Slide 4 — Numerical confidence and the preferred candidate

**Time: 3:15–4:00**

Visible content:

| Evidence | Present interpretation |
| --- | --- |
| Zero-surge control | Declared incremental screens passed |
| Structural and hydraulic refinement | Pairwise screens passed |
| Structural timestep | Peak differences <1%; force-history differences reach about 6% |
| Slower closure | Lower reported peaks in the existing 1 s comparison |

Closing statement: “Slower closure is the stronger candidate in this model;
its operating suitability still depends on shutdown requirements and the
hydraulic model's phase limitations.”

One reserved result slot: **Longer S200 record — [duration] s; [peak demand
comparison with the first second]; [continued, periodic or decaying motion as
actually observed].** Add one small history figure or one quantitative sentence
after review. Do not prefill a settling time or assume the response decays.

Speaker notes:

> We have checked that the cold state does not generate artificial surge
> motion, and compared structural and hydraulic refinements. Those screens
> passed. The timestep comparison is still open: peak differences are below
> one percent, but anchor Y-force histories differ by up to about six percent.
> This supports closer agreement of peak demand than of the detailed timing.
> Slower closure gives the strongest improvement among the changes studied.
> Its practical use must also meet shutdown requirements. The single-phase
> hydraulic model remains a limitation once the pressure approaches conditions
> where vapour can form. These results support a comparative recommendation,
> rather than a certified operating limit.

Insert the reviewed longer-record finding into this slide's narration when it
arrives. Until then, record the earlier slides independently or leave this
single slide's final take until the result is available. T125 completion is not
a prerequisite for preparing or recording the existing-results slides.

Sources in notes: owner-returned comparison summary from
`stage4-20261128T212309999402Z`, the [detailed metric review](timestep-metrics-review.md),
the [returned focused history review](timestep-histories-review.md),
retained Z06 review, and the derivation above. The longer
record remains outstanding. Thermal static exports are now reviewed, with
their zero-gravity warning recorded and the final execution-provenance ZIP pending.

## Backup material and exact completion slots

| Backup / slot | Content that can be prepared now | Evidence needed to finish |
| --- | --- | --- |
| Modal excitation | $Q_i=\phi_i^T\Delta f$ and six mode-specific histories/spectra | Local modal figure output and its provenance |
| Thermal accommodation | $K u_{th}=f_{th}$, TH6/TH8 movement and anchor-load comparison | Final execution-provenance ZIP and independent stress comparison |
| Timestep review | Returned figures, exact peak/waveform metrics and worst-difference times | No new run needed to present the existing limitation; T125 is deferred |
| Damping | 0.5%, 1%, 2% Rayleigh target comparison | Existing design/damping suite output |
| Preferred design persistence | One reserved longer-duration result slot | New owner-run preferred-case record with timestep settings and limitations stated |
| Nonlinear closure extension | Matched start/end speed and duration, documented profile | Profile inputs and numerical settings agreed after review |

The nonlinear closure study is deferred as an optional extension. Extra external-pressure or
wall-gradient cases would need a newly justified physical model and inputs.
They are not required merely to increase the number of simulations.

## Equations and references for questions

Longitudinal nominal extrema from native element resultants:

$$\sigma_\pm=\frac{N}{A_s}\pm\frac{r_o}{I}
\sqrt{M_y^2+M_z^2}.$$

Rayleigh damping:

$$C=aM+bK,\qquad \zeta_i=\frac{a}{2\omega_i}+\frac{b\omega_i}{2}.$$

Reference sources belong in speaker notes or a backup references slide:

1. MECH0074 coursework brief, 2026/27, version 5, Part B Stage 4.
2. The repository's [transient derivation and bibliography](transient-study.tex).
3. Ansys, PIPE288 Element Reference. Use the installed 2024 R1 help to match the
   actual solver. [Online 2024 R2 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_elem/Hlp_E_PIPE288.html)
   is a documentation reference, not execution evidence for 2024 R1.
4. NumPy, [DFT conventions](https://numpy.org/doc/stable/reference/routines.fft.html)
   and [Hann window](https://numpy.org/doc/stable/reference/generated/numpy.hanning.html),
   accessed 28 November 2026. The modal-analysis document gives the exact scaling.

No allowable stress, safety factor, resonance claim or grade prediction follows
from these draft slides. The chosen numerical checks and physical assumptions
must accompany the eventual interpretation.

