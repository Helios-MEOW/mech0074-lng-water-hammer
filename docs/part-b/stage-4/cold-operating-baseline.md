# Stage 4: define the state before valve closure

Start with [the mathematical specification](cold-operating-baseline.tex). This is a preparation step: no operating-baseline macro or new solver results are supplied here. The immediate owner action is [reviewing the existing b4verify02 run](review-existing-run.md).

## Learning sequence

1. Separate the installation reference, thermal-only diagnostic and actual pre-closure operating state. Explain which loads belong to each.
2. Identify the physical orientation and support arrangement. The source calls its XY geometry a plan view; its labels for vertical legs describe the drawing and do not establish gravity.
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
| Mesh/interpolation | All nine thermal case CSVs received | Finish full verification review before recording an accepted choice |
| Gravity | Direction and inclusion unresolved; source says plan view | Establish physical orientation or justify an explicit omission; do not infer negative Y |
| Added mass | Source uses steel density plus LNG mass per length | Audit assembled mass and gravity reactions; thermal static checks did not test mass |
| Steady pressure | Brief gives 0.7 MPa internal absolute and 0.101325 MPa external | Decide whether uniform teaching pressure is an adopted baseline approximation; actual network profile is not supplied |
| Pressure implementation | Existing thermal model is BEAM188 with a CTUBE section | Specify equivalent loads and included pressure strains/stresses, or verify an appropriate pipe-element route before adoption |
| Hydraulic location | Local loop coordinates known; reservoir offset and full route unknown | Obtain actual bend stations and simultaneous histories before physical surge forcing |
| Prestress treatment | Original modal reproduction was unprestressed | Compare the chosen cold-state formulation with an otherwise matching reference; do not reuse modes by assumption |

## Proposed calculation sequence

These are proposed cases, not a ready-to-run driver. Preserve the thermal suite as a separate record.

| Case | Loads and formulation | Purpose |
| --- | --- | --- |
| T | Thermal, same accepted mesh and constant material convention | Re-establish the reference on the selected representation |
| G | Gravity only, if included | Verify mass, direction, support reactions and load integration |
| P | Declared steady-pressure representation only | Verify pressure force/moment balance and stress/strain conventions |
| O-L | T + G + P, fixed linear stiffness and supports | Establish the candidate linear operating state and check component superposition |
| O-N | Same declared loads, with geometric effects | Assess the consequence of geometric/prestress effects before choosing a dynamic linearisation |

If G is omitted, record why and exclude it consistently from O-L and O-N. O-N requires the pressure-load direction and section treatment to be defined consistently; simply turning on a nonlinear option is not a complete specification.

Record total and component displacements, all support reaction components, signed section resultants and stated nominal stress components. Compare the same locations and section fibres. Retain native files needed for a subsequent prestressed modal analysis. Keep numerical acceptance, model-form adequacy and any code interpretation as separate conclusions.

## Deliverable

The next accepted deliverable will be a documented cold operating equilibrium, its load checks, and a justified modal reference for surge analysis. It does not yet include the physical pressure transient or the design modifications. No material, gravity, pressure, damping or network unknown is silently assigned a value in `preparation.json`.
