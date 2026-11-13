"""Project local elbow forces onto cold-loop modes and reconstruct bend motions."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from .stage4 import _csv, _numbers, map_pressures, modal_coordinate


def forcing_spectrum(time_s: NDArray, projected_n: NDArray) -> tuple[NDArray, NDArray]:
    """One-sided amplitude of demeaned force on a uniform clock, rectangular window."""
    dt = np.diff(time_s)
    if dt.size == 0 or np.any(dt <= 0) or not np.allclose(dt, dt[0], rtol=1e-8, atol=0):
        raise ValueError("The spectrum requires uniformly spaced increasing times")
    n = len(time_s)
    if projected_n.shape != (n,) or not np.isfinite(projected_n).all():
        raise ValueError("Supply one finite force per time sample")
    amplitude = abs(np.fft.rfft(projected_n - np.mean(projected_n))) / n
    amplitude[1 : (n + 1) // 2] *= 2
    return np.fft.rfftfreq(n, dt[0]), amplitude


def write_response(
    bends_file: Path, pressure_file: Path, modes_file: Path, output: Path, quantity: str
) -> None:
    """Write modal histories, modal force spectra, or summed incremental bend motions.

    Each modal shape must be signed, dimensionless and evaluated at the load
    application point. The exported generalised mass must use the same scaling.
    """
    time, bend_ids, _, force = map_pressures(bends_file, pressure_file)
    parameters = ["natural_hz", "mass_kg", "damping_ratio"]
    components = ["phi_x", "phi_y", "phi_z"]
    modes = defaultdict(dict)
    for row in _csv(modes_file, ["mode_id", "bend_id", *parameters, *components]):
        name, bend = row["mode_id"].strip(), row["bend_id"].strip()
        if not name or bend in modes[name]:
            raise ValueError("Mode IDs must be nonempty and each mode/bend pair unique")
        modes[name][bend] = row
    motions = np.zeros_like(force)
    rows = []
    headers = {
        "modal": ["time_s", "mode_id", "natural_hz", "modal_force_n", "q_m"],
        "spectrum": ["frequency_hz", "mode_id", "natural_hz", "force_amplitude_n"],
        "displacement": ["time_s", "bend_id", "ux_m", "uy_m", "uz_m"],
    }
    if quantity not in headers:
        raise ValueError(f"Unknown output quantity {quantity}")
    for mode_id, by_bend in modes.items():
        if by_bend.keys() != set(bend_ids):
            raise ValueError(f"Mode {mode_id} must include exactly the mapped bend IDs")
        ordered = [by_bend[b] for b in bend_ids]
        modal_parameters = _numbers(ordered, parameters)
        if not (modal_parameters == modal_parameters[0]).all():
            raise ValueError(f"Inconsistent modal parameters for {mode_id}")
        frequency, mass, damping = modal_parameters[0]
        phi = _numbers(ordered, components)
        projected, q = modal_coordinate(time, force, phi, mass, frequency, damping)
        if quantity == "displacement":
            motions += q[:, None, None] * phi[None, :, :]
        elif quantity == "modal":
            rows.extend(
                (t, mode_id, frequency, g, y) for t, g, y in zip(time, projected, q, strict=True)
            )
        else:
            bins, amplitudes = forcing_spectrum(time, projected)
            rows.extend((f, mode_id, frequency, a) for f, a in zip(bins, amplitudes, strict=True))
    if quantity == "displacement":
        rows = (
            (t, bend, *vector)
            for t, values in zip(time, motions, strict=True)
            for bend, vector in zip(bend_ids, values, strict=True)
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(headers[quantity])
        writer.writerows(rows)


def main() -> None:
    """Run the Stage 4 modal calculation with CSV inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bends", type=Path)
    parser.add_argument("pressures", type=Path)
    parser.add_argument("modes", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--quantity", choices=("modal", "spectrum", "displacement"), default="modal"
    )
    args = parser.parse_args()
    write_response(args.bends, args.pressures, args.modes, args.output, args.quantity)


if __name__ == "__main__":
    main()
