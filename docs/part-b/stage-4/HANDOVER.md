# Stage 4 handover: code, execution order and interpretation

Frozen working scope: 29 November 2026. The deliverable uses the **completed one-second study**. No additional solver run is required to reproduce its figures. The preferred-design five-second extension was attempted at the preparation stage but is **not completed**; it is excluded from the reported results. T125 and solver-acceleration experiments are also optional, unexecuted extensions in this handover.

## 1. What this work answers

Can travelling pressure loads excite the expansion-loop modes, and do slower valve closure or longer loop legs reduce the resulting structural demands?

The evidence shows nonzero generalized forcing of the six selected in-plane modes and frequency content near the baseline second mode. Slower closure reduces the reported one-second response peaks. Longer legs produce mixed benefits. Neither frequency overlap nor a one-second record establishes sustained resonance. This is an illustrative single-phase calculation, not validated LNG operating performance or code compliance.

The calculation order is: verified structural components → cold operating equilibrium → signed modal handoff → hydraulic histories and bend loads → full transient response → numerical comparisons → modal excitation analysis → figures and native animations. Modal projection diagnoses excitation; the production response uses full direct integration, not a six-mode truncation.

## 2. Source and evidence identities

| Item | Frozen source / meaning |
| --- | --- |
| Working code | `Helios-MEOW/b4-coupled-response`; record `git rev-parse HEAD` after pulling this handover |
| Preserved simulation/review base | `4a954dec7d1a8c6cd6f536c630161d0ae7cce7a6` |
| Incorporated plotting/animation source | `dfa9558eac439ff217edcfe3df1ad992bf4a1bd3` from `Helios-MEOW/data-visualisation` |
| Raw CSV evidence snapshot | `a095c4264eee5e1af3639da7507e2cee14b89d54` on `Helios-MEOW/b4-run-evidence` |
| Input identities and case mappings | [response-comparisons.json](../../../configs/stage4/response-comparisons.json), [modal-forcing.json](../../../configs/stage4/modal-forcing.json) |
| Native solver | Owner-run ANSYS Mechanical APDL 2024 R1; execution/provenance qualifications remain in the individual reviews |
| Compact animation inputs | Owner-exported `B32a01_*` files; retained with the final animation pack, separately from the Git evidence snapshot |

Do not combine folders from different attempts simply because their filenames match. Failed/interrupted attempts are retained as diagnostics, not successful responses. The late H800 warning and D020 post-export crash dispositions remain in the [bulk review](../../../results/selected/stage4/upload-review-01/README.md).

## 3. Fast route: reproduce figures from existing evidence

Run from the repository root on the owner's machine. Preserve uncommitted work before switching branches. Use a new output directory for every command.

```bash
git status --short
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
git rev-parse HEAD
git worktree add --detach ../mech0074-stage4-evidence a095c4264eee5e1af3639da7507e2cee14b89d54
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-visualisation.txt
.venv/bin/python -m unittest discover -s tests -p 'test_stage4*.py'
```

Reuse an existing matching evidence worktree and virtual environment; do not repeat their creation. The evidence root below contains case folders such as `b4b3201`, `S200` and `b4modes01`; it is not the repository root. These are reproduction commands, not a claim that the complete regression suite was executed during this documentation update.

**A. Response comparisons: why and how much does each change matter?**

```bash
.venv/bin/python scripts/stage4/compare_responses.py \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --groups convergence design damping --formats pdf png \
  --output runs/final-response-comparisons
```

Expected: `metrics.csv`, `metrics.json`, `provenance.json`, a generated README and response/difference figures. All 56 channels per pair are assessed, even when only key channels are plotted. The default key selection generates 12 figures per pair: seven pairs give 84 figures, each in the requested formats. Exit **1 with completed outputs** means numerical channels require review; it is expected for the unresolved timestep comparison. Exit 2 is an input/configuration/filesystem failure. Do not chain this command with `&&` to unrelated postprocessing and mistake the review status for missing figures.

The reader enforces case hashes, native clocks, physical station mappings and completion metadata. It compares native coincident times without smoothing or phase alignment; refined native peaks include intervening samples. See [definitions and tolerances](response-comparisons.md).

**B. Modal forcing: which modes can be excited, and at which frequencies?**

```bash
.venv/bin/python scripts/stage4/analyse_modal_forcing.py \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --end-time 1 --formats pdf png --output runs/final-modal-forcing
```

