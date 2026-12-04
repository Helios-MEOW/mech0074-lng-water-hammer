# B32 completed reference for numerical refinement

The owner supplied the B32 cold and forced-transient CSVs, two main solver transcripts, progress file and selected error files on 28 November 2026. **The received run is complete and can serve as the reference for the three numerical refinements.** This is not acceptance of response convergence or physical LNG validity.

## What the supplied evidence establishes

- `B32C_solver.out` reaches its cold-export marker. The exported force and moment balance flags are both 1, with reported residuals 0.14492648615154 N and 1.0172087663105 N m, below their native limits 1.6894983302221 N and 7.6191839701319 N m.
- `B32T_solver.out` reads all eight force CSVs, passes the sampled time/value/interpolation guards (`TABLE_OK = 1`), completes transient substep 2000, and verifies 2002 result sets and final solver time 1.001 s (`DYNOK = 1`). The 0.001 s initialization offset leaves a 0–1 s physical history.
- The transient transcript reaches `B4_FULL_TRANSIENT_EXPORTS_COMPLETE_REVIEW_CHECKS` and saves `B32T.db`. The wrapper progress file reports `B4_B32_EXPORTS_READY_FOR_REVIEW`.
- Neither supplied main transcript contains `*** ERROR`, `*** WARNING` or `*** FATAL` markers. Supplied selected error files contain ANSYS 2024 R1 release banners only. The transient-specific `B32T.err` is still outstanding.
- CSV format inspection found consistent columns, no blank fields and no duplicate appropriate keys. History has 2001 records, anchors 4002 (two anchors per time), and bend motion 8004 (four bends per time). The run status has 16 metrics. These are structural inspections, not an assistant-run numerical response checker.

The reported native maxima and scientific interpretation are recorded in [b32-result-review.tex](../../../../docs/part-b/stage-4/b32-result-review.tex). `zero_surge_control_pass = 0` is expected for B32's nonzero forcing; the accepted Z06 control is separate.

## Provenance and retained files

`review-receipt.json` hashes all received B32 CSVs and logs and maps the selected uploaded names to retained names. Small summary CSVs, the displacement/stress history and both full solver transcripts are retained here. Larger detailed CSVs remain in the owner's run folder and supplied attachments; their receipt hashes preserve the review identity. Native `.rst` and `.db` stay with the owner.

The retained `B4z007.err` is copied from uploaded `B4z007(1).err`, whose release banner is 13:16:57. The unsuffixed upload `B4z007.err` belongs to the earlier Z06 receipt and is not used here. The duplicate B32 error uploads are identified in the receipt.

The earlier preparation record verified 119 input hashes. The current force-table checks exercise CSV transfer at sampled locations, but do not verify every value or establish the full current executed-input identity. The exact executed macro/force-file copies, full launcher banner and native result identities remain secondary evidence for the final ZIP. The redirected logs do not independently establish the current directory or parallel configuration. No repeat B32 solve is requested for those items.

## Next action and limits

Proceed with [M64, H800 and T250](../../../../docs/part-b/stage-4/refinement-run.md), compared separately against this reference. Mesh, hydraulic and structural-time-step response convergence remain unaccepted. Damping, design modifications, thermal movement, longer-record interpretation and animations also remain separate work.

The recorded full-history displacement and tensile-stress peaks occur after the illustrative hydraulic model first reports nonpositive absolute pressure at about 0.201364 s. They are formal single-phase responses, not physically validated LNG design values. Positive pressure at earlier times does not alone establish phase stability. No yield, fatigue or piping-code pass is asserted.

Review method: direct reading of owner-generated logs and native metrics, CSV structural inspection and file hashing. No solver, numerical checker, regression test, plot or LaTeX build was executed by the assistant.
