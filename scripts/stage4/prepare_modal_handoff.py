"""Stage a fresh modal handoff folder; optionally launch owner-local PyMAPDL."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT/"models/ansys/dynamics"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--execute", action="store_true",
                        help="owner host with a local licensed ANSYS executable only")
    parser.add_argument("--ansys-exe", type=Path)
    parser.add_argument("--nproc", type=int, default=2)
    args = parser.parse_args()
    if args.nproc < 1:
        parser.error("--nproc must be positive")
    if args.ansys_exe and not args.ansys_exe.is_file():
        parser.error("--ansys-exe does not name an existing executable")
    folder = args.run_dir.resolve()
    if folder.exists():
        parser.error("use a new folder; existing results are never overwritten")
    names = ("run_modal_handoff.mac", "b4_dynamic_cold.mac", "b4_modal_export.mac", "cases.json")
    for name in names:
        if not (SOURCES/name).is_file():
            parser.error(f"missing repository source: {name}")
    contract = json.loads((SOURCES/"cases.json").read_text())
    for name, expected in contract["input_sha256"].items():
        if digest(SOURCES/name) != expected:
            parser.error(f"source differs from frozen contract: {name}")
    folder.mkdir(parents=True)
    for name in names:
        shutil.copy2(SOURCES/name, folder/name)
    commit = git("rev-parse", "HEAD")
    (folder/"source_commit.txt").write_text((commit or "unknown")+"\n")
    hashes = {name:digest(folder/name) for name in names}
    (folder/"source_sha256.txt").write_text("".join(f"{h}  {n}\n" for n,h in hashes.items()))
    manifest = dict(created_utc=datetime.now(timezone.utc).isoformat(), source_commit=commit,
        git_status=git("status", "--porcelain"), python=platform.python_version(),
        input_sha256=hashes, status="prepared_not_executed", solver_version=None,
        route="owner native /INPUT" if not args.execute else "owner local PyMAPDL")
    path = folder/"run-manifest.json"
    path.write_text(json.dumps(manifest,indent=2)+"\n")
    if not args.execute:
        print(f"Prepared: {folder}")
        print("Copy this folder to the ANSYS host; set its working directory; enter:")
        print("/INPUT,run_modal_handoff,mac")
        return 0
    mapdl = None
    try:
        from ansys.mapdl.core import launch_mapdl
        manifest["pymapdl_version"] = importlib.metadata.version("ansys-mapdl-core")
        manifest["status"] = "launching"
        path.write_text(json.dumps(manifest,indent=2)+"\n")
        kwargs = dict(run_location=str(folder), jobname="B4Modes", nproc=args.nproc,
            mode="grpc", start_instance=True, override=False, set_no_abort=False,
            cleanup_on_exit=True, remove_temp_dir_on_exit=False, additional_switches="-smp",
            log_apdl=str(folder/"pymapdl_commands.log"))
        if args.ansys_exe:
            kwargs["exec_file"] = str(args.ansys_exe.resolve())
        mapdl = launch_mapdl(**kwargs)
        manifest["solver_version"] = str(mapdl.version)
        output = mapdl.input(str(folder/"run_modal_handoff.mac"))
        (folder/"driver-output.txt").write_text(str(output))
        manifest["status"] = "driver_returned_review_required"
    except Exception as exc:
        manifest["status"] = "launch_or_run_failed"
        manifest["error"] = str(exc)
        raise
    finally:
        if mapdl is not None:
            try:
                mapdl.exit()
            except Exception as exc:
                manifest["exit_error"] = str(exc)
        path.write_text(json.dumps(manifest,indent=2)+"\n")
    print(f"Run folder: {folder}; review the three cold/modal model pairs before accepting results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
