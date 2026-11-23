# Hydraulics

The current implementation is the Stage 1 valve boundary module:

- closure_profile.m: linear, cubic, half-cosine and two-stage fluid-velocity laws.
- two_stage_feasible_region.m: exact parameter bounds for a supplied deceleration cap.
- preview_closure_profiles.m: owner-run local diagnostic plots, tables and provenance.

See the [Stage 1 guide](../../docs/part-b/stage-1/README.md) for derivations and commands.

A hydraulic pressure/velocity solver is not yet implemented on this branch. The preview generates no pressure, modal, stress or optimisation results. Code and tests have not been executed by the assistant.
