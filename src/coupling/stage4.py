"""One-way, compact-elbow pressure loads and optional modal response, in SI."""

import argparse
import csv
from pathlib import Path

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.signal import lsim


def _csv(path, columns):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(columns) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path} must contain {', '.join(columns)}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{path} is empty")
    return rows


def _numbers(rows, fields):
    values = np.array([[float(row[k]) for k in fields] for row in rows])
    if not np.isfinite(values).all():
        raise ValueError(f"Non-finite data in {fields}")
    return values


def map_pressures(
    bends_file: Path, pressures_file: Path
) -> tuple[NDArray, list[str], NDArray, NDArray]:
    """Return time (T,), IDs, application points (B,3), forces (T,B,3).

    Local pressure incurs no further delay. Exact station matching avoids
    shifting a wavefront through an unverified spatial interpolation.
    """
    xyz = ["x_m", "y_m", "z_m"]
    inlet = ["tin_x", "tin_y", "tin_z"]
    outlet = ["tout_x", "tout_y", "tout_z"]
    bends = _csv(bends_file, ["bend_id", "station_m", "bore_m", *xyz, *inlet, *outlet])
    ids = [row["bend_id"].strip() for row in bends]
    if "" in ids or len(set(ids)) != len(ids):
        raise ValueError("Bend IDs must be unique and nonempty")
    positions = _numbers(bends, xyz)
    stations, bores = _numbers(bends, ["station_m", "bore_m"]).T
    if np.any(np.diff(stations) <= 0) or min(stations) < 0 or min(bores) <= 0:
        raise ValueError("List bends in increasing hydraulic station order with positive bores")
    tangents_in, tangents_out = _numbers(bends, inlet), _numbers(bends, outlet)
    for tangents in (tangents_in, tangents_out):
        if not np.allclose(np.linalg.norm(tangents, axis=1), 1, atol=1e-7, rtol=0):
            raise ValueError("Each tangent must be a unit vector along positive pipe station")
    rows = _csv(pressures_file, ["time_s", "station_m", "dp_pa"])
    samples = _numbers(rows, ["time_s", "station_m", "dp_pa"])
    # Map by station, then by time. File row order has no physical meaning.
    supplied = np.unique(samples[:, 1])
    increments = []
    used = set()
    for index, station in enumerate(stations):
        match = supplied[np.isclose(supplied, station, atol=1e-6, rtol=0)]
        if len(match) != 1 or match[0] in used:
            raise ValueError(f"Missing or ambiguous pressure station at {station} m")
        used.add(match[0])
        series = samples[samples[:, 1] == match[0]]
        series = series[np.argsort(series[:, 0])]
        if index == 0:
            times = np.unique(series[:, 0])
            if len(times) < 2 or times[0] != 0:
                raise ValueError("Supply a common clock starting at t=0 with at least two samples")
        if not np.array_equal(series[:, 0], times):
            raise ValueError(f"Duplicated or missing time samples at {station} m")
        if abs(series[0, 2]) > 1e-6:
            raise ValueError("dp_pa must be the increment from the pre-closure state")
        increments.append(series[:, 2])
    areas = np.pi * bores**2 / 4
    load_per_pa = areas[:, None] * (tangents_in - tangents_out)
    return times, ids, positions, np.asarray(increments).T[:, :, None] * load_per_pa


def modal_coordinate(
    time_s: ArrayLike,
    force_n: ArrayLike,
    shape: ArrayLike,
    mass_kg: float,
    natural_hz: float,
    damping_ratio: float,
) -> tuple[NDArray, NDArray]:
    """Response about equilibrium for one classically damped, uncoupled mode.

    shape contains signed, dimensionless translational mode components at the
    same physical DOFs as force_n (T,B,3). Generalised mass uses that scaling.
    Zero initial incremental displacement and velocity. Linear force interpolation.
    """
    t, force, phi = [np.asarray(a, dtype=float) for a in (time_s, force_n, shape)]
    params = [mass_kg, natural_hz, damping_ratio]
    if not all(np.isfinite(a).all() for a in (t, force, phi, params)):
        raise ValueError("All modal inputs must be finite")
    if t.ndim != 1 or len(t) < 2 or t[0] != 0:
        raise ValueError("Use a one-dimensional time vector starting at zero")
    dt = np.diff(t)
    if min(dt) <= 0 or not np.allclose(dt, dt[0], atol=0, rtol=1e-8):
        raise ValueError("The modal integrator requires equally spaced, increasing times")
    if mass_kg <= 0 or natural_hz <= 0 or damping_ratio < 0:
        raise ValueError("Positive generalised mass and frequency, nonnegative damping required")
    if (
        force.ndim != 3
        or force.shape[0] != len(t)
        or force.shape[2] != 3
        or phi.shape != force.shape[1:]
    ):
        raise ValueError("Load and mode shapes must share the same bend order and xyz directions")
    projected = np.einsum("tbi,bi->t", force, phi)
    omega = 2 * np.pi * natural_hz
    _, q, _ = lsim(([1 / mass_kg], [1, 2 * damping_ratio * omega, omega**2]), projected, t)
    return projected, q


def write_forces(output: Path, times: NDArray, ids: list[str], force: NDArray) -> None:
    """Write the mapped bend force components on their original clock."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time_s", "bend_id", "fx_n", "fy_n", "fz_n"])
        for t, loads in zip(times, force, strict=True):
            writer.writerows((t, name, *vector) for name, vector in zip(ids, loads, strict=True))


def main() -> None:
    """Write transient bend loads in the declared right-handed global frame."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bends", type=Path)
    parser.add_argument("pressure", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    times, ids, _, force = map_pressures(args.bends, args.pressure)
    write_forces(args.output, times, ids, force)


if __name__ == "__main__":
    main()
