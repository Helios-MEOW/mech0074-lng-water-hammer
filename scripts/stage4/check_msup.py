"""Owner-local comparison of modal candidates with the completed full B32 run."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = {
    "History": ("Time_s", "U_increment_max_m", "U_total_max_m", "Sigma_min_Pa", "Sigma_max_Pa"),
    "Anchors": ("Time_s", "Node", "FX_N", "FY_N", "FZ_N", "MX_Nm", "MY_Nm", "MZ_Nm"),
    "BendMotion": ("Time_s", "Node", "UX_m", "UY_m", "UZ_m", "dUX_m", "dUY_m", "dUZ_m"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def numeric_rows(path: Path, fields: tuple[str, ...]) -> list[dict[str, float]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"Unexpected columns: {path.name}")
        rows = []
        for line, row in enumerate(reader, 2):
            if None in row or any(row.get(k) is None for k in fields):
                raise ValueError(f"Malformed row: {path.name}:{line}")
            item = {key: float(row[key]) for key in fields}
            if not all(math.isfinite(x) for x in item.values()):
                raise ValueError(f"Nonfinite value: {path.name}:{line}")
            rows.append(item)
    if not rows:
        raise ValueError(f"Empty CSV: {path.name}")
    return rows


def metric_rows(path: Path) -> dict[str, float]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["Metric", "Value"]:
            raise ValueError(f"Unexpected metric header: {path.name}")
        result = {}
        for row in reader:
            name, value = row["Metric"], float(row["Value"])
            if name in result or not math.isfinite(value):
                raise ValueError(f"Duplicate/nonfinite metric: {path.name}: {name}")
            result[name] = value
    return result


def index_rows(rows: list[dict[str, float]], suffix: str, steps: int, dt: float):
    result = {}
    expected_entities = {"History": 1, "Anchors": 2, "BendMotion": 4}[suffix]
    entities = set()
    for row in rows:
        t = row["Time_s"]
        step = round(t / dt)
        if step < 0 or step > steps or abs(t - step * dt) > 1e-9:
            raise ValueError("Off-grid time; interpolation is not allowed")
        node = row.get("Node", 0.0)
        if node != int(node) or (suffix != "History" and node <= 0):
            raise ValueError("Invalid node ID")
        key = (step, int(node))
        if key in result:
            raise ValueError(f"Duplicate time/entity key: {key}")
        entities.add(int(node))
        result[key] = row
    if len(entities) != expected_entities or len(result) != (steps + 1) * expected_entities:
        raise ValueError(f"Incomplete {suffix} grid")
    if any((step, node) not in result for step in range(steps + 1) for node in entities):
        raise ValueError(f"Missing time/entity row in {suffix}")
    return result


def absolute_floor(column: str) -> float:
    if column.endswith("_Pa"):
        return 100.0
    if column.endswith("_N") or column.endswith("_Nm"):
        return 1.0
    if column.endswith("_m"):
        return 1e-8
    raise ValueError(f"No declared error scale for {column}")


def compare_grids(reference, candidate, columns, relative: float):
    if reference.keys() != candidate.keys():
        raise ValueError("Candidate and reference time/entity keys differ")
    reports = []
    for node in sorted({key[1] for key in reference}):
        keys = sorted(key for key in reference if key[1] == node)
        for column in columns:
            if column in ("Time_s", "Node"):
                continue
            # Also check change from t=0 so a large cold offset cannot hide error.
            for incremental in (False, True):
                r0 = reference[keys[0]][column] if incremental else 0.0
                c0 = candidate[keys[0]][column] if incremental else 0.0
                r = [reference[k][column] - r0 for k in keys]
                c = [candidate[k][column] - c0 for k in keys]
                scale = max(abs(x) for x in r)
                limit = max(absolute_floor(column), relative * scale)
                differences = [abs(a - b) for a, b in zip(r, c)]
                peak_error = abs(max(abs(x) for x in c) - scale)
                reports.append(dict(node=node, column=column, change_from_initial=incremental,
                                    reference_scale=scale, absolute_limit=limit,
                                    maximum_history_error=max(differences), peak_error=peak_error,
                                    passed=max(differences) <= limit and peak_error <= limit))
    return reports


def inspect_logs(folder: Path, modal: bool):
    markers = {"B32C_solver.out": "B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS",
               "B32T_solver.out": ("B4_MSUP_EXPORTS_COMPLETE_REVIEW_CHECKS" if modal
                                   else "B4_FULL_TRANSIENT_EXPORTS_COMPLETE_REVIEW_CHECKS")}
    report = []
    for name, marker in markers.items():
        p = folder / name
        text = p.read_text(errors="replace")
        problems = re.findall(r"(?im)^\s*\*{3}\s*(?:ERROR|FATAL|WARNING)\b.*", text)
        report.append(dict(file=name, sha256=sha(p), completion=marker in text, messages=problems))
    for job in ("B32C", "B32T"):
        errors = list(folder.glob(job + "*.err"))
        if not errors:
            report.append(dict(file=job + "*.err", completion=False, messages=["Error files missing"]))
        for p in errors:
            text = p.read_text(errors="replace")
            problems = re.findall(r"(?im)^\s*\*{3}\s*(?:ERROR|FATAL|WARNING)\b.*", text)
            report.append(dict(file=p.name, sha256=sha(p), completion=True, messages=problems))
    return report


def load_run(folder: Path, modal: bool):
    status = metric_rows(folder / "B32T_RunStatus.csv")
    if status["transient_steps"] != 2000 or status["duration_s"] != 1.0:
        raise ValueError("Validation requires the complete one-second B32 replay")
    if abs(status["structural_dt_s"] - 0.0005) > 1e-12:
        raise ValueError("Validation must keep B32's time step")
    if abs(status["initialization_offset_s"] - 0.001) > 1e-12:
        raise ValueError("Unexpected initialization offset")
    if status["result_sets"] != (2001 if modal else 2002):
        raise ValueError("Incomplete or unexpected result-set count")
    manifest = None
    if modal:
        if status.get("solver_method_msup") != 1 or status.get("native_rst_is_incremental") != 1:
            raise ValueError("Not a supported modal export")
        if abs(status["initial_increment_m"]) > 1e-8:
            raise ValueError("Nonzero initial incremental response")
        manifest = json.loads((folder / "msup_manifest.json").read_text())
        if manifest["case_id"] != "B32" or manifest["method"] != "msup_increment_plus_cold_components":
            raise ValueError("Wrong modal candidate")
        contract = json.loads((ROOT / "models/ansys/transient/b32-input-contract.json").read_text())
        if manifest["source_input_sha256"] != contract["required_input_sha256"]:
            raise ValueError("Modal source identity differs from the B32 contract")
        for name, expected in manifest["source_input_sha256"].items():
            if Path(name).name != name or sha(folder / "source_inputs" / name) != expected:
                raise ValueError(f"Changed source input: {name}")
        for name, expected in manifest["runtime_input_sha256"].items():
            if Path(name).name != name or sha(folder / name) != expected:
                raise ValueError(f"Changed runtime input: {name}")
        if status["requested_modal_cutoff"] != manifest["requested_modes"]:
            raise ValueError("Requested mode count differs from manifest")
        for name in ("requested_modal_cutoff", "retained_modes", "extracted_modes"):
            if status[name] != int(status[name]):
                raise ValueError("Noninteger modal count")
        if status["extracted_modes"] != status["requested_modal_cutoff"] + 8:
            raise ValueError("Unexpected look-ahead mode count")
        retained = status["retained_modes"]
        if not status["requested_modal_cutoff"] <= retained < status["extracted_modes"]:
            raise ValueError("Unresolved cutoff or invalid retained-mode count")
        frequencies = numeric_rows(folder / "B32T_Frequencies.csv", ("Mode", "Frequency_Hz", "Retained"))
        if len(frequencies) != status["extracted_modes"]:
            raise ValueError("Missing modal frequencies")
        for i, row in enumerate(frequencies, 1):
            if row["Mode"] != i or row["Frequency_Hz"] <= 0 or row["Retained"] != int(i <= retained):
                raise ValueError("Invalid frequency/retention record")
            if i > 1 and row["Frequency_Hz"] < frequencies[i-2]["Frequency_Hz"]:
                raise ValueError("Unordered modal frequencies")
    grids, hashes = {}, {}
    for suffix, fields in SCHEMAS.items():
        p = folder / ("B32T_" + suffix + ".csv")
        grids[suffix] = index_rows(numeric_rows(p, fields), suffix, 2000, 0.0005)
        hashes[p.name] = sha(p)
    hashes["B32T_RunStatus.csv"] = sha(folder / "B32T_RunStatus.csv")
    if modal:
        hashes["msup_manifest.json"] = sha(folder / "msup_manifest.json")
        hashes["B32T_Frequencies.csv"] = sha(folder / "B32T_Frequencies.csv")
    return dict(status=status, grids=grids, hashes=hashes, manifest=manifest,
                logs=inspect_logs(folder, modal))


def review(reference: Path, coarse: Path, fine: Path, relative: float = 0.001):
    if not math.isfinite(relative) or not 0 < relative <= 0.01:
        raise ValueError("Relative screen must be positive and at most 1%")
    runs = {"full": load_run(reference, False), "coarse": load_run(coarse, True), "fine": load_run(fine, True)}
    if runs["fine"]["status"]["retained_modes"] <= runs["coarse"]["status"]["retained_modes"]:
        raise ValueError("The fine candidate must retain more modes")
    for name in ("b4_msup_solve.mac", "b4_msup_export.mac", "b4_dynamic_cold.mac"):
        a, b = (runs[key]["manifest"]["runtime_input_sha256"][name] for key in ("coarse", "fine"))
        if a != b:
            raise ValueError("Modal candidates use different implementations")
    for label in ("Rayleigh_alpha_per_s", "Rayleigh_beta_s"):
        target = runs["full"]["status"][label]
        if any(not math.isclose(runs[k]["status"][label], target, rel_tol=1e-12, abs_tol=1e-15)
               for k in ("coarse", "fine")):
            raise ValueError("Damping differs from the full reference")
    comparisons = {}
    for a, b in (("full", "coarse"), ("full", "fine"), ("fine", "coarse")):
        comparisons[a + "_vs_" + b] = {
            suffix: compare_grids(runs[a]["grids"][suffix], runs[b]["grids"][suffix], fields, relative)
            for suffix, fields in SCHEMAS.items()}
    numerical_pass = all(row["passed"] for comp in comparisons.values() for rows in comp.values() for row in rows)
    log_pass = all(row["completion"] and not row["messages"] for run in runs.values() for row in run["logs"])
    return dict(status="numerical_screens_pass_review_pending" if numerical_pass and log_pass else "review_required",
                relative_screen=relative, numerical_pass=numerical_pass, log_screen_pass=log_pass,
                comparisons=comparisons,
                provenance={k: {key: r[key] for key in ("status", "hashes", "logs")} for k, r in runs.items()},
                limitations=["Owner must review startup, timing, model scope and native warnings.",
                             "Runtime improvement is not established by numerical agreement.",
                             "Original full-run executed input identity is not newly established here.",
                             "This comparison does not validate LNG phase behaviour or code compliance."])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference-dir", type=Path, required=True)
    p.add_argument("--coarse-dir", type=Path, required=True)
    p.add_argument("--fine-dir", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if a.output.exists():
        p.error("Choose a new report path")
    try:
        result = review(a.reference_dir, a.coarse_dir, a.fine_dir)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = dict(status="review_required", error=str(exc))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(result["status"])
    print(f"Report: {a.output}")
    if result["status"] != "numerical_screens_pass_review_pending":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