Expected: `modal_metrics.csv`, `modal_metrics.json`, `provenance.json` and 18 paired history/spectrum figures (six modes each for B32, S200 and L8). Input forcing/frequency files are hash checked. The spectrum removes the mean, applies a symmetric Hann window, corrects coherent gain and uses the proper one-sided amplitude factors. There is no zero padding. Approximately 1 Hz bins and window broadening limit interpretation of the one-second record.

**C. Native response animations: show what the calculated motion looks like.**

```bash
.venv/bin/python -m pip install -r requirements-animation.txt
.venv/bin/python scripts/stage4/animate_native.py \
  --export-dir /absolute/path/to/animation-csv --prefix B32a01 --case B32 \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --check-only --output runs/final-animation-check
.venv/bin/python scripts/stage4/render_presentation_animations.py \
  --export-dir /absolute/path/to/animation-csv \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --output runs/final-slide-clips --gif
```

The [animation receipt](../../../results/selected/stage4/presentation-animations-01/README.md) preserves the exact published clip hashes. The compact renderer retains the camera, 900 × 700 frame, typography and fixed colour ranges used for the final slides. It writes `du.mp4`, `sigma_max.mp4`, sampled-peak PNGs, optional GIFs and provenance. `--gif` needs `ffmpeg` on PATH. The original desktop renderer also offers additional fields and views; see [native-animation.md](native-animation.md). On a headless machine a compatible VTK rendering backend is required; use an isolated environment rather than replacing a working desktop installation. Backend failure is not a solver result.

If the compact inputs are unavailable, the native export macro reads existing B32 result files in Citrix; it does **not** solve again. Follow the export preconditions in the native animation guide before `/INPUT,export_B32_animation,mac`. The Git CSV evidence alone cannot reconstruct all native animation nodal/element fields.

## 4. Historical solver order and why it exists

This section documents reproduction from source, not a request to repeat completed solves. Use the original run records and inputs when reproducing a particular historical result; regenerated current macros are a new run with a new identity.

| Order | Code / entry point | Purpose and expected evidence |
| --- | --- | --- |
| 1 | `models/ansys/stage3_handoff.mac`; supplied `source/ExpansionLoop_Modal_Displacements.mac` | Preserve structural geometry, axes, material/section assumptions and native modal exports; inspect coordinates, frequency tables and signed eigenvectors |
| 2 | `models/ansys/verification/run_verification.mac`; `scripts/stage4/check_verification.py` | Free/restrained thermal and mesh/element controls; case CSVs, analytical comparison report, solver logs |
| 3 | `stage4_gravity.mac`, `stage4_gravity_refinement.mac`; `check_gravity.py` | Separate gravity, mass and equilibrium effects; G32/G64 displacement, reactions, balance and comparison report |
| 4 | `stage4_pressure_checks.mac`; `models/ansys/loop-pressure/run_loop_pressure.mac`; `check_loop_pressure.py` | Straight-pipe and full-loop pressure/terminal-load accounting; prevent duplicated pressure thrust |
| 5 | `prepare_cold_baseline.py` → `run_cold_baseline.mac` → `check_cold_baseline.py` | Establish combined cooling, gravity and steady-pressure state; cold displacement/stress/reactions and balance |
| 6 | `prepare_modal_handoff.py` → `run_modal_handoff.mac` → `check_modal_handoff.py` | D32/D64/L832 cold/modal bundles, signed mass-normalized shapes and corresponding-mode matches; six baseline/refined pairs have recorded MAC 1.0 and frequency changes below 0.011% |
| 7 | `prepare_transient_study.py`, `transient_inputs.py` | Validate the modal bundle; generate illustrative MOC pressures, eight bend-force tables, signed modal forces, Rayleigh coefficients, manifests and case macros. Preparation is not a structural solve |
| 8 | Zero control, then B32; subsequently M64, H800, T250; design/damping cases | Direct structural integration with separate cold initialization per case; response histories, bend motion, reactions, run-status metadata and logs. Z06 is the accepted historical retry, not the earlier interrupted Z0 |
| 9 | `prepare_thermal_controls.py` → `run_TH6.mac` / `run_TH8.mac` | Isolate thermal movement from the combined cold state; thermal summaries and anchor components for 6 m / 8 m legs |
| 10 | Response/modal analysis, then native animation export/rendering | Quantify numerical differences and design effects before selecting presentation graphics |

