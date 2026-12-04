"""Summarise like-for-like FE history exports for the Stage 4 design comparison."""

import argparse
import csv
from pathlib import Path

import numpy as np

from .stage4 import _csv, _numbers

# Each quantity has a declared reference state, a physical unit and fixed locations.
# Locations for stress identify both a section and a fibre in an agreed local frame.
QUANTITIES = {
    "thermal_displacement_m": ("m", 3),
    "surge_displacement_m": ("m", 3),
    "total_support_reaction_n": ("N", 3),
    "total_nominal_longitudinal_stress_pa": ("Pa", 1),
}


def compare_histories(source: Path, output: Path) -> None:
    """Return peak magnitude, case, location, time and signed components from FE exports."""
    rows = _csv(source, ["case_id", "quantity", "location_id", "time_s", "a", "b", "c"])
    by_case = {}
    for row in rows:
        case, quantity, loc = (row[k].strip() for k in ("case_id", "quantity", "location_id"))
        if not case or not loc or quantity not in QUANTITIES:
            raise ValueError("Expected a case, a location and a documented quantity")
        unit, size = QUANTITIES[quantity]
        if size == 1 and (row["b"].strip() or row["c"].strip()):
            raise ValueError("A longitudinal stress is scalar: leave b and c empty")
        fields = ["a", "b", "c"][:size]
        t, *values = _numbers([row], ["time_s", *fields])[0]
        histories = by_case.setdefault(case, {}).setdefault(quantity, {}).setdefault(loc, {})
        if t < 0 or t in histories:
            raise ValueError(f"Negative or duplicate time in {case}/{quantity}/{loc}")
        histories[t] = (np.linalg.norm(values), t, loc, unit, *values)

    peaks = []
    comparable = {}
    for case, quantities in by_case.items():
        if set(quantities) != QUANTITIES.keys():
            raise ValueError(f"Incomplete set of design metrics for {case}")
        for name, locations in quantities.items():
            grids = [sorted(series) for series in locations.values()]
            if any(grid != grids[0] for grid in grids):
                raise ValueError(f"Locations need a common time grid for {case}/{name}")
            if name == "thermal_displacement_m":
                if len(grids[0]) != 1:
                    raise ValueError("Use one equilibrated cooldown snapshot per location")
            elif len(grids[0]) < 2 or grids[0][0] != 0:
                raise ValueError(
                    "Transient histories must start at t=0 and contain multiple samples"
                )
            coverage = (set(locations), None if name == "thermal_displacement_m" else grids[0][-1])
            if comparable.setdefault(name, coverage) != coverage:
                raise ValueError(f"Designs need matching location IDs and time windows for {name}")
            # Resolve equal peaks by earliest sample then location ID.
            peak = min(
                (p for h in locations.values() for p in h.values()),
                key=lambda p: (-p[0], p[1], p[2]),
            )
            magnitude, t, loc, unit, *values = peak
            peaks.append(
                [case, name, magnitude, unit, loc, t, *values, *([""] * (3 - len(values)))]
            )
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "case_id",
                "quantity",
                "peak_magnitude",
                "unit",
                "location_id",
                "time_s",
                "a",
                "b",
                "c",
            ]
        )
        writer.writerows(peaks)


def main() -> None:
    """Write design peaks from Stage 4 histories exported on a consistent basis."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("histories", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare_histories(args.histories, args.output)


if __name__ == "__main__":
    main()
