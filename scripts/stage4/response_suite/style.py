"""Shared figure rules. Dynamic prose and trusted Mathtext are kept separate."""
import re
import unicodedata

RC = {
    "font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 10,
    "mathtext.fontset": "stix", "text.usetex": False,
    "axes.titlesize": 11, "axes.titlelocation": "center", "axes.labelsize": 10,
    "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 8.5,
    "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": 1.5, "lines.markersize": 4,
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": True,
    "savefig.facecolor": "white", "figure.facecolor": "white",
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
}

STYLES = {
    "B32": ("#0072B2", "-", "o"), "M64": ("#D55E00", "--", "s"),
    "H800": ("#009E73", "-.", "^"), "T250": ("#CC79A7", ":", "D"),
    "S200": ("#009E73", "--", "v"), "L8": ("#CC79A7", "-.", "P"),
    "D005": ("#E69F00", "--", "s"), "D020": ("#56B4E9", "-.", "^"),
}


def clean_label(value: str) -> str:
    """Human prose: replace identifier underscores and remove control characters.

    Callers disable Mathtext parsing for dynamic text. Mathematical subscripts
    in the suite's explicit axis-label definitions are intentionally preserved.
    """
    value = unicodedata.normalize("NFKC", str(value)).replace("_", " ")
    value = "".join(" " if unicodedata.category(c).startswith("C") else c for c in value)
    return " ".join(value.split())


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", clean_label(value).lower()).strip("-")


def axis_label(symbol: str, unit: str) -> str:
    units = {"mm": r"\mathrm{mm}", "MPa": r"\mathrm{MPa}", "kN": r"\mathrm{kN}", "kN m": r"\mathrm{kN\,m}"}
    return "$" + symbol + r"\;(" + units[unit] + r")$"
