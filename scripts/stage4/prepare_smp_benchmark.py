"""Stage identical short B32 inputs for owner-run SMP timing; never launch a solver."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "models/ansys/transient/b32-input-contract.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def assignment(text: str, name: str) -> tuple[str, float]:
    pattern = rf"(?m)^[ \t]*{re.escape(name)}[ \t]*=[ \t]*([^!\r\n]+)(?:![^\r\n]*)?$"
    matches = list(re.finditer(pattern, text))
    if len(matches) != 1:
        raise ValueError(f"Expected one scalar assignment for {name}")
    value = float(matches[0].group(1).strip())
    if not math.isfinite(value):
        raise ValueError(f"Nonfinite {name}")
    return pattern, value


def stage(prepared: Path, output: Path, duration: float) -> None:
    prepared = prepared.resolve()
    output = output.resolve()
    if output.exists():
        raise FileExistsError("Choose a new destination; existing evidence is never overwritten")
    contract_bytes = CONTRACT.read_bytes()
    contract = json.loads(contract_bytes)
    inputs: dict[str, bytes] = {}
    for name, expected in contract["required_input_sha256"].items():
        if Path(name).name != name:
            raise ValueError("Contract names must be plain filenames")
        data = (prepared / name).read_bytes()
        if digest(data) != expected:
            raise ValueError(f"Input hash mismatch: {name}; do not modify production evidence")
        inputs[name] = data
    driver = inputs["run_B32.mac"].decode("utf-8")
    time_pattern, original_duration = assignment(driver, "TEND")
    steps_pattern, original_steps = assignment(driver, "NSTEPS")
    _, dt = assignment(driver, "DTSTRUCT")
    if original_duration != 1.0 or original_steps != 2000 or dt != 0.0005:
        raise ValueError("The benchmark expects the original one-second B32 driver")
    if not math.isfinite(duration) or not 0 < duration <= original_duration:
        raise ValueError("Duration must be finite, positive and at most the production duration")
    steps = round(duration / dt)
    if steps < 1 or not math.isclose(steps * dt, duration, rel_tol=0, abs_tol=1e-12):
        raise ValueError("Duration must be an integer number of original structural steps")
    driver = re.sub(time_pattern, f"TEND = {duration:.14g}", driver)
    driver = re.sub(steps_pattern, f"NSTEPS = {steps}", driver)
    inputs["run_B32.mac"] = driver.encode("utf-8")
    wrapper = [
        "! TIMING ONLY: shortened B32, never substitute for production evidence.",
        "! Fresh disposable session and isolated folder; set SMP cores in launcher.",
        "FINISH", "B4READY = 1",
    ]
    for name in inputs:
        file = Path(name)
        wrapper.extend([
            f"/INQUIRE,B4EXIST,EXIST,{file.stem},{file.suffix[1:]}",
            "*IF,B4EXIST,NE,1,THEN", "  B4READY = 0", "*ENDIF",
        ])
    for job in ("B32C", "B32T"):
        for stem, extension in [(job, ext) for ext in ("db", "rst", "rdb", "err", "log", "lock")] + [
            (job + "_solver", "out"), (job + "_RunStatus", "csv"),
            (job + "_History", "csv"), (job + "_Anchors", "csv"),
            (job + "_BendMotion", "csv"), (job + "_Metadata", "csv"),
        ]:
            wrapper.extend([
                f"/INQUIRE,B4EXIST,EXIST,{stem},{extension}",
                "*IF,B4EXIST,EQ,1,THEN", "  B4READY = 0", "*ENDIF",
            ])
    wrapper.extend([
        "*IF,B4READY,EQ,1,THEN",
        "  /INPUT,run_B32,mac",
        "  /COM,B4_BENCHMARK_INPUT_RETURNED_REVIEW_OUTPUTS",
        "*ELSE",
        "  /COM,B4_BENCHMARK_STOP_MISSING_INPUT_OR_USED_FOLDER",
        "*ENDIF",
    ])
    inputs["run_benchmark.mac"] = ("\n".join(wrapper) + "\n").encode("ascii")
    # Validate every source and modification before creating any destination.
    output.mkdir(parents=True, exist_ok=False)
    for cores in (1, 2, 4):
        folder = output / f"smp{cores}"
        folder.mkdir()
        for name, data in inputs.items():
            (folder / name).write_bytes(data)
        record = {
            "status": "prepared_not_executed",
            "purpose": "timing_only_not_production",
            "intended_parallel_mode": "SMP",
            "intended_cores": cores,
            "launch_settings_are_not_enforced_by_macro": True,
            "duration_s": duration,
            "structural_dt_s": dt,
            "transient_steps": steps,
            "source_contract_sha256": digest(contract_bytes),
            "source_input_sha256": contract["required_input_sha256"],
            "staged_input_sha256": {name: digest(data) for name, data in inputs.items()},
            "changes": ["TEND", "NSTEPS", "added timing-only entry wrapper"],
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "warning": "Keep in this isolated folder; B32 prefixes do not mean production results",
        }
        (folder / "benchmark_manifest.json").write_text(
            json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    (output / "README.txt").write_text(
        "Run smp1, smp2, smp4 sequentially on the same idle solver host.\n"
        "Each uses identical computational inputs; set SMP cores in the launcher.\n"
        "Do not run beside the active production solve. No solver was launched here.\n"
        "Use /INPUT,run_benchmark,mac in a new session for each fresh folder.\n"
        "Retain startup, solver logs, all errors and exports. Compare timing and response.\n"
        "Never overwrite accepted B32 results with this shortened timing case.\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--duration", type=float, default=0.1)
    args = parser.parse_args()
    try:
        stage(args.prepared_dir, args.output_dir, args.duration)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Benchmark preparation stopped: {exc}\n")
    print(f"Prepared only: {args.output_dir}. No simulation executed.")


if __name__ == "__main__":
    main()
