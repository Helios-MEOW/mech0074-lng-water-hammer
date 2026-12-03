# Stage 1 — pressure-wave formulation and closure profiles

**Current received benchmark:** [the Stage 1 package guide](../../../part-b/stage-1/README.md) now contains the supplied MATLAB solver and results. The closure-profile extension below remains a separate earlier development path; it is not part of the received benchmark execution.

## Current increment

The benchmark question is: what pressure rise, travel times and forcing frequencies follow a prescribed rapid valve-velocity closure in the 100 m pipe?

The agreed extension is a constrained closure-profile design study. This first implementation supplies boundary laws, analytical feasibility bounds and a local comparison preview. It does not yet solve the hydraulic PDE, evaluate a pressure spectrum or optimise structural response. The nonlinear-profile code and tests are prepared but have not been executed by the assistant.

Read the [Part B workflow](../WORKFLOW.md) and the canonical AGENTS.md on main first. All simulations, tests, previews and document builds are executed by the owner on their own computer.

## Files and reading order

| File | Purpose |
| --- | --- |
| [model-derivation.tex](model-derivation.tex) | Given benchmark inputs, assumptions, acoustic conservation laws and analytical predictions |
| [closure-profile-study.tex](closure-profile-study.tex) | Profile derivations, deceleration feasibility, throughput, spectral mechanism and constrained-study definition |
| [benchmark-specification.json](../../../configs/stage1/benchmark-specification.json) | Supplied physical values and unresolved extensions; the preview reads its given velocity, closure time and diameter |
| [closure-study.json](../../../configs/stage1/closure-study.json) | Reference profiles, illustrative two-stage parameters, display sampling and explicit unresolved constraints |
| [closure_profile.m](../../../src/hydraulics/closure_profile.m) | Velocity, derivative, exact peak deceleration and velocity-time integral |
| [two_stage_feasible_region.m](../../../src/hydraulics/two_stage_feasible_region.m) | Analytical bounds on intermediate velocity for an explicitly supplied deceleration cap |
| [preview_closure_profiles.m](../../../src/hydraulics/preview_closure_profiles.m) | Local plots, CSVs and provenance snapshots; no pressure solution |
| [test_closure_profiles.m](../../../tests/matlab/test_closure_profiles.m) | Local checks of boundary-law mathematics and invalid inputs |
| [local-run-record.md](local-run-record.md) | Record of actual execution evidence |

## Understand the implementation

1. Read the profile definitions in the new LaTeX note. The dimensionless time is t/tc; every profile is extended to constant initial velocity before closure and zero afterwards.
2. Follow closure_profile.m: validate inputs, evaluate the chosen dimensionless law and derivative, convert to SI units, then return analytical quantities.
3. Compare the exact maximum deceleration with a sampled plot. A plot containing only the endpoints would miss the cubic profile's entire interior deceleration peak. Constraints therefore use exact extrema.
4. Read the two-stage bounds. A deceleration cap below u0/tc cannot complete closure; a cap exactly equal to u0/tc allows only linear closure.
5. Compare closure throughput. At fixed u0 and tc, the three symmetric reference profiles pass equal volumes. The general two-stage profile need not. Imposing that same volume on this two-stage family makes it linear.
6. Read the convolution and frequency argument. Closure shape changes excitation amplitudes and phases; it does not change the fixed ideal pipe's eigenfrequencies.

The two-stage example uses switch_fraction=0.4 and velocity_fraction=0.3 to demonstrate the interface. It is not an optimum or a recommendation. The allowed parameter interval is strictly (0,1) for both fractions, excluding delayed starts and early completion.

Slope values at jumps use the right-hand derivative. In particular, the derivative is zero at and after tc. Linear and two-stage laws have slope discontinuities; no finite-jerk actuator behaviour is claimed.

## Local execution

Base MATLAB is sufficient for this increment. No optimisation, signal-processing or parallel-computing toolbox is required by these functions. The MATLAB function-based unit-test framework is used. No CI or remote runner is configured.

From the repository root in your local MATLAB session:

~~~matlab
addpath('src/hydraulics')
results = runtests('tests/matlab');
disp(table(results))
assert(~isempty(results) && all([results.Passed]), ...
    'The local closure-profile checks did not all pass.')
