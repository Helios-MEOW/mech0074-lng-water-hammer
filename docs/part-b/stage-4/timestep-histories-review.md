# Focused timestep-history review

Reviewed 28 November 2026 from the owner's six figures, `metrics(1).json` and
`provenance(2).json`. This is inspection of reported results, not an independent
numerical rerun. File identities are retained in
`timestep-histories-receipt.json`. The earlier
[metric review](timestep-metrics-review.md) remains part of the evidence.

## What the returned figures establish

B32 (0.5 ms) and T250 (0.25 ms) have close sampled peak amplitudes. The reported
maximum-displacement history also meets the declared 1% waveform screen.
Several force, bend-displacement and stress histories do not. The summary still
flags 30 of 56 channels. Peak agreement and waveform agreement answer different
questions; neither should be substituted for the other.

| Channel | Peak difference / % | Maximum waveform difference / % | Maximum absolute difference | Time of that difference / s |
| --- | ---: | ---: | ---: | ---: |
| Maximum incremental displacement | 0.007360 | 0.584936 | 0.118343 mm | 0.9825 |
| Maximum nominal longitudinal stress | 0.679919 | 2.300622 | 5.291315 MPa | 0.7480 |
| Minimum nominal longitudinal stress | 0.511002 | 3.100333 | 5.607042 MPa | 0.7480 |
| Bend 1 incremental Y displacement | 0.337821 | 5.566617 | 0.055897 mm | 0.9555 |
| Anchor 1 incremental Y force | 0.621473 | 6.284650 | 31.932370 kN | 0.9555 |
| Anchor 2 incremental Y force | 0.099039 | 6.231388 | 32.400505 kN | 0.7910 |

Values are transcribed from the returned metrics, rounded and converted to the
display units. Waveform percentages use the refined record's maximum absolute
amplitude as denominator, not the instantaneous value near a zero crossing.
The reference is the finer computed record, not an exact solution.

The largest discrepancies occur away from the response maxima. For example,
anchor 1's incremental Y forces at 0.9555 s are approximately -158.709 and
-126.777 kN, while both records put their largest absolute Y-force peak at
0.4265 s. The two stress envelopes have their largest discrepancies at 0.748 s,
whereas their absolute response peaks occur around 0.774 s. This explains why
examining only the peak values would miss the history discrepancy.

## Interpretation and its limits

The difference curves oscillate, with generally larger excursions later in the
record. They are consistent with accumulated timing error. The pictures do not
isolate that mechanism from amplitude error, different numerical integration
of the tabulated loading or the changing location of a global envelope.
They do not establish a growing physical instability or resonance.

For two illustrative equal-amplitude sinusoids,

$$q_b=A\sin\theta,\qquad q_r=A\sin(\theta+\delta),$$

the identity

$$q_b-q_r=-2A\sin(\delta/2)\cos(\theta+\delta/2)$$

shows how similar peak amplitudes can accompany an appreciable instantaneous
difference. If a small frequency error makes $\delta$ accumulate in time, the
difference envelope can grow. This is a mechanism illustration, not a fit to
the supplied multimodal, damped, forced histories. No phase shift was estimated
or removed, and no curve was smoothed.

Ansys documents timestep-related period elongation for Newmark integration and
requires the step to resolve both relevant response frequencies and the load
history. Its points-per-cycle guidance is not a guarantee of 1% agreement over
this complete record. See the primary
[integration-step guidance](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_str/Hlp_G_STR5_12.html)
(2024 R2 documentation, accessed 28 November 2026; execution is 2024 R1).

The grey boundary at about 0.201 s marks the hydraulic model's nonpositive
absolute pressure, not a change of structural timestep. Neither timestep run
repairs that physical-model limitation. LNG phase change could occur earlier;
the remaining record is a formal single-phase continuation.

## Decision

1. Retain the original 1% peak and waveform screens. Report close peak
   agreement without calling all histories timestep-independent.
2. Prepare **one T125 full-method case**, with a 0.125 ms structural step over
   the same 1 s. Preserve the existing 400-cell force tables, mesh, cold state,
   damping, integration parameters and every-step outputs. This provides a
   third timestep without changing the numerical method simultaneously.
3. Compare T250 against T125 at native common times when the new exports
   arrive; retain all native samples for peak calculations. Review the same
   56 channels and the six focused histories. A third record can test whether
   differences decrease; no convergence order or pass is promised in advance.
4. Do not shorten the comparison to the early part of the record: the reported
   largest discrepancies are late. Do not reuse a coarse-state restart to
   claim an independently refined complete history.
5. Continue the acquired-data design/damping and modal-forcing analysis and
   the four-minute presentation independently. Do not rerun the already
   completed mesh, hydraulic, thermal or design studies merely for this check.

The [T125 run instructions](t125-run.md) give the isolated folder and native
entry macro. This is 8000 dynamic steps, versus T250's 4000. It is not a speed-up
and there is no measured wall-time estimate for this new run. The existing
modal-acceleration candidate remains unvalidated; substituting it here would
introduce another source of error. Further closure-profile and long-record
settings remain provisional until the timestep decision is resolved.

## Presentation wording

> Halving the timestep changed the sampled peaks by less than 1%, while some
> anchor-force histories differed by about 6%. We therefore distinguish peak
> agreement from full-history accuracy and retain a further timestep check.

Use the maximum-displacement comparison and one anchor-force difference plot
as backup evidence. Six dense comparison figures would take too much of the
four-minute main segment. The animation illustrates the response; its frames
are not used to establish timestep accuracy.

## Provenance

The focused generation reports source commit
`9f1311d1784d3bd72dc14000f9d35b8b35694129` and matching declared/observed evidence
commit `a095c4264eee5e1af3639da7507e2cee14b89d54`. Its configuration and input
identities are unchanged. The source hashes include the added maximum-error
time fields. The six selected plot channels do not restrict the 56-channel
metric screening. A successful figure generation is not a passing numerical
screen or evidence that the owner-side unit tests passed.
