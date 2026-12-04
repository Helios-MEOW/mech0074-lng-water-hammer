"""Read immutable exports and compare corresponding physical responses in SI."""
from __future__ import annotations

import csv
import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

import numpy as np


class EvidenceError(ValueError):
    """Input evidence cannot support the requested comparison."""


@dataclass
class Series:
    key: str
    title: str
    symbol: str
    unit: str
    display_unit: str
    scale: float
    time: np.ndarray
    values: np.ndarray
    key_figure: bool = False


@dataclass
class Case:
    name: str
    spec: dict
    series: dict[str, Series]
    coordinates: dict[str, np.ndarray]
    provenance: list[dict]


def file_bytes(path: Path, expected: dict) -> tuple[bytes, dict]:
    """Verify exact input bytes without newline conversion."""
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if "sha256" in expected and digest != expected["sha256"]:
        raise EvidenceError(f"SHA-256 mismatch: {path}; use the pinned evidence snapshot")
    if "git_blob_sha1" in expected and blob != expected["git_blob_sha1"]:
        raise EvidenceError(f"Git blob mismatch: {path}; use the pinned evidence snapshot")
    if not expected:
        raise EvidenceError(f"Missing expected file identity: {path}")
    return raw, {"file": str(path), "bytes": len(raw), "sha256": digest, "git_blob_sha1": blob}


def read_table(path: Path, columns: list[str], expected: dict) -> tuple[np.ndarray, dict]:
    """Hash before parsing; never repair or silently drop rows."""
    raw, identity = file_bytes(path, expected)
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
    if not rows or rows[0] != columns or len(rows) < 2:
        raise EvidenceError(f"Unexpected header or empty CSV: {path}")
    if any(len(r) != len(columns) or any(not v.strip() for v in r) for r in rows[1:]):
        raise EvidenceError(f"Malformed or blank CSV fields: {path}")
    try:
        data = np.asarray(rows[1:], dtype=float)
    except ValueError as exc:
        raise EvidenceError(f"Non-numeric CSV fields: {path}") from exc
    if not np.isfinite(data).all():
        raise EvidenceError(f"Non-finite CSV values: {path}")
    return data, identity


def check_clock(actual: np.ndarray, expected: np.ndarray, atol: float) -> None:
    if (actual.shape != expected.shape or not np.isfinite(actual).all()
            or np.any(np.diff(actual) <= 0)
            or not np.allclose(actual, expected, rtol=0, atol=atol)):
        raise EvidenceError("Missing, duplicate, unordered or shifted physical time samples")


def node_ids(values: np.ndarray) -> np.ndarray:
    if not np.all(values == np.floor(values)) or np.any(values <= 0):
        raise EvidenceError("Node IDs must be positive integers, including CSV values such as 17.")
    return values.astype(np.int64)


def entity_rows(data: np.ndarray, ids: list[int], time: np.ndarray, atol: float) -> dict[int, np.ndarray]:
    actual = node_ids(data[:, 1])
    if set(actual) != set(ids) or len(ids) != len(set(ids)):
        raise EvidenceError("Entity IDs disagree with the declared physical-location mapping")
    result = {}
    for node in ids:
        rows = data[actual == node]
        check_clock(rows[:, 0], time, atol)
        result[node] = rows
    return result