[summary, outDir] = preview_closure_profiles('profiles-01');
~~~

If tests fail, keep their output and investigate before interpreting the preview. These commands have not been executed here. Use a new run ID for each preview; the function refuses to overwrite an existing output directory.

The preview writes under runs/stage1/profiles-01/:

- profile_histories.csv: time, velocity and deceleration with SI units and profile name.
- profile_summary.csv: analytical deceleration maxima and closure throughput.
- closure_profiles.png: velocity and deceleration plots.
- snapshot/: the configuration files and the three MATLAB source files used.
- manifest.json: version, platform, Git commit/status and execution scope.
- two_stage_feasible_region.csv only when an explicit deceleration cap is supplied.

The manifest records preview completion only after outputs are written. It does not claim that tests or hydraulics passed. Record the actual test results, command and local machine in the run record; save the displayed test results or session log with the local evidence. A failed Git metadata command is recorded by exit status, while source/input snapshots remain available.

The preview sampling count controls the drawing and CSV sampling only. It is not a hydraulic mesh or timestep, and it is not a numerical convergence study.

## Constraints that remain unresolved

The deceleration cap and its basis are null in closure-study.json. The default preview therefore labels every profile's cap assessment as unassessed_no_limit. It does not silently assume an actuator capability or mark the profiles physically feasible.

To investigate a cap later, enter both a numerical max_deceleration_m_s2 and a textual max_deceleration_basis describing its evidence or its explicitly hypothetical status. The two-stage interval returned by the feasibility function must also be intersected with 0 < velocity_fraction < 1: displayed endpoints zero and one are excluded.

The pressure limits, objective/band and uncertainty ranges are also null. They are not needed for this kinematic preview. They must be defined before any dependent physical optimisation. The configuration requires monotonic closure and equal initial velocity/closure time; the present functions implement those conditions. Equal closure throughput is not imposed on the two-stage example.

## Build the notes locally

From the repository root with a local TeX distribution and latexmk:

~~~bash
mkdir -p build/stage1
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build/stage1 docs/part-b/stage-1/model-derivation.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build/stage1 docs/part-b/stage-1/closure-profile-study.tex
~~~

Neither note has been compiled or visually checked by the assistant. Build output remains under the ignored build/ directory.

## Next dependency

After inspecting the local boundary checks, derive and implement the characteristic pressure/velocity updates using this module for the valve boundary. Verify the original linear benchmark before comparing pressure histories and spectra. Optimisation then needs an explicit objective, justified constraints and parameter ranges; structural objectives additionally require the B3/B4 model.

For rapid closure before the first return reflection, the initial ideal valve-pressure rise remains rho*c*u0 for every admissible full closure. The analytical baseline rise is 0.75075 MPa, while the first peak absolute pressure is 1.45075 MPa. These are predictions, not new simulation results.

## Sources and provenance

- User-supplied MECH0074 brief, pp. 3–4: requirements and given values.
- Supplied MECH0074_Stage1.zip: earlier MATLAB implementation and saved outputs, inspected for context. Its scripts/results have not been copied into this branch.
- MECH0074_PartB_project.zip: reference-only archive; its geometry, solver files, figures and conclusions are not adopted.
- The new mathematical derivations and implementation were prepared with AI assistance for owner-run verification.
- The Ghidaoui and Bergant references in model-derivation.tex supply modelling context. Their university-repository metadata and abstracts were checked previously; full text was not retrieved in that increment.
- Chen et al. (2015), DOI 10.1016/j.conengprac.2015.08.008, establishes prior research on parameterised boundary-control optimisation. The [author-university abstract](https://scholarprofiles.sunwayuniversity.edu.my/en/publications/water-hammer-mitigation-via-pde-constrained-optimization/) and metadata were checked. No full-text algorithm or LNG-specific result is claimed from that source. The profile and spectral equations in the note are derived directly.
- [MathWorks functiontests documentation](https://www.mathworks.com/help/matlab/ref/functiontests.html) describes the software test API; it is software documentation, not peer-reviewed evidence for the physical model.
