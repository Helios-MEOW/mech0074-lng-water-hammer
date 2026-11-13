"""Opt-in integration test of the real LAMMPS and OVITO launcher pair."""

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.solver
def test_free_particle_trajectory(tmp_path):
    for filename in ("in.free_particle", "read_trajectory.py"):
        shutil.copy(FIXTURES / filename, tmp_path)
    subprocess.run(
        ["bash", str(ROOT / "scripts/run_lammps.sh"), str(tmp_path / "in.free_particle")],
        check=True,
        timeout=90,
    )
    read = subprocess.run(
        [
            "bash",
            str(ROOT / "scripts/run_ovito.sh"),
            str(tmp_path / "read_trajectory.py"),
            "trajectory.dump",
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=90,
    )
    frames = json.loads(read.stdout)
    assert [frame["step"] for frame in frames] == [0, 10]
    assert [frame["ids"] for frame in frames] == [[1], [1]]
    np.testing.assert_allclose(
        [frame["xyz"] for frame in frames], [[[1, 1, 1]], [[1.05, 1, 1]]], atol=1e-6, rtol=0
    )
