# Part B, Stage 2 — liquid-filled cantilever verification

Current delivery: **30 November 2026**. The original Live Scripts, workbooks, Workbench descriptor and figures are retained by content in [receipt.json](receipt.json). Historical code and results are under [archive](archive/README.md). The independent `team-python` variant, where present in the combined ZIP, remains separate.

## Question, model and inputs

How do the first six bending frequencies of 4, 10 and 20 m LNG-filled cantilevers compare with Euler–Bernoulli theory, and how sensitive are the 10 m frequencies to mesh refinement? The supplied model describes BEAM188, fixed–free restraints, Block Lanczos and undamped unprestressed modes. MATLAB uses E = 213.233 GPa, steel density 8000 kg/m³, LNG density 455 kg/m³, Do = 0.813 m and Di = 0.79394 m. The LNG mass per length is approximately 225.26 kg/m.

## Run order and purpose

| Order | File | What it does / expected outputs |
| --- | --- | --- |
| 1 | `matlab/4m-10m-20m.xlsx` | Updated received FEA frequencies at all three lengths; required input for the analytical script |
| 2 | `matlab/mesh analysis.xlsx` | Received 10 m frequencies at 20, 40, 80 and 160 elements |
| 3 | `matlab/Stage2_EB_Analytical.m` | Computes section properties, cantilever roots and EB frequencies; reads three-length FEA data; writes analytical, all-length comparison, 10 m comparison and error-summary workbooks, plus per-length and combined plots |
| 4 | `matlab/Stage2_Mesh_Convergence.m` | Reads mesh data; writes `Stage2_Mesh_Convergence.xlsx`, `Stage2_Normalised_Convergence.png` and `Stage2_Mesh_Sensitivity.png` |
| Originals | `matlab/EB_vs_FEA.mlx`, `matlab/mesh_convergence.mlx` | Unmodified Live Scripts; the `.m` files are extracted readable code, not independently rewritten solvers |
| Review | `results/`, `data/` | Received exports and CSV views of stored workbook values; see the receipt for exact provenance |

From the repository root, run in MATLAB in a new output directory:

```matlab
repoRoot = pwd;
out = fullfile(repoRoot,'runs','stage2-reproduction-20261130');
assert(~isfolder(out),'Choose a new output folder.');
mkdir(out);
copyfile(fullfile(repoRoot,'part-b','stage-2','matlab','Stage2_*.m'),out);
copyfile(fullfile(repoRoot,'part-b','stage-2','matlab','4m-10m-20m.xlsx'),out);
copyfile(fullfile(repoRoot,'part-b','stage-2','matlab','mesh analysis.xlsx'),out);
cd(out);
Stage2_EB_Analytical
Stage2_Mesh_Convergence
```

Both scripts clear workspace variables and write into the working directory. The two required workbooks must be copied before running either script. This reproduces postprocessing from received FEA data; it does not solve an ANSYS model. MATLAB and ANSYS were not run during this integration.

## What the outputs mean

The revised three-length workbook now uses the selected 80-element results for the 10 m column: **5.508, 32.56, 84.16, 149.79, 224.03, 303.06 Hz**. The older 40-element values remain in the archived snapshot and some received mode screenshots; do not mix them with the selected comparison.

The saved final pairwise mesh change (80 → 160 elements) is at most **0.1189296%**, below the script's **1%** screen. This is a mesh-sensitivity statement. Analytical disagreement is larger: the mean absolute relative errors across modes 1–6 are **43.2132% (4 m), 18.1282% (10 m), and 6.5455% (20 m)**. FEA frequencies lie below EB predictions, with a growing gap at higher modes. The pattern is consistent with the differing beam assumptions, but a small mesh change alone does not validate those assumptions or explain all error.

`Stage2_All_Lengths_Comparison.xlsx` records signed errors for each mode and length; `Stage2_Error_Summary.xlsx` summarizes absolute errors. `Stage2_Mesh_Convergence.xlsx` reports changes between successive meshes, using the finer frequency in the denominator. CSV files are readable views of saved values, not a new solver run.

## Native ANSYS limitation and handoff

The new `ansys/upload/stage-2.wbpj` is a Workbench project descriptor, not a self-contained archive. Referenced Mechanical/geometry/EngineeringData files remain absent. The earlier alternate descriptor is retained for traceability. A matching `stage-2_files` directory or complete `.wbpz` is required for a native rerun.

Stage 2 informs element, fluid-mass and mesh reasoning. It does not automatically validate Stage 3 loop geometry or Stage 4 PIPE288 transients, pressure loads or timesteps. This import changes documentation and received Stage 2 evidence; it does not recouple or rerun Stage 4.
