# Part B, Stage 2 — liquid-filled cantilever verification

The received `stage2 upload.zip` and `stage2.zip` packages contain MATLAB Live Scripts, ANSYS Workbench project descriptors, frequency workbooks and figures. All original files are retained by content; exact duplicates share a repository path. [receipt.json](receipt.json) records every original entry and its destination. Both distinct Workbench descriptors are preserved. The [received README](received-readme.txt) remains unchanged; use the corrected instructions below for actual supplied filenames.

## Question and model

How do the first six bending frequencies of 4, 10 and 20 m LNG-filled cantilevers compare with Euler–Bernoulli predictions, and how sensitive are the 10 m results to mesh size?

The supplied documentation specifies BEAM188, fixed–free restraints, Block Lanczos, undamped unprestressed modes and LNG represented by approximately 225.26 kg/m of added mass. MATLAB uses E = 213.233 GPa, steel density 8000 kg/m³, LNG density 455 kg/m³ and diameters 0.813 / 0.79394 m. These are supplied model descriptions; the underlying Mechanical model files are absent from this upload.

## Code, data and execution order

| Order | File | Purpose / expected output |
| --- | --- | --- |
| 1 | [data/frequencies_4m_10m_20m.xlsx](data/frequencies_4m_10m_20m.xlsx) | Received first-six bending frequencies at three lengths; the 10 m column matches the 40-element column of the mesh workbook |
| 2 | [matlab/mesh analysis.xlsx](<matlab/mesh analysis.xlsx>) | Received 10 m frequencies at 20, 40, 80 and 160 elements |
| 3 | [Stage2_EB_Analytical.m](matlab/Stage2_EB_Analytical.m) | Section/mass properties, cantilever roots, analytical frequencies, selected 80-element 10 m FEA comparison, Excel tables and three PNG figures |
| 4 | [Stage2_Mesh_Convergence.m](matlab/Stage2_Mesh_Convergence.m) | Reads the mesh workbook; exports relative changes, normalized frequencies and two comparison figures |
| Originals | [EB_vs_FEA.mlx](matlab/EB_vs_FEA.mlx), [mesh_convergence.mlx](matlab/mesh_convergence.mlx) | Original Live Scripts; readable `.m` copies were extracted from their embedded code without changing equations or numerical values |
| Received outputs | [results](results) | Original exported tables, plots and mode screenshots; these were not regenerated during import |

CSV views of the five principal workbooks are also provided beside the source/results tables. They copy stored sheet values without recalculating them; their identities and source workbooks are recorded in the receipt.

The source README refers to `.m` filenames that were absent from the archive. The two plain-text scripts now provide those entry points. It also refers to `mesh analysis(1).xlsx`; the actual supplied file and code use `mesh analysis.xlsx`.

Run postprocessing on the owner's MATLAB installation in a fresh folder. Both scripts clear workspace variables and write outputs to the current directory:

```matlab
repoRoot = pwd;
out = fullfile(repoRoot,'runs','stage2-reproduction');
assert(~isfolder(out),'Choose a new output folder.');
mkdir(out);
copyfile(fullfile(repoRoot,'part-b','stage-2','matlab','Stage2_*.m'),out);
copyfile(fullfile(repoRoot,'part-b','stage-2','matlab','mesh analysis.xlsx'),out);
cd(out);
Stage2_EB_Analytical
Stage2_Mesh_Convergence
```

This reproduces the analytical comparison and plotting from received data; it does not run ANSYS. No MATLAB execution was performed during import.

## Keep the mesh identities separate

| Source | 10 m bending frequencies, modes 1–6 / Hz | Meaning |
| --- | --- | --- |
| Three-length workbook / 40-element mesh column | 5.5079, 32.5687, 84.2359, 150.0725, 224.7281, 304.474 | Received coarser reference; several supplied mode screenshots use these values |
| Analytical comparison script / 80-element mesh column | 5.508, 32.56, 84.16, 149.79, 224.03, 303.06 | Selected 0.125 m mesh for the 10 m comparison |
| Finest mesh column, 160 elements | 5.508, 32.558, 84.142, 149.72, 223.85, 302.7 | Reference for the final pairwise mesh screen |

The saved `Stage2_Mesh_Convergence.xlsx` reports a maximum 80-to-160-element change of **0.1189296%**, below the supplied **1%** criterion. This supports that pairwise mesh screen. It does not establish agreement with beam theory: the saved 80-element comparison differs from Euler–Bernoulli by approximately −1.13% to −35.93% across the six modes. Element formulation and physical assumptions need their own explanation. Do not present the mesh percentage as an analytical-validation error.

## ANSYS package limitation

[ansys/upload/stage-2.wbpj](ansys/upload/stage-2.wbpj) and [ansys/alternate/stage-2.wbpj](ansys/alternate/stage-2.wbpj) are different XML project descriptors. Both identify Workbench 2023 R1 and reference external geometry/Mechanical files, including `.agdb`, `.mechdb` and EngineeringData files. Neither companion project directory nor a `.wbpz` archive was supplied.

Therefore, the repository preserves the received project records and results but does **not** claim a self-contained ANSYS rerun. To complete native reproduction, supply a Workbench archive with the referenced project data, or the full matching `stage-2_files` directory. Keep both existing descriptors until the matching complete project is identified. The provided results can still be reviewed and the MATLAB postprocessing can be reproduced.

## Handoff to Stage 3/4

Stage 2 informs element, fluid-mass and mesh reasoning. Its cantilever mesh choice and analytical errors do not automatically validate the expansion loop, its pressure formulation or its transient timestep. Stage 3 uses its own loop geometry; the retained Stage 4 response uses PIPE288 with separate component checks. Preserve this distinction when explaining the progression between stages.
