# Supplied reference inventory

`CFD_Course-main/` is the complete, unchanged extraction of the user-supplied `CFD_Course-main.zip`: 271 files, including four notebooks. Archive SHA-256: `e182a6ceead28b3a3a14777a5c514b0e4e88843487fdec78e9ba4572bb5ba017`.

`SHA256.json` records every extracted file's SHA-256. Run `python3 scripts/verify_references.py` to detect missing, modified or additional files. Empty directories are not represented by Git.

| Material | Location / use |
| --- | --- |
| Water-hammer examples | `CFD_Course-main/MECH0074/WaterHammer/`; MOC, valve closure, bend forces and Colab entry point |
| OpenFOAM teaching cases | Lecture folders; case layouts, meshing and post-processing examples |
| Molecular notebook | `CFD_Course-main/MD_LAMMPS_prebuild_using_conda_colab.ipynb` |
| Cavity plotting notebook | `CFD_Course-main/Lecture2/cavity/plot_cavity_samples.ipynb` |

These examples have not been executed or scientifically validated by this import. Preserve original notices and attribution. No licence grant is inferred from possession of the ZIP. Any adapted group code belongs outside this snapshot, with its source and changes documented. Inspect notebook installation/download commands before execution.

The separate MECH0074 lecture/paper archive and MECH0026 report are not included here. The existing parameter transcription remains provisional until checked against the original brief. Do not treat the teaching notebook's 600 m, water-like baseline as the LNG coursework baseline.
