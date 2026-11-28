"""Stage an owner-run MSUP candidate from immutable existing transient inputs.

No hydraulic calculation, solver launch, or numerical analysis occurs here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / "models/ansys/transient"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def guard_wrapper(required: list[str], case: str) -> str:
    lines = ["! Fresh disposable owner session; choose SMP cores in the launcher.",
             "! This candidate is not a validated replacement for the full solver.",
             "FINISH", "/GOPR", "B4READY = 1"]
    for name in required:
        p = Path(name)
        lines += [f"/INQUIRE,B4EXIST,EXIST,{p.stem},{p.suffix[1:]}",
                  "*IF,B4EXIST,NE,1,THEN", f"/COM,MISSING_INPUT: {name}",
                  "B4READY = 0", "*ENDIF"]
    old = ["msup_started.txt"]
    for job in (case + "C", case + "T"):
        old += [job + "." + ext for ext in ("db", "rdb", "rst", "mode", "rdsp", "err", "log", "lock")]
        old += [job + "_solver.out", job + "0.lock", job + "_0.lock"]
        old += [job + "_" + suffix + ".csv" for suffix in ("Metadata", "History", "Anchors", "BendMotion", "RunStatus")]
    for name in old:
        p = Path(name)
        lines += [f"/INQUIRE,B4EXIST,EXIST,{p.stem},{p.suffix[1:]}",
                  "*IF,B4EXIST,EQ,1,THEN", f"/COM,EXISTING_OUTPUT: {name}",
                  "B4READY = 0", "*ENDIF"]
    lines += ["*IF,B4READY,EQ,1,THEN", "*CFOPEN,msup_started,txt", "*VWRITE",
              "('Candidate started; preserve all files, including incomplete results.')", "*CFCLOS",
              "/INPUT,msup_case,mac", "/OUTPUT", "/GOPR",
              "/COM,B4_MSUP_INPUT_RETURNED_REVIEW_LOGS_AND_EXPORTS", "*ELSE",
              "/COM,B4_MSUP_NOT_STARTED_MISSING_INPUT_OR_USED_FOLDER", "*ENDIF"]
    return "\n".join(lines) + "\n"


def stage(prepared: Path, output: Path, case: str, modes: int) -> Path:
    if case not in ("B32", "H800", "T250"):
        raise ValueError("Supported candidates: B32, H800, T250")
    if isinstance(modes, bool) or not isinstance(modes, int) or not 16 <= modes <= 640:
        raise ValueError("Choose an integer modal cutoff from 16 to 640")
    prepared, output = prepared.resolve(), output.resolve()
    if output.exists():
        raise FileExistsError("Choose a fresh destination; existing evidence is never overwritten")
    contract_path = NATIVE / ("b32-input-contract.json" if case == "B32" else "refinement-input-contract.json")
    contract_bytes = contract_path.read_bytes()
    contract = json.loads(contract_bytes)
    names = ["b4_dynamic_cold.mac", "b4_full_transient.mac", "b4_transient_export.mac",
             f"run_{case}.mac", f"{case}T_tables.mac"]
    names += [f"{case}T_B{b}{a}.csv" for b in range(1, 5) for a in ("X", "Y")]
    original: dict[str, bytes] = {}
    for name in names:
        data = (prepared / name).read_bytes()
        if digest(data) != contract["required_input_sha256"][name]:
            raise ValueError(f"Prepared input differs from reviewed contract: {name}")
        original[name] = data
    driver = original[f"run_{case}.mac"].decode("utf-8")
    old_call = "/INPUT,b4_full_transient,mac"
    if driver.count(old_call) != 1 or driver.count("/CLEAR,NOSTART") != 1:
        raise ValueError("Unexpected original case driver structure")
    # No geometry, hydraulic table, damping, duration or step assignment changes.
    driver = driver.replace("/CLEAR,NOSTART", f"/CLEAR,NOSTART\nB4NM = {modes}")
    driver = driver.replace(old_call, "/INPUT,b4_msup_solve,mac")
    runtime = {name: data for name, data in original.items()
               if name not in (f"run_{case}.mac", "b4_full_transient.mac", "b4_transient_export.mac")}
    runtime["msup_case.mac"] = driver.encode("utf-8")
    for name in ("b4_msup_solve.mac", "b4_msup_export.mac"):
        runtime[name] = (NATIVE / "msup" / name).read_bytes()
    runtime["run_msup.mac"] = guard_wrapper(list(runtime), case).encode("ascii")
    manifest = dict(schema_version=1, method="msup_increment_plus_cold_components",
                    status="candidate_owner_execution_required", case_id=case,
                    requested_modes=modes, lookahead_modes=8, residual_vectors=False,
                    created_utc=datetime.now(timezone.utc).isoformat(),
                    original_contract_sha256=digest(contract_bytes),
                    source_input_sha256={n: digest(d) for n, d in original.items()},
                    runtime_input_sha256={n: digest(d) for n, d in runtime.items()},
                    preparation_script_sha256=digest(Path(__file__).read_bytes()),
                    native_rst="incremental displacement/stress/reactions only",
                    csv_outputs="cold plus increment; components combined before extrema",
                    execution_performed_by_preparation=False)
    # Validate all sources before creating any destination.
    output.mkdir(parents=True, exist_ok=False)
    snapshot = output / "source_inputs"
    snapshot.mkdir()
    for name, data in original.items():
        (snapshot / name).write_bytes(data)
    for name, data in runtime.items():
        (output / name).write_bytes(data)
    (output / "msup_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (output / "source_contract.json").write_bytes(contract_bytes)
    for name in ("study_manifest.json", "modal_preflight.json", f"{case}T_Pressure.csv", f"{case}T_ModalForcing.csv"):
        source = prepared / name
        if source.is_file():
            (snapshot / name).write_bytes(source.read_bytes())
    return output


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepared-dir", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    p.add_argument("--case", choices=("B32", "H800", "T250"), default="B32")
    p.add_argument("--modes", nargs="+", type=int, default=[80, 160])
    a = p.parse_args()
    if a.output_dir.exists():
        p.error("--output-dir must not exist")
    if len(set(a.modes)) != len(a.modes):
        p.error("Repeated mode counts are not allowed")
    for n in a.modes:
        result = stage(a.prepared_dir, a.output_dir / f"{a.case}_m{n}", a.case, n)
        print(f"Prepared candidate only: {result}")
    print("Run each separately in a fresh owner MAPDL session: /INPUT,run_msup,mac")
    print("Validate B32 against the completed full reference before H800/T250 use.")


if __name__ == "__main__":
    main()
