"""Owner-run PH32/OL32/OX32 exported-data checks. No solver is launched."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts.stage4.check_loop_pressure import (
    FORCE, MOMENT, ROT, UVW, XYZ, field_screen, inspect_case, inspect_logs,
    load_case, pressure_predictions, qois, screen, sha256, terminal_reaction_screen,
)

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT/"models/ansys/cold-baseline"
CONTRACT_SHA = "e8adad10a224d8ccfc8ee5ff5bb96b43390450b476bc54c0afd3b58526575188"
CASES = ("PH32", "OL32", "OX32")
REFERENCES = ("PT32", "PG32", "PP32")
LINEAR_FIELDS = (
    ("NodeDisplacements", UVW, 1e-8), ("NodalRotations", ROT, 1e-8),
    ("AnchorReactions", FORCE, 1.), ("AnchorReactions", MOMENT, 1.),
    ("PipeEndResults", ("N_N", "My_Nm", "Mz_Nm"), 1.),
    ("PipeShearTorsion", ("Torque_Nm", "SFy_N", "SFz_N"), 1.),
)


def superposition_screen(name, obtained, components, fields, relative, absolute):
    """Sum signed corresponding components, never independent maxima."""
    if not components or any(set(table) != set(obtained) for table in components):
        raise ValueError(f"{name}: empty components or unmatched row IDs")
    return screen(name, ((f"{key}:{field}", obtained[key][field],
                         sum(table[key][field] for table in components))
                        for key in sorted(obtained) for field in fields), relative, absolute)


def compare_cold(cases, references):
    checks = []
    thermal = references["PT32"]
    for cid, data in {**references, **cases}.items():
        checks.append(field_screen(f"{cid}: matching coordinates", data["NodeDisplacements"],
                                   thermal["NodeDisplacements"], XYZ, 0., 1e-8))
        for key in ("area_FE_m2", "Iyy_FE_m4", "Izz_FE_m4"):
            checks.append(screen(f"{cid}: common section {key}",
                          [(key, data["Metadata"][key], thermal["Metadata"][key])], 1e-12, 1e-14))
    for table, fields, floor in LINEAR_FIELDS:
        checks.append(superposition_screen(f"OL32 superposition:{table}:{fields[0]}",
            cases["OL32"][table], [references[c][table] for c in REFERENCES]+[cases["PH32"][table]],
            fields, 1e-6, floor))
    # The hydrostatic ambient component has nonzero axial strain and wall force.
    thrust, _, _, scale = pressure_predictions(101325., 101325.)
    for table, fields, floor in LINEAR_FIELDS:
        checks.append(field_screen(f"PH32 thermal identity:{table}:{fields[0]}",
            cases["PH32"][table], thermal[table], fields, .001, floor, scale,
            {"N_N": thrust} if table == "PipeEndResults" else {}))
    for table, fields, floor in (
        ("NodeDisplacements", UVW, 1e-10), ("NodalRotations", ROT, 1e-10),
        ("PipeEndResults", ("N_N", "My_Nm", "Mz_Nm"), .1),
        ("PipeShearTorsion", ("Torque_Nm", "SFy_N", "SFz_N"), .1),
        ("SectionStress", ("Min_Pa", "Max_Pa"), 10.),
        ("AnchorReactions", MOMENT, .1),
    ):
        checks.append(field_screen(f"OX32/OL32 identity:{table}", cases["OX32"][table],
                                   cases["OL32"][table], fields, 1e-6, floor))
    check = terminal_reaction_screen(cases["OX32"]["AnchorReactions"],
        cases["OL32"]["AnchorReactions"], cases["OX32"]["TerminalForces"])
    check["name"] = "OX32-OL32 anchor-force shift"
    checks.append(check)
    return checks


def disposition(numerical, logs):
    if not numerical:
        return "cold_numerical_review_required"
    if any(item["errors"] for item in logs.values()):
        return "cold_numerical_screens_pass_solver_log_failure"
    if set(logs) != set(CASES) or not all(item["completion_verified"] for item in logs.values()):
        return "cold_numerical_screens_pass_solver_logs_pending"
    return "cold_numerical_screens_pass_review_pending"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--reference-dir", type=Path,
                        default=ROOT/"results/selected/stage4/loop-pressure-01")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    hashes, cases, references, reports, logs, errors, comparisons = {}, {}, {}, {}, {}, [], []
    contract_path = SOURCES/"cases.json"
    try:
        hashes[str(contract_path)] = sha256(contract_path)
        if hashes[str(contract_path)] != CONTRACT_SHA:
            raise ValueError("cold contract changed; review contract and checker together")
        contract = json.loads(contract_path.read_text())
        for name, expected in contract["input_sha256"].items():
            if sha256(SOURCES/name) != expected:
                raise ValueError(f"prepared macro changed: {name}")
        for cid in CASES:
            try:
                data = load_case(args.run_dir, cid, hashes)
                cases[cid] = data
                c = contract["cases"][cid]
                values = (c["case_number"], c["temperature_K"], c["gravity_m_s2"],
                          c["internal_absolute_Pa"], c["cancel_terminal_caps"])
                checks = inspect_case(cid, data, case_values=values,
                    external_pressure=c["external_absolute_Pa"], pressure_reference="absolute")
                reports[cid] = dict(checks=checks, qoi=qois(data), errors=[],
                                    screens_pass=all(x["pass"] for x in checks))
                logs[cid] = inspect_logs(args.run_dir, cid, data["Metadata"], hashes,
                                        marker_prefix="B4_COLD_CASE")
            except (OSError, ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as exc:
                reports[cid] = dict(checks=[], errors=[str(exc)], screens_pass=False)
        for cid in REFERENCES:
            data = load_case(args.reference_dir, cid, hashes)
            checks = inspect_case(cid, data)
            if not all(x["pass"] for x in checks):
                raise ValueError(f"reference case checks fail: {cid}")
            references[cid] = data
        comparisons = compare_cold(cases, references)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as exc:
        errors.append(str(exc))
    execution_hashes, missing_sources = {}, []
    for name in ("run_cold_baseline.mac", "b4_cold_case.mac", "cases.json"):
        path = args.run_dir/name
        if path.is_file():
            execution_hashes[name] = sha256(path)
            if execution_hashes[name] != sha256(SOURCES/name):
                errors.append(f"run input differs from prepared source: {name}")
        else:
            missing_sources.append(name)
    numerical = (not errors and set(reports) == set(CASES) and bool(comparisons)
                 and all(x["screens_pass"] for x in reports.values())
                 and all(x["pass"] for x in comparisons))
    report = dict(created_utc=now.isoformat(), status=disposition(numerical, logs),
        numerical_screens_pass=numerical, python_version=sys.version, cases=reports,
        comparisons=comparisons, solver_logs=logs, errors=errors, input_sha256=hashes,
        supplied_execution_input_sha256=execution_hashes, missing_source_snapshots=missing_sources,
        reviewer_source_sha256={str(p.relative_to(ROOT)):sha256(p) for p in (
            Path(__file__).resolve(), ROOT/"scripts/stage4/check_loop_pressure.py",
            ROOT/"scripts/stage4/check_gravity.py", ROOT/"scripts/stage4/check_verification.py")},
        scope="Owner-exported linear cold-state check; no solver launched",
        limitations=["No sum of separately selected stress maxima or equivalent stress is used.",
            "Uniform pressure and the installation reference are explicit assumptions.",
            "OL32/OX32 are boundary conventions; actual network end traction is unresolved.",
            "No prestressed dynamics, transient response or code-compliance acceptance follows.",
            "Secondary files and regression-test output are deferred to the final owner ZIP."])
    output = args.output or ROOT/"runs/stage4/cold-review"/f"cold_report_{now.strftime('%Y%m%dT%H%M%S%f')}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print(report["status"])
    for cid, item in reports.items():
        print(f"{cid}: {'CSV screens pass' if item['screens_pass'] else 'review required'}")
        for error in item["errors"]:
            print(f"  ERROR {error}")
        for check in item["checks"]:
            if not check["pass"]:
                print(f"  FAIL {check['name']}: {check['worst']}")
    for check in comparisons:
        if not check["pass"]:
            print(f"FAIL {check['name']}: {check['worst']}")
    for cid, item in logs.items():
        for message in item["errors"]+item["warnings"]+item["missing"]:
            print(f"{cid} LOG REVIEW: {message}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"Report: {output}")
    return 0 if numerical and not any(x["errors"] for x in logs.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
