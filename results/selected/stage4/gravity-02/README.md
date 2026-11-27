# G64 gravity refinement and supplementary G32 logs

The owner supplied `OneDrive_1_27-11-2026(3).zip` on 27 November 2026. Archive SHA-256: `b51b5b1da6cab2293fc5372a6f131c2bb5ef12f582be252f523cfc011383986a`. [archive-receipt.json](archive-receipt.json) records every member's original path, retained path, size and SHA-256. All eight G64 CSVs, its solver output and three worker error files are preserved byte-for-byte here. The supplementary G32 output and worker error files are retained in `../gravity-01/`. Empty G64 error files are originals, not fabricated placeholders.

Both solver outputs identify ANSYS 2024 R1 on Windows x64. They show load step 1/substep 1 completed and the exact `B4_GRAVITY_EXPORTS_COMPLETE_REVIEW_CHECKS` marker. No error or warning markers were found in the supplied logs. This establishes completed static steps and exports; process exit was not independently observed. Worker error files 1–3 are supplied, but processor-zero error files are not.

G64 metadata report the intended 385 external nodes, 384 cubic beam elements, 64 chords per bend and maximum straight length 0.125 m. The saved result-set identity passes the exported guard; raw CNVG remains zero as in the completed static workflow. Temperature equals reference temperature at 293 K, with the constant cold modulus unchanged. No thermal strain or pressure load is included.

| Quantity | G64 exported value |
| --- | ---: |
| Predicted FE mass | 10357.135676406 kg |
| Predicted weight | 101603.50098554 N |
| Vertical reaction sum | 101603.50149003 N |
| Force residual / limit | 0.00050448499678169 / 0.10260350098554 N |
| Moment residual / limit | 0.0082668394089044 / 0.97639360946121 N m |
| Top-midpoint UZ | −0.020076196106643 m |

Both reported balance flags pass. The tracked sag changes from G32's 20.07396908 mm to 20.07619611 mm, about 0.0111%. This manual tracked-point comparison is not the complete six-quantity result. Global sampled displacement, torque and normal-stress extrema remain for the owner-local checker.

Expected source: `models/ansys/stage4_gravity_refinement.mac`, introduced at commit `73f22b53fb6fc22a486747531583069d001eb05f`, SHA-256 `de06e5e23277610ba98a8e6f6fdb7eb2d13af98eac7cba1006b3e57910852ff0`. This records the supplied-source association and matching model settings. No execution-time input snapshot or native database/result files were included; their identity is outside the received-export review. The archive subfolder was `grav02/`; no absolute Citrix path is inferred.

Read [the LaTeX review](../../../../docs/part-b/stage-4/gravity-result-review.tex) and run [the owner-local comparison](../../../../docs/part-b/stage-4/gravity-check.md). Its new source and five regression tests are prepared and syntax-parsed only. No solver, numerical checker, test, plot or document build was executed by the assistant. No repeat ANSYS solve is requested at this point.
