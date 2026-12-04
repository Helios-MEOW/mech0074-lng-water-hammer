# Part B, Stage 1 — pressure waves

Received team package: `MECH0074_Stage1.zip`, inside the 29 November 2026 OneDrive archive. All 22 supplied files are retained byte-for-byte, including the full five-second MAT pressure field. [receipt.json](receipt.json) maps original filenames to repository paths and records hashes. The supplied [README](matlab/README.md), [model description](matlab/MODEL.md) and [handoff instructions](received-handoff.txt) retain the original explanation and attribution.

## Question and method

What pressure rise, travel times and forcing frequencies follow rapid valve closure? The supplied code solves a linear, lossless, single-phase reservoir–pipe–valve benchmark using characteristic invariants. It uses a 100 m pipe, density 455 kg/m³, wave speed 1100 m/s, initial velocity 1.5 m/s, 0.7 MPa absolute initial pressure and a 20 ms linear closure. External pressure is 101325 Pa. The production grid has 400 cells at Courant number one.

## Code and run order

| Order | File | Purpose / output |
| --- | --- | --- |
| 1 | [benchmark_parameters.m](matlab/benchmark_parameters.m) | Central SI input values and monitor stations |
| 2 | [check_model.m](matlab/check_model.m) | Hydraulic code/input checks before the benchmark |
| 3 | [solve_water_hammer.m](matlab/solve_water_hammer.m) | Characteristic update, reservoir/valve boundaries and pressure field |
| 4 | [run_benchmark.m](matlab/run_benchmark.m) | Produce one- and five-second histories, full MAT field and figures |
| 5 | [validate_benchmark.m](matlab/validate_benchmark.m) | Analytical arrivals/surge/period, spectral peaks, mesh and fixed-grid time-step comparisons |
| 6 | [map_stage4_pressures.m](matlab/map_stage4_pressures.m) | Interpolate pressure at requested developed hydraulic stations on the original clock |
| Entry point | [run_stage1.m](matlab/run_stage1.m) | Calls the checks, benchmark, validation and export/interface checks in order |

The delivered README records MATLAB R2022b Update 7 on Windows. No MATLAB or hydraulic solver was executed during this import. From a full branch checkout, use a new output folder to protect received results:

```matlab
repoRoot = pwd;
addpath(fullfile(repoRoot,'part-b','stage-1','matlab'));
out = fullfile(repoRoot,'runs','stage1-reproduction');
assert(~isfolder(out),'Choose a new output folder.');
run_stage1(out);
```

Calling `run_stage1` without an argument overwrites its named files in the source package's `outputs` folder. The command above avoids that. The files in [matlab/outputs](matlab/outputs) are supplied results, not newly generated import results.

## Expected outputs and received values

| Output | Meaning |
| --- | --- |
| `pressure_histories_1s.csv` / `pressure_histories_5s.csv` | Absolute pressure in Pa at 10, 25, 50 and 100 m; respectively 4401 / 22001 time samples including the endpoints |
| `pressure_field_5s.mat` | Time-by-position absolute pressure, coordinates, boundary velocities and metadata; needed to sample actual bend stations rather than benchmark monitor positions |
| `validation.csv` | Supplied theory-versus-simulation checks: initial rise 750750 Pa, one-way travel 0.0909091 s, valve period 0.363636 s, fitted spectral peak 2.749989 Hz versus 2.75 Hz |
| `forcing_frequencies.csv` | Dominant valve spectrum peaks and corresponding theoretical frequencies |
| `mesh_refinement.csv` | Error against the delayed-wave reference on a common comparison grid |
| `time_step_sensitivity.csv` | Fixed-grid characteristic interpolation sensitivity; decreasing Courant number introduces interpolation diffusion in this implementation |
| `physical_limits.csv` | Minimum absolute pressure −50750 Pa, first nonpositive sample 0.201363636 s, and estimated first zero crossing 0.201142191 s |
| Four PNG figures | Geometry, pressure histories, analytical/spectral verification and resolution comparison |

The frequency estimate uses a Hann window, zero padding and local peak fitting in the supplied Stage 1 code. The fit is not the raw FFT-bin spacing. This convention differs from the unpadded Stage 4 modal-forcing spectra; label each plot accordingly.

## Handoff to Stage 4

```matlab
% Define the actual developed reservoir-to-bend distances first.
h = map_stage4_pressures( ...
    fullfile(repoRoot,'part-b','stage-1','matlab','outputs','pressure_field_5s.mat'), ...
    bendStations_m);
```

`h.delta_p_Pa` is the increment from the initial pressure, for a structure that already carries the steady load. `h.p_transmural_Pa` includes the initial internal-minus-external pressure. `h.p_abs_Pa` is for hydraulic phase screening. All bend columns must retain the same `h.t_s` clock. The 10/25/50/100 m benchmark monitors are not an adopted bend-location list.

The supplied five-second **hydraulic** record does not establish a five-second **structural** response. Existing Stage 4 results remain the original one-second calculation with its own pinned preparation; this import does not replace those loads or rerun the coupling.

## Scope and relationship to earlier branch work

Negative absolute pressure marks failure of the liquid-only model. A mixture-specific bubble-point threshold could be reached earlier. Retain the original trace as a formal teaching-model continuation, not a physical LNG load history; do not silently clip it.

The earlier `src/hydraulics/closure_profile.m`, preview and constrained-profile study remain separate optional development on the Stage 1 branch. They are not automatically called by this received benchmark and do not change the supplied results. See the branch's historical reading guide for that work.
