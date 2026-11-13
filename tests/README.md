# Running the tests

Use the root README to install the locked core environment. Run from the repository root.

| Command | Scope |
| --- | --- |
| `python -m pytest` | Reference archive, Bash launchers and analytical benchmarks |
| `python -m pytest tests/test_benchmarks.py` | Rapid-closure pressure and filled-cantilever references |
| `python3 -m unittest discover -s tests -p test_infrastructure.py -v` | Six infrastructure tests using the standard library |
| `python -m pytest -m solver` | LAMMPS → trajectory → OVITO, using the environment below |

**Pressure.** The fixture uses 1,100 m/s explicitly as the verification wave speed. Rapid closure in the ideal 100 m pipe gives a 750,750 Pa pressure increment, 1/11 s one-way transit, 4/11 s period and 2.75 Hz fundamental. The first-arrival checks measure distance from the valve to stations 10, 25, 50 and 100 m from the reservoir. Inputs include closure duration, preserving the rapid-closure validity limit. The zero-flow case gives zero surge. The production effective wave speed remains an open input.

**Cantilevers.** Each length (4, 10 and 20 m) has six in-plane Euler–Bernoulli bending references. The tests compare frequencies computed from roots of the characteristic equation against separately evaluated frequencies using tabulated roots, rounded to six decimal places. The 0.000001 Hz absolute tolerance covers reference rounding. A second check uses independently calculated wall and filled line masses to detect fluid mass or stiffness errors. These tolerances apply to evaluating the analytical expressions. FE comparison and mesh tolerances are in [the verification plan](../docs/verification.md).

**Other platforms.** For a compatible unlocked development environment on Python 3.11 or newer, install `requirements/core.txt` and `requirements/dev.txt` together, then run `python -m pip check` and `python -m pytest`. Record the resolved versions for your run. Each lock under `requirements/locks/` covers the CPython 3.12 Linux x86-64 wheels only. To refresh a lock, resolve its source requirements in an empty environment, download the exact wheels, record their SHA-256 hashes and rerun the tests in a clean installation.

## Serial LAMMPS and OVITO check

From the repository root with the core environment active, create an isolated molecular environment outside the checkout. Choose an empty directory for it.

```bash
python3.12 -m venv ../mech0074-md
../mech0074-md/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements/locks/md-cp312-linux-x86_64.txt
../mech0074-md/bin/python -m pip check
UCX_TLS=self OMP_NUM_THREADS=1 \
  LAMMPS_EXECUTABLE="$PWD/../mech0074-md/bin/lmp" \
  OVITO_PYTHON="$PWD/../mech0074-md/bin/python" \
  python -m pytest -m solver
```

This fixture runs one particle with zero interaction force from x = 1 at velocity 0.5 in reduced units. Ten steps of 0.01 give x = 1.05. The test checks particle ID, both frame timesteps and all three coordinates after OVITO loads the LAMMPS dump. It uses a temporary job directory and a single MPI rank. Selecting this test with missing executables fails the test. A headless Linux runner needs the shared libraries required by the OVITO wheel, including libGL and libOpenGL.

The hosted workflow runs the default suite and the serial integration test. The Abaqus and ANSYS verification runs still require their licensed installations.
