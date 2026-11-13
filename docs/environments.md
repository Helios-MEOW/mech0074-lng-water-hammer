# Environment profiles

The reference environment uses CPython 3.12 on Linux x86-64 (glibc). The files in `requirements/locks/` pin the package versions and wheel hashes for the core/development and serial molecular profiles. Use the commands in the root README and test guide. The other optional profiles still use bootstrap constraints. Use a separate virtual environment for each optional integration, resolve compatible versions against the installed product release, then record `python -m pip freeze` with the run. Never upgrade the embedded Abaqus/Mechanical Python environment using the generic requirements files.

| Profile | Install / prerequisite | Evidence before use |
| --- | --- | --- |
| Core | Python 3.11+, `pip install -r requirements/core.txt` | Analytical tests and dependency versions |
| Development | `pip install -r requirements/dev.txt`; Bash and ShellCheck | Unit tests, Ruff, shell syntax and ShellCheck |
| Notebooks/Colab | `requirements/notebooks.txt` plus core | Restart-and-run-all; save outputs persistently; pin repository commit |
| ANSYS | Licensed MAPDL/Mechanical plus matching `requirements/ansys.txt` clients | Record server/client versions; launch, solve and inspect a small verification model |
| Abaqus | Licensed Abaqus and its bundled Python | Run CAE/ODB scripts using that release; ordinary Python only for portable input generation |
| OpenFOAM | Install chosen distribution/release; source its environment | Record distribution/version and required utilities; do not mix case syntax across releases |
| LAMMPS | Installed `lmp`, or `LAMMPS_EXECUTABLE` naming a single executable | `lmp -h`; check required styles/packages for each input; MPI optional |
| OVITO | Isolated Python with `requirements/ovito.txt`, or installed `ovitos` | Import check and known small dataset; record module version |
| MATLAB | Licensed MATLAB; required toolboxes declared per model | `matlab -batch "assertSuccess(runtests('matlab'))"` once tests exist |
| C++ | C++17 compiler, CMake 3.20+, Ninja or Make | `cmake -S cpp -B build/cpp`, build and CTest after targets exist |

### Launcher contracts

```bash
bash scripts/run_lammps.sh path/to/case/in.model [LAMMPS arguments...]
OVITO_PYTHON=python3 bash scripts/run_ovito.sh path/to/analysis.py [script arguments...]
```

Each launcher changes to the input/script directory. Relative includes and output paths therefore resolve there. Stage each case in a unique `runs/<case-id>/` directory first, including its dependencies. Never run against the immutable reference snapshot. Launchers preserve argument boundaries and solver exit status; they do not parse physical results or guarantee successful science. `LAMMPS_EXECUTABLE` and `OVITO_PYTHON` accept an executable name or absolute path, not a string of shell commands. Defaults are `lmp` and `python3`. For OVITO Pro's interpreter use `OVITO_PYTHON=/absolute/path/to/ovitos`.

LAMMPS input scripts must declare the unit style, atom style, interaction potential and required compiled packages. No blanket package list is valid before a physical model is selected. The shell launcher is serial; design and verify an MPI launcher separately when needed. OVITO analysis must distinguish particle IDs, units, periodic boundaries and frame/time selection.

### Reproduction

Record OS, CPU, compiler/solver versions, dependency lock, commit, input hashes, command, seed and thread count with each run. Colab is optional and ephemeral: keep completed results outside the runtime. Installing PyAnsys clients does not install ANSYS or provide a licence. No proprietary solver or cloud compute resource has been provisioned by this setup.
