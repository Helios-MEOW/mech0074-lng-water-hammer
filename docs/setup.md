# Setup and implementation sequence

## Computing

Read [the Part B working agreement](part-b/WORKFLOW.md) first. All simulations, tests, notebooks, post-processing and document builds are executed by the owner on their own computer. The assistant prepares and reviews files and commands. Do not use Colab, hosted notebooks, GitHub Actions or assistant/cloud runtimes for execution.

The initial B1 implementation is planned in MATLAB. Python can support independent checking when deliberately introduced and run locally. Structural work will use the owner's available licensed ANSYS installation; older Abaqus material remains an unselected alternative, not a completed ANSYS model.

Record the installed MATLAB, Python and structural-solver versions when each is first used. Add dependencies alongside the implementation that needs them. A documentation-only increment does not require numerical dependencies to be installed.

## Current sequence

1. Derive the B1 100 m acoustic benchmark, record assumptions and analytical expectations.
2. Explain and implement the characteristic update in a separate increment.
3. Have the owner execute B1 locally; review boundary, waveform, resolution and frequency checks.
4. Derive and verify B2 liquid-filled cantilever behaviour and candidate structural elements.
5. Define and verify B3 loop geometry, supports and modes.
6. Verify B4 pressure-to-force transfer, then compare cold-loop transient cases.

Stages can be prepared independently where their inputs permit, but each numerical conclusion must be supported by local execution evidence.

## Structural formulation

Fluid added mass, pipe bending and bend flexibility require explicit checks. Element selection, mesh refinement, time-step refinement and modal truncation are separate decisions. Historical Abaqus candidate notes do not select an ANSYS element or justify a mesh. Do not transfer settings from a different material or loading problem without a new justification.

## Interfaces

Hydraulics must export time_s, station_m and a declared pressure quantity in Pa.
Load mapping must preserve station travel times and declare axes, signs, force units and steady/transient separation.
Structural results must declare node/section identifiers, coordinate frame, units and whether values include the steady baseline.
