#!/usr/bin/env python3
"""Package the existing thermal controls locally; never launch ANSYS."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "b4_dynamic_cold.mac": ROOT / "models/ansys/dynamics/b4_dynamic_cold.mac",
    "b4_thermal_summary.mac": ROOT / "models/ansys/transient/b4_thermal_summary.mac",
}


def wrapper(case: str, leg: int) -> str:
    """Same physics as prepare_transient_study.py; fresh-directory guards added."""
    if (case, leg) not in {("TH6", 6), ("TH8", 8)}:
        raise ValueError("Only the two declared thermal controls are supported")
    lines = ["! Fresh disposable session; change to this case's folder first.",
             f"! Startup job: B4launch{leg}. Do not use {case} or a case-only variation.",
             "! No pressure, gravity or transient forcing: isolated thermal control.",
             "FINISH", "/CLEAR,NOSTART", "/GOPR", "B4READY = 1"]
    for name in SOURCES:
        lines += [f"/INQUIRE,B4EXIST,EXIST,{Path(name).stem},mac",
                  "*IF,B4EXIST,NE,1,THEN", f"  /COM,B4_{case}_MISSING_INPUT: {name}",
                  "  B4READY = 0", "*ENDIF"]
    prior = [(case, ext) for ext in ("db", "rst", "lock", "err")]
    prior += [(case + "0", "lock"), (case + "_solver", "out"),
              (case + "_started", "txt"), (case + "_Metadata", "csv"),
              (case + "_ThermalSummary", "csv")]
    for stem, ext in prior:
        lines += [f"/INQUIRE,B4EXIST,EXIST,{stem},{ext}",
                  "*IF,B4EXIST,EQ,1,THEN", f"  /COM,B4_{case}_EXISTING_FILE: {stem}.{ext}",
                  "  B4READY = 0", "*ENDIF"]
    lines += ["*IF,B4READY,EQ,1,THEN", f"*CFOPEN,{case}_started,txt", "*VWRITE",
              "('Started: retain this folder and use a new folder for any repeat.')", "*CFCLOS",
              f"CASEID = '{case}'", "CASENUM = 30", "NARC = 32", "MAXEL = 0.25",
              f"LVERT = {leg}", "WTOP = 4", "TCOLD = 111", "GRAV = 0",
              "PTARG = 0", "POUT = 0", "CUTMODE = 0", "RESOK = 0",
              "/INPUT,b4_dynamic_cold,mac", "*IF,RESOK,EQ,1,THEN",
              "/INPUT,b4_thermal_summary,mac", "/OUTPUT", "/GOPR", "B4EXPORT = 1"]
    for suffix in ("ThermalSummary", "NodeDisplacements", "AnchorReactions",
                   "PipeEndResults", "Metadata", "LoadBalance"):
        lines += [f"/INQUIRE,B4EXIST,EXIST,{case}_{suffix},csv",
                  "*IF,B4EXIST,NE,1,THEN", "  B4EXPORT = 0", "*ENDIF"]
    lines += ["*IF,B4EXPORT,EQ,1,THEN", f"*CFOPEN,{case}_progress,txt", "*VWRITE",
              f"('B4_{case}_EXPORTS_READY_FOR_REVIEW')", "*CFCLOS",
              f"/COM,B4_{case}_EXPORTS_READY_FOR_REVIEW", "*ELSE",
              f"/COM,B4_{case}_INCOMPLETE: retain files and inspect logs.", "*ENDIF",
              "*ELSE", f"/COM,B4_{case}_INVALID_RESULT_SET: inspect logs.", "*ENDIF",
              "*ELSE", f"/COM,B4_{case}_NOT_STARTED: see named files above.",
              f"/COM,Use a fresh folder and startup job B4launch{leg}; case-only renaming is insufficient.",
              "*ENDIF", ""]
    return "\n".join(lines)


def prepare(output: Path) -> dict:
    output = output.resolve()
    raw = {name: path.read_bytes() for name, path in SOURCES.items()}
    output.mkdir(parents=True, exist_ok=False)
    manifest = {"created_utc": datetime.now(timezone.utc).isoformat(),
                "status": "prepared_not_executed", "cases": {},
                "purpose": "Thermal-only controls; zero mechanical pressure loads are a decomposition, not a physical LNG vacuum state."}
    try:
        manifest["source_commit"] = subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True, stderr=subprocess.PIPE).strip()
    except (OSError, subprocess.CalledProcessError):
        manifest["source_commit"] = None
    for case, leg in (("TH6", 6), ("TH8", 8)):
        folder = output / case
        folder.mkdir()
        for name, content in raw.items():
            (folder / name).write_bytes(content)
        (folder / f"run_{case}_only.mac").write_text(wrapper(case, leg), encoding="ascii")
        manifest["cases"][case] = {"leg_length_m": leg, "temperature_K": 111,
            "reference_temperature_K": 293, "gravity_m_s2": 0,
            "internal_pressure_load_Pa": 0, "external_pressure_load_Pa": 0,
            "files_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())}}
    (output / "thermal_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(ROOT / "docs/part-b/stage-4/thermal-controls.md", output / "README.md")
    return {"output": str(output), "status": "prepared_not_executed", "cases": ["TH6", "TH8"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New directory; existing folders are refused")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.output), indent=2))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Thermal preparation stopped: {exc}\n")


if __name__ == "__main__":
    main()
