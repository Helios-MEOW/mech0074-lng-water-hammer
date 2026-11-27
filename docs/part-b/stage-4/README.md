# Stage 4: first formulation and input handoff

Start with [formulation.tex](formulation.tex). It contains the scientific derivation, givens, assumptions and analytical expectations. This guide contains the learning sequence and local workflow.

This increment prepares the physical specification. No simulation, numerical script, test or LaTeX build was executed for it. The Stage 3 PDF provides reported choices, not a complete numerical model. The existing synthetic examples remain examples.

## Work through the first calculation

1. Define one bend with flow entering along +X and leaving along +Y. Draw pressure acting into the fluid at both cut faces.
2. Write the fluid momentum balance, then reverse the wall-on-fluid force to obtain the fluid-on-pipe force.
3. Under the compact, pressure-only approximation, obtain F = A dp (tin - tout). Explain why the outlet component is negative and why the bore area is used.
4. Substitute the brief's Joukowsky pressure scale. Each signed component has magnitude about 371.67 kN; the resultant is about 525.62 kN. This is a local bend-load scale, not a support reaction.
5. Locate the force's line of action. If transferring to an offset FE node, include the equivalent moment. Static equivalence does not by itself prove identical modal work on a flexible arc.
6. Check a uniform-pressure free body, including the declared end contributions. Then explain why zero net force does not imply zero modal force.
7. Read the compactness and inertia estimates before adopting the pressure-only approximation for a production run.

These equations also clarify the existing code. In [stage4.py](../../../../src/coupling/stage4.py), the map_pressures function forms the bore area and multiplies each local increment by tin - tout. It preserves the supplied clock and does not interpolate hydraulic stations. It returns forces only. It does not implement arc-resolved loading, a general offset-moment adapter, thermal equilibrium, or stress/reaction recovery.

## Inputs that can be specified now

[The input contract](input-contract.md) defines geometry, pressure, structural model and output handoffs. [The preparation manifest](../../../../configs/stage4/preparation.json) records reported choices and leaves unknowns as null. It is documentation, not a runnable configuration and not a new schema consumed by the existing Python runner.

The proposed first reference is the nominal loop with anchored ends and no intermediate guides, corresponding to Stage 3 arrangement A. Its selection and exact geometry remain to be confirmed from the model. Other support arrangements remain available for comparison.

Do not copy a frequency from the report into the synthetic modes file and treat the example as the physical model. A native structural model or numerical modes with consistent masses and recovery data are needed.

## What comes next

| Work | Can proceed now? | Input required before a physical run |
| --- | --- | --- |
| Force signs, moment transfer and analytical balance derivation | Yes | Exact geometry to apply the derivation |
| Source and interface specification | Yes | Model and hydraulic exports |
| Reproduce the Stage 3 model locally | Prepare now | Native model or complete geometry/material/element/support specification |
| Establish cold equilibrium | Formulation now | Actual model, load conventions and support state |
| Map local pressure histories | Interface ready | Bend stations in the agreed network and simultaneous pressure histories |
| Calculate displacement, reactions and stress | Wait for numerical handoff | Cold model, loads, damping and output definitions |
| Compare feasible modifications | Define cases now | Valid baseline and verified modified cases |

The 100 m B1 benchmark is a verification case, not automatically the Stage 4 network. Changed loop dimensions can change both stiffness and hydraulic stationing.

## Local review

From your existing checkout, first inspect git status. Preserve any uncommitted work before switching branches.

~~~bash
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
~~~

Read the LaTeX source in VS Code. If a local TeX installation is available, build into an ignored run folder from the repository root:

~~~bash
mkdir -p runs/stage4/formulation
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=runs/stage4/formulation docs/part-b/stage-4/formulation.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=runs/stage4/formulation docs/part-b/stage-4/formulation.tex
~~~

These are owner-executed commands; compilation has not been checked here. The bibliography is included in the source, so no separate bibliography processor is needed.

The next useful handoff is the native ANSYS model or model-generation input, with its associated files and exact geometry. With that we can inspect the chosen element, mass representation and load locations before preparing the first local physical calculation.
