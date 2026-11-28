"""Publication-oriented static figures; import only when the owner requests plots."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .style import RC, STYLES, axis_label, clean_label, slug


def _legend(ax, **kwargs):
    legend = ax.legend(frameon=True, framealpha=0.95, edgecolor="0.8", **kwargs)
    for label in legend.get_texts():
        label.set_text(clean_label(label.get_text()))
        label.set_parse_math(False)
    return legend


def save_comparison(base, reference, series_key, metric, difference, comparison,
                    output: Path, formats: list[str], dpi: int, tolerance: float) -> list[str]:
    b, r = base.series[series_key], reference.series[series_key]
    with plt.rc_context(RC):
        fig, (top, lower) = plt.subplots(2, 1, sharex=True, figsize=(7.1, 5.3),
                                       gridspec_kw={"height_ratios": [2.1, 1]})
        fig.subplots_adjust(left=0.14, right=0.97, top=0.86, bottom=0.20, hspace=0.20)
        fig.suptitle(clean_label(comparison["title"]) + "\n" + clean_label(b.title),
                     x=0.5, y=0.98, ha="center", va="top", fontsize=11, parse_math=False)
        for offset, (case, item) in enumerate([(base, b), (reference, r)]):
            color, linestyle, marker = STYLES[case.name]
            spacing = max(1, len(item.time) // 16)
            top.plot(item.time, item.values * item.scale, color=color, linestyle=linestyle,
                     marker=marker, markevery=(offset * spacing // 2, spacing),
                     markerfacecolor="white", markeredgewidth=0.9,
                     label=clean_label(case.spec["label"]))
        top.set_ylabel(axis_label(b.symbol, b.display_unit))
        _legend(top, loc="best", ncol=1)
        lower.plot(b.time, difference * b.scale, color="#333333", linestyle="-",
                   marker=".", markevery=max(1, len(b.time) // 20), markersize=3,
                   label="Baseline minus comparison")
        lower.axhline(0, color="0.35", linewidth=0.7, linestyle=":")
        if comparison["kind"] == "convergence":
            limit = metric["allowed_absolute_difference_SI"] * b.scale
            label = (f"{100*tolerance:g}% amplitude screen" if metric["normalization"] == "reference_amplitude"
                     else "Absolute screen for small response")
            lower.axhspan(-limit, limit, color="#009E73", alpha=0.10, label=label)
            for level in (-limit, limit):
                lower.axhline(level, color="#009E73", linewidth=0.8, linestyle="--")
        lower.set_ylabel(axis_label(r"q_{\mathrm{b}}-q_{\mathrm{r}}", b.display_unit))
        lower.set_xlabel(r"Physical time, $t\;(\mathrm{s})$")
        _legend(lower, loc="best", ncol=1)
        for ax in (top, lower):
            ax.grid(True, which="major", color="0.90", linewidth=0.6)
            ax.set_axisbelow(True)
            ax.margins(x=0)
            ax.ticklabel_format(axis="y", style="sci", scilimits=(-3, 4), useOffset=False)
        events = [case.spec["nonpositive_pressure_time_s"] for case in (base, reference)
                  if case.spec["nonpositive_pressure_time_s"] is not None]
        if events:
            onset = min(events)
            for ax in (top, lower):
                ax.axvspan(onset, max(b.time[-1], r.time[-1]), color="0.5", alpha=0.055)
                ax.axvline(onset, color="0.5", linestyle="-.", linewidth=0.7)
            phase_note = "Grey region: after earliest network nonpositive pressure; phase change may begin earlier."
        else:
            phase_note = "LNG phase stability is not established by positive pressure alone."
        scope = "Illustrative single-phase continuation; not a validated LNG operating prediction."
        fig.text(0.5, 0.065, clean_label(phase_note) + "\n" + clean_label(scope), ha="center", va="center",
                 fontsize=7.3, color="0.30", parse_math=False, wrap=True)
        stem = slug(comparison["id"] + "-" + series_key)
        files = []
        try:
            for extension in formats:
                path = output / (stem + "." + extension)
                fig.savefig(path, dpi=dpi, facecolor="white")
                files.append(path.name)
        finally:
            plt.close(fig)
        return files