Detailed executable commands remain in the [source catalogue](CODE_GUIDE.md) and linked original guides. For a genuinely new transient preparation:

```bash
python3 -m scripts.stage4.prepare_transient_study \
  --modal-dir /absolute/path/to/complete-modal-run \
  --run-dir /absolute/path/to/new-transient-inputs
```

Expected preparer outputs include `modal_preflight.json`, `study_manifest.json`, `run_*.mac`, `*_Pressure.csv`, `*_ModalForcing.csv`, `*_B1X.csv` through `*_B4Y.csv` and `*_tables.mac`. A failed preflight writes `preparation_failure.json`; do not launch that folder. In a fresh disposable MAPDL session, the prepared batch entry is `/INPUT,run_transient_study,mac`. It starts with a zero-control gate. Case-specific recovery wrappers are documented separately; do not mix them casually with a newly generated batch.

### The missing `cases.json` incident

`--modal-dir` must contain the original modal run's `cases.json`, its matching macro copies, D32/D64/L832 cold and modal CSVs, and completed solver logs. A folder containing `study_manifest.json`, `modal_preflight.json`, `S200LT_*.csv` and `run_S200L.mac` is a **prepared transient folder**. It is not the modal handoff, even if it also contains a cold macro. Do not fabricate `cases.json`, copy the current contract over an older bundle, or rerun ANSYS just to create a filename.

For existing figures, no preparation step is needed. For future new loads, restore the complete original modal bundle from the retained archive or inspect the pinned evidence snapshot for all required identities first. The failed S200L preparation and the presence of load tables do not establish a completed five-second solve.

## 5. Output dictionary

| Output | Quantity and units | Meaning / use |
| --- | --- | --- |
| `*_Pressure.csv` | Native hydraulic time and declared pressure channels, Pa | Travelling load input; distinguish absolute, gauge and incremental pressure using the header and manifest |
| `*_B1X.csv` … `*_B4Y.csv` | Time, signed global bend-force component, N | Solver load tables; signs and travel times are essential |
| `*_ModalForcing.csv` | Time and signed generalized forces, N kg^(-1/2) for the mass-normalized convention | Projection onto each selected mode, not physical displacement or a support force |
| `*M_Frequencies.csv`, mode translations/rotations | Hz and solver eigenvector convention | Damping calibration and frequency comparison; mode number alone is not a shape match |
| `*C_NodeDisplacements.csv` | Coordinates and cold translations, m | Initial operating offset and physical station matching; not thermal-only unless the case excludes gravity/pressure |
| `*T_History.csv` | Global displacement/stress envelopes in declared SI columns | Peaks over the entire saved structure; maxima can occur at different locations/times |
| `*T_BendMotion.csv` | Signed total/incremental translations at bend nodes, m | Direction, timing and local response; vector norms are distinct from components |
| `*T_Anchors.csv` | Total/incremental forces, N, and moments, N m | Restraint demand; distinguish a vector resultant from a named component |
| `*T_RunStatus.csv`, metadata and logs | Completion, result-set counts, clocks, exported flags | Evidence that a run/export completed; not a convergence or safety certificate |
| `ThermalSummary.csv`, `AnchorReactions.csv` for TH6/TH8 | Thermal-only displacement and signed reactions | Separates thermal accommodation from combined operating/transient response |
| `metrics.json` | Peak and waveform differences, times, relative/absolute screens | Quantifies numerical sensitivity; a relative error near zero needs the declared absolute screen |
| `provenance.json` / manifests | Source/input hashes, configuration, software and status | Connects each figure/output to its exact inputs and calculation choices |
| `B32a01_*` | Sampled native nodes, connectivity, translations and section forces | Checked animation inputs; not a new transient run or individual-mode animation |

## 6. Completed comparisons and interpretation

Peaks below are rounded from the retained [design/sensitivity review](../../../results/selected/stage4/design-sensitivity-01/README.md), over the full one-second formal record. Columns are separate maxima, not simultaneous values.

