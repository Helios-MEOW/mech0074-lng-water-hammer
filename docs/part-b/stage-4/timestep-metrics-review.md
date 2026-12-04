# Review of the owner's timestep-comparison output

Reviewed 28 November 2026. This document reads reported metrics; it does not
rerun the numerical comparison or the solver. The original attached files are
identified in `timestep-review-receipt.json` beside this document.

Update: the owner has now returned the six focused histories and maximum-error
times. See the [focused history review](timestep-histories-review.md) for the
subsequent interpretation and prepared T125 comparison. The figures no longer
need to be requested. The original receipt and metrics below remain unchanged.

## Finding

The comparison is B32 at 0.5 ms against T250 at 0.25 ms, over the complete
one-second record. The owner's suite reports 56 channels, with 30 requiring
review. Every reported non-null relative peak difference is below 1%. The
largest is 0.757334% for anchor 1's incremental force norm. Full-history
differences exceed the declared 1% screen in the flagged channels.

Thus the available evidence supports close agreement of these sampled peaks
between this pair. It does not establish timestep convergence of all histories,
or prove that 0.25 ms is an accepted reference solution. The screen is not
changed after observing the results.

## Selected reported metrics

Percentages below are transcribed and rounded from `metrics.json`. Waveform
means the maximum absolute coincident-time difference divided by the refined
record's maximum absolute amplitude. It is not a pointwise relative error.

| Quantity | Peak difference / % | Waveform difference / % | RMS difference / % |
| --- | ---: | ---: | ---: |
| Global surge displacement maximum | 0.007360 | 0.584936 | 0.094395 |
| Global total displacement maximum | 0.143376 | 0.299776 | 0.097270 |
| Maximum nominal longitudinal stress | 0.679919 | 2.300622 | 0.648081 |
| Minimum nominal longitudinal stress | 0.511002 | 3.100333 | 0.786456 |
| Bend 1 incremental Y displacement | 0.337821 | 5.566617 | 1.834233 |
| Anchor 1 total Y-force | 0.621473 | 6.284650 | 2.260726 |
| Anchor 2 total Y-force | 0.099039 | 6.231388 | 2.174932 |
| Anchor 1 incremental force norm | 0.757334 | 4.867197 | 1.313853 |

The anchor 1 Y-force maximum coincident-time difference is reported as
31932.37 N, against an allowed 5081.0101 N. The maximum-stress envelope
difference is 5291314.6 Pa, against an allowed 2299949.373 Pa. These are
materially nonzero channels, not percentage inflation against near-zero loads.
Small out-of-plane incremental channels use the declared absolute screens.

Peak timing needs interpretation as well. Bend 1's displacement-norm maximum
occurs at 0.5105 s in B32 and 0.46825 s in T250, despite a peak-amplitude
difference of only 0.382487%. Bend 4's total-displacement maximum moves from
0.774 s to 0.41125 s while its amplitude difference is only 0.019774%.
Competing nearly equal local peaks could explain these changes. This is a
hypothesis requiring the histories, not proof that the entire response shifted
by those amounts. Do not phase-align the records to erase the discrepancy.

## Provenance and interpretation

The supplied provenance reports a completed comparison generation, source
commit `ca4872aeb4853ae8fd53bc4a924c2acf0964d7fe`, and matching declared/observed
evidence commit `a095c4264eee5e1af3639da7507e2cee14b89d54`. Its saved
configuration hash matches the repository configuration, and its recorded
input identities agree with that configuration. The pinned comparison source
is inspected separately against the recorded source hash.

Processing uses 2001 baseline and 4001 refined native samples, with 2001 common
times for waveform differences and all native samples for each peak. The
provenance states no smoothing, interpolation or phase alignment. These checks
establish consistency of the supplied record, not an independent recomputation
of its numerical values or proof of the unobserved solver state.

The owner reports that mesh and hydraulic comparisons meet their declared
screens across all 56 channels. Those pairwise results remain distinct from
the timestep finding. Most large response peaks occur after the hydraulic
model's recorded nonpositive-pressure event, so full-record comparisons retain
their formal single-phase interpretation.

## Decision for the ongoing work

- Proceed with TH6/TH8: they are static controls with no transient timestep.
- Proceed with acquired-data plots, forcing spectra and draft slides. State
  that peak agreement is stronger than full-history agreement.
- Keep the full-history timestep status open. Inspect the flagged Y-force,
  Y-displacement and stress histories for high-frequency content and repeated
  peaks. A phase-error explanation remains a hypothesis until inspected.
- A further 0.125 ms comparison would be a logical next refinement if full
  histories are required to satisfy the unchanged 1% screen. It is not started
  or asserted to pass here. A shortened run would only assess its chosen
  interval and cannot clear the entire one-second record.
- Do not promote all new closure-profile cases to a supposedly verified step,
  or start the long preferred-case record solely because 0.25 ms is smaller.

Presentation wording: “Peak differences between 0.5 and 0.25 ms are below 1%.
Some force and stress histories exceed our 1% waveform screen, so timestep
acceptance remains open.”
