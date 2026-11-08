# Verification plan

## Required cases
- Pressure: 100 m benchmark; histories at 10, 25, 50 and 100 m; compare jump rho*c*delta_u, travel time L/c and reservoir–closed-valve period 4L/c. Use a longer record for frequency estimation.
- Cantilevers: 4, 10 and 20 m; first six bending frequencies in a defined plane; compare Euler–Bernoulli theory and distinguish shear/rotary-inertia effects from discretisation error.
- Loop: first six in-plane modes, thermal movement, justified supports and fluid mass; vary geometry and guides.
- Coupling: verify bend-force directions, hydraulic station mapping, travel delays and uniform-pressure force/moment balance with terminal contributions.
- Design: cryogenic baseline plus at least two modifications; compare thermal movement, surge displacement, support forces and nominal stresses. Test damping and extend the preferred-design record.

## Independent convergence studies
1. Element formulation and model idealisation.
2. Structural mesh: at least three systematic levels.
3. Hydraulic spacing and compatible timestep.
4. Structural time integration.
5. Modal truncation, where modal superposition is used.

Track mode shapes, total mass, frequencies, displacement, reactions and stress at fixed sections. Do not use singular nodal peak stress as the sole acceptance metric.
Keep physical inputs unchanged within a numerical refinement study.

## Provisional tolerances
These are proposed project targets, not requirements stated in the brief:
- Relevant frequencies: less than 1% change.
- Displacement and support reactions: less than 2% change.
- Nominal stress at fixed sections: less than 3% change.

Require consistent refinement trends; tighten tolerances if resonance sensitivity or design ranking demands it.
Analytical agreement and mesh convergence are separate checks. The executable analytical reference checks and their tolerances are documented in [the test guide](../tests/README.md). Solver discretisation and convergence studies remain pending.

