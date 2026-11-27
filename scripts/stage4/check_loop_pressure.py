"""Owner-run review of PT32/PG32/PP32/PX32 exports; stdlib, Python 3.11+.

Launches no solver and never edits inputs. Numerical screens and solver-log
coverage are reported separately. A numerical pass is not physical acceptance.
Run from the repository root: python3 -m scripts.stage4.check_loop_pressure
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts.stage4.check_gravity import (
    force_moment_residual, nominal_coordinates, read_metrics,
)
from scripts.stage4.check_verification import (
    HEADERS, cross, indexed, norm, read_rows, require_completed_static_set, sha256,
)

ROOT = Path(__file__).resolve().parents[2]
CASES = {"PT32": (1, 111., 0., 0., 0), "PG32": (2, 293., 9.81, 0., 0),
         "PP32": (3, 293., 0., 598675., 0), "PX32": (4, 293., 0., 598675., 1)}
XYZ = ("X_m", "Y_m", "Z_m")
UVW = ("UX_m", "UY_m", "UZ_m")
ROT = ("ROTX_rad", "ROTY_rad", "ROTZ_rad")
FORCE = ("FX_N", "FY_N", "FZ_N")
MOMENT = ("MX_Nm", "MY_Nm", "MZ_Nm")
AREA = math.pi*(.813**2-.79394**2)/4
FLUID_AREA = math.pi*.79394**2/4
INERTIA = math.pi*(.813**4-.79394**4)/64
MODULUS, NU, ALPHA = 213.233e9, .30, 1.4e-5
THRUST = 598675.*FLUID_AREA
KAPPA = (1.-2.*NU)*THRUST/(MODULUS*AREA)/(ALPHA*(111.-293.))
CONTRACT_SHA = "2960dc78d17c7a5c4890e8a5f269bbbfb3ec5091edd5726f0eda1e0f42661950"
COLUMNS = {
    "NodeDisplacements": HEADERS["NodeDisplacements"],
    "NodalRotations": HEADERS["NodalRotations"],
    "AnchorReactions": HEADERS["AnchorReactions"],
    "PipeEndResults": HEADERS["BeamEndResults"],
    "PipeShearTorsion": "Element,End,Node,Torque_Nm,SFy_N,SFz_N",
    "ElementMass": "Element,NodeI,NodeJ,Length_m,Mass_kg,Xc_m,Yc_m,Zc_m",
    "SectionStress": "Element,Component,Min_Pa,Max_Pa",
    "TerminalForces": "Node,Kind,FX_N,FY_N,FZ_N",
}
FAILURE = re.compile(r"\*{3}\s*(?:ERROR|FATAL)|B4_LOOP_CASE_RESULT_SET_INVALID", re.I)


def screen(name, pairs, relative, absolute):
    """Evaluate every signed observation; retain the worst tolerance ratio.

    pairs yields (location, observed, predicted). Nonfinite or empty data is
    an error, never a pass. Relative tolerance uses the prediction, not max(a,b).
    """
    if relative < 0 or absolute <= 0 or not all(map(math.isfinite, (relative, absolute))):
        raise ValueError("invalid screen tolerance")
    count, failed, worst = 0, 0, None
    for location, observed, predicted in pairs:
        if not all(map(math.isfinite, (observed, predicted))):
            raise ValueError(f"{name}: nonfinite value at {location}")
        error = abs(observed-predicted)
        limit = absolute+relative*abs(predicted)
        ratio = error/limit
        if not all(map(math.isfinite, (error, limit, ratio))):
            raise ValueError(f"{name}: nonfinite derived comparison")
        count += 1
        failed += int(error > limit)
        if worst is None or ratio > worst["tolerance_ratio"]:
            worst = dict(location=location, observed=observed, predicted=predicted,
                         absolute_error=error, limit=limit, tolerance_ratio=ratio)
    if not count:
        raise ValueError(f"{name}: empty comparison")
    return dict(name=name, samples=count, failed_samples=failed,
                relative_tolerance=relative, absolute_floor=absolute,
                worst=worst, **{"pass": failed == 0})


def field_screen(name, obtained, reference, fields, relative, absolute, scale=1., offsets=None):
    if set(obtained) != set(reference):
        raise ValueError(f"{name}: unmatched row IDs")
    offsets = offsets or {}
    return screen(name, ((f"{key}:{field}", obtained[key][field],
                          scale*reference[key][field]+offsets.get(field, 0.))
                         for key in sorted(reference) for field in fields), relative, absolute)


def terminal_reaction_screen(obtained, reference, terminal):
    if set(obtained) != set(reference):
        raise ValueError("terminal comparison: unmatched anchors")
    return screen("PX32-PP32 anchor force shift",
                  ((f"{key}:{field}", obtained[key][field]-reference[key][field],
                    -terminal[(key[0], 2)][field])
                   for key in sorted(reference) for field in FORCE), 1e-6, .1)


def pressure_balance(nodes, anchors, masses, gravity, corrections):
    """Uniform native cap pairs self-equilibrate; include extra end loads once."""
    rf, rm = force_moment_residual(nodes, anchors, masses, gravity)
    rf, rm = list(rf), list(rm)
    for node, force in corrections.items():
        moment = cross(tuple(nodes[(node,)][v] for v in XYZ), force)
        for j in range(3):
            rf[j] += force[j]
            rm[j] += moment[j]
    return tuple(rf), tuple(rm)


def load_case(folder, cid, hashes):
    tables = {}
    expected = {
        "NodeDisplacements": (("Node",), {(i,) for i in range(1, 194)}),
        "NodalRotations": (("Node",), {(i,) for i in range(1, 194)}),
        "AnchorReactions": (("Node",), {(1,), (193,)}),
        "PipeEndResults": (("Element", "End"), {(i, j) for i in range(1, 193) for j in (1, 2)}),
        "PipeShearTorsion": (("Element", "End"), {(i, j) for i in range(1, 193) for j in (1, 2)}),
        "ElementMass": (("Element",), {(i,) for i in range(1, 193)}),
        "SectionStress": (("Element", "Component"), {(i, j) for i in range(1, 193) for j in range(1, 5)}),
        "TerminalForces": (("Node", "Kind"), {(i, j) for i in (1, 193) for j in (1, 2)}),
    }
    for suffix, header in COLUMNS.items():
        path = folder/f"{cid}_{suffix}.csv"
        hashes[str(path)] = sha256(path)
        keys, ids = expected[suffix]
        tables[suffix] = indexed(read_rows(path, header), keys, ids)
    for suffix in ("Metadata", "LoadBalance"):
        path = folder/f"{cid}_{suffix}.csv"
        hashes[str(path)] = sha256(path)
        tables[suffix] = read_metrics(path)
    return tables


def pressure_predictions(internal, external=0.):
    """Signed wall thrust and free axial strain for both pressure surfaces."""
    if not all(map(math.isfinite, (internal, external))):
        raise ValueError("nonfinite pressure input")
    thrust = internal*FLUID_AREA-external*(math.pi*.813**2/4)
    lame = thrust/AREA
    strain = (1-2*NU)*lame/MODULUS
    return thrust, lame, strain, strain/(ALPHA*(111.-293.))


def inspect_case(cid, data, *, case_values=None, external_pressure=0.,
                 pressure_reference="increment"):
    """The default still checks the original, unchanged four-case contract."""
    number, temperature, g, pressure, cancel = CASES[cid] if case_values is None else case_values
    if pressure_reference not in ("increment", "absolute"):
        raise ValueError("unknown pressure reference")
    if pressure_reference == "absolute" and min(pressure, external_pressure) < 0:
        raise ValueError("negative absolute pressure")
    thrust, lame, strain, scale = pressure_predictions(pressure, external_pressure)
    meta, audit = data["Metadata"], data["LoadBalance"]
    nodes, rots = data["NodeDisplacements"], data["NodalRotations"]
    anchors, terminals = data["AnchorReactions"], data["TerminalForces"]
    checks = []

    def one(name, actual, target, absolute, relative=0.):
        checks.append(screen(name, [(name, actual, target)], relative, absolute))

    expected = dict(model=0., keyopt3=3., narc=32., maxel_m=.25, nodes=193., elements=192.,
                    anchor1=1., anchor2=193., anchors=2., tracking_node=97., Tref_K=293.,
                    T_K=temperature, alpha_per_K=ALPHA, E_Pa=MODULUS, Dout_m=.813,
                    Din_m=.79394, bar_length_m=6., section_circumferential_cells=32.,
                    section_wall_cells=5., case_number=number, element_number=288.,
                    keyopt4=2., keyopt6=0., large_deflection=0., pressure_load_stiffness=0.,
                    prestress_requested=0., internal_fluid_material=2.,
                    additional_line_mass_kg_m=0., poisson_ratio=NU,
                    numerical_free_surface_Z_m=1.,
                    head_datum_correction_Pa=455.*g, SFE_face1_input_Pa=pressure-455.*g,
                    analytic_cap_thrust_N=thrust,
                    Lame_A_Pa=lame,
                    free_pressure_strain_prediction=strain,
                    thermal_reference_strain_prediction=ALPHA*(111.-293.),
                    pressure_to_PT32_scale_prediction=scale,
                    terminal_cap_cancellation=cancel, area_analytic_m2=AREA,
                    I_analytic_m4=INERTIA, result_sets=1., result_load_step=1.,
                    result_substep=1., result_time=1., result_set_verified=1.)
    expected[f"target_internal_{pressure_reference}_pressure_Pa" if pressure_reference == "absolute"
             else "target_internal_pressure_increment_Pa"] = pressure
    expected[f"external_{pressure_reference}_pressure_Pa" if pressure_reference == "absolute"
             else "external_pressure_increment_Pa"] = external_pressure
    for key, target in expected.items():
        one(f"metadata:{key}", meta[key], target, 1e-12, 1e-12)
    # Read the raw flag for completeness only; it is not an acceptance gate.
    _ = meta["solver_cnvg_raw"]
    for key, target in dict(rho_steel_kg_m3=8000., rho_LNG_kg_m3=455., g_m_s2=g,
                            gravity_Z_m_s2=-g, reference_acceleration_Z_m_s2=g,
                            force_balance_screen=1., moment_balance_screen=1.).items():
        one(f"audit:{key}", audit[key], target, 1e-12)
    for key, target in (("area_FE_m2", AREA), ("Iyy_FE_m4", INERTIA), ("Izz_FE_m4", INERTIA)):
        if meta[key] <= 0:
            raise ValueError(f"{cid}: nonpositive {key}")
        one(f"section approximation:{key}", meta[key], target, 1e-14, .01)
    geometry = nominal_coordinates(32, .25)
    checks.append(screen("nominal coordinates", ((f"{i}:{v}", nodes[(i,)][v], x)
                         for i, point in enumerate(geometry, 1) for v, x in zip(XYZ, point)), 0., 1e-8))
    for fields, table, units in ((UVW, nodes, "m"), (ROT, rots, "rad")):
        checks.append(screen(f"fixed anchors:{units}", ((f"{k}:{v}", table[k][v], 0.)
                             for k in anchors for v in fields), 0., 1e-10))
    for suffix in ("PipeEndResults", "PipeShearTorsion"):
        if any(row["Node"] != i+j-1 for (i, j), row in data[suffix].items()):
            raise ValueError(f"{cid}: {suffix} connectivity mismatch")
    for key, row in data["SectionStress"].items():
        if row["Min_Pa"] > row["Max_Pa"] or (key[1] == 4 and row["Min_Pa"] < 0):
            raise ValueError(f"{cid}: invalid section-stress extrema at {key}")
    masses, mass_pairs, length_pairs, centre_pairs = [], [], [], []
    line_mass = 8000.*meta["area_FE_m2"]+455.*FLUID_AREA
    for i in range(1, 193):
        row = data["ElementMass"][(i,)]
        if row["NodeI"] != i or row["NodeJ"] != i+1:
            raise ValueError(f"{cid}: mass connectivity mismatch")
        a, b = nodes[(i,)], nodes[(i+1,)]
        length = norm(tuple(b[v]-a[v] for v in XYZ))
        if length <= 0:
            raise ValueError("zero-length element")
        centre = tuple((a[v]+b[v])/2 for v in XYZ)
        mass = line_mass*length
        masses.append((mass, centre))
        mass_pairs.append((i, row["Mass_kg"], mass))
        length_pairs.append((i, row["Length_m"], length))
        centre_pairs.extend((f"{i}:{v}", row[v], x) for v, x in zip(("Xc_m", "Yc_m", "Zc_m"), centre))
    checks.extend([screen("chord masses", mass_pairs, 0., 1e-5),
                   screen("chord lengths", length_pairs, 0., 1e-8),
                   screen("chord centres", centre_pairs, 0., 1e-8)])
    tangents = {}
    for node, left, right, label in ((1, 1, 2, "start"), (193, 192, 193, "end")):
        direction = tuple(nodes[(right,)][v]-nodes[(left,)][v] for v in XYZ)
        tangent = tuple(x/norm(direction) for x in direction)
        tangents[node] = tangent
        for v, x in zip("XYZ", tangent):
            one(f"terminal tangent:{node}:{v}", meta[f"{label}_chord_tangent_{v}"], x, 1e-8)
    corrections = {}
    for node, native_sign in ((1, -1.), (193, 1.)):
        native = tuple(native_sign*thrust*x for x in tangents[node])
        corrections[node] = tuple(-cancel*x for x in native)
        for j, field in enumerate(FORCE):
            one(f"terminal native:{node}:{field}", terminals[(node, 1)][field], native[j], .01)
            one(f"terminal correction:{node}:{field}", terminals[(node, 2)][field], corrections[node][j], .01)
    rf, rm = pressure_balance(nodes, anchors, masses, g, corrections)
    weight = g*sum(m for m, _ in masses)
    ftol, mtol = 1.+1e-6*(weight+2*abs(thrust)), 1.+1e-6*(weight+2*abs(thrust))*9.6
    one("independent force equilibrium", norm(rf), 0., ftol)
    one("independent moment equilibrium", norm(rm), 0., mtol)
    total_mass = sum(m for m, _ in masses)
    centre_mass = tuple(sum(m*r[j] for m, r in masses)/total_mass for j in range(3))
    gravity_moment = tuple(sum(cross(r, (0., 0., -g*m))[j] for m, r in masses) for j in range(3))
    correction_force = tuple(sum(f[j] for f in corrections.values()) for j in range(3))
    correction_moment = tuple(sum(cross(tuple(nodes[(node,)][v] for v in XYZ), f)[j]
                                  for node, f in corrections.items()) for j in range(3))
    reaction_force = tuple(sum(row[v] for row in anchors.values()) for v in FORCE)
    reaction_moment = tuple(sum(row[MOMENT[j]]+cross(tuple(nodes[k][v] for v in XYZ),
                            tuple(row[v] for v in FORCE))[j] for k, row in anchors.items()) for j in range(3))
    for j, axis in enumerate("XYZ"):
        for key, value, floor in (
            (f"cg_{axis}_m", centre_mass[j], 1e-8),
            (f"extra_terminal_F{axis}_N", correction_force[j], .01),
            (f"extra_terminal_M{axis}_about_origin_Nm", correction_moment[j], .1),
            (f"reaction_sum_F{axis}_N", reaction_force[j], .001),
            (f"reaction_M{axis}_about_origin_Nm", reaction_moment[j], .01),
            (f"force_residual_{axis}_N", rf[j], .001),
            (f"moment_residual_{axis}_Nm", rm[j], .01),
        ):
            one(f"audit consistency:{key}", audit[key], value, floor)
    for key, value, floor in (
        ("predicted_mass_FE_kg", total_mass, 1e-4),
        ("steel_line_mass_FE_kg_m", 8000.*meta["area_FE_m2"], 1e-8),
        ("LNG_line_mass_kg_m", 455.*FLUID_AREA, 1e-8),
        ("total_line_mass_FE_kg_m", line_mass, 1e-8),
        ("chord_length_sum_m", sum(row[2] for row in length_pairs), 1e-7),
        ("chord_length_formula_m", 16.+8*32*1.4*math.sin(math.pi/128), 1e-10),
        ("ideal_arc_length_m", 16.+2*math.pi*1.4, 1e-10),
        ("ideal_arc_mass_kg", (16.+2*math.pi*1.4)*(8000.*AREA+455.*FLUID_AREA), 1e-7),
        ("gravity_MX_about_origin_Nm", gravity_moment[0], .01),
        ("gravity_MY_about_origin_Nm", gravity_moment[1], .01),
        ("force_reference_scale_N", weight+2*abs(thrust), .001),
        ("weight_magnitude_N", weight, 1e-3),
        ("force_tolerance_N", ftol, 1e-8), ("moment_tolerance_Nm", mtol, 1e-7),
        ("force_residual_norm_N", norm(rf), 1e-3),
        ("moment_residual_norm_Nm", norm(rm), 1e-2),
        ("top_node_UZ_m", nodes[(97,)]["UZ_m"], 1e-10),
    ):
        one(f"audit consistency:{key}", audit[key], value, floor)
    if cid == "PG32":
        checks.extend([
            screen("gravity-only UX/UY", ((f"{k}:{v}", row[v], 0.) for k, row in nodes.items() for v in UVW[:2]), 0., 1e-8),
            screen("gravity-only ROTZ", ((str(k), row["ROTZ_rad"], 0.) for k, row in rots.items()), 0., 1e-8),
            screen("gravity-only anchor FX/FY", ((f"{k}:{v}", row[v], 0.) for k, row in anchors.items() for v in FORCE[:2]), 0., 1.),
            screen("gravity-only anchor MZ", ((str(k), row["MZ_Nm"], 0.) for k, row in anchors.items()), 0., 1.),
        ])
    recovery = []
    for key, row in data["PipeEndResults"].items():
        bending = .813/2*math.hypot(row["My_Nm"], row["Mz_Nm"])/INERTIA
        recovery.extend([(f"{key}:min", row["Sigma_min_Pa"], row["N_N"]/AREA-bending),
                         (f"{key}:max", row["Sigma_max_Pa"], row["N_N"]/AREA+bending)])
    checks.append(screen("nominal stress reconstruction", recovery, 1e-8, 1.))
    return checks


def qois(data):
    nodes, anchors = data["NodeDisplacements"], data["AnchorReactions"]
    result = dict(top_uy_m=nodes[(97,)]["UY_m"], top_uz_m=nodes[(97,)]["UZ_m"],
                  nodal_umax_m=max(norm(tuple(row[v] for v in UVW)) for row in nodes.values()),
                  left_fx_N=anchors[(1,)]["FX_N"], left_mz_Nm=anchors[(1,)]["MZ_Nm"],
                  left_mx_Nm=anchors[(1,)]["MX_Nm"], left_my_Nm=anchors[(1,)]["MY_Nm"],
                  nominal_stress_Pa=max(abs(row[v]) for row in data["PipeEndResults"].values()
                                       for v in ("Sigma_min_Pa", "Sigma_max_Pa")))
    if "PipeShearTorsion" in data:
        result["torque_Nm"] = max(abs(row["Torque_Nm"]) for row in data["PipeShearTorsion"].values())
    return result


def reference_data(folder, cid, hashes):
    aliases = {"NodeDisplacements": "NodeDisplacements", "AnchorReactions": "AnchorReactions",
               "PipeEndResults": "BeamEndResults"}
    if cid == "G32":
        aliases["PipeShearTorsion"] = "BeamShearTorsion"
    result = {}
    for kind, suffix in aliases.items():
        path = folder/f"{cid}_{suffix}.csv"
        hashes[str(path)] = sha256(path)
        keys = ("Element", "End") if kind.startswith("Pipe") else ("Node",)
        ids = ({(i, j) for i in range(1, 193) for j in (1, 2)} if kind.startswith("Pipe")
               else {(1,), (193,)} if kind == "AnchorReactions" else {(i,) for i in range(1, 194)})
        result[kind] = indexed(read_rows(path, COLUMNS[kind]), keys, ids)
    return result


def compare_cases(cases, c32, g32):
    checks = []
    for candidate, reference, quantities in (
        ("PT32", c32, {"top_uy_m": 1e-8, "nodal_umax_m": 1e-8, "left_fx_N": 1., "left_mz_Nm": 1., "nominal_stress_Pa": 1000.}),
        ("PG32", g32, {"top_uz_m": 1e-8, "nodal_umax_m": 1e-8, "left_mx_Nm": 1., "left_my_Nm": 1., "torque_Nm": 1., "nominal_stress_Pa": 1000.}),
    ):
        a, b = qois(cases[candidate]), qois(reference)
        checks.append(field_screen(f"{candidate}: reference coordinates", cases[candidate]["NodeDisplacements"],
                                   reference["NodeDisplacements"], XYZ, 0., 1e-8))
        for quantity, floor in quantities.items():
            checks.append(screen(f"{candidate}: {quantity}", [(quantity, a[quantity], b[quantity])], .01, floor))
    pt, pp, px = (cases[c] for c in ("PT32", "PP32", "PX32"))
    for cid in ("PG32", "PP32", "PX32"):
        checks.append(field_screen(f"{cid}: common coordinates", cases[cid]["NodeDisplacements"], pt["NodeDisplacements"], XYZ, 0., 1e-8))
    for table, fields, floor in (
        ("NodeDisplacements", UVW, 1e-8), ("NodalRotations", ROT, 1e-8),
        ("AnchorReactions", FORCE, 1.), ("AnchorReactions", MOMENT, 1.),
        ("PipeEndResults", ("N_N", "My_Nm", "Mz_Nm"), 1.),
        ("PipeShearTorsion", ("Torque_Nm", "SFy_N", "SFz_N"), 1.),
    ):
        offsets = {"N_N": THRUST} if table == "PipeEndResults" else {}
        checks.append(field_screen(f"pressure/thermal:{table}:{fields[0]}", pp[table], pt[table],
                                   fields, .001, floor, KAPPA, offsets))
    for table, fields, floor in (
        ("NodeDisplacements", UVW, 1e-10), ("NodalRotations", ROT, 1e-10),
        ("PipeEndResults", ("N_N", "My_Nm", "Mz_Nm"), .1),
        ("PipeShearTorsion", ("Torque_Nm", "SFy_N", "SFz_N"), .1),
        ("SectionStress", ("Min_Pa", "Max_Pa"), 10.),
        ("AnchorReactions", MOMENT, .1),
    ):
        checks.append(field_screen(f"terminal convention:{table}", px[table], pp[table], fields, 1e-6, floor))
    checks.append(terminal_reaction_screen(px["AnchorReactions"], pp["AnchorReactions"], px["TerminalForces"]))
    return checks


def inspect_logs(folder, cid, meta, hashes, *, marker_prefix="B4_LOOP_CASE"):
    path = folder/f"{cid}_solver.out"
    result = dict(completion_verified=False, errors=[], warnings=[], missing=[], error_files=[])
    errfiles = sorted(folder.glob(f"{cid}*.err"))
    if not path.is_file():
        result["missing"].append(path.name)
    else:
        hashes[str(path)] = sha256(path)
        content = path.read_text(errors="replace")
        try:
            if FAILURE.search(content) or marker_prefix+"_RESULT_SET_INVALID" in content:
                raise ValueError("solver error or invalid-result marker")
            require_completed_static_set(content, meta)
            if marker_prefix+"_EXPORTS_COMPLETE_REVIEW_CHECKS" not in {line.strip() for line in content.splitlines()}:
                raise ValueError("case export completion marker absent")
            releases = sorted(set(re.findall(r"RELEASE\s+(20\d{2}\s+R\d+)", content)))
            result.update(completion_verified=True, solver_releases=releases)
            if not releases:
                # /OUTPUT may start after the release banner. Keep provenance
                # incomplete without reclassifying a completed solve as failed.
                result["missing"].append("solver release banner (version unconfirmed)")
        except ValueError as exc:
            result["errors"].append(str(exc))
        if re.search(r"\*{3}\s*WARNING", content, re.I):
            result["warnings"].append(f"{path.name}: warning requires review")
    for error_file in errfiles:
        hashes[str(error_file)] = sha256(error_file)
        content = error_file.read_text(errors="replace")
        result["error_files"].append(error_file.name)
        if FAILURE.search(content):
            result["errors"].append(f"failure marker in {error_file.name}")
        if re.search(r"\*{3}\s*WARNING", content, re.I):
            result["warnings"].append(f"{error_file.name}: warning requires review")
    if not errfiles:
        result["missing"].append(f"{cid}*.err (coverage unconfirmed)")
    return result


def disposition(numerical_pass, logs):
    if not numerical_pass:
        return "incomplete_or_numerical_review_required"
    if any(item["errors"] for item in logs.values()):
        return "numerical_screens_pass_solver_log_failure"
    if len(logs) != 4 or not all(item["completion_verified"] for item in logs.values()):
        return "numerical_screens_pass_solver_logs_pending"
    return "numerical_screens_pass_review_pending"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, default=ROOT/"results/selected/stage4/loop-pressure-01")
    parser.add_argument("--logs-dir", type=Path, help="defaults to --run-dir; may be supplied later")
    parser.add_argument("--c32-dir", type=Path, default=ROOT/"results/selected/stage4/verification-02-partial")
    parser.add_argument("--g32-dir", type=Path, default=ROOT/"results/selected/stage4/gravity-01")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    cases, case_reports, hashes, logs, errors, comparisons = {}, {}, {}, {}, [], []
    contract = ROOT/"models/ansys/loop-pressure/cases.json"
    try:
        hashes[str(contract)] = sha256(contract)
        if hashes[str(contract)] != CONTRACT_SHA:
            raise ValueError("case contract changed; review checker and contract together")
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    for cid in CASES:
        try:
            data = load_case(args.run_dir, cid, hashes)
            cases[cid] = data
            checks = inspect_case(cid, data)
            case_reports[cid] = dict(checks=checks, qoi=qois(data), errors=[],
                                      screens_pass=all(row["pass"] for row in checks))
            logs[cid] = inspect_logs(args.logs_dir or args.run_dir, cid, data["Metadata"], hashes)
        except (OSError, ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as exc:
            case_reports[cid] = dict(checks=[], errors=[str(exc)], screens_pass=False)
    try:
        c32 = reference_data(args.c32_dir, "C32", hashes)
        g32 = reference_data(args.g32_dir, "G32", hashes)
        comparisons = compare_cases(cases, c32, g32)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as exc:
        errors.append(f"paired comparison unavailable: {exc}")
    numerical = (not errors and len(case_reports) == 4 and bool(comparisons)
                 and all(row["screens_pass"] for row in case_reports.values())
                 and all(row["pass"] for row in comparisons))
    source_hashes = {str(p.relative_to(ROOT)): sha256(p) for p in (
        Path(__file__).resolve(), ROOT/"scripts/stage4/check_gravity.py",
        ROOT/"scripts/stage4/check_verification.py",
        ROOT/"models/ansys/loop-pressure/run_loop_pressure.mac",
        ROOT/"models/ansys/loop-pressure/b4_loop_case.mac")}
    execution_inputs = {}
    for name in ("run_loop_pressure.mac", "b4_loop_case.mac", "cases.json", "source_commit.txt", "source_sha256.txt"):
        path = args.run_dir/name
        if path.is_file():
            execution_inputs[name] = sha256(path)
    report = dict(created_utc=now.isoformat(), status=disposition(numerical, logs),
                  numerical_screens_pass=numerical, python_version=sys.version,
                  cases=case_reports, comparisons=comparisons, solver_logs=logs,
                  errors=errors, input_sha256=hashes, reviewer_source_sha256=source_hashes,
                  supplied_execution_input_sha256=execution_inputs,
                  predictions=dict(cap_thrust_N=THRUST, pressure_thermal_scale=KAPPA),
                  scope="owner-local exported-data check; no solver launched",
                  limitations=[
                      "Solver transcripts are associated by filename; native database/result identity is not established.",
                      "Repository source hashes are not proof of execution-time input identity.",
                      "Missing error files are recorded, not inferred clean; warnings require human review.",
                      "CSV numerical screens do not establish physical pressure profile, terminal traction or bend ovalisation.",
                      "Extrema are sampled; no dynamic, pressure-mesh, prestress or code-compliance acceptance follows.",
                  ])
    output = args.output or ROOT/"runs/stage4/loop-pressure-review"/f"loop_pressure_report_{now.strftime('%Y%m%dT%H%M%S%f')}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print(report["status"])
    for cid, item in case_reports.items():
        print(f"{cid}: {'CSV screens pass' if item['screens_pass'] else 'review required'}")
        for error in item["errors"]:
            print(f"  ERROR {error}")
        for check in item["checks"]:
            if not check["pass"]:
                print(f"  FAIL {check['name']}: {check['failed_samples']} samples; worst {check['worst']}")
    for check in comparisons:
        print(f"{'PASS' if check['pass'] else 'FAIL'} {check['name']}: worst {check['worst']['tolerance_ratio']:.6g} of tolerance")
    for cid, item in logs.items():
        for message in item["errors"]+item["warnings"]+item["missing"]:
            print(f"{cid} LOG REVIEW: {message}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"Report: {output}")
    return 0 if numerical and not any(item["errors"] for item in logs.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
