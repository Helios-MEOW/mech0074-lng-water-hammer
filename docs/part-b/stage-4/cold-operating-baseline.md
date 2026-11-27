# Stage 4: define the state before valve closure

Start with [the mathematical specification](cold-operating-baseline.tex). The [three-case linear operating batch](cold-state-run.md) is now prepared, with the [superposition derivation](cold-state-superposition.tex). Owner execution and acceptance remain pending. The owner has supplied G32 and G64 gravity exports and solver logs; both reported balance screens pass and both static steps and exports completed in 2024 R1. [The owner-local comparison](gravity-check.md) passes both cases and all six quantities, with a largest change of 0.366618% against the 1% criterion. The scoped gravity response screen is accepted. The [four-case full-loop pressure formulation suite](loop-pressure.md), whose [derivation](loop-pressure.tex) defines diagnostic pressure and terminal-force conventions, is also complete. Its owner numerical report passes all cases and 29 comparison groups; the four transcripts confirm completed solves and exports. [The review](loop-pressure-result-review.tex) accepts the declared static response screens with the documented zero-gravity warnings. Remaining secondary evidence is deferred to final ZIP archives. Uniform teaching pressure is adopted for the illustrative baseline; the actual network profile and physical terminal traction remain unresolved. The thermal numerical screens have passed and the supplied macro source is owner-confirmed; raw thermal logs/native identity remain under review.

## Learning sequence

1. Separate the installation reference, thermal-only diagnostic and actual pre-closure operating state. Explain which loads belong to each.
2. Use the horizontal XY orientation adopted by the owner on 27 November 2026, with physical gravity in negative Z. The source plan-view description supports this explicit modelling assumption; the brief itself does not specify orientation. Retain arrangement A for the first diagnostic.
3. Account once for steel and contained LNG mass. Define the gravity load from the confirmed direction, and use support-force balance to check its implementation.
4. Distinguish initial absolute pressure, external pressure and surge increment. State the pressure free body, terminal contributions and pressure-stress convention before applying loads.
5. Calculate component cases and their combined linear response once the inputs are settled. Use superposition as an implementation check under unchanged stiffness and boundary conditions.
6. Assess whether the cold preloaded state changes the modal basis sufficiently to matter to the intended response. Match mode shapes as well as comparing frequencies.

The pressure-loading and modal software references are cited in the LaTeX specification. They are vendor documentation for implementation semantics, rather than experimental validation of this loop. The cited releases differ from the owner's observed 2024 R1; proposed commands and outputs require local verification in that release.

## Input decisions before implementation

| Input | Current evidence | Required treatment |
| --- | --- | --- |
| Geometry | Source-defined 6 m legs, 4 m top straight and four 1.4 m bends in XY | Preserve nominal geometry while selecting the numerical representation |
| Installation reference | Stress-free geometry at 293 K adopted for the thermal diagnostic | Carry this assumption explicitly into the candidate baseline |
| Supports | Thermal diagnostic uses arrangement A: terminal anchors, no intermediate guides | Retain A as the proposed reference; document the operating support interpretation |
| Mesh/interpolation | All 308 thermal case checks and 42 comparisons pass | Use the reviewed 192-element PIPE288 representation for this linear baseline; pressure/dynamic mesh checks remain separate |
| Gravity | Horizontal XY loop adopted; physical gravity (0, 0, −9.81) m/s²; G32/G64 balance screens reported pass | All six quantities pass the 1% paired screen; retain the 192-element mesh for baseline preparation |
| Added mass | Source uses steel density plus LNG mass per length | Audit assembled mass and gravity reactions; thermal static checks did not test mass |
| Steady pressure | Brief gives 0.7 MPa internal absolute and 0.101325 MPa external | Uniform teaching pressure is adopted explicitly for OL32/OX32; actual network profile remains unconfirmed |
| Pressure implementation | PIPE288 component controls passed | Use the same thick-pipe, native-fluid formulation for PH32/OL32/OX32 |
| Hydraulic location | Local loop coordinates known; owner authorised an illustrative network | Centre the loop in a stated 100 m route, retain common-clock travel delays; do not label it the actual team network |
| Prestress treatment | Original modal reproduction was unprestressed | Compare the chosen cold-state formulation with an otherwise matching reference; do not reuse modes by assumption |

## Proposed calculation sequence

The fixed-stiffness OL32/OX32 cases are prepared and PH32 supplies common ambient. The earlier PT32, PG32 and PP32 cases are reused; do not rerun them. A geometrically nonlinear operating calculation remains outside this first batch. G32 and G64 have completed static steps and exports in the supplied 2024 R1 logs, and their reported weight and moment balances pass. The received owner-local report passes their full six-quantity comparison; it does not establish pressure or dynamic mesh sensitivity. Processor-zero error-file coverage and native identity remain outside the received record. Preserve the thermal suite as a separate record.

| Case | Loads and formulation | Purpose |
| --- | --- | --- |
| T | Thermal, same accepted mesh and constant material convention | Re-establish the reference on the selected representation |
| G32 / G64 | Both owner runs and passing Python comparison received | Verify weight, reactions, load integration and gravity response sensitivity |
| P | Declared steady-pressure representation only | Verify pressure force/moment balance and stress/strain conventions |
| O-L | T + G + P, fixed linear stiffness and supports | Establish the candidate linear operating state and check component superposition |
| O-N | Same declared loads, with geometric effects | Assess the consequence of geometric/prestress effects before choosing a dynamic linearisation |

Gravity is included in the proposed operating baseline following the adopted orientation. O-N requires the pressure-load direction and section treatment to be defined consistently; simply turning on a nonlinear option is not a complete specification.

Record total and component displacements, all support reaction components, signed section resultants and stated nominal stress components. Compare the same locations and section fibres. Retain native files needed for a subsequent prestressed modal analysis. Keep numerical acceptance, model-form adequacy and any code interpretation as separate conclusions.

## Deliverable

The next accepted deliverable will be a documented cold operating equilibrium, its load checks, and a justified modal reference for surge analysis. It does not yet include the physical pressure transient or the design modifications. Adopted assumptions are recorded explicitly in `preparation.json` and `illustrative-network.json`; unconfirmed actual-network inputs remain distinct.
