# Stage 1 — pressure-wave formulation

## Current increment

The engineering question is: what pressure rise, wave travel times and forcing frequencies follow a prescribed rapid valve-velocity closure in the 100 m benchmark?

This increment supplies a LaTeX derivation and a machine-readable input specification. It does not add a solver, run numerical code or claim new verified results. The numerical method is the next increment, after the formulation is discussed.

Read the [Part B workflow](../WORKFLOW.md) and the canonical AGENTS.md on main first.

## Files

| File | Purpose |
| --- | --- |
| [model-derivation.tex](model-derivation.tex) | Scientific account of given values, assumptions, conservation laws, boundary conditions, wave propagation and analytical predictions |
| [benchmark-specification.json](../../../configs/stage1/benchmark-specification.json) | Given values and explicit proposed assumptions; unresolved physical extensions remain null |
| [improvement-register.md](improvement-register.md) | Findings from the supplied MATLAB package and a reason for each proposed improvement |
| [local-run-record.md](local-run-record.md) | Blank record for future execution evidence; no fabricated pass/fail entries |

## Read in three passes

1. **Question and model:** sections 1–4. Explain what p(x,t) and u(x,t) represent, which inputs are given, and why only one boundary variable is imposed at each end.
2. **Mathematics:** sections 5–7. Trace continuity and momentum into the acoustic equations, their characteristic variables and the positive pressure rise caused by a negative velocity change.
3. **Predictions and limitations:** sections 8–11. Explain the 4L/c period, the reduced first peak at 10 m, and why agreement with the ideal model does not establish a physical five-second LNG prediction.

Useful questions for the discussion:
- What would break if the liquid were assumed strictly incompressible?
- Why does diameter cancel from the constant-area pressure/velocity equations but reappear in bend forces?
- Why can pressure rise even though the reservoir pressure is fixed?
- Why does the reservoir reflection reverse pressure sign, while the closed valve reflection retains it?
- Why do 2L/c and 4L/c represent different events?
- Which assumptions are adequate for verification but require further investigation for physical prediction?

These are learning prompts, not an approval form.

## Build the note on your computer

From the repository root, with a local TeX distribution and latexmk installed:

~~~bash
mkdir -p build/stage1
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build/stage1 docs/part-b/stage-1/model-derivation.tex
~~~

Expected file: build/stage1/model-derivation.pdf. This command has not been executed by the assistant. No PDF has been rendered or visually checked. The source uses standard LaTeX packages and an inline bibliography; it does not download or run model code. Build output remains under the existing ignored build/ directory.

## Next increment

Derive the MOC updates from the characteristic relations before implementing them. Then define the data layout, boundary updates, Courant condition, local tests and run commands. The owner will run those commands and share the actual logs/figures for interpretation.

Baseline predictions are analytical expectations. In particular, 0.75075 MPa is the pressure **rise**, while 1.45075 MPa is the first peak **absolute** pressure. They must not be reported as fresh simulation results.

## Sources and provenance

- User-supplied MECH0074 brief, pp. 3–4: requirements and prescribed values.
- Supplied MECH0074_Stage1.zip: earlier MATLAB implementation and saved outputs, inspected for improvement opportunities. Its scripts/results have not been copied into this branch.
- MECH0074_PartB_project.zip: reference-only archive; none of its geometry, solver files, output figures or conclusions is adopted.
- This formulation and improvement register were drafted with AI assistance for discussion and local verification.
- The two peer-reviewed references in the LaTeX note provide modelling context and the column-separation warning. Publication metadata and abstracts were checked through the authors' university repositories. Their full texts were not retrieved in this increment; no equation number or page-specific claim is attributed to them. The equations are derived explicitly in the note.
