# Explanatory notebooks

Start with [stage4_model_walkthrough.ipynb](stage4_model_walkthrough.ipynb). It connects the current native workflow to equations, software choices, verification and output conventions. Markdown LaTeX contains the derivations; source excerpts are read from repository files rather than maintaining another solver.

The notebook is committed unexecuted with empty outputs. Optional cells inspect source/configuration and plot selected completed B32 data; no cell launches MAPDL or invokes the hydraulic solver. Use [local setup](../docs/setup.md). Provisional data remain provisional when plotted.

Keep generated figures under ignored `runs/` until deliberately selected with provenance. Clear notebook outputs before committing, avoiding accidental local paths or large plots. Follow [the visualisation specification](../docs/visualisation.md).
