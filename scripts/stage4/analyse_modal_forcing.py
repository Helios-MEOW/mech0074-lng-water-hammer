#!/usr/bin/env python3
"""Owner-local spectra of saved modal loads; no hydraulic or structural solve."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import platform
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from response_suite.analysis import EvidenceError, file_bytes, read_table
from response_suite.runner import _git_revision, _write_json
from response_suite.style import RC, STYLES, clean_label

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "configs/stage4/modal-forcing.json"


def amplitude_spectrum(time, values):
    """Symmetric Hann, mean removed, coherent-gain corrected real FFT.

    Bin spacing is not the ability to resolve nearby frequencies. The Hann
    main lobe broadens peaks. Finite transient amplitudes are window dependent.
    """
    time, values = np.asarray(time, float), np.asarray(values, float)
    if (time.ndim != 1 or values.shape != time.shape or len(time) < 8
            or not np.isfinite(time).all() or not np.isfinite(values).all()):
        raise EvidenceError("Spectrum requires at least eight finite paired samples")
    steps = np.diff(time)
    dt = float(np.mean(steps))
    if dt <= 0 or np.any(steps <= 0) or not np.allclose(steps, dt, rtol=1e-8, atol=1e-12):
        raise EvidenceError("FFT requires unique, increasing, uniformly spaced time samples")
    window = np.hanning(len(time))
    transformed = np.fft.rfft((values - np.mean(values)) * window)
    amplitude = np.abs(transformed) / np.sum(window)
    if len(time) % 2 == 0:
        amplitude[1:-1] *= 2  # DC and the even-length Nyquist bin are not doubled.
    else:
        amplitude[1:] *= 2
    frequency = np.fft.rfftfreq(len(time), d=dt)
    return frequency, amplitude, {
        "samples": len(time), "dt_s": dt,
        "start_time_s": float(time[0]), "end_time_s": float(time[-1]),
        "record_span_s": float(time[-1] - time[0]),
        "DFT_period_s": len(time) * dt, "bin_spacing_Hz": 1 / (len(time) * dt),
        "nyquist_Hz": 1 / (2 * dt), "window": "symmetric Hann",
        "removed_mean": float(np.mean(values)), "zero_padding": False,
    }


def load_forcing(root, spec, duration, end_time):
    paths = [(root / spec[key]).resolve() for key in ("forcing", "frequencies")]
    if any(not p.is_relative_to(root.resolve()) for p in paths):
        raise EvidenceError("Input path escapes the evidence folder")
    raw, _ = file_bytes(paths[0], {"git_blob_sha1": spec["forcing_blob"]})
    header = next(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
    matches = [re.fullmatch(r"Q_mode_([1-9][0-9]*)_N_per_sqrt_kg", h) for h in header[1:]]
    if len(header) != 7 or header[0] != "Time_s" or not all(matches):
        raise EvidenceError("Expected time and six named modal-force columns")
    modes = [int(m.group(1)) for m in matches]
    if len(set(modes)) != len(modes):
        raise EvidenceError("Duplicate modal-force IDs")
    data, identity = read_table(paths[0], header, {"git_blob_sha1": spec["forcing_blob"]})
    freqs, freq_id = read_table(paths[1], ["Mode", "Frequency_Hz"], {"git_blob_sha1": spec["frequencies_blob"]})
    if (np.any(freqs[:, 0] != np.floor(freqs[:, 0])) or np.any(freqs <= 0)
            or len(set(freqs[:, 0])) != len(freqs)):
        raise EvidenceError("Invalid or duplicate natural-frequency IDs")
    lookup = {int(row[0]): float(row[1]) for row in freqs}
    if not set(modes).issubset(lookup):
        raise EvidenceError("A modal-force ID has no matching natural frequency")
    # Validate the entire pinned clock before any explicitly requested truncation.
    _, _, clock = amplitude_spectrum(data[:, 0], data[:, 1])
    if abs(data[0, 0]) > 1e-12 or abs(data[-1, 0] - duration) > clock["dt_s"] + 1e-12:
        raise EvidenceError("Forcing record does not cover the declared study interval")
    data = data[data[:, 0] <= end_time + 1e-12]
    return data, modes, lookup, [identity, freq_id]


def run(root, output=None, end_time=1.0, formats=("pdf", "png")):
    root = Path(root).resolve()
    raw_config = CONFIG.read_bytes()
    config = json.loads(raw_config)
    if config["schema_version"] != 1 or not np.isfinite(end_time) or not 0 < end_time <= config["duration_s"]:
        raise EvidenceError("Select an end time inside the existing one-second record")
    if not formats or set(formats) - {"pdf", "svg", "png"}:
        raise EvidenceError("Supported formats are PDF, SVG and PNG")
    loaded = {name: load_forcing(root, spec, config["duration_s"], end_time)
              for name, spec in config["cases"].items()}
    jobs, rows = [], []
    for name, (data, modes, lookup, identities) in loaded.items():
        for column, mode in enumerate(modes, 1):
            f, amp, clock = amplitude_spectrum(data[:, 0], data[:, column])
            fn = lookup[mode]
            if fn >= clock["nyquist_Hz"]:
                raise EvidenceError("Natural frequency is outside the forcing sampling bandwidth")
            dominant = int(np.argmax(amp[1:])) + 1
            nearest = int(np.argmin(abs(f - fn)))
            rows.append({"case": name, "mode": mode, "natural_frequency_Hz": fn,
                "force_abs_peak_N_per_sqrt_kg": float(np.max(abs(data[:, column]))),
                "dominant_non_DC_bin_Hz": float(f[dominant]) if np.max(amp[1:]) > 0 else None,
                "dominant_bin_amplitude_N_per_sqrt_kg": float(amp[dominant]),
                "nearest_natural_frequency_bin_Hz": float(f[nearest]),
                "nearest_bin_amplitude_N_per_sqrt_kg": float(amp[nearest]), **clock})
            jobs.append((name, mode, fn, data[:, 0], data[:, column], f, amp))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = Path(output).resolve() if output else ROOT / "runs/visualisation" / ("modal-forcing-" + stamp)
    if output == root or output.is_relative_to(root):
        raise EvidenceError("Write outside the immutable evidence folder")
    output.mkdir(parents=True, exist_ok=False)
    provenance = {"status": "metrics_complete_figures_pending", "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": _git_revision(ROOT), "declared_evidence_commit": config["evidence_commit"],
        "observed_evidence_commit": _git_revision(root), "config_sha256": hashlib.sha256(raw_config).hexdigest(),
        "input_identities": {name: item[3] for name, item in loaded.items()},
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in
            [Path(__file__), ROOT / "scripts/stage4/response_suite/analysis.py",
             ROOT / "scripts/stage4/response_suite/style.py", ROOT / "scripts/stage4/response_suite/runner.py"]},
        "python": platform.python_version(), "numpy": np.__version__, "requested_end_time_s": end_time,
        "interpretation": "Saved generalized loads, not measured response participation. Full-record formal single-phase continuation; positive pressure does not establish phase stability. Frequency overlap alone does not prove resonance.",
        "processing": "No solver, smoothing, interpolation or phase alignment. Per-mode signed mean removed only for FFT; native history retained. No cross-geometry mode-number equivalence assumed.",
        "figures": []}
    _write_json(output / "modal_metrics.json", {"modes": rows})
    with (output / "modal_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    _write_json(output / "provenance.json", provenance)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        provenance["matplotlib"] = matplotlib.__version__
        with plt.rc_context(RC):
            for name, mode, fn, t, q, f, amp in jobs:
                fig, axes = plt.subplots(2, 1, figsize=(7.1, 5.3), layout="constrained")
                colour, line, marker = STYLES[name]
                axes[0].plot(t, q, color=colour, linestyle=line, marker=marker,
                             markevery=max(1, len(t)//14), label="Saved generalized load")
                axes[0].set_xlabel(r"$t\;(\mathrm{s})$")
                axes[0].set_ylabel(r"$Q_i\;(\mathrm{N}\,\mathrm{kg}^{-1/2})$")
                axes[1].plot(f, amp, color=colour, linestyle=line, marker=marker,
                             markevery=max(1, int(np.searchsorted(f, 1.5*fn))//14), label="Hann amplitude spectrum")
                axes[1].axvline(fn, color="#333333", linestyle="--", linewidth=1,
                                label=rf"$f_i={fn:.3g}\;\mathrm{{Hz}}$")
                axes[1].set_xlim(0, min(f[-1], max(50, 1.5*fn)))
                axes[1].set_xlabel(r"$f\;(\mathrm{Hz})$")
                axes[1].set_ylabel(r"$A_{Q_i}\;(\mathrm{N}\,\mathrm{kg}^{-1/2})$")
                fig.suptitle(clean_label(f"{name}: generalized forcing, mode {mode}"), ha="center", parse_math=False)
                for ax in axes:
                    ax.grid(alpha=.18); ax.legend(loc="best")
                for ext in formats:
                    filename = f"{name.lower()}-mode-{mode}.{ext}"
                    fig.savefig(output / filename, dpi=300)
                    provenance["figures"].append(filename)
                plt.close(fig)
        provenance["status"] = "complete_owner_review_required"
    except Exception as exc:
        provenance.update(status="figure_generation_failed", failure=str(exc))
        raise
    finally:
        _write_json(output / "provenance.json", provenance)
    return {"output": str(output), "status": provenance["status"], "modes": len(rows), "figure_files": len(provenance["figures"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-root", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--end-time", type=float, default=1.0)
    parser.add_argument("--formats", nargs="+", choices=["pdf", "svg", "png"], default=["pdf", "png"])
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.evidence_root, args.output, args.end_time, args.formats), indent=2))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"Modal analysis stopped: {exc}\n")


if __name__ == "__main__":
    main()
