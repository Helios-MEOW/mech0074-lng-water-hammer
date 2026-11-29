# Local setup

Read the [working agreement](part-b/WORKFLOW.md). The owner runs simulations, numerical analysis, tests, notebooks and document builds. Source preparation does not execute or validate the model. The owner-selected UCL Windows ANSYS session through Citrix is authorised; Citrix is the display/access client.

## Read and plot

The explanatory notebook renders on GitHub without installation. For its optional cells, from the repository root on Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-visualisation.txt
python -m jupyterlab notebooks/stage4_model_walkthrough.ipynb
```

Python 3.10+ is required by existing source syntax. The dependency file is an installation specification, not a tested lockfile. Record actual versions locally:

```bash
mkdir -p runs/visualisation-environment
python --version > runs/visualisation-environment/python.txt
python -m pip freeze > runs/visualisation-environment/requirements-resolved.txt
git rev-parse HEAD > runs/visualisation-environment/source-commit.txt
```

On Windows create the environment with `py -m venv .venv` and activate `.venv\Scripts\Activate.ps1`. Jupyter runs on the machine reading/plotting data, which need not be the solver host.

## Current solver path

Use [the native MAPDL guide](part-b/stage-4/README.md) and the specific case instructions. The recorded solver is Mechanical APDL 2024 R1 through the university licence. Use a fresh working folder on the solver host; preserve the startup banner, inputs, output and all error files. Copy native results to durable owner storage after normal exit.

For a new study only:

```bash
python -m scripts.stage4.prepare_transient_study --modal-dir /absolute/path/to/complete-modal-run --run-dir /absolute/path/to/new-study
```

This requires the complete modal handoff and its contract, writes preparation/provenance files and does not launch ANSYS. Selected Git evidence is not necessarily a complete executable run folder. **For the completed study, reproduce figures from pinned evidence; no new preparation or solver run is required.** Historical recovery runs reused the unchanged b4trans03 inputs.

PyMAPDL optionally controls the same solver. Install `requirements-stage4-ansys.txt` on an authorised host with MAPDL access. The existing cooldown/verification runners expose `--nproc` and select SMP; they are not general transient launchers. See [performance](part-b/stage-4/performance.md) for a native 1/2/4-core trial.

## Other implementations and checks

B1 MATLAB work remains on its branch. Current B4 lossless hydraulics is Python. Earlier `src/coupling/` modal/Abaqus examples use different CSV and normalisation contracts; read those before reuse. Abaqus is not a dependency of the current native run.

Run relevant regression checks locally when changing their implementation, for example:

```bash
python -m unittest discover -s tests -p 'test_stage4_transient_inputs.py'
```

Record the actual outcome. Source/JSON inspection establishes structure only. No solver, numerical checker, regression suite, notebook execution or LaTeX build accompanied this documentation increment.

