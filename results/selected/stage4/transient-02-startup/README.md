# First transient startup: table-check stop

The owner supplied `Z0T3.zip` from `N:\Desktop\b4trans02` after the compact ZIP command encountered a locked `Z0T0.err` file. The selected original text files here are preserved byte for byte. `review-receipt.json` records the source archive and retained-file hashes. Large native database/result files are excluded from Git.

## Observed outcome

- `Z0C_solver.out` reaches `B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS`. The cold static export reports passing force/moment screens; this review does not reconstruct equilibrium independently.
- `Z0T_solver.out` reads eight force tables, sets `TABLE_OK` to zero in the generated time-column checks and ends at `B4_TRANSIENT_FORCE_TABLE_INVALID` before entering the transient solution branch.
- No Z0 transient result histories or zero-surge pass are established. No later response cases are established by this upload.
- `Z0T3.out` has a generic worker `RUN COMPLETED` footer. That footer is not evidence that the transient analysis or the study passed.
- The supplied case `.err` files contain release headers only. The application-level stop is visible in the solver transcript, illustrating why error-file absence alone is insufficient.

The generated macro checked expressions such as `F1X(1,0)` as if they returned row 1's time coordinate. APDL TABLE expressions evaluate by the independent coordinate, unlike integer-indexed ARRAY expressions. In this zero-force case the returned value is zero, producing a false time-coordinate mismatch. The check correctly prevented a solve after flagging failure, but the check itself was wrong.

The corrected preparer uses `*VFUN,...,COPY` to transfer stored time/force columns to ordinary ARRAY parameters before row-based checking. It additionally evaluates each TABLE at the corresponding physical times. The pressure histories, force convention, model and numerical tolerances are unchanged. The correction awaits native execution; the zero-surge gate remains in place.

Primary software references: [APDL array/TABLE semantics](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_apdl/Hlp_P_APDL3_11.html) and [the VFUN copy operation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_VFUN.html). These references explain the software behaviour and do not replace owner execution evidence.

The archive does not include the complete preparation manifest and generated driver set, so complete run-input identity is not certified here. The owner separately supplied terminal output showing six modal pairs passing their preflight; the JSON preflight record remains to be received.

## Packaging and recovery

`pack_exports.ps1` creates an archive beside the run directory, not an exports subfolder. MAPDL must exit normally after completion/stoppage so worker files close. The updated script checks exclusive readability before compression, preserves pre-existing archives, and uses a temporary archive that is renamed only on success. It never excludes a locked error file to make packaging appear successful.

Retain this failed attempt. Pull the corrected preparer and create a new `b4trans03` folder using the existing `b4modal_input01` inputs. Run the new folder's native driver in a fresh disposable MAPDL session. No modal solve is required again. Source review, file reads/copies/hashes and Python AST parsing were the only assistant operations; no solver, numerical check, test or document build was executed.
