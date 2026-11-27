# Review the completed b4verify02 run

The owner has supplied all 45 CSVs. Continue with the existing `b4verify02` folder; this step does not require another ANSYS solve. It produces the full checker report needed to review mesh selection. The scientific observations already made are in [thermal-verification-review.tex](thermal-verification-review.tex).

## Current reviewed status

The run folder is now confirmed at `/home/helios/Desktop/b4verify02` on Arch. The owner ran the seven checker regression tests successfully and supplied [the numerical report](../../../results/selected/stage4/verification-02-partial/verification_report_20261127T174348.json). All 308 case checks and 42 comparisons pass. The only reported blocker is the missing original `b4_verify_case.mac`. `cases.json` was restored from the repository for postprocessing, with a recovery note requested; it is not an original retained input.

Recover the original shared macro from the Citrix run/working folders if available, then rerun only the Python checker and retain the new report separately. Do not copy a fresh macro into the folder and describe it as proof of the executed version. Raw current-run solver logs and the later C64 save history remain to be reviewed. The instructions below remain useful for moving or rechecking the folder; no additional thermal solve is indicated by the current numerical screens.

## 1. Make the complete folder available on Linux

If `b4verify02` is on the Citrix desktop, its location is expected to be `N:\Desktop\b4verify02`, following the earlier desktop path. Close the completed MAPDL session to flush its files, then copy the **whole folder** through the available Citrix file-transfer or university-drive route to your Linux Desktop. A drive inside Citrix is not automatically a Linux path.

If it is already on your Linux Desktop, no transfer is needed. The commands below use `$HOME/Desktop/b4verify02`; edit that assignment if the folder is elsewhere. Keep the original run and its input files intact.

The folder should retain:

- The executed `run_verification.mac`, `b4_verify_case.mac` and `cases.json`.
- Five CSVs for each of BFree, BFixed, Zero, L16, L32, L64, C16, C32 and C64.
- Each case's `*_solver.out`, native `.err` files, `.db`, `.rst` and `_Model.cdb`.
- The other original `.out` and `.log` files, including distributed-process logs.

Do not substitute the earlier stopped-attempt BFree files, replace executed macros with new downloads, create an empty error file to satisfy a check, or rename another case's files. Report any missing file as missing. Keep the native results locally; they are not needed as Git attachments.

## 2. Update the checkout and run the checker

In the repository root, inspect `git status` first and preserve any uncommitted work before changing branches. Then:

```bash
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
python3 --version
```

The checker uses the Python standard library and requires Python 3.11 or newer. It does not require ANSYS or PyMAPDL on Linux. Run these commands yourself:

```bash
b4_run_dir="$HOME/Desktop/b4verify02"
python3 scripts/stage4/check_verification.py "$b4_run_dir" \
  --solver-version "ANSYS 2024 R1"
```

Use the release in the actual case logs if different from the previously observed 2024 R1. The script reads the existing inputs/results and writes `verification_report.json` and `verification_comparisons.csv` into that folder. Existing copies of those two reports are replaced, so preserve any earlier checker reports separately if needed. No solver is launched.

If the full Git commit used when copying the executed macros was recorded, also supply `--source-commit` with that 40-character SHA. Otherwise omit it: the report records `source_commit: null`. It still requires the saved macros to match the contract's SHA-256 hashes and the saved `cases.json` to match the checkout. Today's documentation commit is not evidence of the original run's commit, and the previously expected revision must not be entered as a known fact without a record.

## 3. Interpret and return the evidence

| Output | Meaning | Next action |
| --- | --- | --- |
| `screens_pass_review_pending` | All declared numerical screens passed | Review warnings and modelling limitations before selecting a mesh |
| `incomplete_or_refinement_required` | At least one evidence or numerical check failed | Read the named failures; do not assume another solve is necessary |
| `Cannot inspect verification run` | The folder or contract cannot be read/accepted | Check the path and matching saved inputs first |

Return the two generated reports and the current case `*_solver.out`/`.err` files, together with the three executed input files. The 45 CSVs are already received. Do not include licence files, software installations or the large native results in the review upload. Do not erase failure records or relax tolerances to obtain a pass.

The review covers the six quantities of interest, both successive refinements in each family, the finest linear/cubic comparison, analytical controls, restraints, symmetry and global force/moment balance. Warnings remain subject to human interpretation. A numerical screen does not establish physical validation or code compliance.

## 4. Prepare the next physical calculation

Read [cold-operating-baseline.md](cold-operating-baseline.md) and its [derivation](cold-operating-baseline.tex). The next calculation defines the loaded state immediately before valve closure. The baseline specification can be prepared while verification evidence is collected; a production mesh and transient modal basis remain unselected until their corresponding checks are reviewed.

The owner-run checker regression command is:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_verification.py'
```

The optional-commit regression isolates provenance with mocked numerical responses and verifies that modified/missing macros and a changed contract remain rejected. It is not a substitute for the physical verification suite. No checker, regression test or document build was executed by the assistant for this increment.
