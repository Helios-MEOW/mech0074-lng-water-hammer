"""Interface and regression checks for the Stage 4 run and FE load transfer."""

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from src.coupling.run_case import run_case

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "stage4"


def test_one_command_and_load_deck_round_trip(tmp_path):
    run = tmp_path / "out"
    subprocess.run(
        [sys.executable, "-m", "src.coupling.run_case", EXAMPLE, run], cwd=ROOT, check=True
    )
    manifest = json.loads((run / "manifest.json").read_text())
    for name, digest in manifest["input_sha256"].items():
        assert hashlib.sha256((EXAMPLE / name).read_bytes()).hexdigest() == digest
        assert (run / "inputs" / name).read_bytes() == (EXAMPLE / name).read_bytes()
    for image in ("bend_forces.png", "modal_forcing.png"):
        assert (run / image).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert {"modal.csv", "spectrum.csv", "bend_motion.csv", "peaks.csv"} <= set(manifest["outputs"])

    # Reconstruct every component of the Abaqus load from its keyword and reference N.
    curves = {}
    for line in (run / "abaqus" / "amplitudes.inp").read_text().splitlines():
        if line.startswith("**"):
            continue
        if line.startswith("*AMPLITUDE"):
            name = line.split("NAME=")[1].split(",")[0]
            assert "TIME=STEP TIME" in line
            curves[name] = {}
        else:
            t, value = map(float, line.split(","))
            curves[name][t] = value
    reconstructed = {}
    for line in (run / "abaqus" / "bend_loads.inp").read_text().splitlines():
        if line.startswith("**"):
            continue
        if line.startswith("*CLOAD"):
            name = line.split("AMPLITUDE=")[1]
        else:
            set_name, dof, scale = line.split(", ")
            assert (set_name, int(dof)) not in reconstructed
            reconstructed[(set_name, int(dof))] = {
                t: v * float(scale) for t, v in curves[name].items()
            }
    assert len(reconstructed) == 8
    with (run / "bend_forces.csv").open() as f:
        for row in csv.DictReader(f):
            node = f"DEMO_BEND_{row['bend_id'][1:]}"
            t = float(row["time_s"])
            expected = [float(row[k]) for k in ("fx_n", "fy_n", "fz_n")]
            actual = [
                reconstructed[(node, j)][t] if (node, j) in reconstructed else 0 for j in (1, 2, 3)
            ]
            np.testing.assert_allclose(actual, expected, atol=1e-8, rtol=1e-12)
    with pytest.raises(FileExistsError):
        run_case(EXAMPLE, run)


@pytest.mark.parametrize("fault", ["offset", "missing", "duplicate_set", "invalid_name"])
def test_bad_fe_mapping_fails_without_publishing(tmp_path, fault):
    for name in ("abaqus_nodes.csv", "bends.csv", "pressure.csv"):
        shutil.copy(EXAMPLE / name, tmp_path / name)
    target = tmp_path / "abaqus_nodes.csv"
    text = target.read_text()
    if fault == "missing":
        text = "\n".join(text.splitlines()[:-1])
    elif fault == "offset":
        text = text.replace("B1,DEMO_BEND_1,2", "B1,DEMO_BEND_1,3")
    elif fault == "duplicate_set":
        text = text.replace("DEMO_BEND_2", "demo_bend_1")
    else:
        text = text.replace("DEMO_BEND_1", "bad,name")
    target.write_text(text)
    run = tmp_path / "out"
    with pytest.raises(ValueError):
        run_case(tmp_path, run)
    assert not run.exists()


def test_partial_handover_runs_without_modes_or_node_map(tmp_path):
    for name in ("bends.csv", "pressure.csv"):
        shutil.copy(EXAMPLE / name, tmp_path / name)
    out = tmp_path / "hydraulic"
    run_case(tmp_path, out)
    assert (out / "bend_forces.csv").is_file()
    for name in ("modal.csv", "abaqus", "peaks.csv"):
        assert not (out / name).exists()


def test_fixture_oscillator_matches_independent_triangular_pulse_solution():
    from src.coupling.stage4 import map_pressures, modal_coordinate

    time, ids, _, forces = map_pressures(EXAMPLE / "bends.csv", EXAMPLE / "pressure.csv")
    mass, stiffness = 1_000.0, 10_000_000.0
    omega = np.sqrt(stiffness / mass)
    force = forces[:, [ids.index("B1")]]
    _, motion = modal_coordinate(time, force, [[1, 0, 0]], mass, omega / (2 * np.pi), 0)

    def ramp(age):
        return np.where(age > 0, age - np.sin(omega * age) / omega, 0)

    peak = 100_000 * np.pi * 0.79394**2 / 4
    exact = (
        peak
        / (0.004 * stiffness)
        * (ramp(time - 0.012) - 2 * ramp(time - 0.016) + ramp(time - 0.020))
    )
    np.testing.assert_allclose(motion, exact, rtol=2e-11, atol=1e-14)
    assert motion[20] * 1000 == pytest.approx(0.76092755)
    assert -force[16, 0, 1] == pytest.approx(49_506.845)
