# Review the completed b4verify02 run

The owner has supplied all 45 CSVs. Continue with the existing `b4verify02` folder; this step does not require another ANSYS solve. The checker report has already been received; the steps below support source bookkeeping and any later recheck. The scientific observations already made are in [thermal-verification-review.tex](thermal-verification-review.tex).

## Current reviewed status

The run folder is now confirmed at `/home/helios/Desktop/b4verify02` on Arch. The owner ran the seven checker regression tests successfully and supplied [the numerical report](../../../results/selected/stage4/verification-02-partial/verification_report_20261127T174348.json). All 308 case checks and 42 comparisons pass. The report predates the owner's confirmation that the supplied `b4_verify_case.mac` was used; its recorded failure is the absent copy in the transferred folder. `cases.json` was restored from the repository for postprocessing, with a recovery note requested; it is not an original retained input.

The owner has confirmed that the executed shared macro was the file downloaded from this conversation. The retained repository copy matches the contract's expected SHA-256. Its absence from the transferred run folder is a recoverable packaging omission; it does not block operating-baseline preparation. This records owner-confirmed source identity, without claiming an independently retained execution-time snapshot.

The source is already available at `models/ansys/verification/b4_verify_case.mac`, with SHA-256 `b7477209d4664cdfcd5447f3b95506b10df4c6a8e3f7393f54e64cd859af924e`. No further upload or search for this macro is required. If restoring the local run folder, copy that matching source and add a note that it was restored after the run based on the owner's confirmation. Preserve the existing report before optionally rerunning only the Python checker. A restored file is not described as an original retained snapshot.

Raw current-run solver logs and the later C64 save history remain to be reviewed. Those reviews can proceed alongside cold-baseline preparation using C32 as the provisional mesh. No additional thermal solve is indicated by the numerical screens.

## 1. Make the complete folder available on Linux

If `b4verify02` is on the Citrix desktop, its location is expected to be `N:\Desktop\b4verify02`, following the earlier desktop path. Close the completed MAPDL session to flush its files, then copy the **whole folder** through the available Citrix file-transfer or university-drive route to your Linux Desktop. A drive inside Citrix is not automatically a Linux path.

If it is already on your Linux Desktop, no transfer is needed. The commands below use `$HOME/Desktop/b4verify02`; edit that assignment if the folder is elsewhere. Keep the original run and its input files intact.

The folder should retain:

- The driver and shared macro, with any later source restoration documented, plus `cases.json` (restored after this run for postprocessing).
- Five CSVs for each of BFree, BFixed, Zero, L16, L32, L64, C16, C32 and C64.
- Each case's `*_solver.out`, native `.err` files, `.db`, `.rst` and `_Model.cdb`.
- The other original `.out` and `.log` files, including distributed-process logs.

Do not substitute the earlier stopped-attempt BFree files, silently change the macro version, create an empty error file to satisfy a check, or rename another case's files. Report any missing file as missing. Keep the native results locally; they are not needed as Git attachments.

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

The report, all 45 CSVs and the owner-confirmed source macro are already available. The remaining upload for review is the current case `*_solver.out`/`.err` files and `C64_0.log`. If a checker report is regenerated, return that new report separately. Do not include licence files, software installations or the large native results in the review upload. Do not erase failure records or relax tolerances to obtain a pass.

The review covers the six quantities of interest, both successive refinements in each family, the finest linear/cubic comparison, analytical controls, restraints, symmetry and global force/moment balance. Warnings remain subject to human interpretation. A numerical screen does not establish physical validation or code compliance.

## 4. Prepare the next physical calculation

Read [cold-operating-baseline.md](cold-operating-baseline.md) and its [derivation](cold-operating-baseline.tex). The next calculation defines the loaded state immediately before valve closure. The baseline specification can be prepared while verification evidence is collected; a production mesh and transient modal basis remain unselected until their corresponding checks are reviewed.

The owner-run checker regression command is:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_verification.py'
```

The optional-commit regression isolates provenance with mocked numerical responses and verifies that modified/missing macros and a changed contract remain rejected. It is not a substitute for the physical verification suite. No checker, regression test or document build was executed by the assistant for this increment.
