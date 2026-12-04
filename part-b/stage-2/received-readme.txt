1. Project Overview

This project investigates the first six bending natural frequencies of LNG-filled cantilever pipes with lengths of 4 m, 10 m and 20 m. Finite element results are compared with Euler–Bernoulli analytical predictions. A mesh convergence study is conducted using the 10 m cantilever to assess numerical sensitivity and justify the selected element size.

2. Software Requirements

ANSYS Workbench 2023 R1

MATLAB

3. Model Configuration

Element type: BEAM188 (Timoshenko beam formulation)

Eigensolver: Block Lanczos

Boundary conditions: Fixed–free

Pipe material: 304 stainless steel

LNG representation: Uniformly distributed mass of approximately 225.26 kg/m

Selected element size: 0.125 m

Analysis type: Undamped modal analysis without pre-stress

4. File Organisation

ANSYS: Archived Workbench project containing the finite element models and analysis settings.

MATLAB: Scripts for Euler–Bernoulli analytical calculations, frequency comparison and mesh convergence analysis.

Data: Original FEA frequency data and mesh convergence results.

Figures: Selected bending mode shapes, analytical comparison plots and mesh convergence plots.

5. Instructions for Reproduction

Restore the ANSYS Workbench archive (.wbpz) and open the corresponding Modal analysis systems.

Verify the geometry, material properties, distributed mass, boundary conditions and mesh settings.

Solve the models if necessary and extract the first six distinct bending natural frequencies, excluding axial and torsional modes and duplicate orthogonal bending modes.

Open MATLAB and set the current working directory to the MATLAB folder.

Run Stage2_EB_Analytical.m to calculate the analytical frequencies and reproduce the 10 m FEA comparison.

Ensure that mesh analysis(1).xlsx is located in the MATLAB working directory, then run Stage2_Mesh_Convergence.m.

The scripts export the calculated results as Excel files and the corresponding figures as PNG files.

6. Mesh Convergence

The 10 m cantilever was investigated using 20, 40, 80 and 160 elements. Refinement from 80 to 160 elements produced a maximum relative frequency change of approximately 0.119%, below the adopted 1% convergence criterion. This supports the selection of a 0.125 m element size for the investigated 10 m model.

7. Model Limitations

The LNG is represented by distributed mass rather than an explicit fluid domain. Differences between the analytical and finite element predictions may arise from shear deformation, rotary inertia and other modelling assumptions. The mesh convergence assessment establishes numerical stability for the investigated model but does not independently establish physical accuracy.

8. Original and Developed Materials

The geometric dimensions and material properties were specified in the coursework brief. The ANSYS models, MATLAB calculations, numerical comparisons and mesh convergence analysis were developed for Stage 2 of this coursework.