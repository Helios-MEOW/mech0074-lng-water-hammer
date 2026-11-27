# First thermal-verification attempt: post-solve gate defect

Owner evidence received 27 November 2026. This record describes the first BFree attempt and the required code correction; it is not a passed benchmark or mesh-convergence result.

## Observed evidence

The supplied BFree0.log identifies ANSYS 2024 R1, build 24.1. The primary [BFree_solver.out](BFree_solver.out) is retained byte-for-byte. It reports the intended 6 m bar, 12 cubic BEAM188 elements, 13 external nodes and 24 solver-created internal nodes, a fixed left end, and the intended material/temperature inputs. Four distributed processes were used.

The output records:

```text
*** LOAD STEP     1   SUBSTEP     1  COMPLETED.    CUM ITER =      1
*** TIME =   1.00000         TIME INC =   1.00000      NEW TRIANG MATRIX
Solution is done!
*GET  SOLVOK    FROM  ACTI  ITEM=SOLU CNVG  VALUE=  0.00000000
B4_VERIFY_CASE_SOLUTION_NOT_CONVERGED
```

These are selected log statements; intervening lines and whitespace are omitted here. The full primary output is linked above. The sparse solver reported positive minimum/maximum pivots. No `*** ERROR ***` or `*** WARNING ***` message was found in the supplied BFree text outputs. The dedicated `.err`, combined `.rst`, executed macro snapshots and numerical CSVs were not supplied in this upload, so complete numerical verification remains open.

BFree1.out, BFree2.out and BFree3.out contain the contemporaneous distributed worker output, including the same completed load step. They do not constitute three additional meshes. The B4verify worker files belong to the earlier initial session and do not establish completion of BFixed, Zero or any L/C loop case.

## Diagnosis and correction

The completion guard in source revision `447989d93c20ff38fb0f5e427d544274ab74bfe0` assumed that the pre-POST1 `CNVG` flag must equal one. The supplied output demonstrates that this assumption rejected a static solve which reported load-step completion. The exact executed source-file hashes cannot be confirmed without the owner's input snapshots; the logged commands and failure path are consistent with that revision.

The corrected kernel records CNVG as diagnostic metadata only. After leaving solution, it reads the combined case result file in POST1 and requires exactly one saved set, load step 1, substep 1 and static load coordinate 1. Invalid identities skip exports through a conditional block rather than an unqualified `*RETURN`. The checker independently requires the completed-step log, rejects solver errors and retains all export, analytical and equilibrium checks. A readable set or CNVG=0 alone never establishes success.

Case metadata changes from `solver_converged` to `solver_cnvg_raw` plus explicit result-set identity fields; the case contract is revision 2. The source hashes and owner-run regression tests are updated. The physics, mesh ladder, tolerances and existing initial loop result are unchanged.

The corrected revision has not been run by the assistant or verified on the owner host. Preserve this attempt, copy the corrected source/contract together into a fresh directory and rerun there. The first review target is complete BFree exports; further cases can then be evaluated from the same suite run. See [the updated guide](../../../../docs/part-b/stage-4/verification.md).

## Uploaded-file provenance

Only the primary calculation output is selected for Git; the remaining uploaded files are identified here without reproducing their session headers. SHA-256 is over the original uploaded bytes.

| Uploaded file | SHA-256 |
| --- | --- |
| BFree0.log | `a4f4e9df3cbf24d434d0b7c383ee92c4dc433d2f33edd0b097dfb09832865b5d` |
| BFree_solver.out | `f3054db7c1051c17f937fab6f4b0504ddb6f3aebe4dcb30ceabb3e31e85aef56` |
| B4verify0.log | `a42fc29e1a3bfd6a7103284679965c9d917d633aa2ae5ecf7566c058e6b9bf37` |
| B4verify1.out | `7a086ecee24f8a9a379602ff9ac44638f63aeb82889f4f41933dff8caa6f8362` |
| BFree3.out | `c5896e1aad6a32ed7619246813551ad0acdf4f58d736d392f26cae341129b449` |
| B4verify3.out | `44d27da08520a62277e33dcefaaf500edef79a03d088c8d6ed56f104e0d7a649` |
| B4verify2.out | `fb7f9a7217e9113a7b35af7c8dc5a44a27277ef0bfebeedac39e367fbe8f9fc0` |
| BFree2.out | `bbc2f3423695ac5df7d3b348da0769aa6c63bf2de11de5de49c1196381851d02` |
| BFree1.out | `d2c53eea0461f829982ee64b5f9a576d81a6778c0e1e8a10b627de123ac6152c` |
