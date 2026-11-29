# TH6 and TH8: owner-run thermal controls

Status: completed static load steps and cold-state exports observed in the
supplied MAPDL 2024 R1 logs. The scalar thermal summaries are also supplied.
This is an inspection of native exports, not a rerun of the solver or an
independent numerical postprocessing calculation.

## Reported comparison

Both cases use uniform cooling from 293 K to 111 K, zero gravity and zero
internal/external pressure loads. The leg lengths are 6 m and 8 m respectively.
The metadata retains the same section, material properties, 32 chords per bend
and 0.25 m straight-element size. Each end fixes all six degrees of freedom.

| Reported quantity | TH6: 6 m legs | TH8: 8 m legs |
| --- | ---: | ---: |
| Maximum thermal displacement magnitude / mm | 25.202 | 29.591 |
| Anchor X-force magnitude / kN, approximately equal at both ends | 41.619 | 24.877 |
| Anchor Z-moment magnitude / kN m, approximately equal at both ends | 212.665 | 152.996 |

Values are rounded unit conversions of `ThermalSummary.csv` and
`AnchorReactions.csv`. The force and moment rows identify components, not
newly calculated vector norms. Signed reactions reverse between the ends.

The longer loop moves more during isolated cooling while developing smaller
anchor X-forces and Z-moments. This supports a thermal accommodation benefit in
restraint demand. It does not establish improvement in every stress component,
total operating movement, or transient response. The earlier L8 transient
comparison includes gravity, steady pressure, changed hydraulic stationing and
its own damping calibration, so the two comparisons answer different questions.

## Completion and checks observed

Both logs contain `LOAD STEP 1 SUBSTEP 1 COMPLETED` at result time 1 and
`B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS`. Their metadata reports one result
set with the expected load step, substep and time, and `result_set_verified=1`.
`solver_cnvg_raw=0` also appears, as in the established linear static workflow.
The completed load step and readable result identity are the completion evidence;
the raw CNVG field alone is not used to declare failure or acceptance.

Both native load-balance files report passing force and moment screens:

| Native reported residual | TH6 | TH8 | Declared tolerance |
| --- | ---: | ---: | ---: |
| Force norm / N | 0.00181583 | 0.00609493 | 1 |
| Moment norm about the origin / N m | 0.0148818 | 0.0290606 | 1 |

The supplied endpoint rows show zero constrained translations. The inspected
metadata confirms zero pressure load and gravity rather than the combined cold
operating case. These are native reported screens, not independently recomputed
equilibrium or displacement checks.

Each solver log contains one warning: an internal fluid material/free surface
is specified without vertical acceleration. This matches the deliberately
retained fluid-section definition and zero-gravity thermal load decomposition.
For this static control, fluid inertia is not a load and gravity has intentionally
been removed. No ERROR or FATAL marker was found in the supplied solver logs.
Keep the warning in the evidence record; this review does not claim a clean
warning-free solve.

The standalone `.err` files, launcher transcripts, final wrapper progress files
and executed-input manifest were not among these attachments. Add them to the
owner's eventual compact ZIP to close execution provenance. The cold export
marker is in the solver output; the wrapper's later marker is not asserted to
have been observed here. No rerun is requested solely to obtain those files.

## Display orientation versus physical orientation

To change an existing MAPDL plot's camera to an isometric view:

```text
/VUP,1,Y
/VIEW,1,1,-1,1
/REPLOT
```

For a face-on view of the loop's XY plane:

```text
/VUP,1,Y
/VIEW,1,0,0,1
/REPLOT
```

The GUI route is **Utility Menu > PlotCtrls > Pan, Zoom, Rotate**. These controls
change the display and leave the solved coordinates, gravity and results alone.
They need an existing plot to replot. Sources:
[Ansys /VIEW](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_VIEW.html)
and [Ansys /VUP](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_VUP.html),
accessed 28 November 2026. These are 2024 R2 online command references; the
observed execution release is 2024 R1.

The local animation renderer already supports `--view upright-iso`, `--view
iso`, `--view xy`, `--view xz`, `--view yz`, and custom `--azimuth`/`--elevation`.
Those options require only a local rerender of the existing animation exports.

A physically vertical loop under gravity is a different operating case. It
requires consistent gravity, hydrostatic pressure/head and restraint definitions
and a new cold-state calculation. For the isolated isotropic, uniformly cooled,
zero-gravity controls, a rigid rotation of the complete model and restraints
would rotate vectors without changing displacement magnitudes. A camera change
must not be presented as a new physical-orientation experiment.

## Provenance

The adjacent `thermal-review-receipt.json` records hashes of all 24 supplied
files. Selected scalar exports are retained under
`results/selected/stage4/thermal02-review/`. Full native result files remain
with the owner. No ANSYS, numerical checker, figure rendering or tests were
executed in the assistant environment for this review.
