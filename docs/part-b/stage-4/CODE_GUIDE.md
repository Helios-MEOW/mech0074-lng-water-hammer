# Stage 4 source catalogue

Read [HANDOVER.md](HANDOVER.md) for the completed result set, run order, units and interpretation. Paths below are relative to the repository root. This catalogue distinguishes the production calculation from optional and earlier prototype routes. A script's presence is not evidence of its execution.

## Production preparation, checks and postprocessing

| Source | Inputs → outputs | Why it is retained / execution guide |
| --- | --- | --- |
| `scripts/stage4/transient_inputs.py` | Network assumptions, grid, closure and bend stations → characteristic pressure histories, delayed-wave reference, Rayleigh coefficients, bend geometry and uniform-load balance | Shared mathematics behind the illustrative input generation; [formulation](transient-study.tex) |
| `prepare_transient_study.py` | Complete modal run and `configs/stage4/illustrative-network.json` → checked modal preflight, load CSVs, native case macros and study manifest | Production preparation; [study guide](transient-study-run.md). Also contains the optional five-second preparation switch |
| `prepare_modal_handoff.py` | `models/ansys/dynamics/` source contract → new cold/modal run folder, launcher and manifest | D32/D64/L832 inputs; [modal guide](modal-handoff-run.md). `--execute` is optional and solver-dependent |
| `check_modal_handoff.py` | Modal/cold CSVs, exact input contracts and logs → mode classification, weighted MAC matches and report | Prevent mode-number-only matching; narrowly recognizes the documented legacy bend-table defect without editing evidence |
| `prepare_cold_baseline.py` | `models/ansys/cold-baseline/` → staged native cases and manifest | Combined cooling/gravity/pressure preparation; [cold guide](cold-state-run.md) |
| `check_cold_baseline.py` | Cold case exports plus component references → numerical and provenance report | Separates equilibrium screens from source/log completeness |
| `run_cooldown.py` | New folder and available licensed solver → thermal diagnostic run and exports | Optional PyMAPDL launch route; [cooldown](cooldown.md). It executes a solver; it is not required to read results |
| `run_verification.py` | Native verification definitions and installed solver → verification run | Optional launcher for the same native cases; [verification](verification.md) |
| `check_verification.py` | Run folder, actual solver version, optional known commit → per-case checks and mesh/element comparisons | Bar limits and loop thermal controls; [existing-run review](review-existing-run.md) |
| `check_gravity.py` | G32/G64 component exports → force/moment/mass and response comparisons | Gravity-only verification; [gravity guide](gravity-check.md) |
| `check_loop_pressure.py` | PT32/PG32/PP32/PX32 exports, logs and thermal/gravity references → checks/report | PIPE288 pressure and terminal-force accounting; [loop pressure](loop-pressure.md) |
| `prepare_thermal_controls.py` | Current native cold macro → new TH6/TH8 static folder and input manifest | Isolated cooling comparison; [thermal instructions](thermal-controls.md) and [received results](thermal-results-review.md) |
| `compare_responses.py` | Pinned completed response cases → comparisons via `response_suite` | Main chart CLI; [comparison guide](response-comparisons.md) |
| `response_suite/analysis.py` | Strict CSV/config reader → physical response channels, coincident-clock differences and screening metrics | Core numerical definitions, units and input validation |
| `response_suite/plots.py`, `style.py` | Compared channels → labelled histories/differences in PDF/SVG/PNG | Consistent presentation units, axis labels and styling; no new solver physics |
| `response_suite/runner.py`, `__init__.py` | CLI selections/config → new output directory, metrics, provenance and exit status | Orchestration, not a separate calculation method |
| `analyse_modal_forcing.py` | Pinned signed modal forces and matching frequencies → peaks, Hann spectra, metrics and figures | Direct evidence for the excitation question; [completion analysis](completion-analysis.md) |
| `animate_native.py` | Native `B32a01_*` exports plus pinned B32 histories → checked movies/stills/provenance | Validates native nodal/section-force sampling before rendering; [animation guide](native-animation.md) |
| `native_animation_geometry.py` | Native centreline nodes and translations → display positions and tube mesh | Combines simultaneous xyz motion; visual surface is not a shell FE solution |
| `render_presentation_animations.py` | Same validated B32 inputs → two compact MP4/GIF clips, peak frames and provenance | Final slide layout extracted from the executed compact rendering recipe; new CLI wrapper is source-checked, not separately rerendered in this handover |

All script names without a directory in this table live under `scripts/stage4/`.

## Native MAPDL calculation and export sources

