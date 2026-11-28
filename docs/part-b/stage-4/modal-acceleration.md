# Modal acceleration candidate

Status: **implemented as source; owner execution and validation pending**. The user wants a substantial reduction from multi-hour runs; 30 minutes per case is a useful target, not a hard cutoff or a promised runtime.

This work is on `Helios-MEOW/b4-modal-acceleration`, based on the Stage 4 branch. It leaves the full-transient implementation, completed B32, active M64, and their inputs unchanged. No simulation, numerical checker, test suite or LaTeX build has run in the assistant environment.

## What changes

The original `TRNOPT,FULL` job solves the physical equations at each time step. The candidate uses `TRNOPT,MSUP` and mass-normalized Block Lanczos modes. `MXPAND,ALL,,,YES,,YES` calculates element contributions once per extracted mode so the expansion can combine them instead of repeating the full element calculation at every time step. This is the main algorithmic change; four-core SMP is a separate launch option. The original full solver already reuses its factored matrix, so repeated matrix factorization is not the proposed explanation for its cost.

ANSYS does not support thermal loads, or PIPE pressure stresses, in this fast element-combination route. The candidate therefore saves the complete cold-state displacement, anchor reaction and element-end force/moment components first. The dynamic solve contains only incremental bend forces. It adds cold and incremental components before computing norms and nominal longitudinal stress extrema. The [LaTeX derivation](modal-acceleration.tex) states the assumptions and equations.

The incremental model retains the original geometry, 32 circumferential / 5 wall section settings, consistent mass, cold elastic modulus and native liquid density/wetting. Only the constant loads and incremental thermal expansion coefficient are removed. `SFE` face 3 remains present, so the original LNG mass mechanism is retained; zero `ACEL` removes its artificial hydrostatic head. This equivalence must be checked against the full reference. Prestress and pressure-load stiffness remain disabled as in the reference.

Both pressure-wave and structural time grids remain unchanged. The table coordinates keep their original +0.001 s offset. MSUP starts with zero increments at solver time zero; the unforced prelude reaches 0.001 s before physical time starts. Every physical sample is expanded and its actual native time checked. No decimation or interpolation is used to manufacture the CSV grid.

## First owner action: B32 replay

Let M64 and its exports finish. Do not change the active job. Keep the unused H800/T250 drivers on hold if running the original sequential wrapper.

On the owner's computer, update the repository and select this branch. From the repository root, stage the two **modal** B32 candidates using the original prepared folder (the folder containing `run_B32.mac` and the force CSVs):

```bash
git fetch origin
git switch --track origin/Helios-MEOW/b4-modal-acceleration
python3 -m scripts.stage4.prepare_msup --prepared-dir /path/to/b4trans03 --output-dir /path/to/new-b4msup01
```

If already on a local copy of this branch, use `git switch Helios-MEOW/b4-modal-acceleration` and `git pull --ff-only` instead. The staging utility creates `B32_m80` and `B32_m160`. It verifies all 13 original computational input hashes, preserves an exact source snapshot, and records hashes of every new runtime input. It does not regenerate hydraulics or launch ANSYS. Paths above are placeholders for the owner's actual folders.

Copy each complete staged folder to a new directory on the Citrix Windows solver host's local disk, for example under `%LOCALAPPDATA%\MECH0074\b4msup01`. Keep the `source_inputs` subfolder and manifests. Start a fresh disposable MAPDL 2024 R1 session in `B32_m80`, with a unique initial job name such as `B4m080`, SMP and four allocated cores (or fewer if the host allocation requires it). Then:

```apdl
/INPUT,run_msup,mac
```

Run **B32_m80 first**. The next folder never starts automatically. Wait for `B4_MSUP_EXPORTS_COMPLETE_REVIEW_CHECKS` and complete input return. Record wall time from the start of cold setup through final export; retain the launcher transcript. The native phase messages distinguish modal extraction, modal integration and expansion. Exit normally, then review this first run before launching the second if there is any error or unexpectedly poor speed. After a clean first run, repeat in `B32_m160` using a new session and job name.

80 and 160 are initial trial cutoffs, not established adequate mode counts. All mode families are eligible. Eight additional eigenvalues are calculated to avoid cutting through a closely spaced frequency group; the retained cutoff extends to a gap greater than 1e-4 relative. If no such gap is found, the macro stops before the transient. Residual vectors are not used in this first implementation, so adequacy must come from response comparisons and additional modes where required.

