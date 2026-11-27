# Stage 4 · Coupled response of the cold expansion loop

For the current physical formulation, begin with the [Stage 4 reading guide](../../docs/part-b/stage-4/README.md), [LaTeX derivation](../../docs/part-b/stage-4/formulation.tex) and [input contract](../../docs/part-b/stage-4/input-contract.md). The commands below describe the existing prototype and synthetic fixtures. They are not an import of the supplied Stage 3 model. The new preparation manifest is documentation only and is not read by this runner.

**Question.** Does valve closure do appreciable work on a vibration mode of the cooled, liquid-filled loop? Which feasible change improves the response while preserving thermal flexibility? The assignment is in *MECH0074 CW1 2026/27 v5*, pp. 3–4. The workflow below can be exercised with synthetic records. The teaching geometry, support response and preferred design still require B1 and B3 inputs.

## Run the software pipeline

Use a local Python environment with NumPy, SciPy, Matplotlib and pytest. Run the following from the repository root on the Stage 4 branch. Use a fresh output directory for each run.

```bash
python -m src.coupling.run_case examples/stage4 runs/stage4/rehearsal-01
python -m pytest -q tests/test_stage4.py tests/test_stage4_pipeline.py
```

The directory supplied as the first argument decides which computations run. Start a clean input directory for each real case and copy in only the datasets for that case. Keep the bundled synthetic files together as a separate rehearsal. The runner archives the input snapshots, hashes, code hashes, runtime versions and generated file list in the output directory. The two figures show signed bend forces and the spectra of the projected loads alongside the modal frequencies. Use the standalone example plot below to inspect the synthetic time response. Output stress and support reactions come from the separately supplied structural histories.

| Files available in the case directory | Output | Software |
| --- | --- | --- |
| `bends.csv` + `pressure.csv` | Signed global XYZ bend loads and plot | NumPy, Matplotlib |
| Add `modes.csv` | Modal forces, modal coordinates, reconstructed bend motion, modal load spectra and frequency markers | SciPy, NumPy, Matplotlib |
| Add `abaqus_nodes.csv` | `abaqus/amplitudes.inp`, `abaqus/bend_loads.inp`, and a table mapping each active component to a bend and node set | Python text export |
| Then run B3's cold model using those load histories | Motion, support force and section response over time | Abaqus/Standard on a licensed machine, or ANSYS Mechanical using the same force histories if B3 selected ANSYS |
| Add the FE export as `structural_histories.csv` and choose a fresh run directory | Comparable peaks with units, location, sign/components and time for each case and metric | Python |

### First licensed run without B3

A small [Abaqus input deck](../../examples/stage4/abaqus_load_check.inp) accepts the generated synthetic amplitude and load files directly. It has four independent 1000 kg point masses, each attached to ground by a 10 MN/m spring in x, with y and z restrained. It is a transfer benchmark. Its frequencies differ intentionally from the invented modes in `modes.csv`. On a licensed machine, after the Python rehearsal above, run from the repository root:

```bash
cp examples/stage4/abaqus_load_check.inp runs/stage4/rehearsal-01/
cd runs/stage4/rehearsal-01
abaqus job=stage4_load_check input=abaqus_load_check.inp interactive
```

In the output database inspect node 1 in `DEMO_BEND_1`. The x force has a triangular pulse from 12 to 20 ms with its peak at 16 ms. For an undamped oscillator let ω = √(k/m) = 100 rad/s, and define R(t) = t − sin(ωt)/ω for t > 0, and zero otherwise. Superposition of three ramp responses gives uₓ(t) = Fₚ/[0.004 k] × [R(t−0.012) − 2R(t−0.016) + R(t−0.020)], with t in seconds. The expected U1 is **+0.76093 mm at 20 ms**. At 16 ms the expected RF2 is **+49.507 kN** because the y DOF is fixed and the applied force is negative. The Python suite checks the oscillator against this analytical solution. Inspect the actual ODB and repeat at half the step size to verify the licensed FE calculation. This fixture can be run before any B1 or B3 data arrive.

### Connect B3's FE model

