# Received straight-pipe pressure controls

Received on 27 November 2026: the eight `PCheck_*.csv` exports from the owner-operated pressure calculation. The files are retained byte-for-byte, including their CRLF line endings. [provenance.json](provenance.json) records their sizes and SHA-256 hashes. `pressure-01` identifies this evidence collection; the actual owner run-folder name was not supplied.

[The LaTeX review](../../../../docs/part-b/stage-4/pressure-result-review.tex) compares the exports with [the predeclared derivation](../../../../docs/part-b/stage-4/pressure-check.tex). The four controls show the expected extension, restraint reactions, cap-load-excluded contraction and hydrostatic compression. The inspected quantities are consistent with the declared screens. This is an exported-response review, not an automated checker report or complete-run acceptance.

| Case | Tip axial displacement (mm) | Main observation |
| --- | ---: | --- |
| PFree | +0.138675824263 | Extension; negligible anchor reaction |
| PFixed | 0 | Left/right axial reactions approximately +118.554/-118.554 kN |
| PNoCap | -0.208013736262 | Contraction; negligible axial wall force |
| PHydro | -0.001140442615 | Recovered normal stresses -0.101325 MPa; zero reported von Mises stress |

The metadata describes 52 explicit nodes and 48 elements, with saved-set identity flag 1 and raw CNVG 0. The latter is not used as the sole success criterion. The eight files have the expected data-row counts: 17, 4, 52, 52, 25, 864, 192 and 48 for metadata, cases, nodes, rotations, reactions, elements, stress and targets respectively.

Small stress-recovery residuals remain visible: the differential-pressure cases report an inner radial minimum of -598222 Pa versus -598675 Pa analytically, and an outer radial maximum of about +343 Pa versus zero. PNoCap section axial stresses are about 34–194 Pa despite a practically zero force-derived axial stress. These differences lie within the previously specified recovery screen; they have not been erased or assigned a proven numerical cause.

Still needed from the existing run: `PCheck_solver.out`, all generated error files, the executed `stage4_pressure_checks.mac`, and any saved `source_commit.txt`, `working_tree.txt`, `input.sha256` and `run_notes.txt`. The prepared source commit and hash are recorded separately from the unknown execution identity. Keep native `.db`, `.rst` and `.cdb` files locally. No repeat solve is requested on the basis of these exports.

No solver, numerical checker, regression test, render or LaTeX build was executed by the assistant. Completed macro sources and all existing thermal/gravity records are unchanged. These straight controls do not accept the loop pressure profile, curved-element formulation, operating equilibrium or dynamic mesh.
