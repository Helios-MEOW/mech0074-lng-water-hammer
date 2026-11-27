"""Owner-run, thermal-only MAPDL check. Source reviewed; not runtime-validated.

Run on the machine hosting a licensed MAPDL installation. Citrix display access
alone does not provide a remote PyMAPDL connection from the Arch client.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
from importlib.metadata import distributions, version
import json
import math
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "models" / "ansys" / "stage4_cooldown.mac"
EXPECTED_CSV_ROWS = {
    "B4Cool_NodeDisplacements.csv": 97,
    "B4Cool_NodalRotations.csv": 97,
    "B4Cool_AnchorReactions.csv": 2,
    "B4Cool_BeamEndResults.csv": 192,
}


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def git_record() -> dict[str, str | None]:
    result: dict[str, str | None] = {"commit": None, "working_tree_status": None}
    for key, command in (
        ("commit", ["git", "rev-parse", "HEAD"]),
        ("working_tree_status", ["git", "status", "--porcelain"]),
    ):
        try:
            result[key] = subprocess.run(
                command, cwd=ROOT, check=True, text=True, capture_output=True
            ).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            pass
    return result


def inspect_exports(folder: Path) -> dict[str, int]:
    """Check completeness and numeric fields, not physical/model correctness."""
    counts: dict[str, int] = {}
    for filename, expected in EXPECTED_CSV_ROWS.items():
        path = folder / filename
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
                raise ValueError(f"Missing or duplicate CSV headers: {filename}")
            rows = list(reader)
        if len(rows) != expected:
            raise ValueError(f"{filename}: expected {expected} rows, received {len(rows)}")
        for row in rows:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row: {filename}")
            if not all(math.isfinite(float(value)) for value in row.values()):
                raise ValueError(f"Non-finite CSV field: {filename}")
        if filename == "B4Cool_BeamEndResults.csv":
            keys = [(float(row["Element"]), float(row["End"])) for row in rows]
            expected_keys = {(float(e), float(end)) for e in range(1, 97) for end in (1, 2)}
        else:
            keys = [float(row["Node"]) for row in rows]
            expected_keys = {1.0, 97.0} if "Anchor" in filename else set(map(float, range(1, 98)))
        if len(set(keys)) != len(keys) or set(keys) != expected_keys:
            raise ValueError(f"Missing, duplicate or unexpected record identifiers: {filename}")
        counts[filename] = len(rows)
    for filename in ("B4Cool_Conventions.txt", "B4Cool_Model.cdb", "B4Cool.db", "B4Cool.rst"):
        path = folder / filename
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Missing or empty output: {filename}")
    for path in folder.glob("*.err"):
        if re.search(r"\*\*\*\s*(?:ERROR|FATAL)\s*\*\*\*", path.read_text(errors="replace"), re.I):
            raise ValueError(f"Solver error in {path.name}; inspect the preserved run folder")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path, help="New, nonexistent run directory")
    parser.add_argument("--ansys-exe", type=Path, help="Installed MAPDL executable, if auto-discovery fails")
    parser.add_argument("--nproc", type=int, default=2)
    args = parser.parse_args()
    if args.nproc < 1:
        parser.error("--nproc must be positive")
    if not SOURCE.is_file():
        parser.error(f"Missing source macro: {SOURCE}")
    if args.ansys_exe is not None and not args.ansys_exe.is_file():
        parser.error("--ansys-exe must name an existing installed executable")
    try:
        from ansys.mapdl.core import launch_mapdl
    except ImportError:
        parser.error("Install requirements-stage4-ansys.txt in this Python environment first")

    folder = args.run_dir.expanduser().resolve()
    # Never reuse a job directory or override another session's lock.
    folder.mkdir(parents=True, exist_ok=False)
    snapshot = folder / SOURCE.name
    shutil.copy2(SOURCE, snapshot)
    manifest = {
        "case": "thermal-only-linear-diagnostic",
        "status": "starting",
        "started_utc": timestamp(),
        "python": sys.version,
        "platform": platform.platform(),
        "pymapdl_version": version("ansys-mapdl-core"),
        "git": git_record(),
        "macro_sha256": sha256(snapshot),
        "command": sys.argv,
        "assumptions": {
            "stress_free_temperature_K": 293.0,
            "uniform_temperature_K": 111.0,
            "constant_E_Pa": 213233000000.0,
            "constant_alpha_per_K": 1.4e-5,
            "guides": "none; both terminal nodes fixed in six DOFs",
            "geometric_nonlinearity": False,
            "steady_pressure_included": False,
            "gravity_included": False,
            "surge_included": False,
        },
    }
    manifest_path = folder / "run-manifest.json"

    def save_manifest() -> None:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    save_manifest()
    packages = sorted({f"{d.metadata.get('Name', 'unknown')}=={d.version}" for d in distributions()})
    (folder / "requirements-resolved.txt").write_text("\n".join(packages) + "\n", encoding="utf-8")
    mapdl = None
    try:
        options = {
            "run_location": str(folder),
            "jobname": "B4Cool",
            "nproc": args.nproc,
            "mode": "grpc",
            "start_instance": True,
            "override": False,
            "set_no_abort": False,
            "cleanup_on_exit": True,
            "remove_temp_dir_on_exit": False,
            "additional_switches": "-smp",
            "log_apdl": str(folder / "pymapdl_commands.log"),
        }
        if args.ansys_exe is not None:
            options["exec_file"] = str(args.ansys_exe.resolve())
        mapdl = launch_mapdl(**options)
        manifest["mapdl_version"] = str(mapdl.version)
        manifest["status"] = "running"
        save_manifest()
        response = mapdl.input(str(snapshot))
        (folder / "macro-output.txt").write_text(str(response), encoding="utf-8")
        if re.search(r"\*\*\*\s*(?:ERROR|FATAL)\s*\*\*\*", str(response), re.I):
            raise RuntimeError("MAPDL reported an error; inspect macro-output.txt")
        if "B4_COOLDOWN_EXPORTS_COMPLETE" not in str(response):
            raise RuntimeError("The macro's completion marker was not received")
        manifest["csv_record_counts"] = inspect_exports(folder)
        manifest["output_sha256"] = {
            path.name: sha256(path)
            for path in folder.iterdir()
            if path.suffix.lower() in {".csv", ".cdb"} or path.name == "B4Cool_Conventions.txt"
        }
        manifest["status"] = "exports_complete_physics_review_pending"
        print(f"Exports complete: {folder}\nReview solver warnings, equilibrium and deformation before acceptance.")
        return 0
    except Exception as error:
        manifest["status"] = "failed"
        manifest["error"] = f"{type(error).__name__}: {error}"
        print(f"Run stopped: {error}\nFiles retained: {folder}", file=sys.stderr)
        return 1
    finally:
        if mapdl is not None:
            try:
                mapdl.exit()
            except Exception as error:
                manifest["shutdown_note"] = f"{type(error).__name__}: {error}"
        manifest["finished_utc"] = timestamp()
        save_manifest()


if __name__ == "__main__":
    raise SystemExit(main())
