#!/usr/bin/env python3
"""Owner-run optional PyMAPDL launcher for the same nine native cases.

Run on a host with an accessible licensed MAPDL executable. Citrix display access
alone does not expose a MAPDL service to Python on Arch. Native /INPUT remains
available without Python. This launcher has not yet been exercised on the UCL host.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import platform
import shutil
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

from check_verification import collect, sha256, write_report

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT/"models/ansys/verification"


def git(*args: str) -> str:
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir",required=True,type=Path,help="new, nonexistent directory")
    parser.add_argument("--ansys-exe",type=Path)
    parser.add_argument("--nproc",type=int,default=2)
    args = parser.parse_args()
    if args.nproc < 1:
        parser.error("--nproc must be positive")
    folder = args.run_dir.resolve()
    if folder.exists():
        parser.error("use a new run directory to avoid stale results or active jobs")
    from ansys.mapdl.core import launch_mapdl
    manifest = {"created_utc":datetime.now(timezone.utc).isoformat(),
                "source_commit":git("rev-parse","HEAD"),"git_status":git("status","--porcelain"),
                "python":platform.python_version(),"pymapdl":importlib.metadata.version("ansys-mapdl-core"),
                "status":"starting","nproc":args.nproc,"route":"owner PyMAPDL native-driver input"}
    folder.mkdir(parents=True)
    for name in ("run_verification.mac","b4_verify_case.mac","cases.json"):
        shutil.copy2(SOURCES/name,folder/name)
    manifest["input_sha256"] = {p.name:sha256(p) for p in sorted(folder.iterdir())}
    mapdl = None
    try:
        kwargs = dict(run_location=str(folder),jobname="B4Verify",nproc=args.nproc,
                      mode="grpc",start_instance=True,override=False,set_no_abort=False,
                      cleanup_on_exit=True,remove_temp_dir_on_exit=False,
                      additional_switches="-smp",log_apdl=str(folder/"pymapdl_commands.log"))
        if args.ansys_exe:
            kwargs["exec_file"] = str(args.ansys_exe.resolve())
        mapdl = launch_mapdl(**kwargs)
        manifest["solver_version"] = str(mapdl.version)
        output = mapdl.input(str(folder/"run_verification.mac"))
        (folder/"driver-output.txt").write_text(output)
        mapdl.exit()
        mapdl = None
        report = collect(folder,manifest["source_commit"],manifest["solver_version"])
        write_report(folder,report)
        manifest["status"] = report["status"]
        print(report["status"])
        print("Review verification_report.json and every solver .out/.err file.")
        return 0 if report["numerical_screens_pass"] else 1
    except Exception:
        manifest["status"] = "launch_or_inspection_failed"
        (folder/"runner-error.txt").write_text(traceback.format_exc())
        raise
    finally:
        if mapdl is not None:
            try:
                mapdl.exit()
            except Exception as exc:
                manifest["exit_error"] = str(exc)
        (folder/"run-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")


if __name__ == "__main__":
    raise SystemExit(main())
