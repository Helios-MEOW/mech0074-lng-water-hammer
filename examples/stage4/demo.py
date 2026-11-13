"""Plot a synthetic four-bend handover and its participating mode (SI units)."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt

from src.coupling.modal_response import write_response
from src.coupling.stage4 import map_pressures


def main() -> None:
    """Use the bundled fictitious route to exercise both coupling stages."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    out = parser.parse_args().output
    folder = Path(__file__).parent
    bends, pressure, modes = (folder / name for name in ("bends.csv", "pressure.csv", "modes.csv"))
    t, names, _, force = map_pressures(bends, pressure)
    with TemporaryDirectory() as tmp:
        modal = Path(tmp) / "modal.csv"
        write_response(bends, pressure, modes, modal, "modal")
        with modal.open() as stream:
            history = [row for row in csv.DictReader(stream) if row["mode_id"] == "demo-x"]
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True, layout="constrained")
    axes[0].plot(1000 * t, force[:, :, 0] / 1000)
    axes[0].legend(names, ncol=4, frameon=False)
    axes[0].set_ylabel("Bend force $F_x$ [kN]")
    axes[1].plot(1000 * t, [float(row["modal_force_n"]) / 1000 for row in history], color="#305876")
    axes[1].set_ylabel("Modal force [kN]")
    axes[2].plot(1000 * t, [1000 * float(row["q_m"]) for row in history], color="#175e50")
    axes[2].set_ylabel("Modal coordinate [mm]")
    axes[2].set_xlabel("Time [ms]")
    fig.suptitle(
        "Synthetic interface test | four delayed bend pulses and one assumed in-plane mode"
    )
    for ax in axes:
        ax.grid(alpha=0.22)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as dest:
        fig.savefig(dest, format="png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
