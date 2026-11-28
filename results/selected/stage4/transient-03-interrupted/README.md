# Received transient attempt: b4trans03

The owner supplied `b4trans03_exports.zip` after reporting an unresponsive session and closing MAPDL. The retained files are original archive bytes; `review-receipt.json` records their hashes and the archive identity. Read-only review establishes the following scope.

| Evidence | Finding |
| --- | --- |
| Preparation manifest | Clean source revision `22ec6d6d9f0adbd4e2433eebea3214669b4b34ce`; all 119 listed prepared inputs match their hashes in the archive |
| Repository source identities | All seven source hashes in the manifest match that source snapshot |
| Owner modal preflight | Status `pass`; six matched in-plane mode pairs pass the declared classification, MAC and frequency criteria |
| Modal report identity | Input hashes in the received report match the previously supplied `D32C0.zip` |
| Z0 cold stage | Static result and export completion recorded; exported force and moment screen flags pass |
| Native table guard | `TABLE_OK = 1`; the corrected guard allows transient integration |
| Transient progress | Main and three worker logs end at load step 2, substep 166 of 200; solver time 0.084 s including the 0.001 s initialization offset |
| Error evidence | No ERROR/WARNING/FATAL markers in the retained main cold/transient and three worker transcripts; the four transient `.err` files are empty |
| Completion evidence | No transient export completion, `Z0T_RunStatus.csv` or established zero-surge control pass; later response cases have not started |

The modal screen is accepted within its predeclared six-pair scope using the owner's numerical report. This review did not rerun it, reconstruct a mass matrix, or establish transient convergence. The recorded frequency changes are below the report's 1% limit; full-precision values and mode identities remain in `modal_preflight.json`.

The logs identify ANSYS 2024 R1, four distributed INTELMPI processes, `N:\Desktop\b4trans03`, 3,450 equations and a sparse in-core solution. The reported solver-specific requirement is 4.790 MB; that is not total application memory. There is no recorded out-of-core memory failure. The owner reported closing the application while three workers remained CPU-active. CPU use without new log output does not establish useful progress, numerical failure or a deadlock. The original cause is unknown.

Retain this attempt as **interrupted, not accepted**. [The focused retry guide](../../../../docs/part-b/stage-4/transient-retry-run.md) stages the same Z0 inputs in a fresh local-profile directory for one-core shared-memory batch execution. Changing both storage location and processing mode is a practical recovery comparison; success would not isolate either as the original cause. No mathematical input, output cadence or acceptance tolerance is relaxed.

The selected evidence omits large native binaries and most unchanged prepared files. The archive hash and manifest retain their identities; the owner must keep the complete original run folder. Only source/log/format inspection and hashing were performed by the assistant. No numerical check, PowerShell preparation, simulation, plot or document build was run here.
