# MECH0074 CW1 Part B · Stage 1

MATLAB benchmark and Stage 4 pressure-data handoff for a 100 m LNG line. [MODEL.md](MODEL.md) gives the governing equations, boundaries and inputs.

## Reproduce

Open this project folder in a PowerShell terminal. The delivered files were generated using base MATLAB R2022b Update 7 on Windows.

~~~powershell
matlab -batch "run_stage1"
~~~

MATLAB can also run `run_stage1` from the Current Folder. Supply `run_stage1("another_directory")` for a different output directory. The default run replaces the named files in `outputs/`. It checks the model, benchmark runs, analytical and resolution verification, and data transfer in order.

## Outputs

| File | Contents |
| --- | --- |
| [pressure_histories_1s.csv](outputs/pressure_histories_1s.csv) | 4,401 times from 0 through 1 s at 10, 25, 50 and 100 m |
| [pressure_histories_5s.csv](outputs/pressure_histories_5s.csv) | 22,001 times from 0 through 5 s at the same four stations |
| [pressure_field_5s.mat](outputs/pressure_field_5s.mat) | Full time-by-position pressure array and metadata, including the first 1 s |
| [benchmark_schematic.png](outputs/benchmark_schematic.png) | Model boundaries, gauge locations and direction of the first wave |
| [pressure_histories_1s.png](outputs/pressure_histories_1s.png) | Four-station 1 s transient. Dashed red marks zero absolute pressure. |
| [benchmark_verification.png](outputs/benchmark_verification.png) | Exact reflected wave overlaid on the valve trace and the 5 s spectrum |
| [resolution_sensitivity.png](outputs/resolution_sensitivity.png) | Mesh refinement and fixed-grid time-step sensitivity |
| [validation.csv](outputs/validation.csv) | Theory, extracted numerical values and absolute relative errors in percent |
| [forcing_frequencies.csv](outputs/forcing_frequencies.csv) | Five dominant valve-pressure spectral peaks with theoretical frequencies |
| [mesh_refinement.csv](outputs/mesh_refinement.csv), [time_step_sensitivity.csv](outputs/time_step_sensitivity.csv) | Discretization, Courant number and common-grid waveform errors |
| [physical_limits.csv](outputs/physical_limits.csv) | Pressure extrema, first nonpositive sample, estimated first zero crossing and maximum exact-waveform discrepancy |

The MAT file is MATLAB v7. `x_m` is a row vector from 0 to 100 m at 0.25 m spacing, `t_s` is a column vector with nominal step 1/4400 s, and `p_abs_Pa(i,j)` is absolute internal pressure at time `t_s(i)` and station `x_m(j)`. The 0–1 s part occupies rows 1–4401. Saved boundary velocities are column vectors in m/s. The `parameters` structure contains the physical inputs. `first_nonpositive_sample_s` gives the first sampled time when any hydraulic node reaches a nonpositive absolute pressure.

## Verification and interpretation

| Metric | Theory | MATLAB |
| --- | ---: | ---: |
| First valve pressure rise | 0.750750 MPa | 0.750750 MPa |
| One-way travel from valve to reservoir | 0.090909 s | 0.090909 s |
| Sustained valve period | 0.363636 s | 0.363636 s |
| Dominant valve frequency | 2.750000 Hz | 2.749989 Hz |

The 20 ms closure ends before the first reflection returns to the valve at 181.818 ms. This permits the full Joukowsky rise before the reflected rarefaction. Travel times are measured from the valve's first half-rise to the same point on the incident ramp at each interior station. At the reservoir, fixed pressure makes the corresponding first zero crossing of velocity the arrival marker. The marker differences remove the common 10 ms ramp-midpoint delay. The period uses repeated upward crossings of the initial pressure after the first closure ramp. The FFT independently uses valve samples from 0.1 to 5 s, a Hann window, zero-padding and a local peak fit. The five strongest peaks in 1–30 Hz align with the odd quarter-wave modes.

The reference uses an alternating series of delayed closure ramps. Define $S(t)=\min(\max(t/t_c,0),1)$, $\tau=L/c$ and $F(t)=\rho c u_0\sum_{k\ge0}(-1)^k S(t-2k\tau)$. Then $p(x,t)=p_0+F(t-(L-x)/c)-F(t-(L+x)/c)$. The Courant-one runs move the invariants exactly between grid nodes. The largest discrepancies on coarse grids occur around ramp corners, where reconstruction between space-time nodes smooths the kink. The 0.25 m production mesh also samples the 20 ms closure endpoint exactly. It matches the analytical pressure field on the saved first-second grid to about $1.04\times10^{-8}$ Pa.

