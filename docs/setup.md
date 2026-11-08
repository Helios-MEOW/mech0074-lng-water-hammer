# Setup and implementation sequence

## Computing
Use local Python or Colab for analytical calculations, hydraulics, load mapping and post-processing.
Use an installed, licensed Abaqus environment for Abaqus model APIs, solver execution and ODB extraction.
Colab is optional; save run outputs outside its temporary runtime. A GPU does not automatically accelerate ordinary Python or a commercial solver.
Record installed Python, Abaqus/ANSYS and dependency versions before the first run. The core/development and serial molecular profiles have CPython 3.12 Linux wheel locks under requirements/locks/.

## First implementation milestone
1. Script analytical frequencies for 4, 10 and 20 m liquid-filled cantilevers.
2. Generate controlled Abaqus line-element cases and verify total mass and section properties.
3. Compare candidate formulations and systematic mesh refinements.
4. Independently implement the 100 m hydraulic benchmark.
5. Build the cooled loop only after verification and geometry/support decisions.
6. Verify pressure-to-force transfer before transient design comparisons.

## Element decision record
Candidate line elements: B31/B32 or PIPE31/PIPE32; final selection remains subject to comparison.
Ordinary curved pipe elements do not resolve elbow ovalisation. Assess ELBOW31/ELBOW32 or a shell reference where bend flexibility matters.
Candidate shell reference: structured S4R with selected S4 formulation checks.
For shell meshes, separate longitudinal and circumferential refinement and preserve geometry/support locations.
Do not transfer CPS4R plane-stress tensile settings, damage laws, automatic stabilisation or tiny static increments without a new justification.

## Interfaces
Hydraulics must export time_s, station_m and a declared pressure quantity in Pa.
Load mapping must preserve station travel times and declare axes, signs, force units and steady/transient separation.
Structural results must declare node/section identifiers, coordinate frame, units and whether values include the steady baseline.

