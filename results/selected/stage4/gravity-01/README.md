# G32 gravity exports

All eight CSVs from `OneDrive_1_27-11-2026(2)(1).zip` are preserved byte-for-byte. The archive SHA-256 is `85cd91b4e1a9bd9480d2eb63af1d4a3fa47b69879b1f14e9fae8bec98f1571f6`. [received-manifest.json](received-manifest.json) records individual hashes and data-row counts.

Read [gravity-result-review.tex](../../../../docs/part-b/stage-4/gravity-result-review.tex) for the scientific interpretation and [gravity-check.md](../../../../docs/part-b/stage-4/gravity-check.md) for the workflow.

The supplied gravity audit reports both balance screens passing:

| Quantity | Exported value |
| --- | ---: |
| Predicted FE mass | 10356.859023504 kg |
| Predicted weight | 101600.78702057 N |
| Vertical reaction sum | 101600.78714382 N |
| Force residual / limit | 0.00012324478302619 / 0.10260078702057 N |
| Moment residual / limit | 0.0020409831348467 / 0.97636755539751 N m |
| Top-midpoint UZ | −0.020073969076204 m |

Metadata report the intended G32 mesh and a valid saved set. The two anchor displacement/rotation rows are zero, and the anchor vertical reactions are approximately equal. Sampled interior rows have zero printed in-plane displacements and rotation about Z. This review distinguishes sampled observations from a complete independently executed whole-field checker.

The end exports show substantial torsion: the first element's I-end torque is −257778.4531 N m and the last element's J-end is +257778.4531 N m. These are sampled end values, not independently computed global maxima. The axial/bending stress columns exclude shear.

Current `G32_solver.out`, `.err` files, native files and an executed-input snapshot were not present in the archive. The prepared source is already retained in the repository; no repeat macro upload is requested. Its expected SHA-256 is `e456e2b92f6b06dbc0ad99a1f61542a83ee0a799b37a279b90a06ea79e5022d9`. This records the supplied-source association and matching model settings, rather than an independent execution-time byte comparison. The actual release and termination/warnings remain to be confirmed from current logs.

G32 need not be rerun solely to obtain missing logs: retrieve them from its original folder. Keep native files locally. The next new calculation is the separate [G64 refinement](../../../../models/ansys/stage4_gravity_refinement.mac), using unchanged physics and twice the element count. Gravity response convergence is not inferred from the earlier thermal study.

No solver, numerical checker, regression test, plot or document build was executed by the assistant. The numerical residuals above were supplied by the owner's MAPDL export.

