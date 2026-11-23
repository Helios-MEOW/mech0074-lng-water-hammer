# Stage 1 improvement register

## Evidence boundary

The latest OneDrive_1_11-23-2026.zip contains the same nested MECH0074_Stage1.zip and stage2.zip as the earlier handover. The MATLAB package is imported evidence, not a new local run by this project. Observations below refer to its source and saved outputs reviewed before this documentation increment. No numerical work has been executed for this increment.

## Priorities

| ID | Observation in the supplied package | Proposed change and reason | Current status |
| --- | --- | --- | --- |
| B1-01 | The solver implements linear lossless acoustics, but the derivation is mainly summarised in MODEL.md. | Derive continuity, compressibility, momentum, characteristics and boundary conditions; distinguish small density changes from incompressibility. | LaTeX formulation prepared; discussion pending. |
| B1-02 | The input file supplies c = 1100 m/s; a compliant-pipe estimate is printed separately. | Declare rigid-wall benchmark assumptions. Treat effective wave speed as a separate, restraint-dependent study. | Benchmark assumption documented; sensitivity not run. |
| B1-03 | The mesh sweep is N = 20, 40, 80, 160, 320, 400. Saved RMS errors are 0.0229% at 320 and near round-off at 400. | Explain characteristic/grid and closure-end alignment; extend systematic refinements and test off-grid events instead of inferring general accuracy from the aligned case alone. | Planned; acceptance thresholds to be discussed. |
| B1-04 | At fixed 1 m spacing, reducing Courant number from 1 to 0.25 increases saved RMS error from about 0.072% to 13.82%. | Derive and diagnose interpolation-induced diffusion; separate it from physical damping and from joint space/time refinement. | Planned. |
| B1-05 | The FFT uses t >= 0.1 s, a Hann window, zero-padding, fitted peaks, and a hard-coded search over 1–30 Hz. | Compare record lengths and cycle periods; distinguish fitted peak spacing from resolving power; make the search band case-dependent before changing pipe length. | Planned. |
| B1-06 | Four pressure histories are already provided. | Add event annotations and a pressure–distance–time map. Explain the 10 m first peak analytically rather than merely displaying it. | Analytical prediction documented; no new plot generated. |
| B1-07 | Negative absolute pressure and first zero crossing are reported. | Preserve the ideal benchmark; identify the actual mixture bubble-point threshold when properties are available. Do not clip pressure or shift the physical initial state to conceal the limitation. | Physical threshold unresolved. |
| B1-08 | Friction is omitted. | Quantify that approximation in a separate sensitivity case. A frictional run must start from a compatible steady pressure/velocity field. | Viscosity/roughness and model choice unresolved. |
| B1-09 | The exported data distinguish absolute, transmural and incremental pressures and preserve a common time axis. | Retain this interface, add case provenance and ensure future stations/lengths belong to the group's own geometry. | Interface requirements retained; no new export. |
| B1-10 | Theory agreement is described as validation in some filenames. | Use verification for agreement with the stated equations; reserve physical validation for appropriate independent observations. | Distinction documented. |

## Next work, in sequence

1. Discuss the model formulation and physical meaning.
2. Derive the numerical update and select meaningful checks.
3. Implement a small MATLAB baseline with owner-run commands.
4. Inspect the owner's logs and results before claiming verification.
5. Investigate B1-03/B1-04/B1-05, then prioritize physical sensitivities.

The current source is not an approved industrial design model. No code-compliance conclusion or selected Stage 4 geometry follows from these analytical checks.
