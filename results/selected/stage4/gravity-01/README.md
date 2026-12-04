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

The subsequent `OneDrive_1_27-11-2026(3).zip` supplied `G32_solver.out` and worker error files 1–3. [The supplementary receipt](../gravity-02/archive-receipt.json) records their original hashes and paths. The output confirms a completed static step and completed exports in ANSYS 2024 R1. No error or warning markers were found in the supplied logs; the worker error files contain release headers only. Processor-zero error files and native database/result files were not supplied. A completed step/export path is distinguished from an independently observed process exit.

The prepared source remains retained, SHA-256 `e456e2b92f6b06dbc0ad99a1f61542a83ee0a799b37a279b90a06ea79e5022d9`. Its supplied-source association and matching exported settings are not an independent execution-time byte comparison. No repeat macro upload is requested.

[G64 exports](../gravity-02/README.md) and logs are now also retained. The received [owner-local report](../gravity-02/gravity_report_20261127T185335557896.json) passes all 1,397 G32 checks, 2,741 G64 checks and six paired quantities; the largest change is 0.366618%, below the 1% limit. All 24 input hashes match the retained files. See [the reviewed disposition](../../../../docs/part-b/stage-4/gravity-result-review.tex). No further ANSYS solve is requested at this stage. Gravity response convergence is not inferred from the earlier thermal study.

No solver, numerical checker, regression test, plot or document build was executed by the assistant. The numerical residuals above were supplied by the owner's MAPDL export.

