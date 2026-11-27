# Stage 4 input contract

All numerical exports use SI units. This document defines the handoff; it does not certify that the inputs have arrived or that the current prototype implements every loading option. Scientific definitions and derivations are in [formulation.tex](formulation.tex).

## 1. Source identity

Record case ID, geometry revision, source commit or immutable snapshot, solver/version, units, coordinate basis and the command used for every result. Preserve the originals and record any conversion.

| Document | SHA-256 |
| --- | --- |
| MECH0074_CW1_2026_27_v5.pdf | caed2203a6651208bc1fc657e28417129cc8fab1e3f25ad149ea2ae5e8729eb5 |
| MECH0074_Part_B_Stage_3.pdf | 211e8c2b4b5e61d0a3ca565cffd8647e02db3f786a864dcaa1e7cb0fb4f6f685 |

The brief supplies teaching values. The Stage 3 report supplies reported geometry and support choices. The PDFs are source documents, not numerical datasets. This change does not add them to Git.

## 2. Geometry and supports

Supply the native model or a model-generation input, plus:

- Exact centreline coordinates, connectivity, element formulation and section properties.
- Whether each reported length is a tangent-to-tangent straight, an overall dimension or another measurement.
- Four arc centres, radii, start/end points, downstream tangent directions and model node IDs.
- Terminal straight lengths, anchor coordinates, guide coordinates and restrained degrees of freedom.
- Global frame, direction of gravity and whether gravity is included in the reference state.
- Network origin, reservoir/valve locations, total hydraulic length and bend stations; distinguish bend inlet, midpoint and outlet stations.
- Any support stiffness, friction, gaps or contact. Identify ideal guides as assumptions.
- Whether geometry is specified at installation or in the cold state, and which geometry is used for hydraulic stationing.

The illustrative tangent sequence in the derivation is not an exported geometry. Do not infer terminal straight lengths, hydraulic positions or modal normalisation from figures.

## 3. Hydraulic handoff

Supply simultaneous local histories on the common closure time origin. Metadata must include:

- Initial local absolute pressure, external absolute pressure and whether the series is absolute, transmural/gauge or incremental.
- Wave speed used and its basis, friction law, hydraulic mesh, timestep, duration and closure law.
- Bend stations and the spatial sampling/interpolation procedure.
- Local velocities for evaluating momentum terms.
- Minimum absolute pressure, phase-limit assumption and any restricted validity interval. Keep the threshold unresolved when composition/property evidence is unavailable.
- Whether the record is a formal verification benchmark or a candidate physical network calculation.

The existing mapper reads a long-format pressure.csv with headers:

~~~text
time_s,station_m,dp_pa
~~~

dp_pa means p_abs(s,t) - p_abs(s,0), not total gauge pressure. Supply one series for each bend station on a shared clock beginning at zero, with zero initial increment. Do not add another delay to an already local trace. The mapper matches station values within 1e-6 m and does not interpolate or extrapolate.

A record at 10, 25 or 50 m is useful only if that station corresponds to the declared bend location. Benchmark monitoring positions do not establish actual bend positions.

## 4. Force and moment mapping

The current bends.csv headers are:

~~~text
bend_id,station_m,bore_m,x_m,y_m,z_m,tin_x,tin_y,tin_z,tout_x,tout_y,tout_z
~~~

x_m,y_m,z_m identify the declared force application point; station_m identifies the hydraulic pressure sampling location. These are different concepts: a virtual tangent intersection need not lie on the centreline. Both tangents point downstream. Bend IDs are unique and ordered by increasing station.

Before using this translation-only interface, document:

1. The compact-pressure approximation and the station representing each bend.
2. Whether the force is at the tangent-line intersection or another point proven to lie on its resultant line.
3. The structural degrees of freedom receiving the load.
4. Any offset moment or rigid/distributed transfer needed to preserve the chosen virtual-work representation.
5. Terminal forces and pressure-induced stresses, avoiding duplicated pressure thrust.

The current mapper produces no applied moment history. General offset moments or arc-resolved loads require an FE adapter or an extended interface before those cases can run. Do not silently set a missing moment to zero.

For uniform test pressure, check force and moment sums about one origin with the analytical end contributions. Separately inspect FE reactions under a static load. A closed-free-body check does not predict zero resultant on a transient open segment.

## 5. Structural handoff

Preferred: the complete native model, its inputs and dependencies, supports, material/section definitions, liquid-mass method and named output locations. It must be possible to reproduce the supplied modes on the owner's computer.

For an external reduced model instead, supply:

- Signed eigenvectors at all force/moment degrees of freedom, explicit normalisation and matching generalised masses.
- Frequencies for that same model and equilibrium state.
- Damping assumptions and sensitivity range, justified independently of mesh convergence.
- The cold static state and either tangent-stiffness modes about it or the explicit approximation neglecting prestress.
- Verified displacement, reaction and stress recovery data at the required locations.

Effective modal participation mass is not generalised mass. Magnitude-only contours are insufficient. Native FE may manage modal quantities internally; separate modal CSV files are then unnecessary.

The current modes.csv interface supports only signed translations at coincident bend load points. It is not a complete model exchange and does not provide stress or reaction recovery.

## 6. Cases and outputs

Prepare a baseline, one closure-time modification and one loop-size modification. Select actual settings after the baseline and operational limits are established. A fixed-duration closure-profile comparison is an additional study.

| Quantity | Required reference and coverage |
| --- | --- |
| Thermal movement | Cold equilibrium minus installation displacement, at common physical locations |
| Surge displacement | Increment relative to pre-closure equilibrium, with full monitoring coverage |
| Support force | Total signed cold-plus-surge components; sum nodes within each support before taking its resultant |
| Nominal stress | Total signed longitudinal stress at agreed section fibres, using a stated pressure/section convention |

Combine baseline and incremental components at the same time and location before taking a peak. Report peak time, location and components. Distinguish nominal section stress from local elbow stress; a simple beam calculation does not resolve ovalisation or certify code compliance.

Plan separate checks for formulation, structural mesh, hydraulic resolution, structural timestep, modal truncation, damping and longer records. Frequency separation alone does not select the preferred design.
