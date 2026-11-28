"""Copy pinned T250 inputs into one fresh owner-run T125 comparison folder.

File preparation only: no hydraulic computation, solver call or result analysis.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "models/ansys/transient/refinement-input-contract.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wrapper(required: list[str]) -> str:
    lines = [
        "! Owner-run T125: same full method and loads as T250; 8000 dynamic steps.",
        "! Fresh folder/session. Initial launcher job name: B4launch125.",
        "! Existence guards do not establish numerical acceptance.",
        "FINISH", "/GOPR", "B4READY = 1",
    ]
    for name in required:
        p = Path(name)
        lines += [f"/INQUIRE,B4EXIST,EXIST,{p.stem},{p.suffix[1:]}",
                  "*IF,B4EXIST,NE,1,THEN", f"/COM,MISSING_INPUT: {name}",
                  "B4READY = 0", "*ENDIF"]
    old = ["T125_progress.txt"]
    for job in ("T125C", "T125T"):
        old += [f"{job}.{ext}" for ext in ("db", "rdb", "rst", "err", "log", "lock")]
        old += [f"{job}_solver.out", f"{job}0.lock", f"{job}_0.lock"]
        old += [f"{job}_{suffix}.csv" for suffix in
                ("Metadata", "History", "Anchors", "BendMotion", "RunStatus")]
    for name in old:
        p = Path(name)
        lines += [f"/INQUIRE,B4EXIST,EXIST,{p.stem},{p.suffix[1:]}",
                  "*IF,B4EXIST,EQ,1,THEN", f"/COM,EXISTING_OUTPUT: {name}",
                  "B4READY = 0", "*ENDIF"]
    lines += ["*IF,B4READY,EQ,1,THEN", "*CFOPEN,T125_progress,txt", "*VWRITE",
              "('STARTED_T125: cold, transient, then CSV extraction.')", "*CFCLOS",
              "/INPUT,run_T125,mac", "/OUTPUT", "/GOPR", "B4EXPORT = 1"]
    # The driver clears parameters. Recreate the completion guard after it returns.
    for suffix in ("History", "Anchors", "BendMotion", "RunStatus"):
        lines += [f"/INQUIRE,B4EXIST,EXIST,T125T_{suffix},csv",
                  "*IF,B4EXIST,NE,1,THEN", "B4EXPORT = 0", "*ENDIF"]
    lines += ["*IF,B4EXPORT,EQ,1,THEN",
              "/COM,B4_T125_EXPORTS_READY_FOR_REVIEW",
              "*CFOPEN,T125_progress,txt", "*VWRITE",
              "('B4_T125_EXPORTS_READY_FOR_REVIEW')", "*CFCLOS", "*ELSE",
              "/COM,B4_T125_INCOMPLETE: preserve outputs; inspect logs.", "*ENDIF",
              "*ELSE", "/COM,B4_T125_NOT_STARTED: missing input or used folder.",
              "*ENDIF", "! No subsequent case is launched. Exit normally after input returns."]
    return "\n".join(lines) + "\n"


def stage(prepared: Path, output: Path) -> Path:
    prepared, output = prepared.resolve(), output.resolve()
    if output.exists():
        raise FileExistsError("Choose a new destination; existing results are never overwritten")
    contract_bytes = CONTRACT.read_bytes()
    contract = json.loads(contract_bytes)
    names = ["b4_dynamic_cold.mac", "b4_full_transient.mac", "b4_transient_export.mac",
             "run_T250.mac", "T250T_tables.mac"]
    names += [f"T250T_B{bend}{axis}.csv" for bend in range(1, 5) for axis in ("X", "Y")]
    original: dict[str, bytes] = {}
    for name in names:
        data = (prepared / name).read_bytes()
        if digest(data) != contract["required_input_sha256"][name]:
            raise ValueError(f"Source hash mismatch: {name}; keep the original evidence unchanged")
        original[name] = data
    driver = original["run_T250.mac"].decode("utf-8")
    replacements = {
        "CASEID = 'T250C'": "CASEID = 'T125C'",
        "RUNID = 'T250T'": "RUNID = 'T125T'",
        "CASENUM = 20": "CASENUM = 125",
        "NSTEPS = 4000": "NSTEPS = 8000",
        "DTSTRUCT = 0.00025": "DTSTRUCT = 0.000125",
    }
    for before, after in replacements.items():
        if driver.splitlines().count(before) != 1:
            raise ValueError(f"Unexpected pinned driver assignment: {before}")
        driver = driver.replace(before + "\n", after + "\n")
    if driver.count("/INPUT,b4_full_transient,mac") != 1:
        raise ValueError("Expected the original full-transient solver call")
    runtime = {name: data for name, data in original.items()
               if name not in ("run_T250.mac", "T250T_tables.mac")}
    runtime["run_T125.mac"] = driver.encode("utf-8")
    # Only the table macro's filename changes; it still reads the exact T250 force CSVs.
    runtime["T125T_tables.mac"] = original["T250T_tables.mac"]
    runtime["run_T125_only.mac"] = wrapper(list(runtime)).encode("ascii")
    audit = {}
    for name in ("study_manifest.json", "modal_preflight.json", "T250T_Pressure.csv",
                 "T250T_ModalForcing.csv"):
        if (prepared / name).is_file():
            audit[name] = (prepared / name).read_bytes()
    manifest = {
        "schema_version": 1, "status": "prepared_owner_execution_required",
        "case_id": "T125", "source_case": "T250",
        "recommended_source_evidence_commit": "a095c4264eee5e1af3639da7507e2cee14b89d54",
        "recommended_source_folder": "results/incoming/stage4/t250_parallel01",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "duration_s": 1.0, "structural_dt_s": 0.000125, "dynamic_steps": 8000,
        "expected_result_sets": 8002, "expected_history_rows": 8001,
        "physical_time_offset_s": 0.001, "expected_final_solver_time_s": 1.001,
        "method": "unchanged_full_transient_Newmark", "hydraulic_cells": 400,
        "assignment_changes": replacements,
        "table_macro": "Renamed to T125T_tables.mac; contents and T250 force CSVs unchanged",
        "source_contract_sha256": digest(contract_bytes),
        "source_input_sha256": {name: digest(data) for name, data in original.items()},
        "runtime_input_sha256": {name: digest(data) for name, data in runtime.items()},
        "optional_audit_sha256": {name: digest(data) for name, data in audit.items()},
        "preparation_script_sha256": digest(Path(__file__).read_bytes()),
        "execution_performed_by_preparation": False,
        "acceptance": "Compare full T250/T125 records at native common times; unchanged screens",
        "limitation": "Formal single-phase continuation; finer time integration does not restore phase validity",
    }
    # Read and verify every source before creating the new directory.
    output.mkdir(parents=True, exist_ok=False)
    source = output / "source_inputs"
    source.mkdir()
    for name, data in {**original, **audit}.items():
        (source / name).write_bytes(data)
    for name, data in runtime.items():
        (output / name).write_bytes(data)
    (output / "source_contract.json").write_bytes(contract_bytes)
    (output / "t125_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (output / "README.txt").write_text(
        "ONE OWNER-RUN TIMESTEP REFINEMENT; no solver has been launched.\n"
        "Copy this whole prepared folder to a fresh Citrix Windows working folder.\n"
        "Launch MAPDL 2024 R1 with initial job B4launch125 (not T125C or T125T).\n"
        "Use the working SMP launcher settings; core count is not set by this macro.\n"
        "Run: /INPUT,run_T125_only,mac\n"
        "There are 8000 dynamic steps over 1 s plus the unchanged static initialization.\n"
        "A solution-complete dialog is not the final export marker.\n"
        "Wait for B4_T125_EXPORTS_READY_FOR_REVIEW and return from input processing.\n"
        "Exit normally, then retain all CSVs, logs/errors, startup record and manifest.\n"
        "Keep native RST/DB files locally; send only compact evidence.\n"
        "This is the full solver, not a speed-up. No completion-time or pass guarantee.\n",
        encoding="utf-8",
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = stage(args.prepared_dir, args.output_dir)
    except (OSError, ValueError, KeyError, UnicodeError) as exc:
        parser.exit(1, f"T125 preparation stopped: {exc}\n")
    print(f"Prepared only: {result}")
    print("Owner MAPDL entry: /INPUT,run_T125_only,mac")


if __name__ == "__main__":
    main()
