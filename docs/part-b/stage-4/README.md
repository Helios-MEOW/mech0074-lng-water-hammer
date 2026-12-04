# Stage 4: coupled response and model excitation

The completed one-second study, plotting code and native animation workflow are consolidated on `Helios-MEOW/b4-coupled-response`.

Start with **[the final handover and reproduction guide](HANDOVER.md)**. It explains the engineering question, why each calculation is needed, execution order, exact inputs, expected outputs, units, interpretation and unresolved limits.

| Need | Read |
| --- | --- |
| Find every production script and native macro | [Source catalogue](CODE_GUIDE.md) |
| Reproduce the response comparisons | [Comparison suite](response-comparisons.md) |
| Explain which modes the loads can excite | [Modal-forcing analysis](completion-analysis.md) |
| Reproduce the two embedded animations | [Handover commands](HANDOVER.md#3-fast-route-reproduce-figures-from-existing-evidence) and [native export details](native-animation.md) |
| Record the final seven-slide explanation | [Recording guide](recording-ready.md) and [speaker script](recording-script.json) |
| Understand thermal-only effects | [TH6/TH8 review](thermal-results-review.md) |
| Understand remaining numerical sensitivity | [Timestep history review](timestep-histories-review.md) |
| Read derivations and original verification progression | [Archived formulation guide](historical-formulation-guide.md) |
| Integrate teammates' code later | [Branch map](../../BRANCHES.md) |

Slower closure gives the clearest reduction in reported one-second peaks. Longer legs create a trade-off. Pressure loading couples to the selected modes, but sustained resonance and later response peaks remain unassessed. The preferred-design long run is uncompleted; no new solve is scheduled by this handover. Formal single-phase continuation, timestep waveform sensitivity and the absence of code-compliance verification remain explicit qualifications.
