# Verification tests

matlab/test_closure_profiles.m contains local tests of the Stage 1 boundary laws:
endpoint and monotonicity constraints, finite-difference derivative checks,
quadrature of total velocity reduction and throughput, switch continuity,
dimensional scaling, feasible-region boundaries and invalid-input rejection.

Run the commands in the [Stage 1 guide](../docs/part-b/stage-1/README.md) on the owner's computer. No tests have been executed by the assistant, and no CI workflow is configured.

Numerical tolerances in these tests address double-precision evaluation, finite differences and quadrature of prescribed analytical functions. They are not acceptance limits for hydraulic discretisation, physical prediction or engineering design. Passing this suite would verify the boundary module only; pressure-wave, structural and coupling checks remain separate.
