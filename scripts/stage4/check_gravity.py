"""Owner-run G32/G64 export review; stdlib, Python 3.11+; launches no solver.

Run from the repository root: python3 -m scripts.stage4.check_gravity
The default inputs are the retained owner exports. Original CSVs are not changed.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

from scripts.stage4.check_verification import (
    HEADERS, cross, indexed, norm, read_rows, require_completed_static_set, sha256,
)

ROOT = Path(__file__).resolve().parents[2]
FAILURE = re.compile(r"\*{3}\s*(?:ERROR|FATAL)|B4_GRAVITY_RESULT_SET_INVALID", re.I)
COLUMNS = dict(HEADERS, **{
    "BeamShearTorsion": "Element,End,Node,Torque_Nm,SFy_N,SFz_N",
    "ElementMass": "Element,NodeI,NodeJ,Length_m,Mass_kg,Xc_m,Yc_m,Zc_m",
})
CASES = {"G32": (32, .25, 193), "G64": (64, .125, 385)}
QOIS = {"top_uz_m": 1e-9, "nodal_umax_m": 1e-9,
        "left_mx_Nm": 1e-3, "left_my_Nm": 1e-3,
        "torque_absmax_Nm": 1e-3, "nominal_normal_stress_absmax_Pa": 1.}
XYZ = ("X_m", "Y_m", "Z_m")
UVW = ("UX_m", "UY_m", "UZ_m")
ROT = ("ROTX_rad", "ROTY_rad", "ROTZ_rad")


def read_metrics(path: Path) -> dict[str, float]:
    result = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["Metric", "Value"]:
            raise ValueError(f"{path.name}: unexpected metric columns")
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"{path.name}: malformed metric row")
            key = row["Metric"]
            value = float(row["Value"])
            if not key or key in result or not math.isfinite(value):
                raise ValueError(f"{path.name}: duplicate/empty key or nonfinite value")
            result[key] = value
    if not result:
        raise ValueError(f"{path.name}: empty metrics")
    return result


def require_gravity_log(text: str, meta: dict, cid: str) -> None:
    if FAILURE.search(text):
        raise ValueError("gravity failure marker in solver output")
    if f"Stage 4 {cid} gravity" not in text:
        raise ValueError("unexpected case title")
    if "B4_GRAVITY_EXPORTS_COMPLETE_REVIEW_CHECKS" not in {
        line.strip() for line in text.splitlines()
    }:
        raise ValueError("gravity export completion marker absent")
    require_completed_static_set(text, meta)


def force_moment_residual(nodes, anchors, masses, g):
    """masses contains independently reconstructed (mass, position) pairs."""
    load_f = (0., 0., -g*sum(m for m, _ in masses))
    load_m = tuple(sum(cross(r, (0., 0., -g*m))[i] for m, r in masses)
                   for i in range(3))
    support_f, support_m = [0.]*3, [0.]*3
    for key, row in anchors.items():
        r = tuple(nodes[key][v] for v in XYZ)
        f = tuple(row[v] for v in ("FX_N", "FY_N", "FZ_N"))
        moment = tuple(row[v] for v in ("MX_Nm", "MY_Nm", "MZ_Nm"))
        lever = cross(r, f)
        for i in range(3):
            support_f[i] += f[i]
            support_m[i] += moment[i]+lever[i]
    rf = tuple(support_f[i]+load_f[i] for i in range(3))
    rm = tuple(support_m[i]+load_m[i] for i in range(3))
    return rf, rm


def nominal_coordinates(narc, maxel):
    """Independent geometric reference for the fixed nominal dimensions."""
    radius, leg, top = 1.4, 6., 4.
    nleg, ntop = round(leg/maxel), round(top/maxel)
    out = [(0., 0., 0.)]

    def arc(cx, cy, start, finish):
        for i in range(1, narc+1):
            a = math.radians(start+(finish-start)*i/narc)
            out.append((cx+radius*math.cos(a), cy+radius*math.sin(a), 0.))

    arc(0., radius, -90., 0.)
    out.extend((radius, radius+leg*i/nleg, 0.) for i in range(1, nleg+1))
    arc(2*radius, radius+leg, 180., 90.)
    out.extend((2*radius+top*i/ntop, leg+2*radius, 0.) for i in range(1, ntop+1))
    arc(2*radius+top, radius+leg, 90., 0.)
    out.extend((3*radius+top, radius+leg-leg*i/nleg, 0.) for i in range(1, nleg+1))
    arc(4*radius+top, radius, 180., 270.)
    return out


def inspect_case(folder: Path, cid: str) -> dict:
    report = {"case": cid, "errors": [], "warnings": [], "checks": [], "hashes": {}}

    def check(name, residual, limit):
        if not math.isfinite(residual) or not math.isfinite(limit):
            raise ValueError(f"{name}: nonfinite check result")
        report["checks"].append({"name": name, "residual": residual, "limit": limit,
                                "pass": math.isfinite(residual) and abs(residual) <= limit})

    try:
        narc, maxel, n = CASES[cid]
        e, mid = n-1, (n+1)//2
        required = [folder/f"{cid}_{suffix}.csv" for suffix in
                    (*COLUMNS, "Metadata", "GravityBalance")]
        log = folder/f"{cid}_solver.out"
        errfiles = sorted(folder.glob(f"{cid}*.err"))
        if not errfiles:
            raise ValueError("no supplied native error files")
        for path in [*required, log, *errfiles]:
            report["hashes"][path.name] = sha256(path)
        meta = read_metrics(folder/f"{cid}_Metadata.csv")
        audit = read_metrics(folder/f"{cid}_GravityBalance.csv")
        text = log.read_text(errors="replace")
        require_gravity_log(text, meta, cid)
        releases = sorted(set(re.findall(r"RELEASE\s+(20\d{2}\s+R\d+)", text)))
        if not releases:
            raise ValueError("solver release absent from log")
        report["solver_releases"] = releases
        for path in [log, *errfiles]:
            text = path.read_text(errors="replace")
            if FAILURE.search(text):
                raise ValueError(f"solver failure marker: {path.name}")
            if re.search(r"\*{3}\s*WARNING", text, re.I):
                report["warnings"].append(f"{path.name}: warning requires review")
        report["error_files_reviewed"] = [p.name for p in errfiles]
        report["processor_zero_err_supplied"] = any(
            re.fullmatch(fr"{cid}_?0\.err", p.name, re.I) for p in errfiles)
        expected = {"model": 0., "keyopt3": 3., "narc": narc, "maxel_m": maxel,
                    "nodes": n, "elements": e, "anchors": 2., "anchor1": 1.,
                    "anchor2": n, "tracking_node": mid, "T_K": 293., "Tref_K": 293.,
                    "E_Pa": 213.233e9, "Dout_m": .813, "Din_m": .79394,
                    "alpha_per_K": 1.4e-5, "bar_length_m": 6., "section_cells": 16.}
        for key, target in expected.items():
            check(f"metadata:{key}", meta[key]-target, max(1e-12, abs(target)*1e-12))
        for key, target in {"rho_steel_kg_m3": 8000., "rho_LNG_kg_m3": 455.,
                            "g_m_s2": 9.81, "gravity_Z_m_s2": -9.81,
                            "reference_acceleration_Z_m_s2": 9.81,
                            "force_balance_screen": 1., "moment_balance_screen": 1.}.items():
            check(f"gravity audit:{key}", audit[key]-target, 1e-12)
        area = math.pi*(.813**2-.79394**2)/4
        inertia = math.pi*(.813**4-.79394**4)/64
        af = math.pi*.79394**2/4
        for key, target in {"area_analytic_m2": area, "I_analytic_m4": inertia}.items():
            check(key, meta[key]-target, target*1e-12)
        for key, target in {"area_FE_m2": area, "Iyy_FE_m4": inertia,
                            "Izz_FE_m4": inertia}.items():
            if meta[key] <= 0:
                raise ValueError("nonpositive FE section property")
            check(f"section approximation:{key}", meta[key]/target-1, .01)
        tables = {key: read_rows(folder/f"{cid}_{key}.csv", header)
                  for key, header in COLUMNS.items()}
        nodes = indexed(tables["NodeDisplacements"], ("Node",), {(i,) for i in range(1,n+1)})
        rots = indexed(tables["NodalRotations"], ("Node",), set(nodes))
        anchors = indexed(tables["AnchorReactions"], ("Node",), {(1,), (n,)})
        ends = {(i,j) for i in range(1,e+1) for j in (1,2)}
        beams = indexed(tables["BeamEndResults"], ("Element","End"), ends)
        shear = indexed(tables["BeamShearTorsion"], ("Element","End"), ends)
        massrows = indexed(tables["ElementMass"], ("Element",), {(i,) for i in range(1,e+1)})
        for table in (beams, shear):
            if any(row["Node"] != i+j-1 for (i,j),row in table.items()):
                raise ValueError("beam end connectivity differs from sequential chain")
        reference = nominal_coordinates(narc, maxel)
        check("nominal geometry", max(norm(tuple(nodes[(i,)][v]-a for v,a in zip(XYZ,p)))
              for i,p in enumerate(reference, 1)), 1e-8)
        for field, table in ((UVW, nodes), (ROT, rots)):
            check(f"fixed anchors:{field[0]}", max(abs(table[k][v]) for k in anchors for v in field), 1e-9)
        check("in-plane translation", max(abs(row[v]) for row in nodes.values() for v in UVW[:2]), 1e-9)
        check("in-plane rotation", max(abs(row["ROTZ_rad"]) for row in rots.values()), 1e-9)
        massline = 8000.*meta["area_FE_m2"]+455.*af
        masses, lengths = [], []
        for i in range(1,e+1):
            row = massrows[(i,)]
            if row["NodeI"] != i or row["NodeJ"] != i+1:
                raise ValueError("element mass connectivity mismatch")
            a,b = nodes[(i,)], nodes[(i+1,)]
            length = norm(tuple(b[v]-a[v] for v in XYZ))
            centre = tuple((a[v]+b[v])/2 for v in XYZ)
            mass = massline*length
            if length <= 0:
                raise ValueError("zero-length element")
            check(f"element {i}: length", row["Length_m"]-length, 1e-8)
            check(f"element {i}: mass", row["Mass_kg"]-mass, 1e-5)
            check(f"element {i}: midpoint", norm(tuple(row[v]-a for v,a in
                  zip(("Xc_m","Yc_m","Zc_m"), centre))), 1e-8)
            lengths.append(length)
            masses.append((mass, centre))
        total = sum(m for m,_ in masses)
        weight = 9.81*total
        rf,rm = force_moment_residual(nodes, anchors, masses, 9.81)
        ftol,mtol = 1e-3+1e-6*weight, 1e-3+1e-6*weight*9.6
        check("independent force balance", norm(rf), ftol)
        check("independent moment balance incl. reaction lever arms", norm(rm), mtol)
        for key, value, tolerance in (
            ("predicted_mass_FE_kg", total, 1e-4),
            ("weight_magnitude_N", weight, 1e-3),
            ("chord_length_sum_m", sum(lengths), 1e-7),
            ("force_tolerance_N", ftol, 1e-8),
            ("moment_tolerance_Nm", mtol, 1e-7),
            ("force_residual_norm_N", norm(rf), 1e-3),
            ("moment_residual_norm_Nm", norm(rm), 1e-2),
            ("top_node_UZ_m", nodes[(mid,)]["UZ_m"], 1e-10),
        ):
            check(f"audit consistency:{key}", audit[key]-value, tolerance)
        for key in anchors:
            check(f"anchor {key[0]} vertical share", anchors[key]["FZ_N"]-weight/2, ftol)
        umax = max(norm(tuple(row[v] for v in UVW)) for row in nodes.values())
        rmax = max(abs(row[v]) for row in rots.values() for v in ROT)
        for v, sign in zip(UVW, (-1,1,1)):
            check(f"reflection:{v}", max(abs(nodes[(i,)][v]-sign*nodes[(n+1-i,)][v])
                  for i in range(1,n+1)), 1e-9+1e-6*umax)
        for v, sign in zip(ROT, (1,-1,-1)):
            check(f"reflection:{v}", max(abs(rots[(i,)][v]-sign*rots[(n+1-i,)][v])
                  for i in range(1,n+1)), 1e-9+1e-6*rmax)
        for key, row in beams.items():
            amplitude = .813/2*math.hypot(row["My_Nm"],row["Mz_Nm"])/inertia
            for label, expected_stress in (("Sigma_min_Pa", row["N_N"]/area-amplitude),
                                           ("Sigma_max_Pa", row["N_N"]/area+amplitude)):
                check(f"normal-stress recovery:{key}:{label}", row[label]-expected_stress,
                      1.+1e-8*abs(expected_stress))
        torque_key = max(shear, key=lambda k: abs(shear[k]["Torque_Nm"]))
        stress_key = max(beams, key=lambda k: max(abs(beams[k][v]) for v in ("Sigma_min_Pa","Sigma_max_Pa")))
        report["qoi"] = {
            "top_uz_m": nodes[(mid,)]["UZ_m"], "nodal_umax_m": umax,
            "left_mx_Nm": anchors[(1,)]["MX_Nm"], "left_my_Nm": anchors[(1,)]["MY_Nm"],
            "torque_absmax_Nm": abs(shear[torque_key]["Torque_Nm"]),
            "nominal_normal_stress_absmax_Pa": max(abs(beams[stress_key][v]) for v in ("Sigma_min_Pa","Sigma_max_Pa")),
        }
        report["extreme_locations"] = {"torque_element_end": torque_key, "normal_stress_element_end": stress_key}
        report["independent_balance"] = {"mass_kg": total, "force_residual_N": rf, "moment_residual_Nm": rm}
    except (OSError, ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as exc:
        report["errors"].append(str(exc))
    report["screens_pass"] = bool(report["checks"]) and not report["errors"] and all(
        item["pass"] for item in report["checks"])
    return report


def compare(results: dict) -> list[dict]:
    comparisons = []
    for name, floor in QOIS.items():
        row = {"quantity": name, "usable": False, "pass": False}
        try:
            a,b = results["G32"], results["G64"]
            coarse,fine = a["qoi"][name], b["qoi"][name]
            if not all(math.isfinite(x) for x in (coarse,fine)):
                raise ValueError("nonfinite comparison")
            absolute = abs(fine) <= floor
            change = abs(coarse-fine) if absolute else abs(coarse-fine)/abs(fine)
            if not math.isfinite(change):
                raise ValueError("nonfinite comparison change")
            limit = floor if absolute else .01
            usable = bool(a["screens_pass"] and b["screens_pass"])
            row.update(coarse=coarse, fine=fine, change=change, limit=limit,
                       absolute_comparison=absolute, usable=usable,
                       **{"pass": usable and change <= limit})
        except (KeyError, ValueError, TypeError, OverflowError):
            pass
        comparisons.append(row)
    return comparisons


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--g32-dir", type=Path, default=ROOT/"results/selected/stage4/gravity-01")
    parser.add_argument("--g64-dir", type=Path, default=ROOT/"results/selected/stage4/gravity-02")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    results = {cid: inspect_case(folder, cid) for cid,folder in
               (("G32",args.g32_dir), ("G64",args.g64_dir))}
    comparisons = compare(results)
    ok = all(r["screens_pass"] for r in results.values()) and all(r["pass"] for r in comparisons)
    report = {
        "created_utc": now.isoformat(),
        "status": "screens_pass_review_pending" if ok else "incomplete_or_refinement_required",
        "numerical_screens_pass": ok,
        "cases": results, "comparisons": comparisons,
        "scope": "retained CSVs and supplied solver/error logs; no solver launched",
        "limitations": [
            "Native database/result identity and execution-time macro byte identity are not established by this checker.",
            "Error-file coverage is listed per case; absent processor-zero files are not inferred clean.",
            "A two-mesh response screen gives no convergence order or continuum-error bound.",
            "Stress/torque extrema are sampled at exported element ends; nominal normal stress excludes shear.",
            "Gravity weight checks do not establish the entire dynamic mass matrix or physical validation.",
        ],
    }
    output = args.output or ROOT/"runs/stage4/gravity-review"/f"gravity_report_{now.strftime('%Y%m%dT%H%M%S%f')}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        parser.error(f"output already exists; choose a new path: {output}")
    output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print(report["status"])
    for cid,result in results.items():
        print(f"{cid}: {'screens pass' if result['screens_pass'] else 'review failures'}")
        for error in result["errors"]:
            print(f"  {error}")
        for warning in result["warnings"]:
            print(f"  REVIEW {warning}")
        for item in result["checks"]:
            if not item["pass"]:
                print(f"  FAIL {item['name']}: |{item['residual']:.8g}| > {item['limit']:.8g}")
    for row in comparisons:
        change = row.get("change")
        display = ("unavailable" if change is None else
                   f"{change:.6g} (absolute)" if row.get("absolute_comparison") else
                   f"{100*change:.6g}%")
        print(f"{row['quantity']}: {display}; {'pass' if row['pass'] else 'review'}")
    print(f"Report: {output}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