1. Ask for the model in its native solver, the analysis unit system, the agreed cold equilibrium and the four load locations. Use a named, **single-node assembly set** at each force application point. The example names and coordinates are fictitious. Confirm global axes with no nodal transformation at those sets, coordinates in metres in the mapping, and a seconds/newtons load convention. Verify the mapped nodes in the FE model. Scripts can check the CSV coordinates and names but cannot count nodes in a model they have not opened.
2. In Abaqus include `amplitudes.inp` at model level before the first step, and `bend_loads.inp` inside the surge step after its procedure definition. In the input deck use `*INCLUDE, INPUT=...` with paths relative to the job working directory. The histories use step time, a positive reference magnitude in N, and signed, dimensionless amplitudes. Align the surge step origin with B1 closure and use a step duration supported by the pressure record. Inspect pre-existing concentrated loads on the same DOFs, static pressure thrust, terminal loads and reserved amplitude names (`S4_B…`) before combining the decks. If a point is offset, use a work-equivalent coupling or include its moment explicitly. The supplied exporter accepts coincident translational load points.
3. Run a small licensed check first. Apply a static unit force on a known axis of a restrained, stable test model. Check the resultant support reaction is equal and opposite and its resultant moment balances about the same origin. In a separate dynamic test compare an oscillator with an analytical solution under a known load and damping. Record the solver version and repeat with a smaller timestep. At a one-DOF static test stiffness k, displacement should be F/k. With changing support contact or lift-off, use direct transient integration about the actual initial state. For linear models compare a small direct transient with the modal result. For solver-specific syntax and behaviour consult the [amplitude keyword](https://docs.software.vt.edu/abaqusv2026/English/SIMACAEKEYRefMap/simakey-r-amplitude.htm), [concentrated loads](https://docs.software.vt.edu/abaqusv2026/English/SIMACAEKEYRefMap/simakey-r-cload.htm) and [dynamic procedures](https://docs.software.vt.edu/abaqusv2026/English/SIMACAEANLRefMap/simaanl-c-dynamicproc.htm) for the release being used.
4. Agree named displacement monitoring points, anchor/guide sets and nominal section fibres before running all cases. In the solver, inspect mode shapes and deformed shapes against the undeformed geometry, noting deformation scale. Export signed components on one timebase. Sum nodal reactions within each physical support before taking its resultant. Use the same local fibre and stress convention across designs. For force or stress output that includes the cold baseline, retain that total once. For perturbation output add the baseline at each time and location before selecting a peak. The comparison utility uses these prepared histories.

### Independent checks using only the brief

For the annulus, calculate inner area Aᵢ = πDᵢ²/4, steel area Aₛ = π(Dₒ² − Dᵢ²)/4, and second moment I = π(Dₒ⁴ − Dᵢ⁴)/64. At the supplied dimensions these give 0.49506845 m², 0.02405539 m², and 0.001941435 m⁴. The nominal straight, filled section has 192.44 kg/m of steel plus 225.26 kg/m of LNG, totalling **417.70 kg/m** before fittings, insulation or attached masses. This independent line-mass check catches a common source of frequency error.

For a straight section in uniaxial bending under an agreed sign convention, check the longitudinal surface stress using σ = N/Aₛ ± M(Dₒ/2)/I. The section modulus is 0.00477598 m³. Under a pure 1 kN·m verification moment the expected stress magnitude at each extreme fibre is 0.20938 MPa. Recover actual section stresses in the agreed local axes using simultaneous section forces and moments. Include pressure-induced axial force once in accordance with the chosen pipe formulation. Curved elbow stresses need an appropriate recovery model.

The demonstration has N = 41, Δt = 0.001 s, hence FFT spacing Δf = 1/(NΔt) = 24.39 Hz. It exercises signs and timing. Resolving the assumed 20 Hz mode needs a longer record. When B3 supplies frequencies, use the required peak separation to plan the record length, sample fast enough for the pressure rise and highest retained mode, then refine both to check the outputs of interest.

## 1. Calculate and check the bend load

Take a control volume through a bend. Both tangents point downstream in the same right-handed global frame. Pressure on the inlet cut acts along the inlet tangent. On the outlet cut it acts opposite to the outlet tangent. Balance the fluid momentum and reverse the wall-on-fluid force to obtain the fluid-on-pipe load. The **pressure contribution** is

```math
\Delta\mathbf F_p(t)=A_i\Delta p_i(t)\,\hat{\mathbf t}_i-A_o\Delta p_o(t)\,\hat{\mathbf t}_o
\;\simeq\; A\Delta p_b(t)(\hat{\mathbf t}_i-\hat{\mathbf t}_o).
```

The implementation uses the rightmost expression. It assumes a common bore, a spatially compact elbow, constant exterior pressure and effectively uniform pressure over each elbow at an instant. Use the bore area. Each pressure increment is relative to the local pre-closure state. Apply the force at the intersection of the tangent lines of action for this lumped model. If the FE node is offset, transfer the equivalent moment **(application point − node point) × force** or use work-equivalent distributed loads. The modal CSV interface supports translational forces at coincident points. Include rotational work if an offset creates a moment.

For a turn from +x to +y using the supplied 0.79394 m bore, the area is 0.49506845 m². A **synthetic** +100 kPa increment gives (+49.507, −49.507, 0) kN and a resultant of 70.013 kN (rounded). The other three directions follow from their own tangents. Each bend receives its local pressure on the original common clock. Applying a second delay or feeding one valve history to all four bends changes their relative phase. Under uniform pressure the open-ended bend system can have a residual force or moment. Close the free body with the appropriate end forces, then check both sums about a declared origin. End-cap forces in the verification fixture are analytical free-body terms. Determine actual terminals, pipe cross-sectional pressure loads and solver pressure-thrust conventions before assigning production loads.

**Check the idealisation.** Compare the transit time along one bend, approximately πR/(2c_eff) for a quarter circle, with the shortest resolved pressure-rise time or significant period. If pressure varies appreciably along the arc, use separate inlet/outlet histories and consistent force/moment transfer or distribute tractions. For full hydraulic load, the momentum-flux contribution is ṁᵢvᵢ − ṁₒvₒ and the unsteady contribution is minus the time derivative of enclosed fluid momentum. Use the B1 velocities and elbow dimensions to screen their increments or include them. Check the B1 single-phase model using minimum absolute pressure and fluid properties. A one-way calculation prescribes pressure independently of elbow motion. Flexible elbow motion can feed back into the wave. See A. S. Tijsseling (2019), *An overview of fluid-structure interaction experiments in single-elbow pipe systems*, [doi:10.1631/jzus.A1800564](https://doi.org/10.1631/jzus.A1800564).

## 2. Project the load and recover the response

Linearise about the 111 K liquid-filled equilibrium, with the actual static pressure, thermal movement and support state already represented. Uniform cooldown from 293 K gives ΔT = −182 K. Page 4 supplies a constant α = 1.4 × 10⁻⁵ K⁻¹, hence a free strain of −0.002548 (2.548 mm contraction per metre). This benchmark is for an unrestrained straight length. Actual loop movement and anchor reactions come from B3.

For each retained mode, take its signed translational components in the same basis as the bend loads. Use its generalised mass with exactly the same normalisation. For dimensionless translational shapes and classical damping,

```math
Q_r(t)=\sum_b \boldsymbol\phi_{br}^{\mathsf T}\Delta\mathbf F_b(t),\qquad
m_r(\ddot q_r+2\zeta_r\omega_r\dot q_r+\omega_r^2 q_r)=Q_r(t),\quad \omega_r=2\pi f_r.
```

The program uses piecewise-linear forcing and zero initial incremental displacement and velocity. Sum signed vector contributions at the same time to recover u(t) = Σφᵣqᵣ. For a visual explanation, show how two equal opposing forces cancel for a mode in which both load points move together, and reinforce for a mode in which the points move oppositely. Compare the spectrum of **each projected force** with its natural frequency, then inspect the time-domain response. Mode shape, duration, bandwidth and damping affect excitation. Use the first six in-plane modes requested in B3 as a starting point, then add modes until the response measures converge. Use direct transient FE where contact, guide lift-off, friction or other nonlinear changes make a fixed mode basis inappropriate.

## 3. Agree the two handovers

| Who | Minimum input for your first run | What you can do when it arrives |
| --- | --- | --- |
| B1 hydraulics | Network/valve reference, agreed bend centreline stations, local simultaneous pressure histories in Pa, t = 0 before closure, static pressure reference, units, timestep, duration, effective wave speed, friction and case ID. Request velocity at each bend, minimum absolute pressure and the longer record for the validity and spectrum checks. | Convert each local absolute trace to its increment once if needed. Calculate signed force histories without waiting for B3. The straight 100 m benchmark gauges serve a separate verification purpose. |
| B3 structures | Cold supported model and geometry revision, station-to-node mapping and axes, support freedoms, thermal/steady baseline, first six in-plane frequencies and signed shapes at load points, generalised masses, normalisation and damping assumption. For recovery request output at agreed nodes, supports and section fibres or a solver-ready model with those outputs. | Check mode mapping with a unit load while B1 is running. With both handovers, calculate physical response and compare with direct FE where available. |
| B2 verification | Evidence for the fluid-filled structural formulation, mass and mesh used by B3. | Cite this when defending the structural model. It is an indirect dependency through B3. |

Before sharing a dataset, identify the model and input revision, solver/version, axes, units, branch/commit, output definitions and the configuration used. Share the bend locations early, even as a provisional geometry table. A change in centreline length changes hydraulic stationing.

## 4. Run the synthetic example

From the repository root, with Python, NumPy, SciPy and Matplotlib available (pytest for checks), run the commands below. After the shared environment is merged follow `docs/setup.md`. The fixtures in `examples/stage4/` have invented stations, pressures, modes and FE-style histories. Only the bore uses the teaching-case value. The 40 ms record deliberately tests timing and signs. It is too short to resolve the assumed 20 Hz mode from a spectrum. Example outputs go into `runs/`; choose a new output filename for each rerun.

```bash
python -m src.coupling.stage4 examples/stage4/bends.csv examples/stage4/pressure.csv runs/stage4/bend_forces.csv
python -m src.coupling.modal_response examples/stage4/bends.csv examples/stage4/pressure.csv examples/stage4/modes.csv runs/stage4/modal.csv
python -m src.coupling.modal_response examples/stage4/bends.csv examples/stage4/pressure.csv examples/stage4/modes.csv runs/stage4/spectrum.csv --quantity spectrum
python -m src.coupling.modal_response examples/stage4/bends.csv examples/stage4/pressure.csv examples/stage4/modes.csv runs/stage4/bend_motion.csv --quantity displacement
python -m src.coupling.compare_designs examples/stage4/structural_histories.csv runs/stage4/peaks.csv
python -m examples.stage4.demo runs/stage4/synthetic_response.png
python -m pytest -q tests/test_stage4.py
```

**File conventions.** The first row in each example gives the required column names. Supply one pressure increment per bend station per time, with a common clock starting at zero. The mapper matches stations within 1 µm and rejects missing or ambiguous matches. It performs no spatial interpolation. The modal and FFT routines require uniform time intervals. The modes file has one row per mode/bend pair. Magnitude-only modes and effective participation masses cannot replace signed shapes and generalised masses. The displacement CSV sums modes at bend points only. To find a maximum elsewhere, recover additional FE output points. The spectrum is a one-sided amplitude spectrum of demeaned force with a rectangular window. Bin spacing is 1/(N Δt). Record duration, sampling, leakage and window sensitivity matter when assigning spectral peaks. Plot actual modal frequencies as markers. Zero-padding alone cannot resolve close frequencies.

**Structural export.** `structural_histories.csv` demonstrates the adapter for direct FE analysis or validated modal recovery. Import one case per design/variant and use comparable output coverage in every case. Record thermal displacement from the warm installation state at the equilibrated cold step, surge displacement relative to pre-closure equilibrium, total cold-plus-surge reaction and total signed nominal longitudinal stress at fixed section fibres. Units are m, N and Pa. Components a/b/c are global x/y/z for vectors and a is the signed scalar for stress. Include pressure-induced stresses and other static terms once using the agreed FE convention. Recover **signed components for the same time and location** before reducing to peaks. The comparison utility also records peak location, time and signed components. Use common physical location labels and matching transient end times for head-to-head comparisons. Process the extended preferred-design record separately. The synthetic FE-style export exercises this reduction independently of the demo modes. Actual support reactions and stresses require FE recovery or verified recovery operators.

## 5. Decide the cases before running the expensive models

| Proposed case | What changes | Reruns needed |
| --- | --- | --- |
| Baseline | 293 → 111 K, supplied 0.02 s linear closure, 1.4 m bends. Freeze the adopted straight lengths, restraints, material and network. | B1 local histories and B3 cold equilibrium/modes, then B4 transient. |
| Slower closure | Change the valve operation only. Choose a feasible closure time in light of the effective reservoir–valve travel time 2L/c and operational limits. Retain the same initial state. | New B1 forcing, same structural model if equilibrium is unchanged. Check whether the forcing moves closer to another mode. |
| Changed loop size | Vary one documented leg dimension while retaining the baseline bore and curvature. Choose a dimension with a credible footprint and guide layout. | Recalculate bend stations/pressures, cold deformation and mode shapes, then B4. Record any change to guide position. |

Compare all three in one table using the four defined metrics. Record location, reference state and sign or resultant with each peak. Check movement against available clearance and support force against known capacity if supplied. Document the trade-off if a modification improves surge response but increases cold travel or support load. Discuss the relevant provisions in the chosen edition of the piping code. ASME B31.3-2024 is a candidate for cryogenic process piping. Verify applicability and load categories in the licensed standard before quoting an allowable or claiming compliance. [ASME scope](https://www.asme.org/codes-standards/find-codes-standards/b31-3-process-piping)

**Evidence for the submission.** Plot pressure and signed forces against time at all four bends, projected force spectrum with natural frequencies, and a response trace showing the critical location and time. Tabulate the four design metrics. Compare structural meshes at unchanged hydraulics, hydraulic resolutions at fixed geometry, structural timesteps, mode count and a justified damping range separately. Track matching modes across meshes/designs. Extend actual forcing and response records for the preferred design until peaks and modal conclusions stabilise. Use consistent durations for head-to-head comparison. Archive case inputs, versions, commands, timings, checks and selected outputs for the reproducible ZIP. The design recommendation follows the evidence from those runs.