| Path under `models/ansys/` | Role / expected outputs |
| --- | --- |
| `source/ExpansionLoop_Modal_Displacements.mac`, `stage3_handoff.mac` | Supplied geometry/modal starting point and derived handoff; preserve source attribution |
| `stage4_cooldown.mac` | Initial thermal-only diagnostic |
| `verification/{cases.json,b4_verify_case.mac,run_verification.mac}` | Reproducible analytical thermal and element/mesh controls |
| `stage4_gravity.mac`, `stage4_gravity_refinement.mac` | G32/G64 self-weight controls and exports |
| `stage4_pressure_checks.mac` | Straight-pipe pressure formulation controls |
| `loop-pressure/{cases.json,b4_loop_case.mac,run_loop_pressure.mac}` | Full-loop pressure/load-decomposition checks |
| `cold-baseline/{cases.json,b4_cold_case.mac,run_cold_baseline.mac}` | Combined operating equilibrium and component cases |
| `dynamics/{cases.json,b4_dynamic_cold.mac,b4_modal_export.mac,run_modal_handoff.mac}` | Cold/modal bundles including signed eigenvectors and frequencies |
| `dynamics/legacy/modal-handoff-v1.json` | Exact historical contract for the documented old export defect; do not substitute it for current generated inputs |
| `transient/b4_full_transient.mac` | Full direct integration, sampled force-table guards, cold initialization and completion checks |
| `transient/b4_transient_export.mac` | Global response histories, signed bend motion, reactions and run-status CSVs |
| `transient/b4_thermal_summary.mac` | Thermal-only scalar summary from a completed static case |
| `transient/run_z0_fresh.mac`, `stage_z0_retry.ps1`, matching provenance | Historical isolated zero-control retry; not a new general batch |
| `transient/run_b32_only.mac`, `b32-input-contract.json` | Run the B32 reference using the reviewed prepared input set |
| `transient/run_refinements.mac`, `refinement-input-contract.json` | Sequential M64/H800/T250 response refinements; [historical instructions](refinement-run.md) |
| `transient/run_H800_only.mac`, `run_T250_only.mac`, `run_S200_only.mac`, `run_L8_only.mac`, `run_D005_only.mac`, `run_D020_only.mac` | Case-specific recovery/separate launch wrappers. Preserve each wrapper's folder and input guards |
| `transient/parallel-kit/*/FILES_TO_COPY.txt` | Exact copy lists for isolated cases, not solver performance evidence |
| `transient/export_B32_animation.mac` | Read existing B32 native results and export compact nodes/connectivity/motion/section forces; no solve |
| `transient/pack_exports.ps1` | After normal solver exit, package readable compact evidence without overwriting prior ZIPs; keep RST/DB separately |
| `animate_mode.mac`, `animate_cooldown.mac` | Earlier native visualisation helpers; distinguish individual eigenmodes/cooling from the final combined transient movie |

The generated `run_B32.mac`, `run_M64.mac`, load-table macros and similar files belong to their prepared run folders. Their generator and exact historical evidence are retained; absence of these generated files beside the source is intentional. A completed run directory must retain its own copies.

## Optional extensions and prototypes

| Source | Status and distinction |
| --- | --- |
| `prepare_t125.py`, [T125 instructions](t125-run.md), `deliverables/b4t12501.zip` | Prepared 0.125 ms refinement over 1 s; not a completed result or the requested longer-duration record |
| `prepare_smp_benchmark.py`, [performance guide](performance.md) | Optional short SMP benchmark preparation; no demonstrated speed-up is claimed |
| `prepare_transient_study.py --long-case S200` | Optional 5 s, 800-cell, 0.25 ms preparation; no completed S200L solve in the final evidence |
| Separate `Helios-MEOW/b4-modal-acceleration` branch | Experimental route, not the direct-integration source of reported B32/S200/L8 responses |
| `src/coupling/`, `examples/stage4/`, `models/abaqus/` | Earlier synthetic modal/CSV and Abaqus-interface prototypes. Keep for development history; do not mix synthetic outputs with native MAPDL results |
| `src/hydraulics/`, `src/postprocessing/` | Scaffold/documentation; production B4 hydraulic preparation is in `transient_inputs.py` |
| `notebooks/stage4_model_walkthrough.ipynb` | Explanatory code/mathematics walkthrough, committed without execution outputs |
| `notebooks/stage4_response_comparisons.ipynb` | Local entry to the shared comparison implementation, not independent validation |

## Regression coverage

`tests/test_stage4*.py` covers the earlier modal prototype/interface, modal handoff, thermal/gravity/cold/pressure checks, transient hydraulic preparation, response comparison, modal spectrum and native animation geometry/exports. Run from the full checkout with the declared dependencies. Passing unit tests verifies those checks, not ANSYS execution, physical LNG validity or complete convergence.

The finalisation commit performs static Python/JSON/notebook/link and source-diff checks only. It does not rerun the numerical suite or solver. Preserve any existing owner test reports as their own dated evidence. The exact compact animation layout was rendered in the preceding presentation task; its parameterized CLI wrapper is supplied for future local reproduction.
