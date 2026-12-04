"""Export translational bend loads at coincident single-node assembly sets in SI."""

import csv
import re
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from .stage4 import _csv, _numbers


def write_abaqus_loads(
    mapping: Path, bends: list[str], points: NDArray, time: NDArray, force: NDArray, output: Path
) -> None:
    """Write model-level amplitudes and step-level loads into a fresh run directory.

    This writer is called by run_case after pressure and geometry validation.
    Mechanical coordinates in the mapping must be expressed in the global SI frame.
    """
    rows = _csv(mapping, ["bend_id", "assembly_nset", "x_m", "y_m", "z_m"])
    by_id = {row["bend_id"].strip(): row for row in rows}
    if len(rows) != len(by_id) or set(by_id) != set(bends):
        raise ValueError("Supply exactly one FE target for each bend ID")
    ordered = [by_id[bend] for bend in bends]
    names = [row["assembly_nset"].strip().upper() for row in ordered]
    if len(set(names)) != len(names) or any(
        not re.fullmatch("[A-Z][A-Z0-9_]{0,79}", n) for n in names
    ):
        raise ValueError(
            "Use distinct unquoted assembly set names of at most 80 letters, digits or underscores"
        )
    nodes = _numbers(ordered, ["x_m", "y_m", "z_m"])
    if np.any(np.linalg.norm(points - nodes, axis=1) > 1e-6):
        raise ValueError(
            "FE node offset exceeds 1 micrometre. Use a work-equivalent moment or coupling."
        )
    output.mkdir()
    with (
        (output / "amplitudes.inp").open("x") as amplitudes,
        (output / "bend_loads.inp").open("x") as loads,
        (output / "channels.csv").open("x", newline="") as channels,
    ):
        amplitudes.write("** Stage 4 incremental pressure loads. Insert before the first step.\n")
        loads.write("** Insert in the surge step. Global DOFs 1, 2 and 3. Reference forces in N.\n")
        writer = csv.writer(channels)
        writer.writerow(["bend_id", "assembly_nset", "dof", "amplitude", "reference_n"])
        for index, (bend, node_set) in enumerate(zip(bends, names, strict=True)):
            for axis, series in enumerate(force[:, index, :].T, start=1):
                scale = float(np.max(np.abs(series)))
                if scale == 0:
                    continue
                name = f"S4_B{index + 1}_D{axis}"
                amplitudes.write(f"*AMPLITUDE, NAME={name}, DEFINITION=TABULAR, TIME=STEP TIME\n")
                for t, value in zip(time, series, strict=True):
                    amplitudes.write(f"{t:.16g}, {value / scale:.16g}\n")
                loads.write(f"*CLOAD, AMPLITUDE={name}\n{node_set}, {axis}, {scale:.16g}\n")
                writer.writerow([bend, node_set, axis, name, scale])