## Review accuracy and speed

Return the compact files after normal solver exit, or run the owner-local checker:

```bash
python3 -m scripts.stage4.check_msup --reference-dir /path/to/completed-B32 --coarse-dir /path/to/B32_m80 --fine-dir /path/to/B32_m160 --output /path/to/new-msup-review.json
```

The completed B32 reference folder must include its three detailed response CSVs, RunStatus, cold/transient solver logs and error files. Missing secondary evidence produces a review-required report; it is not a reason to rerun the full reference.

The proposed modal-error screen is **0.1%**, one tenth of the existing 1% discretisation screen. It checks every aligned history sample and peaks, with explicit absolute floors of 1e-8 m, 1 N, 1 N m and 100 Pa for near-zero quantities. It checks changes from the initial state as well as totals, so a large thermal offset cannot conceal an incorrect dynamic component. Both cutoffs are compared with full B32, and with each other. A low-cutoff failure is a request for a higher comparison pair, not proof that the high-cutoff solution is wrong or that it is already converged.

Input hashes, finite values, complete time/entity grids, initial zero increment, damping identity, retained-mode records and native completion/error messages are also checked. A clean screen still reports `numerical_screens_pass_review_pending`: startup configuration, runtime, physical interpretation and native evidence need review. Equality of maximum displacement alone is insufficient.

Compare end-to-end elapsed time with the retained full B32 transcript. No speedup is claimed before this measurement. Accuracy and speed are separate acceptance questions; selecting a modal method does not guarantee a particular runtime.

## H800 and T250 after the B32 check

Once a modal cutoff has demonstrated adequate accuracy and useful speed, the same staging utility supports `--case H800` and `--case T250`, with `--modes` set to the reviewed cutoff(s). It keeps H800's 800 hydraulic cells and T250's 0.00025 s structural step. These remain separate runs. For example, if 160 has been accepted:

```bash
python3 -m scripts.stage4.prepare_msup --prepared-dir /path/to/b4trans03 --output-dir /path/to/new-h800-msup --case H800 --modes 160
python3 -m scripts.stage4.prepare_msup --prepared-dir /path/to/b4trans03 --output-dir /path/to/new-t250-msup --case T250 --modes 160
```

Use the validated modal B32 result as the same-method reference for the new hydraulic and time-step comparisons, retaining the full B32 comparison as the method check. B32 agreement does not prove modal adequacy for every other excitation. Confirm cutoff stability for the refined cases before final convergence acceptance, particularly if differences approach the 1% screen. The supplied checker is deliberately scoped to the B32 method check; it does not approve H800/T250 convergence.

## Files to retain

Keep all native `.rst`, `.db`, `.mode`, `.rdsp`, `.full`, `.emat`, `.esav`, `.mlv` and `.mcf` files locally when present. The transient `.rst` is **incremental**, while the CSV totals include the cold state. `*_ColdState.csv`, the original cold `.rst/.db`, and `*_modes.rst` preserve the information needed for later total-state animations. Do not label a plot from the incremental `.rst` as total displacement or total stress.

Compact review files are the three response CSVs, RunStatus, Frequencies, ColdState, cold CSVs, solver logs, all error files, startup transcript, runtime inputs, source snapshot and manifests. Do not pack live solver files. No change here resolves the single-phase pressure limitation or establishes a piping-code safety assessment.

## Owner checks and references

Seven checker tests have been written but not executed:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_msup.py'
```

Static source inspection is not a native solver test. The accessible implementation references are Ansys 2024 R2; the observed owner solver is 2024 R1. Confirm behaviour on the installed release. Vendor documentation is the primary source for these command-specific details; it is not a peer-reviewed timing study.

- [Full and mode-superposition methods](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_str/Hlp_G_STR5_4.html)
- [Modal transient procedure and reaction recovery](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_str/Hlp_G_STR5_10.html)
- [Fast expansion limitations](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_str/Hlp_G_STR3_6.html)
- [MXPAND](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_MXPAND.html)
- [TRNOPT](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_TRNOPT.html)
- [Tabular nodal forces](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_F.html)
- [NUMEXP](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_NUMEXP.html)
