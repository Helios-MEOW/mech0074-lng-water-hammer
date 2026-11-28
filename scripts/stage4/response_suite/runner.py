"""Local CLI/notebook orchestration, provenance and review-ready outputs."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from .analysis import EvidenceError, compare_series, load_case, match_locations
from .style import clean_label

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = REPO_ROOT / "configs/stage4/response-comparisons.json"


def _git_revision(path: Path) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                                capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _validate_config(config):
    if config["schema_version"] != 1:
        raise EvidenceError("Unsupported comparison configuration")
    settings = config["settings"]
    import math
    numbers = [settings["relative_tolerance"], settings["time_atol_s"], settings["coordinate_atol_m"],
               *settings["absolute_tolerances_SI"].values()]
    if any(not math.isfinite(v) or v <= 0 for v in numbers):
        raise EvidenceError("Tolerances must be finite and positive")
    if settings["relative_tolerance"] >= 1:
        raise EvidenceError("Relative tolerance is a fraction, not a percent")
    for name, case in config["cases"].items():
        if (not isinstance(case["steps"], int) or case["steps"] < 1
                or not math.isfinite(case["dt_s"]) or case["dt_s"] <= 0
                or not math.isfinite(case["duration_s"]) or case["duration_s"] <= 0
                or len(case["bends"]) != 4 or len(case["anchors"]) != 2):
            raise EvidenceError(f"Invalid case configuration: {name}")
    identifiers = [c["id"] for c in config["comparisons"]]
    if len(set(identifiers)) != len(identifiers):
        raise EvidenceError("Duplicate comparison IDs")
    for pair in config["comparisons"]:
        if pair["kind"] not in {"convergence", "design", "damping"}:
            raise EvidenceError("Unknown comparison kind")
        if any(pair[k] not in config["cases"] for k in ["baseline", "reference"]):
            raise EvidenceError("Comparison references an unknown case")


def run_suite(evidence_root: Path, output: Path | None = None, config_path: Path = DEFAULT_CONFIG,
              groups=("convergence",), figure_level="key", formats=("pdf", "svg", "png"), dpi=600,
              comparisons=None, channels=None) -> dict:
    """Run explicitly on the owner's computer. Never imports a solver interface."""
    evidence_root, config_path = Path(evidence_root).resolve(), Path(config_path).resolve()
    config_raw = config_path.read_bytes()
    config = json.loads(config_raw)
    _validate_config(config)
    if set(groups) - {"convergence", "design", "damping"} or not groups:
        raise EvidenceError("Select convergence, design and/or damping comparisons")
    if figure_level not in {"key", "all", "none"}:
        raise EvidenceError("Figure level must be key, all or none")
    if not formats or set(formats) - {"pdf", "svg", "png"} or dpi < 72:
        raise EvidenceError("Supported formats: pdf, svg, png; dpi must be at least 72")
    pairs = [p for p in config["comparisons"] if p["kind"] in groups]
    if comparisons is not None:
        unknown = set(comparisons) - {p["id"] for p in pairs}
        if unknown:
            raise EvidenceError("Comparisons absent from selected groups: " + ", ".join(sorted(unknown)))
        pairs = [p for p in pairs if p["id"] in comparisons]
    if not pairs:
        raise EvidenceError("No comparisons selected")
    names = list(dict.fromkeys(p[k] for p in pairs for k in ("baseline", "reference")))
    cases = {name: load_case(evidence_root, name, config["cases"][name], config["settings"]) for name in names}
    rows, plot_jobs = [], []
    for pair in pairs:
        b, r = cases[pair["baseline"]], cases[pair["reference"]]
        match_locations(b, r, pair["kind"], config["settings"]["coordinate_atol_m"])
        if set(b.series) != set(r.series):
            raise EvidenceError("Cases do not contain the same response channels")
        if channels is not None and set(channels) - set(b.series):
            raise EvidenceError("Unknown plot channels: " + ", ".join(sorted(set(channels) - set(b.series))))
        for key, series in b.series.items():
            metric, difference = compare_series(series, r.series[key], config["settings"], pair["kind"])
            metric = {"comparison": pair["id"], "kind": pair["kind"], "baseline": b.name, "reference": r.name, **metric}
            rows.append(metric)
            draw = (key in channels) if channels is not None else (figure_level == "all" or series.key_figure)
            if figure_level != "none" and draw:
                plot_jobs.append((b, r, key, metric, difference, pair))
    # No output is created until all required inputs and comparisons validate.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = Path(output).resolve() if output is not None else REPO_ROOT / "runs/visualisation" / ("stage4-" + stamp)
    if output == evidence_root or output.is_relative_to(evidence_root):
        raise EvidenceError("Write figures outside the immutable evidence folder")
    output.mkdir(parents=True, exist_ok=False)
    with (output / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = []
    for pair in pairs:
        selected = [r for r in rows if r["comparison"] == pair["id"]]
        failures = [r["channel"] for r in selected if r["screen"] == "review_required"]
        summary.append({"comparison": pair["id"], "kind": pair["kind"], "channels": len(selected),
                        "status": ("review_required" if failures else "within_declared_screens_review_pending")
                        if pair["kind"] == "convergence" else "descriptive_comparison",
                        "channels_requiring_review": failures})
    _write_json(output / "metrics.json", {"summary": summary, "metrics": rows})
    versions = {"python": platform.python_version()}
    for package in ["numpy", "matplotlib"]:
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    source_hashes = {str(p.relative_to(REPO_ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in sorted(Path(__file__).parent.glob("*.py"))}
    source_hashes["scripts/stage4/compare_responses.py"] = hashlib.sha256((REPO_ROOT / "scripts/stage4/compare_responses.py").read_bytes()).hexdigest()
    provenance = {
        "created_utc": datetime.now(timezone.utc).isoformat(), "generation_status": "metrics_complete_figures_pending",
        "source_commit": _git_revision(REPO_ROOT), "source_sha256": source_hashes,
        "config_sha256": hashlib.sha256(config_raw).hexdigest(), "configuration": config,
        "declared_evidence_commit": config["evidence_commit"], "observed_evidence_checkout_commit": _git_revision(evidence_root),
        "input_identities": {name: cases[name].provenance for name in names},
        "versions": versions, "platform": platform.platform(),
        "settings": {"groups": list(groups), "figure_level": figure_level, "formats": list(formats), "png_dpi": dpi,
                     "comparison_ids": [p["id"] for p in pairs],
                     "plot_channels": list(channels) if channels is not None else None},
        "processing": "SI calculations; no smoothing, interpolation, phase alignment or solver calls. Common native times for differences; all native samples for peaks.",
        "interpretation": "Pairwise numerical screens only; no asymptotic-convergence, physical-validation or design-code claim.",
        "thermal_controls": "TH6/TH8 controls are outside this pinned transient evidence dataset. Consult the separate thermal review; combined cold loads here do not isolate thermal accommodation.",
        "figures": [],
    }
    _write_json(output / "provenance.json", provenance)
    gallery = []
    try:
        if plot_jobs:
            from .plots import save_comparison
            figure_dir = output / "figures"
            figure_dir.mkdir()
            for b, r, key, metric, difference, pair in plot_jobs:
                filenames = save_comparison(b, r, key, metric, difference, pair, figure_dir,
                                            list(formats), dpi, config["settings"]["relative_tolerance"])
                entry = {"comparison": pair["id"], "channel": key, "title": clean_label(b.series[key].title),
                         "files": ["figures/" + f for f in filenames]}
                provenance["figures"].append(entry)
                gallery.append(entry)
        provenance["generation_status"] = "complete_owner_review_required"
    except Exception as exc:
        provenance["generation_status"] = "figure_generation_failed"
        provenance["failure"] = str(exc)
        raise
    finally:
        _write_json(output / "provenance.json", provenance)
    lines = ["# Stage 4 response comparisons", "", "Numerical screens require engineering review. The refined run is not an exact solution.", "",
             "| Comparison | Status | Channels requiring review |", "| --- | --- | --- |"]
    for item in summary:
        lines.append("| " + " | ".join([clean_label(item["comparison"]), clean_label(item["status"]),
                     ", ".join(clean_label(k) for k in item["channels_requiring_review"]) or "None flagged"]) + " |")
    lines += ["", "[Numerical metrics](metrics.csv) · [Detailed metrics](metrics.json) · [Provenance](provenance.json)", "",
              "Peak time is reported, not automatically accepted. Tied peaks use the first sampled occurrence. Near-zero channels use the declared absolute screen.", "",
              "Grey shading starts at the earlier recorded nonpositive network pressure; it is not a measured LNG saturation boundary. Earlier times are not automatically phase-valid.", "",
              "This suite does not ingest TH6/TH8 controls. Design comparisons include combined cold loads; consult the separate thermal review for isolated cooling.", "", "## Figures", ""]
    for item in gallery:
        links = " · ".join(f"[{Path(p).suffix[1:].upper()}]({p})" for p in item["files"])
        lines.append(f"- {clean_label(item['comparison'])}: {item['title']} — {links}")
    (output / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"output": str(output), "summary": summary, "figure_count": len(gallery)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Local Stage 4 response comparisons; no ANSYS launch.")
    parser.add_argument("--evidence-root", type=Path, required=True, help="Folder containing b4b3201, b4ref01, t250_parallel01, etc.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, help="New directory only; default is a timestamped runs/visualisation folder")
    parser.add_argument("--groups", nargs="+", choices=["convergence", "design", "damping"], default=["convergence"])
    parser.add_argument("--figures", choices=["key", "all", "none"], default="key")
    parser.add_argument("--comparisons", nargs="+", help="Comparison IDs within the selected groups, e.g. timestep")
    parser.add_argument("--channels", nargs="+", help="Explicit plot channels; all channels still receive numerical metrics")
    parser.add_argument("--formats", nargs="+", choices=["pdf", "svg", "png"], default=["pdf", "svg", "png"])
    parser.add_argument("--dpi", type=int, default=600)
    args = parser.parse_args(argv)
    try:
        result = run_suite(args.evidence_root, args.output, args.config, args.groups, args.figures, args.formats, args.dpi,
                           args.comparisons, args.channels)
    except (EvidenceError, OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"Comparison stopped: {exc}\n")
    print(json.dumps(result, indent=2))
    return 1 if any(s["status"] == "review_required" for s in result["summary"]) else 0
