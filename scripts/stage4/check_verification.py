#!/usr/bin/env python3
"""Owner-run checks of native MAPDL thermal exports; stdlib, Python >=3.11.

No solver is launched. Exit 0: declared numerical screens passed, review pending.
Exit 1: incomplete inputs, failed checks or unresolved mesh/order/section screen.
No result is a declaration of physical validation or code compliance.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

ERROR = re.compile(r"\*{3}\s*(?:ERROR|FATAL)|B4_VERIFY_CASE_(?:SOLUTION_NOT_CONVERGED|RESULT_SET_INVALID)", re.I)
HEADERS = {
    "NodeDisplacements": "Node,X_m,Y_m,Z_m,UX_m,UY_m,UZ_m",
    "NodalRotations": "Node,ROTX_rad,ROTY_rad,ROTZ_rad",
    "AnchorReactions": "Node,FX_N,FY_N,FZ_N,MX_Nm,MY_Nm,MZ_Nm",
    "BeamEndResults": "Element,End,Node,N_N,My_Nm,Mz_Nm,Sigma_min_Pa,Sigma_max_Pa",
}
QOIS = {"top_uy_m": 1e-9, "nodal_umax_m": 1e-9, "left_fx_N": 1e-3,
        "left_mz_Nm": 1e-3, "sigma_min_Pa": 1., "sigma_max_Pa": 1.}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_rows(path: Path, header: str) -> list[dict[str, float]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != header.split(","):
            raise ValueError(f"{path.name}: unexpected columns")
        rows = []
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"{path.name}: malformed row")
            converted = {k: float(v) for k, v in row.items()}
            if not all(math.isfinite(v) for v in converted.values()):
                raise ValueError(f"{path.name}: non-finite value")
            rows.append(converted)
    if not rows:
        raise ValueError(f"{path.name}: empty table")
    return rows


def indexed(rows: list[dict[str, float]], keys: tuple[str, ...], expected: set) -> dict:
    result = {}
    for row in rows:
        if any(not row[k].is_integer() for k in keys):
            raise ValueError(f"noninteger ID in {keys}")
        key = tuple(int(row[k]) for k in keys)
        if key in result:
            raise ValueError(f"duplicate ID: {key}")
        result[key] = row
    if set(result) != expected:
        raise ValueError(f"missing or unexpected IDs in {keys}")
    return result


def norm(v) -> float:
    return math.sqrt(sum(x*x for x in v))


def cross(a, b) -> tuple[float, float, float]:
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def equilibrium(nodes: dict, anchors: dict) -> tuple[float, float, float, float]:
    forces, moments, moment_scales = [], [], []
    for key, row in anchors.items():
        r = tuple(nodes[key][k] for k in ("X_m", "Y_m", "Z_m"))
        f = tuple(row[k] for k in ("FX_N", "FY_N", "FZ_N"))
        m = tuple(row[k] for k in ("MX_Nm", "MY_Nm", "MZ_Nm"))
        rf = cross(r, f)
        forces.append(f)
        moments.append(tuple(x+y for x, y in zip(m, rf)))
        moment_scales.append(norm(m)+norm(rf))
    return (norm(tuple(map(sum, zip(*forces)))), norm(tuple(map(sum, zip(*moments)))),
            sum(map(norm, forces)), sum(moment_scales))


def scaled_change(coarse: float, fine: float, absolute: float) -> tuple[float, bool]:
    # A relative difference near zero is undefined; compare an absolute floor.
    scale = max(abs(coarse), abs(fine))
    if scale <= absolute:
        return abs(fine-coarse), True
    return abs(fine-coarse)/scale, False


def require_completed_static_set(logtext: str, meta: dict[str, float]) -> None:
    """Require independent completed-step and saved-set evidence; CNVG is diagnostic.

    The owner's 2024 R1 DMP static solve reported completion but CNVG=0 before
    POST1. Do not turn that raw flag into an unconditional pass/fail decision.
    These checks establish output identity only; inspect_case still checks physics.
    """
    if ERROR.search(logtext):
        raise ValueError("solver error/failure marker in the case output")
    if not re.search(r"LOAD\s+STEP\s+1\s+SUBSTEP\s+1\s+COMPLETED\.", logtext, re.I):
        raise ValueError("completed load step 1 / substep 1 absent from solver output")
    expected = {"result_sets":1., "result_load_step":1., "result_substep":1.,
                "result_time":1., "result_set_verified":1.}
    for key,target in expected.items():
        if key not in meta or not math.isfinite(meta[key]):
            raise ValueError(f"missing/non-finite result identity: {key}")
        if abs(meta[key]-target) > (1e-12 if key=="result_time" else 0.):
            raise ValueError(f"unexpected result identity: {key}={meta[key]}")


def inspect_case(folder: Path, case: dict, tol: dict) -> dict:
    cid = case["id"]
    errors, warnings, checks = [], [], []
    report = {"case": cid, "checks": checks, "errors": errors, "warnings": warnings}

    def check(name, residual, limit):
        checks.append({"name": name, "residual": residual, "limit": limit,
                       "pass": math.isfinite(residual) and abs(residual) <= limit})

    try:
        out = folder/f"{cid}_solver.out"
        logtext = out.read_text(errors="replace")
        if not any(line.strip() == "B4_VERIFY_CASE_EXPORTS_COMPLETE" for line in logtext.splitlines()):
            raise ValueError("completion message absent from solver output")
        errfiles = sorted(folder.glob(f"{cid}*.err"))
        if not errfiles:
            raise ValueError("native .err file missing; retain even an empty error file")
        for p in [out, *errfiles]:
            content = p.read_text(errors="replace")
            if ERROR.search(content):
                errors.append(f"Solver error in {p.name}; inspect the full file")
            count = len(re.findall(r"\*{3}\s*WARNING", content, re.I))
            if count:
                warnings.append(f"{p.name}: {count} warning messages require review")
        for suffix in (".db", ".rst", "_Model.cdb"):
            p = folder/f"{cid}{suffix}"
            if not p.is_file() or p.stat().st_size == 0:
                raise ValueError(f"missing/empty native file: {p.name}")
        meta = {}
        with (folder/f"{cid}_Metadata.csv").open(newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ["Metric", "Value"]:
                raise ValueError("unexpected metadata columns")
            for row in reader:
                if row["Metric"] in meta:
                    raise ValueError("duplicate metadata key")
                value = float(row["Value"])
                if not math.isfinite(value):
                    raise ValueError("non-finite metadata")
                meta[row["Metric"]] = value
        require_completed_static_set(logtext,meta)
        report["result_evidence"] = {key:meta[key] for key in (
            "solver_cnvg_raw","result_sets","result_load_step","result_substep",
            "result_time","result_set_verified")}
        expected = {"model":case["model"], "keyopt3":case["keyopt3"], "narc":case["narc"],
                    "maxel_m":case["maxel_m"], "nodes":case["nodes"], "elements":case["elements"],
                    "T_K":case["temperature_K"], "Tref_K":293., "alpha_per_K":1.4e-5,
                    "E_Pa":213.233e9, "Dout_m":.813, "Din_m":.79394,
                    "bar_length_m":6., "section_cells":16.,
                    "anchor1":1., "anchor2":case["nodes"], "anchors":1 if case["model"]==1 else 2}
        for key, value in expected.items():
            check(f"metadata:{key}", meta[key]-value, max(1e-12,abs(value)*1e-12))
        if meta["area_FE_m2"] <= 0 or meta["Iyy_FE_m4"] <= 0 or meta["Izz_FE_m4"] <= 0:
            raise ValueError("nonpositive FE section properties")
        analytic_area = math.pi*(.813**2-.79394**2)/4
        analytic_I = math.pi*(.813**4-.79394**4)/64
        check("analytical area export", meta["area_analytic_m2"]-analytic_area, analytic_area*1e-12)
        check("analytical I export", meta["I_analytic_m4"]-analytic_I, analytic_I*1e-12)
        section_errors = {"area":abs(meta["area_FE_m2"]/analytic_area-1),
                          "Iyy":abs(meta["Iyy_FE_m4"]/analytic_I-1),
                          "Izz":abs(meta["Izz_FE_m4"]/analytic_I-1)}
        report["section_relative_errors"] = section_errors
        for key, value in section_errors.items():
            check(f"section approximation:{key}", value, tol["section_property_relative_error"])
        n, e = case["nodes"], case["elements"]
        tables = {k:read_rows(folder/f"{cid}_{k}.csv", header) for k, header in HEADERS.items()}
        nodes = indexed(tables["NodeDisplacements"], ("Node",), {(i,) for i in range(1,n+1)})
        rots = indexed(tables["NodalRotations"], ("Node",), set(nodes))
        fixed = {(1,)} if case["model"] == 1 else {(1,),(n,)}
        anchors = indexed(tables["AnchorReactions"], ("Node",), fixed)
        beams = indexed(tables["BeamEndResults"], ("Element","End"),
                        {(i,j) for i in range(1,e+1) for j in (1,2)})
        for (i,j), row in beams.items():
            if row["Node"] != i+j-1:
                raise ValueError("beam endpoint connectivity differs from sequential chain")
        xyz = ("X_m","Y_m","Z_m")
        trans = ("UX_m","UY_m","UZ_m")
        rot = ("ROTX_rad","ROTY_rad","ROTZ_rad")
        utol, rtol = tol["translation_absolute_m"], tol["rotation_absolute_rad"]
        check("anchor translations", max(abs(nodes[k][v]) for k in fixed for v in trans), utol)
        check("anchor rotations", max(abs(rots[k][v]) for k in fixed for v in rot), rtol)
        check("out-of-plane displacement", max(abs(r["UZ_m"]) for r in nodes.values()), utol)
        check("out-of-plane rotations", max(abs(r[v]) for r in rots.values() for v in rot[:2]), rtol)
        f_res, m_res, f_scale, m_scale = equilibrium(nodes, anchors)
        check("global force equilibrium", f_res, tol["force_absolute_N"]+tol["balance_relative"]*f_scale)
        check("global moment equilibrium including r cross F", m_res,
              tol["moment_absolute_Nm"]+tol["balance_relative"]*m_scale)
        report["equilibrium"] = {"force_residual_N":f_res,"moment_residual_Nm":m_res,
                                  "force_scale_N":f_scale,"moment_scale_Nm":m_scale}
        track_value = meta["tracking_node"]
        if not track_value.is_integer() or (int(track_value),) not in nodes:
            raise ValueError("invalid tracking node")
        track = nodes[(int(track_value),)]
        uxmax = max(norm(tuple(r[v] for v in trans)) for r in nodes.values())
        smin = min(r["Sigma_min_Pa"] for r in beams.values())
        smax = max(r["Sigma_max_Pa"] for r in beams.values())
        low = min(beams.values(), key=lambda r:r["Sigma_min_Pa"])
        high = max(beams.values(), key=lambda r:r["Sigma_max_Pa"])
        report["stress_extreme_locations"] = {
            "min_element":int(low["Element"]),"min_slot":int(low["End"]),
            "max_element":int(high["Element"]),"max_slot":int(high["End"]),
            "sampling":"centroid repeated" if case["keyopt3"]==0 else "end output slots"}
        report["qoi"] = {"top_uy_m":track["UY_m"],"nodal_umax_m":uxmax,
                         "left_fx_N":anchors[(1,)]["FX_N"],"left_mz_Nm":anchors[(1,)]["MZ_Nm"],
                         "sigma_min_Pa":smin,"sigma_max_Pa":smax}
        if case["model"] == 0:
            check("physical tracking point", norm(tuple(track[v]-x for v,x in zip(xyz,(4.8,8.8,0.)))), 1e-9)
            check("loop endpoints", max(norm(tuple(nodes[key][v]-x for v,x in zip(xyz,pos)))
                  for key,pos in [((1,),(0.,0.,0.)),((n,),(9.6,0.,0.))]), 1e-9)
            mirror_u, mirror_r, mirror_geom = [], [], []
            for i in range(1,n+1):
                a,b = nodes[(i,)], nodes[(n+1-i,)]
                mirror_geom.extend((a["X_m"]+b["X_m"]-9.6,a["Y_m"]-b["Y_m"]))
                mirror_u.extend((a["UX_m"]+b["UX_m"], a["UY_m"]-b["UY_m"]))
                mirror_r.append(rots[(i,)]["ROTZ_rad"]+rots[(n+1-i,)]["ROTZ_rad"])
            check("geometry reflection symmetry", max(map(abs,mirror_geom)), 1e-9)
            check("displacement reflection symmetry", max(map(abs,mirror_u)), utol+uxmax*1e-6)
            check("rotation reflection symmetry", max(map(abs,mirror_r)),
                  rtol+max(abs(r["ROTZ_rad"]) for r in rots.values())*1e-6)
            if cid == "Zero":
                check("zero-load translations", uxmax, utol)
                check("zero-load rotations", max(abs(r[v]) for r in rots.values() for v in rot), rtol)
                check("zero-load individual reactions", max(abs(r[v]) for r in anchors.values()
                      for v in ("FX_N","FY_N","FZ_N")), tol["force_absolute_N"])
                check("zero-load individual moments", max(abs(r[v]) for r in anchors.values()
                      for v in ("MX_Nm","MY_Nm","MZ_Nm")), tol["moment_absolute_Nm"])
                check("zero-load nominal stress", max(abs(smin),abs(smax)), tol["zero_stress_absolute_Pa"])
        else:
            strain = meta["alpha_per_K"]*(meta["T_K"]-meta["Tref_K"])
            stress = -meta["E_Pa"]*strain
            force = stress*meta["area_FE_m2"]
            check("bar coordinates", max(abs(r[v]-x) for i,r in nodes.items()
                  for v,x in zip(xyz,((i[0]-1)*6/e,0.,0.))),1e-9)
            check("bar rotations", max(abs(r[v]) for r in rots.values() for v in rot), rtol)
            check("bar transverse displacement", max(abs(r[v]) for r in nodes.values()
                  for v in ("UY_m","UZ_m")), utol)
            check("bar bending moments", max(abs(r[v]) for r in beams.values()
                  for v in ("My_Nm","Mz_Nm")),tol["moment_absolute_Nm"])
            expected_u = (lambda x:strain*x) if case["model"] == 1 else (lambda x:0.)
            check("analytical axial displacement field", max(abs(r["UX_m"]-expected_u(r["X_m"]))
                  for r in nodes.values()),utol+abs(strain*6)*tol["bar_relative_error"])
            target_force = 0. if case["model"] == 1 else force
            limit_force = tol["force_absolute_N"]+abs(target_force)*tol["bar_relative_error"]
            check("analytical axial force", max(abs(r["N_N"]-target_force) for r in beams.values()),limit_force)
            check("left reaction sign and magnitude", anchors[(1,)]["FX_N"]+target_force,limit_force)
            if case["model"] == 2:
                check("right reaction sign and magnitude", anchors[(n,)]["FX_N"]-force,limit_force)
                check("restrained stress using FE area", max(abs(r["N_N"]/meta["area_FE_m2"]-stress)
                      for r in beams.values()),1.+stress*tol["bar_relative_error"])
            report["analytical"] = {"free_strain":strain,"free_tip_displacement_m":strain*6,
                                     "restrained_stress_Pa":stress,"restrained_force_FE_area_N":force}
    except (OSError,ValueError,KeyError,TypeError,OverflowError) as exc:
        errors.append(str(exc))
    report["screens_pass"] = not errors and bool(checks) and all(c["pass"] for c in checks)
    return report


def compare_cases(results: dict, contract: dict) -> list[dict]:
    comparisons = []
    pairs = [(f"{p}{a}",f"{p}{b}","mesh") for p in ("L","C") for a,b in ((16,32),(32,64))]
    pairs += [(f"L{n}",f"C{n}","interpolation") for n in (16,32,64)]
    for a,b,kind in pairs:
        left,right = results.get(a,{}),results.get(b,{})
        valid = left.get("screens_pass",False) and right.get("screens_pass",False)
        for q,floor in QOIS.items():
            record = {"kind":kind,"case_a":a,"case_b":b,"quantity":q,"usable":valid}
            if "qoi" in left and "qoi" in right:
                difference, absolute = scaled_change(left["qoi"][q], right["qoi"][q], floor)
                limit = floor if absolute else contract["screening_tolerances"]["mesh_relative_change"]
                record.update(change=difference,basis="absolute" if absolute else "relative",
                              limit=limit,pass_screen=valid and difference<=limit)
            else:
                record["pass_screen"] = False
            comparisons.append(record)
    return comparisons


def collect(folder: Path, source_commit: str | None, solver_version: str) -> dict:
    contract = json.loads((folder/"cases.json").read_text())
    trusted_path = Path(__file__).resolve().parents[2]/"models/ansys/verification/cases.json"
    if contract != json.loads(trusted_path.read_text()):
        raise ValueError("run cases.json differs from this checkout; use the matching source commit")
    # Reject altered/missing native input snapshots rather than trusting matching CSV names.
    provenance_errors = []
    for name, expected in contract["source_sha256"].items():
        p = folder/name
        if not p.is_file() or sha256(p) != expected:
            provenance_errors.append(f"Input snapshot hash mismatch: {name}")
    results = {c["id"]:inspect_case(folder,c,contract["screening_tolerances"]) for c in contract["cases"]}
    comparisons = compare_cases(results,contract)
    mesh = [c for c in comparisons if c["kind"]=="mesh"]
    finest_order = [c for c in comparisons if c["case_a"]=="L64" and c["case_b"]=="C64"]
    numerical_pass = (not provenance_errors and all(r["screens_pass"] for r in results.values())
                      and all(c["pass_screen"] for c in mesh+finest_order))
    return {"created_utc":datetime.now(timezone.utc).isoformat(),"source_commit":source_commit,
            "source_commit_basis":"owner_reported_not_git_verified" if source_commit else "not_recorded",
            "input_snapshot_hashes_match":not provenance_errors,
            "solver_version_owner_reported":solver_version,"provenance_errors":provenance_errors,
            "status":"screens_pass_review_pending" if numerical_pass else "incomplete_or_refinement_required",
            "numerical_screens_pass":numerical_pass,"cases":results,"comparisons":comparisons,
            "input_and_text_output_sha256":{p.name:sha256(p) for p in sorted(folder.iterdir())
                if p.is_file() and p.suffix.lower() in {".mac",".csv",".out",".err",".log",".json"}
                and p.name not in {"verification_report.json","verification_comparisons.csv"}},
            "limitations":["No physical validation or code-compliance claim",
                "Source identity is checked against saved macros and cases.json; a reported Git commit is not independently verified",
                "Manual solver-warning review remains required",
                "Nodal displacement and end-slot/centroid stress extrema are sampled quantities",
                "Mesh refinement changes both chord geometry and displacement discretisation",
                "Section, elbow ovalisation, geometric stiffness and operating loads remain separate modelling questions",
                "Static checks do not verify assembled mass, modes, hydraulic resolution or transient timestep"]}


def write_report(folder: Path, report: dict) -> None:
    (folder/"verification_report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    columns = ["kind","case_a","case_b","quantity","usable","change","basis","limit","pass_screen"]
    with (folder/"verification_comparisons.csv").open("w",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=columns)
        writer.writeheader()
        writer.writerows(report["comparisons"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir",type=Path)
    parser.add_argument("--source-commit",help="full Git SHA recorded for the copied source, if known; otherwise omit")
    parser.add_argument("--solver-version",required=True,help="actual version from the solver log")
    args = parser.parse_args()
    if args.source_commit is not None and not re.fullmatch(r"[0-9a-fA-F]{40}",args.source_commit):
        parser.error("--source-commit must be a full 40-character Git SHA")
    folder = args.run_dir.resolve()
    try:
        report = collect(folder,args.source_commit,args.solver_version)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(f"Cannot inspect verification run: {exc}")
        return 1
    write_report(folder,report)
    print(report["status"])
    for cid,r in report["cases"].items():
        print(f"{cid}: {'screens pass' if r['screens_pass'] else 'CHECK REQUIRED'}")
        for error in r["errors"]:
            print(f"  {error}")
        for check in r["checks"]:
            if not check["pass"]:
                print(f"  {check['name']}: {check['residual']:.6g} > {check['limit']:.6g}")
        for warning in r["warnings"]:
            print(f"  {warning}")
    return 0 if report["numerical_screens_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
