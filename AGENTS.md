# Project instructions

## Scope
Prioritise model setup, element selection, verification and reproducibility. Defer presentation work until results exist.
Use the coursework brief as the requirements source and the MECH0026 report as prior reasoning, not as universally transferable solver settings.

## Engineering
- Use SI units in shared configuration and exported interfaces; document any solver-specific conversion.
- Distinguish supplied data, assumptions, derived quantities and validated results.
- Never silently fill null parameters. Resolve or explicitly justify an assumption before dependent runs.
- Keep bulk fluid sound speed distinct from effective pipe wave speed.
- Keep absolute pressure, external pressure, gauge pressure and transient increments distinct.
- Verify fluid mass without double counting or adding unintended stiffness.
- Separate element-formulation, mesh, hydraulic-resolution, timestep and modal-truncation studies.
- Track corresponding mode shapes across refinements; mode number alone is insufficient.
- Preserve local wave travel times in bend loading and check uniform-pressure force/moment balance.
- Avoid double counting pressure thrust; document load conventions and terminal loads.
- Do not claim code compliance from a von Mises contour alone.

## Workflow
- Read existing files before editing. Preserve unrelated changes.
- Use task branches after initial scaffolding; keep commits focused.
- Do not delete branches or force-push shared history without explicit user instruction.
- Do not claim an Abaqus/ANSYS run passed unless that solver was actually executed and its result inspected.
- Record commands, versions, input hashes or immutable input snapshots, commit, outputs and limitations for each run.
- Keep generated jobs in runs/; commit only intentionally selected small outputs with provenance.
- Keep proprietary software, licence configuration and credentials out of Git.
