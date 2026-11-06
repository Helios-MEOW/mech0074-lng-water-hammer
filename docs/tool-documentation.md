# Documentation index for contributors and Codex

Use primary vendor documentation for APIs and installed-release manuals for exact options. These are software references, not peer-reviewed evidence for the physical model. Links collected on 2026-11-06; record the actual release and relevant section with each implementation.

| System | Primary documentation | Consult for |
| --- | --- | --- |
| Python | https://docs.python.org/3/ | Standard library and subprocess behaviour |
| NumPy / SciPy | https://numpy.org/doc/ ; https://docs.scipy.org/doc/scipy/ | Array semantics, eigenproblems and integration |
| PyMAPDL | https://mapdl.docs.pyansys.com/version/stable/getting_started/index.html | Installation, licensed MAPDL and compatible clients |
| PyMechanical | https://mechanical.docs.pyansys.com/ | Mechanical automation, API/version limitations |
| PyDPF | https://dpf.docs.pyansys.com/ | Result extraction and server compatibility |
| Abaqus | https://docs.software.vt.edu/abaqusv2025/English/SIMACAEELMRefMap/simaelm-c-elbows.htm | Elbow formulation; use installed release for scripting and element options |
| OpenFOAM Foundation | https://doc.cfd.direct/openfoam/user-guide-v13/ | Foundation case structure; confirm installed distribution |
| OpenCFD OpenFOAM | https://www.openfoam.com/documentation/ | OpenCFD distribution; do not interchange versions silently |
| LAMMPS | https://docs.lammps.org/Run_basics.html ; https://docs.lammps.org/Packages.html | CLI, input semantics, units and compiled packages |
| OVITO | https://www.ovito.org/docs/current/python/ | Python module, pipeline, file I/O and modifiers |
| MATLAB | https://www.mathworks.com/help/matlab/ | Functions, profiling and unit-test framework |
| CMake / CTest | https://cmake.org/cmake/help/latest/ | Targets, compiler options and test registration |
| Colab | https://research.google.com/colaboratory/faq.html | Runtime limits and persistence |

Read the relevant pages before implementing; this index is not a claim that every optional API or environment has been tested. Prefer links over copied proprietary manuals. Cite scientific papers separately for physical assumptions and numerical methods.
