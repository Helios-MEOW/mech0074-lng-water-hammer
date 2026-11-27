# Stage 4: thermal verification and mesh refinement

Animations are deferred. The next deliverable is an owner-generated verification record for the thermal-only model: benchmark checks, mesh comparisons and an explicit decision about which mesh/interpolation is adequate for the chosen outputs.

Read [verification.tex](verification.tex) for the givens, assumptions, analytical derivations, error definitions and criteria. The [initial thermal result](../../../results/selected/stage4/cooldown-01/README.md) remains unchanged. The first owner attempt completed the BFree solve but hit an unsuitable post-solve flag check before export. [The attempt record](../../../results/selected/stage4/verification-01/README.md) preserves the evidence. All [45 CSVs covering the nine cases](../../../results/selected/stage4/verification-02-partial/README.md) have now been supplied. [The combined LaTeX review](thermal-verification-review.tex) covers the analytical bars and selected linear/cubic loop responses. **The owner checker report is received:** all 308 case checks and 42 comparisons pass. The report's only provenance failure was the absent run-folder copy of `b4_verify_case.mac`. The owner has since confirmed use of the supplied macro; the retained source matches the expected hash. No repeat thermal solve or further recovery of that macro is needed for baseline preparation. Raw solver/native identity review remains open; no additional case CSVs or separate comparison CSV are needed to interpret the report. The checker regression tests remain unexecuted by the assistant. The PyMAPDL launch route remains unverified.

## Continue with the completed run

The completed folder is on the owner's Arch Desktop at `/home/helios/Desktop/b4verify02`. The checker has run. Follow [the existing-run review guide](review-existing-run.md) to document the owner-confirmed input, optionally restore the run-folder copy, and review logs; a new solve is not indicated by the numerical screens. The commands later in this document remain instructions for new runs.

The [cold operating baseline guide](cold-operating-baseline.md) and [derivation](cold-operating-baseline.tex) prepare the next physical step while the complete verification evidence is reviewed.

## What the nine cases do

| Case | Calculation | Purpose |
| --- | --- | --- |
| BFree | 6 m bar, left fixed, right free, cubic, 12 elements | Compare the displacement field with free contraction; check negligible force |
| BFixed | Same bar, both ends fixed | Check tensile force/stress and reaction signs against the analytical elastic solution |
| Zero | Initial loop, reference temperature, linear | Check that removing the temperature increment removes the response |
| L16, L32, L64 | Loop with 96, 192, 384 elements; linear | Assess mesh dependence within the original interpolation choice |
| C16, C32, C64 | Same three chord meshes; cubic | Assess mesh dependence within cubic interpolation and compare corresponding L/C cases |

These are thermal static cases. Hydraulic, transient-timestep and modal-truncation checks follow later with the required inputs. Each series keeps the section, support arrangement and physical dimensions fixed. The section-property screen is separate from the longitudinal mesh ladder. The cubic option changes interpolation along straight chords; it does not create a curved/ovalising elbow model.

## Correction after the first owner attempt

The earlier kernel stopped when the raw pre-POST1 CNVG flag was zero, even though the owner's linear static solve reported load-step completion. The corrected revision reads and verifies the saved result-set identity and retains CNVG only as a diagnostic value. The checker also requires the completed-step message and rejects solver errors. This correction does not waive the analytical or equilibrium tests.

Preserve the first attempt. Copy the current two macros and `cases.json` together into a fresh folder such as `N:\Desktop\b4verify02`, and use that folder in the `/CWD` command below. Update the repository checker too: the result metadata contract has changed. Do not mix old/new files or manually label the failed export attempt as passed. The `...1.out`, `...2.out`, `...3.out` files are distributed-process logs, not separate mesh cases.

## 1. Update and read the source

From a clean checkout, after preserving any uncommitted work:

```bash
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
git rev-parse HEAD
```

Record that full commit SHA with the run. Inspect these files before launching:

- [run_verification.mac](../../../models/ansys/verification/run_verification.mac): nine explicit case definitions. Each clears the model before assigning its parameters.
- [b4_verify_case.mac](../../../models/ansys/verification/b4_verify_case.mac): shared material/section setup, loop or bar geometry, static solution and exports. Its loop geometry derives from the original thermal macro.
- [cases.json](../../../models/ansys/verification/cases.json): expected case counts, source hashes and declared tolerances.
- [check_verification.py](../../../scripts/stage4/check_verification.py): owner-run, standard-library numerical checks and comparisons. Requires Python 3.11 or newer, without ANSYS for postprocessing.

The driver uses distinct job names and output prefixes. It does not put a database clear inside a parameter loop. The existing `stage4_cooldown.mac`, Stage 3 source, selected results and animation helpers are preserved.

## 2. Run the native route in your current Citrix session

Create a **new** folder such as `N:\Desktop\b4verify01` using Windows Explorer. Copy the three files from `models/ansys/verification/` into it: both `.mac` files and `cases.json`. Preserve this executed input snapshot. Record the Git commit and actual ANSYS release from the solver output alongside it.

Save any current MAPDL work before starting: the suite replaces the active model. In an idle MAPDL session, enter:

```apdl
FINISH
/CWD,'N:\Desktop\b4verify01'
/INPUT,run_verification,mac
```

The working directory must contain both macros. Loading the driver by absolute path alone does not change MAPDL's working directory for its nested input call. If the chosen folder differs, edit only the `/CWD` command above.

Each case redirects detailed output to its own `*_solver.out`. The UI can therefore appear quiet. At the end, the command output should show:

```text
B4_VERIFICATION_SEQUENCE_FINISHED_REVIEW_LOGS
```

This message is a sequence marker, not a pass. Check each case log for `B4_VERIFY_CASE_EXPORTS_COMPLETE` and inspect its `.err` file. If ANSYS stops at an error, preserve the run folder and the first error; do not override a job lock or rerun into the same directory. Close the completed MAPDL session to flush the final files before transferring the folder.

## 3. Inspect the results locally on Arch

Transfer the **whole run folder** from the UCL session into an ignored directory, for example `runs/stage4/verification-01`, in your checkout. Keep native `.db`, `.rst`, `_Model.cdb`, `.out`, `.err` and `.log` files with the CSVs. Do not upload proprietary binaries or licence files to Git. Native result files can remain local.

The checker expects saved input snapshots matching the case contract in the checkout. Give the solver release actually used:

```bash
python scripts/stage4/check_verification.py runs/stage4/verification-01 \
  --solver-version "ANSYS 2024 R1"
```

If the executed source commit was recorded, add `--source-commit FULL_SOURCE_COMMIT_SHA` with its 40-character SHA. Otherwise omit the option: the report records an unknown commit explicitly and still enforces the macro hashes and exact case contract. A supplied SHA is owner-reported metadata, not an independently verified Git ancestry check.

It writes `verification_report.json` and `verification_comparisons.csv` into the run directory. Exit code 1 means missing evidence, a failed consistency/analytical screen, or more refinement/investigation is required. The report preserves individual failures. `screens_pass_review_pending` means the declared numerical screens passed; solver warnings and the modelling interpretation still require review.

The checker verifies complete, unique, finite tables; metadata and input hashes; native file presence; completed-step messages, saved result-set identity and errors; fixed-node motions; planar response and reflection symmetry; global force and moment balance including force lever arms; the analytical bar solutions; section properties; and successive mesh/interpolation differences. It reports nominal stress-extreme locations and checks the top midpoint by its coordinates.

To review together, provide the report/comparison files, the case CSVs and solver `.out`/`.err` logs. Keep the complete run directory locally. A completion marker or an attractive contour alone is insufficient evidence.

## 4. Optional PyMAPDL automation

The native route above requires no Python installation in Citrix. The optional [run_verification.py](../../../scripts/stage4/run_verification.py) launches the **same nine-case driver** through PyMAPDL, records a manifest and invokes the same checker. It must run on the machine with the licensed MAPDL executable, unless a separately configured remote service is explicitly arranged. Citrix access by itself is not a PyMAPDL endpoint on Arch.

With Python 3.11+ and [the ANSYS requirements](../../../requirements-stage4-ansys.txt) installed on the solver host, from the repository root:

```text
python scripts/stage4/run_verification.py --run-dir runs/stage4/verification-01 --ansys-exe "PATH_TO_ANSYS_EXECUTABLE" --nproc 2
```

Supply the actual executable path, or omit `--ansys-exe` if local discovery works. The target run directory must not already exist. The launcher preserves job locks, captures source hashes, Git state, Python/PyMAPDL/solver versions and solver evidence. This launch route remains unverified on the UCL host.

## 5. Decide what is acceptable

The proposed screen is at most 1% change in each selected response over **both successive refinements** within each family, plus the finest L/C comparison. The LaTeX document defines absolute handling near zero and the separate benchmark/equilibrium tolerances. These are declared project screens, not a guaranteed 1% continuum-solution error.

If controls fail, investigate thermal references, restraints, section properties, exports and solver messages before interpreting mesh changes. If a mesh series fails, retain it and add a finer case in a new, documented increment. If stress is less stable than displacement, retain the stricter stress requirement for stress reporting. Linear centroidal and cubic end-slot stresses require particular attention.

After a satisfactory review, select the interpolation and mesh for the next operating-baseline work. The thermal study does not settle gravity, steady pressure, geometric stiffness, local elbow flexibility, hydraulic placement or transient verification.

## Owner-run source regression checks

The small [checker regression suite](../../../tests/test_stage4_verification.py) exercises malformed/nonfinite records, duplicate/fractional IDs, the force-lever-arm moment term, near-zero comparison handling prevention of false passes from missing results, and acceptance of a completed saved set without requiring CNVG=1. The latter still rejects missing completion evidence, wrong set/time identities and solver-error markers. It does not require ANSYS and does not replace solver verification:

```bash
python -m unittest discover -s tests -p 'test_stage4_verification.py'
```

The provenance regression also covers an unknown source commit while retaining rejection of modified/missing macros and a changed case contract. It isolates that gate with mocked numerical responses; it does not simulate physical results.

These tests have been prepared but not run by the assistant. Python syntax parsing and static source review are the only assistant code checks for this increment. Optional LaTeX compilation is likewise owner-run, following the existing document-build workflow.