def load_case(root: Path, name: str, spec: dict, settings: dict) -> Case:
    folder = (root / spec["folder"]).resolve()
    if not folder.is_relative_to(root.resolve()):
        raise EvidenceError("Case folder escapes the evidence root")
    run = spec["run_id"]
    provenance = []

    def read(suffix: str, columns: list[str], cold: bool = False) -> np.ndarray:
        filename = (spec["cold_id"] if cold else run) + suffix
        data, identity = read_table(folder / filename, columns, spec["files"][filename])
        identity["file"] = str(Path(spec["folder"]) / filename)
        provenance.append(identity)
        return data

    history = read("_History.csv", ["Time_s", "U_increment_max_m", "U_total_max_m", "Sigma_min_Pa", "Sigma_max_Pa"])
    bends = read("_BendMotion.csv", ["Time_s", "Node", "UX_m", "UY_m", "UZ_m", "dUX_m", "dUY_m", "dUZ_m"])
    anchors = read("_Anchors.csv", ["Time_s", "Node", "FX_N", "FY_N", "FZ_N", "MX_Nm", "MY_Nm", "MZ_Nm"])
    nodes = read("_NodeDisplacements.csv", ["Node", "X_m", "Y_m", "Z_m", "UX_m", "UY_m", "UZ_m"], cold=True)
    status_name = run + "_RunStatus.csv"
    raw, identity = file_bytes(folder / status_name, spec["files"][status_name])
    identity["file"] = str(Path(spec["folder"]) / status_name)
    provenance.append(identity)
    status_rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
    if not status_rows or status_rows[0] != ["Metric", "Value"] or any(len(row) != 2 for row in status_rows[1:]):
        raise EvidenceError(f"Malformed run status: {name}")
    status = {row[0].strip(): float(row[1]) for row in status_rows[1:]}
    if len(status) != len(status_rows) - 1 or not all(np.isfinite(v) for v in status.values()):
        raise EvidenceError(f"Duplicate/non-finite run status: {name}")
    expected_status = {"transient_steps": spec["steps"], "result_sets": spec["steps"] + 2,
                       "structural_dt_s": spec["dt_s"], "duration_s": spec["duration_s"],
                       "initialization_offset_s": spec["initialization_offset_s"]}
    if any(not np.isclose(status[k], v, rtol=0, atol=settings["time_atol_s"]) for k, v in expected_status.items()):
        raise EvidenceError(f"Run status disagrees with configured case: {name}")
    time = np.arange(spec["steps"] + 1, dtype=float) * spec["dt_s"]
    atol = settings["time_atol_s"]
    check_clock(history[:, 0], time, atol)
    if not np.isclose(time[-1], spec["duration_s"], rtol=0, atol=atol):
        raise EvidenceError(f"Inconsistent declared duration: {name}")
    bmap = entity_rows(bends, spec["bends"], time, atol)
    amap = entity_rows(anchors, spec["anchors"], time, atol)
    nids = node_ids(nodes[:, 0])
    if len(set(nids)) != len(nids):
        raise EvidenceError(f"Duplicate cold node coordinates: {name}")
    xyz = {int(n): row[1:4] for n, row in zip(nids, nodes)}
    series = {}
    coordinates = {}

    def add(key, title, symbol, unit, display_unit, scale, values, key_figure=False):
        series[key] = Series(key, title, symbol, unit, display_unit, scale, time, values, key_figure)

    add("global.du", "Maximum incremental displacement", r"\max_n\|\Delta\mathbf{u}_n\|", "m", "mm", 1e3, history[:, 1], True)
    add("global.ut", "Maximum total displacement", r"\max_n\|\mathbf{u}_n\|", "m", "mm", 1e3, history[:, 2], True)
    add("global.sigma_min", "Minimum nominal longitudinal stress", r"\sigma_{\min}", "Pa", "MPa", 1e-6, history[:, 3], True)
    add("global.sigma_max", "Maximum nominal longitudinal stress", r"\sigma_{\max}", "Pa", "MPa", 1e-6, history[:, 4], True)
    for i, node in enumerate(spec["bends"], 1):
        rows = bmap[node]
        role = f"bend{i}"
        if node not in xyz:
            raise EvidenceError(f"Missing coordinates for {role} in {name}")
        coordinates[role] = xyz[node]
        total, increment = rows[:, 2:5], rows[:, 5:8]
        if not np.allclose(total - total[0], increment, rtol=1e-6, atol=1e-9):
            raise EvidenceError(f"Inconsistent cold-relative bend increments: {name}, {role}")
        for j, axis in enumerate("xyz"):
            add(f"{role}.du_{axis}", f"Bend {i}: incremental {axis} displacement", rf"\Delta u_{axis}", "m", "mm", 1e3, increment[:, j])
        add(f"{role}.du_norm", f"Bend {i}: incremental displacement", r"\|\Delta\mathbf{u}\|", "m", "mm", 1e3, np.linalg.norm(increment, axis=1), True)
        add(f"{role}.u_norm", f"Bend {i}: total displacement", r"\|\mathbf{u}\|", "m", "mm", 1e3, np.linalg.norm(total, axis=1))
    for i, node in enumerate(spec["anchors"], 1):
        rows = amap[node]
        role = f"anchor{i}"
        if node not in xyz:
            raise EvidenceError(f"Missing coordinates for {role} in {name}")
        coordinates[role] = xyz[node]
        for kind, cols, unit, disp, symbol in [("f", slice(2, 5), "N", "kN", "F"), ("m", slice(5, 8), "N m", "kN m", "M")]:
            total = rows[:, cols]
            increment = total - total[0]
            for prefix, values, adjective in [("", total, "total"), ("d", increment, "incremental")]:
                math_prefix = r"\Delta " if prefix else ""
                for j, axis in enumerate("xyz"):
                    add(f"{role}.{prefix}{kind}_{axis}", f"Anchor {i}: {adjective} {axis} {'force' if kind == 'f' else 'moment'}", math_prefix + symbol + "_" + axis, unit, disp, 1e-3, values[:, j])
                add(f"{role}.{prefix}{kind}_norm", f"Anchor {i}: {adjective} {'force' if kind == 'f' else 'moment'} resultant", r"\|" + math_prefix + r"\mathbf{" + symbol + r"}\|", unit, disp, 1e-3, np.linalg.norm(values, axis=1), prefix == "d")
    return Case(name, spec, series, coordinates, provenance)


