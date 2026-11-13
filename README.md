# MECH0074 — LNG water hammer and expansion-loop dynamics

Reproducible coursework models for pressure waves, liquid-filled pipe vibration, cryogenic contraction and transient structural response.

## Contents

- [Status](#status)
- [Assessor quick start](#assessor-quick-start)
- [Repository map](#repository-map)
- [Systems and dependencies](#systems-and-dependencies)
- [Verification](#verification)
- [Sources and authorship](#sources-and-authorship)
- [Development and submission](#development-and-submission)

## Status

The test suite covers the 100 m rapid-closure pressure reference and six analytical bending frequencies at each of the three cantilever lengths. The LAMMPS/OVITO integration case checks the particle trajectory through both real launchers. The transient hydraulic model and structural FE runs are pending.

## Assessor quick start

From the repository root on x86-64 Linux with CPython 3.12 and Bash, install the tested wheels and run the default suite.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements/locks/core-dev-cp312-linux-x86_64.txt
python -m pip check
python -m pytest
```

For just the six infrastructure checks, run `python3 -m unittest discover -s tests -p test_infrastructure.py -v`. See the [test guide](tests/README.md) for other platforms and the real LAMMPS/OVITO run.

Read [setup](docs/setup.md), [environment profiles](docs/environments.md), [assumptions](docs/assumptions.md), then [verification](docs/verification.md). `configs/teaching_case.json` contains unresolved values and is deliberately not a runnable case.

## Repository map

| Path | Responsibility |
| --- | --- |
| `configs/` | SI inputs, provenance and unresolved decisions |
| `src/hydraulics/` | Planned 1D pressure-wave solver |
| `src/verification/` | Analytical pressure and cantilever references for solver comparisons |
| `src/coupling/` | Planned station mapping and pressure-to-force transfer |
| `src/postprocessing/` | Planned convergence, mode matching and comparisons |
| `cpp/`, `matlab/` | Optional implementations, subject to verification and timing |
| `models/abaqus/`, `models/ansys/` | Structural model generation and extraction |
| `models/openfoam/` | Optional continuum CFD cases |
| `models/lammps/`, `models/ovito/` | Optional molecular work and analysis; separate from pipe-scale models |
| `scripts/` | Tested reference checker and LAMMPS/OVITO shell launchers |
| `requirements/` | Separate core, development and optional Python profiles |
| `tests/` | Infrastructure, analytical benchmarks and optional solver integration |
| `notebooks/` | Jupyter/Colab entry points importing reusable code |
| `references/CFD_Course-main/` | All 271 original files extracted unchanged |
| `docs/` | Decisions, dependencies, source documentation and reproduction guidance |
| `results/selected/` | Reviewed small results with provenance; none yet |
| `runs/` | Ignored generated jobs and large outputs |

## Systems and dependencies

Python is the common orchestration and data layer. Abaqus and ANSYS are alternative structural routes; neither is installed by pip. MATLAB and C++ remain options for 1D work: benchmark equivalent algorithms and accuracy before claiming a speed benefit. OpenFOAM, LAMMPS and OVITO are optional, separately configured systems. See [environment profiles](docs/environments.md) and [official documentation index](docs/tool-documentation.md).

## Verification

Each new numerical implementation must include independent analytical or manufactured tests, invalid-input checks, convergence studies and documented tolerances. The [verification plan](docs/verification.md) distinguishes formulation, space, time and modal truncation. Passing tests reduces error risk; it cannot establish that all logical errors are absent. Commercial solver checks require that solver and must be reported separately from infrastructure checks.

## Sources and authorship

See [source inventory](references/README.md), [provenance](docs/provenance.md) and [agent instructions](AGENTS.md). Keep supplied examples unchanged and distinguish group contributions and AI assistance. The imported water-hammer notebook's baseline must not replace the LNG coursework inputs. The separate lecture/paper archive is not included in this import.

## Development and submission

Use task branches, focused commits and reviewed pull requests into `main`. Follow `AGENTS.md` plus the relevant segment instructions. Keep credentials, licence files, binaries and generated solver outputs outside Git. No open-source licence has been assigned to the group's coursework; retain all third-party notices.

GitHub holds the development history. Submit the reproducible ZIP required by the brief; see [submission checklist](docs/submission.md). Provide the assessed commit/tag, exact environments, inputs, commands, selected results and known limitations. Ensure the assessor has repository access before relying on private links.
