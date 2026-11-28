# Isolated thermal controls: TH6 and TH8

These are the existing thermal-only definitions from `prepare_transient_study.py`,
packaged independently of the modal handoff. TH6 has 6 m straight legs; TH8 has
8 m legs. Both use 32 chords per bend, 0.25 m straight elements, 4 m top straight,
1.4 m bend radius and the unchanged PIPE288 cold-state builder.

Only uniform cooling from a stress-free 293 K to 111 K acts. Gravity and internal
and external pressure loads are zero. This is a mathematical load decomposition,
not a proposed vacuum operating condition for LNG. The fluid mass is retained in
the element definition but produces no static weight at zero gravity.

## Prepare on Arch

From the repository on `Helios-MEOW/data-visualisation`:

```sh
python3 scripts/stage4/prepare_thermal_controls.py --output "$HOME/Desktop/b4thermal01"
```

Copy the complete new `b4thermal01` folder to the Citrix desktop. No modal data,
hydraulic generation, transient timestep or new Python dependency is needed.
Source hashes are recorded in `thermal_manifest.json`. A used output directory
is refused; preserve it and choose a new name for a repeat.

## Run in Citrix

Open **two fresh disposable MAPDL sessions**, using the successful shared-memory
launcher configuration from the completed runs. Use different startup job names
(for example `B4th6` and `B4th8`, not `TH6` and `TH8`) and separate case working
directories. Do not load these wrappers into a session with an unsaved model:
they clear its database. Each case is a single static solve; neither requires
the long transient loop. They may run concurrently if the licence permits.

In session 1:

```text
/CWD,'N:\Desktop\b4thermal01\TH6'
/INPUT,run_TH6_only,mac
```

In session 2:

```text
/CWD,'N:\Desktop\b4thermal01\TH8'
/INPUT,run_TH8_only,mac
```

Use the actual copied directory if different. Completion is
`B4_TH6_EXPORTS_READY_FOR_REVIEW` / `B4_TH8_EXPORTS_READY_FOR_REVIEW`.
An earlier solution-complete dialog is not the final export marker. These
markers confirm expected files exist, not that the engineering checks passed.

Exit both sessions normally before collecting files. Return a ZIP containing
the manifest, run macros, all case CSVs, `*_solver.out`, every `.err` file and
`*_progress.txt`. Keep `.db` and `.rst` locally; they are not needed in the
compact review ZIP. Do not omit a warning-bearing error file.

## What the comparison answers

For this linear, constant-stiffness model,

$$\boldsymbol\varepsilon_{th}=\alpha(T-T_{ref})\mathbf I,
\qquad \mathbf K\mathbf u_{th}=\mathbf f_{th},$$

with prescribed anchor translations and rotations all zero. A free straight
member would satisfy $\Delta L=\alpha\Delta T L$; the anchored curved loop
instead develops reaction forces and bending. Compare the maximum displacement
norm, both anchor force/moment vectors and nominal longitudinal stress extrema.
Greater movement alone is not proof of better thermal accommodation: reductions
in restraint reactions and stress must also be considered.

Before interpreting results, review the result-set metadata, complete logs,
force/moment balance screens, zero gravity/pressure settings and constrained-node
displacements. No new pass status is asserted by source preparation.

The model has constant $E=213.233$ GPa, $\alpha=1.4\times10^{-5}$ K$^{-1}$ and
$\nu=0.30$. It contains no ambient heat-transfer solution, wall-temperature
gradient, plasticity, ovalisation or external-pressure buckling assessment.
In the existing linear model, cold-state and surge increments are separable;
these controls establish isolated thermal movement, not a new transient response.