def match_locations(base: Case, reference: Case, kind: str, atol: float) -> None:
    if set(base.coordinates) != set(reference.coordinates):
        raise EvidenceError("Missing physical-location roles")
    if kind in {"convergence", "damping"}:
        for key in base.coordinates:
            if not np.allclose(base.coordinates[key], reference.coordinates[key], rtol=0, atol=atol):
                raise EvidenceError(f"Coordinate mismatch at {key}: not the same physical location")
    # Design changes use corresponding bend/anchor roles, not coincident coordinates.


def matching_indices(base_time: np.ndarray, reference_time: np.ndarray, atol: float) -> np.ndarray:
    """Use native coincident samples, with no interpolation, phase shift or extrapolation."""
    if base_time.ndim != 1 or reference_time.ndim != 1 or min(len(base_time), len(reference_time)) < 2:
        raise EvidenceError("Comparison clocks need at least two one-dimensional samples")
    if (not np.isfinite(base_time).all() or not np.isfinite(reference_time).all()
            or np.any(np.diff(base_time) <= 0) or np.any(np.diff(reference_time) <= 0)):
        raise EvidenceError("Comparison clocks must be finite and strictly increasing")
    if not np.allclose(base_time[[0, -1]], reference_time[[0, -1]], rtol=0, atol=atol):
        raise EvidenceError("Comparison records have different physical endpoints")
    right = np.clip(np.searchsorted(reference_time, base_time), 0, len(reference_time) - 1)
    left = np.maximum(0, right - 1)
    idx = np.where(abs(reference_time[left] - base_time) < abs(reference_time[right] - base_time), left, right)
    if len(set(idx)) != len(idx) or np.any(abs(reference_time[idx] - base_time) > atol):
        raise EvidenceError("Non-nested time grids: explicit resampling policy required")
    return idx


def compare_series(base: Series, reference: Series, settings: dict, kind: str) -> tuple[dict, np.ndarray]:
    idx = matching_indices(base.time, reference.time, settings["time_atol_s"])
    b, r = base.values, reference.values
    if base.unit != reference.unit or not np.isfinite(b).all() or not np.isfinite(r).all():
        raise EvidenceError("Incompatible units or non-finite response")
    difference = b - r[idx]
    amplitude = float(np.max(np.abs(r)))  # Retain fine-grid intermediate samples.
    absolute_tol = settings["absolute_tolerances_SI"][base.unit]
    relative_tol = settings["relative_tolerance"]
    relative_resolved = amplitude > absolute_tol / relative_tol
    allowed = max(absolute_tol, relative_tol * amplitude)
    pb, pr = int(np.argmax(abs(b))), int(np.argmax(abs(r)))
    absolute_error = float(np.max(abs(difference)))
    difference_index = int(np.argmax(abs(difference)))
    peak_error = float(abs(abs(b[pb]) - abs(r[pr])))
    rms_error = float(np.sqrt(np.mean(difference**2)))
    passed = absolute_error <= allowed and peak_error <= allowed
    metric = {
        "channel": base.key, "quantity": base.title, "unit_SI": base.unit,
        "reference_amplitude_SI": amplitude, "allowed_absolute_difference_SI": allowed,
        "normalization": "reference_amplitude" if relative_resolved else "absolute_tolerance_only",
        "max_absolute_difference_SI": absolute_error, "rms_difference_SI": rms_error,
        "max_difference_time_s": float(base.time[difference_index]) if absolute_error > 0 else None,
        "baseline_at_max_difference_SI": float(b[difference_index]) if absolute_error > 0 else None,
        "reference_at_max_difference_SI": float(r[idx[difference_index]]) if absolute_error > 0 else None,
        "waveform_error_percent": 100 * absolute_error / amplitude if relative_resolved else None,
        "rms_error_percent": 100 * rms_error / amplitude if relative_resolved else None,
        "peak_error_percent": 100 * peak_error / amplitude if relative_resolved else None,
        "peak_absolute_difference_SI": peak_error,
        "baseline_abs_peak_SI": float(abs(b[pb])), "reference_abs_peak_SI": float(abs(r[pr])),
        "baseline_peak_time_s": float(base.time[pb]), "reference_peak_time_s": float(reference.time[pr]),
        "peak_time_difference_s": float(base.time[pb] - reference.time[pr]) if relative_resolved else None,
        "baseline_signed_min_SI": float(np.min(b)), "baseline_signed_max_SI": float(np.max(b)),
        "reference_signed_min_SI": float(np.min(r)), "reference_signed_max_SI": float(np.max(r)),
        "common_samples": len(idx), "baseline_native_samples": len(b), "reference_native_samples": len(r),
        "screen": ("within_declared_screen" if passed else "review_required") if kind == "convergence" else "not_a_convergence_test",
    }
    return metric, difference
