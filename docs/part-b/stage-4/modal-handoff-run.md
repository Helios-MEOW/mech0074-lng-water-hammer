# Next run: baseline, refined and modified modal models

**Current status — 29 November 2026:** [HANDOVER.md](HANDOVER.md) is the final runbook. The completed one-second results are retained; the longer preferred-design run is uncompleted. The instructions and next-action wording below are historical. No repeat solve is required for finalisation.

## Existing completed run: no repeat solve for the bend-table defect

The owner supplied `D32C0.zip` from `b4modes01`. [The review](../../../results/selected/stage4/modal-01/README.md) records six completed solves, 40 converged modes per model and an isolated ten-row bend-export defect. Corrected four-row tables are retained alongside unchanged originals. The source exporter is fixed; this does not require another solve.

Direct file review is the current handoff: supply CSVs and logs as ZIPs. Do not rerun ANSYS or the Python checker just to clear the original duplicate-ID message. Numerical mode matching and transient convergence are still separate outstanding work.

For a later owner numerical review, the updated checker reads the original `b4modes01` contract and macros, recognises only the exact known array-tail pattern, and reports the recovery without changing the CSVs. Keep the original run's macros and `cases.json` unchanged; do not replace them with the revised sources.

The instructions below apply when preparing a genuinely new run. The revised export macro and four added regression tests have been source-reviewed but not executed.


The owner checker reports PH32, OL32 and OX32 numerical screens passing. [The cold checkpoint](../../../results/selected/stage4/cold-01/README.md) retains that summary and the supplied PH32 files. PH32's warning is the same zero-gravity/free-surface diagnostic already reviewed; its error-file headers identify 2024 R1. Raw OL32/OX32 outputs and the full checker JSON remain deferred. No repeat cold solve is requested because of missing evidence.

This new batch rebuilds the baseline alongside a refined mesh and an 8 m-leg modification, so each model has a self-contained cold state and matching modal basis. These are short static/modal solves; the batch contains no transient solve. [The mathematical note](modal-handoff.tex) defines the normalization, mode classification and shape comparison.

## Execute

From the existing Stage 4 checkout on Linux:

```bash
git pull --ff-only
python3 -m scripts.stage4.prepare_modal_handoff --run-dir "$HOME/Desktop/b4modes01"
```

Copy the prepared folder to the Windows desktop inside Citrix. In a fresh disposable MAPDL session, using the actual Windows location:

```apdl
/CWD,'N:\Desktop\b4modes01'
/INPUT,run_modal_handoff,mac
```

The driver clears its active database between the three model pairs. Existing run folders remain separate. A case-level marker `B4_MODAL_EXPORTS_COMPLETE_REVIEW_CHECKS` means modal exports completed; `B4_MODAL_HANDOFF_SEQUENCE_FINISHED_REVIEW_LOGS` only means the driver reached its end.

Copy the completed folder back to Linux and run:

```bash
python3 -m scripts.stage4.check_modal_handoff --run-dir "$HOME/Desktop/b4modes01"
```

Return the printed summary or its `modal_report_*.json` first. The checker prints the first six in-plane frequencies for each model and the D32-to-D64 shape matches and frequency changes. It reads cold balance flags but does not replace independent cold-state verification for each new geometry. Preserve all native results and secondary files for the final ZIP.

The optional `--execute --ansys-exe /actual/local/executable` preparation route uses PyMAPDL on a host with a licensed ANSYS executable. It is not required for the working Citrix route. See the [cold run guide](cold-state-run.md) for the same launcher convention and official API references.

## What the next calculation will use

- The local bend stations and global node coordinates define pressure sampling and load application.
- Signed mass-normalized translations project bend loads onto each mode, allowing forcing spectra to be compared with natural frequencies.
- A native full transient calculation will supply total displacement, nominal longitudinal stress and dynamic support reactions. Modal reactions alone contain only the static contribution and are not used as complete transient reactions.
- The baseline uses material stiffness about the additive cold offset; prestress changes to stiffness are omitted explicitly. This is a modelling limitation, not a verified negligible effect.

The full transient will use proportional damping calibrated to two identified in-plane frequencies, with the declared damping sensitivity. Structural response mesh and timestep checks remain separate from this frequency comparison. No physical-network or improvement claim follows from mode extraction alone.

For later owner test validation:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_modal_handoff.py'
```

The four tests, scripts and new macros are source-prepared; only AST syntax parsing, JSON readability and file hashes were checked here. No assistant numerical execution or document build occurred.