All resolution errors use the same $x,t$ evaluation grid from the production 1 s run and are expressed as percentages of the Joukowsky rise. At Courant one, RMS error falls from 1.058% at 5 m to 0.0229% at 0.3125 m. At fixed 1 m spacing, reducing the Courant number from 1 to 0.25 raises the RMS error from 0.0720% to 13.82%. Off-grid linear interpolation smears each passing ramp. Use Courant one for this lossless constant-speed model and a sufficiently fine grid for any modified closure ramp. The convergence plot has a labelled display floor and the CSV preserves the actual errors.

## Stage 4 pressure transfer

Use each of the four bend centres' developed hydraulic distances from the reservoir, including the applicable straight segments and bend arc lengths. The group supplies these stations and the reservoir/valve placement from its geometry. The requested 10, 25 and 50 m points are benchmark monitors. Keep all bend histories on the original time axis to preserve phase differences.

~~~matlab
% bendStations_m is a row vector of the group's four hydraulic stations
h = map_stage4_pressures("outputs/pressure_field_5s.mat", bendStations_m);
T = array2table([h.t_s h.delta_p_Pa], 'VariableNames', ...
    {'t_s','bend1_delta_p_Pa','bend2_delta_p_Pa','bend3_delta_p_Pa','bend4_delta_p_Pa'});
writetable(T,"bend_transient_pressures.csv")
~~~

- `p_abs_Pa` is internal absolute pressure. Use it when assessing cavitation or phase change.
- `p_transmural_Pa = p_abs_Pa − p_ext` is the pressure difference across the wall, including steady pressure. The initial difference is 598,675 Pa.
- `delta_p_Pa = p_abs_Pa − p_0` is the transient increment for a structure already equilibrated under initial loads. With constant external pressure, it is also the increment in transmural pressure.

For the local pressure-only centreline bend load, use $A=\pi D_i^2/4$ and $\Delta\mathbf F(t)=A\,\Delta p(t)(\hat{\mathbf t}_{in}-\hat{\mathbf t}_{out})$. Both unit tangents point downstream along their straight legs. This is the pipe reaction to the pressure thrust on the fluid control volume, using one local pressure for the bend and omitting momentum-flux and unsteady fluid inertia contributions. Stage 4 should check force and moment balance for uniform pressure with the complete set of end and bend actions. For a different hydraulic length or valve ramp, change the inputs to `solve_water_hammer` and sample that case using its own hydraulic coordinates.

## Physical scope

The ideal benchmark reaches −50.75 kPa absolute, with the first zero crossing near 0.201 s. That violates the single-phase liquid model. The 5 s record and its 2.75 Hz peak describe the **ideal fixed-pressure/closed-valve model**. Label any Stage 4 calculation using them as an idealized teaching response. The true liquid may reach its mixture bubble point before the calculated zero crossing. Obtain LNG composition and temperature and a suitable bubble-point model to establish the actual validity window. For a physical load prediction, model vapor formation, separation and possible collapse, use a supported effective pipe wave speed and damping, and verify the modified hydraulic transient before transferring it. Clipping the pressure would change the curve without modelling cavity dynamics. [University of Adelaide research on column separation](https://digital.library.adelaide.edu.au/items/895e6922-c515-4f92-9596-5753d6589471)

Lecture 6 v7, slides 38–46, provides the pressure-jump, wall compliance and reflection context. `run_stage1` prints a separate thin-wall estimate using the Brief's dimensions and cold steel modulus. Its simplified support assumption illustrates how the installed pipe may have a different propagation speed. ASME B31.3 covers process piping in cryogenic plants. A design assessment would need credible maximum and minimum differential pressures and resulting loads for the actual piping and supports. [ASME B31.3 scope](https://www.asme.org/codes-standards/find-codes-standards/process-piping)

The supplied sources are the Coursework Brief and lecture material. The MATLAB code, figures and verification files were generated with Codex assistance. The Brief specifies Category 2 for presentation support and Category 3 for numerical-calculation support.