| Case | Change | Incremental motion / mm | Total motion / mm | Tensile nominal stress / MPa | Total anchor force / kN |
| --- | --- | ---: | ---: | ---: | ---: |
| B32 | 20 ms closure, 6 m legs, 1% damping target | 20.230 | 41.208 | 231.559 | 615.169 |
| S200 | 200 ms closure | 4.437 | 33.110 | 90.059 | 274.061 |
| L8 | 8 m legs, revised stations/calibration | 13.294 | 52.910 | 240.174 | 700.509 |
| D005 | 0.5% damping target | 21.216 | 41.698 | 244.874 | 669.558 |
| D020 | 2% damping target | 18.519 | 40.483 | 209.017 | 600.632 |

S200 reduces incremental motion by about 78%, tensile nominal stress by 61% and total anchor force by 55%. It is the clearest candidate within these modelled conditions, subject to emergency-shutdown requirements. L8 reduces incremental motion but raises total movement, tensile stress and total anchor force; its changed hydraulics/damping prevent attributing everything to flexibility alone.

TH6 → TH8 thermal-only movement rises from 25.202 to 29.591 mm, while anchor X-force magnitude falls from 41.619 to 24.877 kN and Z-moment magnitude from 212.665 to 152.996 kN m. Those are named components, not total reaction norms. See the [thermal review](thermal-results-review.md).

Forcing is nonzero for baseline modes 2, 5, 6, 7, 10 and 11. The second natural frequency is 7.379 Hz; nearby 7/8 Hz spectrum bins contain loading, reduced by slower closure. This supports possible resonant excitation. It does not rank modal displacement contributions, resolve the resonance peak precisely or demonstrate sustained resonance.

## 7. Limits that must accompany the figures

- Mesh and hydraulic response screens passed in the received comparison report. **30 of 56 timestep channels require review**. Selected global peak changes below 1% do not erase the reported 2.301% tensile-stress waveform discrepancy.
- The baseline illustrative network first reaches nonpositive absolute pressure at about 0.20136 s. Phase breakdown could occur earlier; a mixture-specific saturation limit is not established. Full-record values are formal single-phase continuations, with no cavitation model.
- The structural response is linear and one-way coupled. Transient pressure enters through compact bend loads. Transient hoop/radial stress increments, elbow ovalisation, prestress-stiffness changes and structural feedback to the fluid are excluded.
- Reported stress is nominal longitudinal axial-plus-bending stress. It is not von Mises stress, a resolved wall contour, a code utilisation ratio or proof of compliance. Use it to inform later ASME B31.3 flexibility/stress and support checks and SIGTTO surge/ESD assessment, without asserting unchecked clauses or allowables.
- No completed longer preferred-design record exists. That brief requirement remains an explicit gap; later peaks and sustained resonance are unassessed. T125 changes timestep, not duration, and cannot close that gap.
- The B32 animations use 401 snapshots over 0–1 s, at 0.0025 s physical spacing. Playback at 30 fps lasts about 13.37 s. Repeating the GIF repeats saved data; it does not simulate periodic operation. Motion is amplified ×10; colour values are not amplified. Sampled animation extrema differ from full-rate peak tables.
- Secondary native-file/launcher provenance remains qualified by each received-run review. Completed exports and reviewed diagnostics do not imply every native archive has been independently audited.

## 8. Presentation and teammate handoff

The [recording guide](recording-ready.md) preserves the final seven-slide sequence, the two embedded animations, equations and speaker script. Figures stay beside the explanation and interpretation. Existing derivations remain in LaTeX; the recording guide supplies `amsmath` snippets rather than full derivations.

The received B1, B2 and B3 packages are now on their respective stage branches and copied into this branch under `part-b/stage-1`, `part-b/stage-2` and `part-b/stage-3`. The [combined index](../../../part-b/README.md), [source snapshot](../../../part-b/snapshot.json), [appendix file map](../SUBMISSION_FILE_MAP.md) and [interface review](../RECEIVED_STAGES_20261129.md) explain execution order and package status. All original archive entries are accounted for; the recorded hashes preserve their identities.

The supplied Stage 3 macro exactly matches the source already retained for our handoff. Stage 1's baseline parameters match the declared illustrative benchmark, but its received MAT field is not asserted to be the source of the historic B32 load files. Stage 2's 40-element workbook and 80-element final comparison are labelled separately, and missing native Workbench dependencies remain disclosed.

This consolidation changes source organisation and documentation, not the completed Stage 4 model or results. A changed team network, modal basis or future re-coupling must receive a new input snapshot and run identity. The five-second hydraulic record does not close the missing longer structural run. Main and the raw Stage 4 evidence branch remain unchanged.
