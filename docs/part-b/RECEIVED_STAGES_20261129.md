# Received Stage 1–3 packages and Stage 4 interface review

Received 29 November 2026 in `OneDrive_1_29-11-2026.zip`. Import authority is the supplied team archive. No code is imported from Beau's separately reviewed example notebook; that attachment was a comparison example, not an instruction to replace our Stage 4 model.

## Package accounting

| Nested package | Original entries | Disposition |
| --- | ---: | --- |
| `MECH0074_Stage1.zip` | 22 | All retained, including the full five-second pressure field |
| `stage2 upload.zip` | 37 | Source, data, figures and Workbench descriptor retained; byte-identical repeated files mapped to shared paths |
| `stage2.zip` | 9 | Duplicate workbooks mapped to the same retained files; six additional mode screenshots and the distinct Workbench descriptor retained |
| `Stage_3_ansys.zip` | 2 | Native macro and instructions retained exactly |

The receipts account for all 70 entries as 56 unique retained paths. Two plain MATLAB scripts were extracted from the Live Scripts and five CSV views were copied from stored workbook cells. Original `.mlx`, `.xlsx`, `.wbpj`, CSV, MAT, images and documentation are preserved with unchanged bytes. Individual authors are not inferred from archive filenames; original attribution is retained.

## Stage 1 to Stage 4

The supplied Stage 1 baseline and the existing Stage 4 illustrative hydraulic preparation share the declared 100 m length, 455 kg/m³ density, 1100 m/s reference wave speed, 1.5 m/s initial velocity, 20 ms baseline closure, 0.7 MPa initial absolute pressure and 101325 Pa external pressure. This is a parameter-contract comparison, not a fresh cross-solver validation or a claim that the received MAT file generated the historic B32 loads.

Stage 1 supplies absolute pressure, transmural pressure and transient increments as distinct outputs. Stage 4 must use the increment when its initial state already includes steady pressure. Actual bend stations, geometry variants and closure changes must use their own declared hydraulic case. Do not substitute the benchmark monitor positions for bend centres.

Stage 1's five-second pressure field is useful retained input data. It does not close Stage 4's missing longer structural simulation. Its fitted/padded valve-pressure spectrum and Stage 4's unpadded Hann modal-forcing spectra have different estimation conventions. Compare the physical definitions before comparing numeric peak labels.

Both records explicitly flag single-phase continuation after nonpositive pressure. The received minimum of −50750 Pa and first nonpositive sample near 0.20136 s remain model-limit evidence, not physically valid LNG pressures.

## Stage 2 to Stage 3/4

The 10 m frequencies in the three-length workbook are the same stored values as the **40-element** mesh column. The final analytical-comparison script uses the **80-element** column. The mode screenshot filenames from `stage2.zip` correspond to the coarser values. These records are preserved and labelled rather than silently replacing one with the other.

The received 80-to-160-element mesh screen is approximately 0.119% against a 1% criterion. The saved 10 m analytical comparison has much larger mode-dependent deviations, approximately −1.13% to −35.93%. Passing the mesh screen does not explain or remove the formulation/model difference from Euler–Bernoulli theory.

Stage 2 documentation reports BEAM188 and LNG added mass; Stage 3's macro explicitly uses BEAM188 with `SECCONTROL` added mass. Stage 4 uses its separately checked PIPE288 formulation and native pressure treatment. The Stage 2 mesh choice is not transferred as universal verification of the loop or transient calculation.

The two `.wbpj` files are different descriptors, both reporting 2023 R1. Referenced Mechanical/geometry/EngineeringData files and a `.wbpz` archive are missing. Source and postprocessing are packaged; native-model reproduction remains incomplete until the corresponding project data are supplied. No replacement Workbench model is fabricated.

## Stage 3 to Stage 4

The received macro exactly matches the Git blob `08ccb5a859c14937c440eee40c2b781a73033686` already retained on Stage 4. Default geometry is the same supplied 6 m-leg, 4 m-top, 1.4 m-bend source. It extracts 30 modes and classifies XY/Z content with length-weighted squared translations.

The new archive has no solver outputs. Stage 4's earlier received modal evidence, derived cold/modal handoff, mode matching and transient records retain their existing dates and scope. Source identity establishes continuity, not a new solver result. Plane-classification percentages are not effective modal masses; modal signs, mass normalization and shape matching still matter for generalized forcing.

## Current completion status

Repository import and documentation are complete when the branch commits and integrity verification are recorded. MATLAB and ANSYS were not executed for this import. Existing source/evidence remains unchanged. Outstanding native Stage 2 dependencies, absent new Stage 3 result exports, Stage 4 timestep waveform sensitivity, physical limits and missing longer structural record remain explicitly open.
