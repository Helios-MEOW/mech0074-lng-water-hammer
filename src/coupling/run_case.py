"""Run Stage 4 from a directory of immutable SI inputs. See the coupling walkthrough."""

import argparse
import csv
import hashlib
import json
import platform
import shutil
import subprocess
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from .abaqus_loads import write_abaqus_loads
from .compare_designs import compare_histories
from .modal_response import write_response
from .stage4 import map_pressures, write_forces


def _figures(run, times, ids, forces):
    fig = Figure(figsize=(8, 5), layout="constrained")
    FigureCanvasAgg(fig)
    axes = fig.subplots(3, 1, sharex=True)
    for axis, label, components in zip(axes, "xyz", forces.transpose(2, 0, 1), strict=True):
        axis.plot(times, components / 1000)
        axis.set_ylabel(f"F{label} [kN]")
        axis.grid(alpha=0.2)
    axes[0].legend(ids, ncol=min(4, len(ids)))
    axes[-1].set_xlabel("Time from closure start [s]")
    fig.savefig(run / "bend_forces.png", dpi=140)
    if not (run / "spectrum.csv").exists():
        return
    with (run / "spectrum.csv").open() as stream:
        spectra = {}
        for row in csv.DictReader(stream):
            key = (row["mode_id"], float(row["natural_hz"]))
            spectra.setdefault(key, []).append(
                (float(row["frequency_hz"]), float(row["force_amplitude_n"]))
            )
    fig = Figure(figsize=(8, 2.25 * len(spectra) + 0.65), layout="constrained")
    FigureCanvasAgg(fig)
    axes = fig.subplots(len(spectra), 1, squeeze=False, sharex=True)
    for axis, ((mode, freq), series) in zip(axes[:, 0], spectra.items(), strict=True):
        hz, amp = zip(*series, strict=True)
        axis.plot(hz, [a / 1000 for a in amp], ".-", markersize=2)
        axis.axvline(freq, color="#a44232", linestyle="--", label=f"Natural frequency {freq:g} Hz")
        axis.set_title(mode, loc="left")
        axis.set_ylabel("|Q| [kN]")
        axis.legend()
    axes[-1, 0].set_xlabel(f"Frequency [Hz]    (bin spacing {hz[1] - hz[0]:.3g} Hz)")
    fig.savefig(run / "modal_forcing.png", dpi=140)


def run_case(inputs: Path, output: Path) -> None:
    """Archive the inputs and publish the completed case under a fresh output name."""
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Choose a new run directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".stage4-") as temp:
        run = Path(temp) / "case"
        snapshot = run / "inputs"
        snapshot.mkdir(parents=True)
        hashes = {}
        required = ("bends.csv", "pressure.csv")
        for name in (*required, "modes.csv", "abaqus_nodes.csv", "structural_histories.csv"):
            src = inputs / name
            if name in required or src.exists():
                copied = Path(shutil.copyfile(src, snapshot / name))
                hashes[name] = hashlib.sha256(copied.read_bytes()).hexdigest()
        geometry, pressure = (snapshot / name for name in required)
        time, ids, points, forces = map_pressures(geometry, pressure)
        write_forces(run / "bend_forces.csv", time, ids, forces)
        if "modes.csv" in hashes:
            for name, quantity in [
                ("modal", "modal"),
                ("spectrum", "spectrum"),
                ("bend_motion", "displacement"),
            ]:
                write_response(
                    geometry, pressure, snapshot / "modes.csv", run / f"{name}.csv", quantity
                )
        if "abaqus_nodes.csv" in hashes:
            write_abaqus_loads(
                snapshot / "abaqus_nodes.csv", ids, points, time, forces, run / "abaqus"
            )
        if "structural_histories.csv" in hashes:
            compare_histories(snapshot / "structural_histories.csv", run / "peaks.csv")
        _figures(run, time, ids, forces)
        commit = (
            subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=Path(__file__).parent,
                text=True,
                capture_output=True,
                check=False,
            )
            if shutil.which("git")
            else None
        )
        sources = {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in Path(__file__).parent.glob("*.py")
        }
        manifest = {
            "replay": "python -m src.coupling.run_case <this-run>/inputs <new-output-dir>",
            "python": platform.python_version(),
            "packages": {p: version(p) for p in ("numpy", "scipy", "matplotlib")},
            "git_head": commit.stdout.strip() if commit and commit.returncode == 0 else None,
            "source_sha256": sources,
            "input_sha256": hashes,
            "outputs": sorted(
                str(p.relative_to(run))
                for p in run.rglob("*")
                if p.is_file() and snapshot not in p.parents
            ),
            "fe_execution": "No FE solver launched. Structural histories are independent inputs.",
        }
        (run / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        run.rename(output)


def main() -> None:
    """Run one synthetic or team-supplied case."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run_case(args.inputs, args.output)


if __name__ == "__main__":
    main()
