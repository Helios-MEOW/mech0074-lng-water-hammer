"""Owner-run modal classification and shape-matched mesh review; no solver."""
from __future__ import annotations

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

from scripts.stage4.check_gravity import read_metrics
from scripts.stage4.check_verification import indexed, read_rows, sha256, norm

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT/"models/ansys/dynamics"
CONTRACT_SHA = "57b029df8caad40cdafbe39191811c51033236e8916c0174b3654936d5d746f5"
FIELDS = ("UX_eig", "UY_eig", "UZ_eig")


def weights(nodes):
    ids = sorted(nodes)
    result = {i:0. for i in ids}
    for i,j in zip(ids,ids[1:]):
        length = norm(tuple(nodes[j][v]-nodes[i][v] for v in ("X_m","Y_m","Z_m")))
        if length <= 0:
            raise ValueError("zero-length centreline chord")
        result[i] += length/2
        result[j] += length/2
    return result


def translation_xy_fraction(shape, w):
    sums = [sum(w[i]*shape[i][v]**2 for i in w) for v in FIELDS]
    total = sum(sums)
    return (sums[0]+sums[1])/total if total > 1e-30 else None


def weighted_mac(a, b, w):
    if set(a) != set(b) or set(a) != set(w):
        raise ValueError("MAC locations differ")
    dot = sum(w[i]*a[i][v]*b[i][v] for i in w for v in FIELDS)
    aa = sum(w[i]*a[i][v]**2 for i in w for v in FIELDS)
    bb = sum(w[i]*b[i][v]**2 for i in w for v in FIELDS)
    if aa <= 0 or bb <= 0:
        raise ValueError("MAC requires nonzero translation shapes")
    return min(1., max(0., dot*dot/(aa*bb)))


def load_model(folder, cid, spec, nmodes, hashes):
    def table(suffix, header, keys, ids):
        p=folder/f"{cid}M_{suffix}.csv";hashes[str(p)]=sha256(p)
        return indexed(read_rows(p,header),keys,ids)
    n=spec["nodes"]; ids={(i,) for i in range(1,n+1)}
    nodes0=table("Nodes","Node,X_m,Y_m,Z_m,Local_arc_s_m,Local_chord_s_m",("Node",),ids)
    nodes={i[0]:row for i,row in nodes0.items()}
    modes={(i,) for i in range(1,nmodes+1)}
    freq0=table("Frequencies","Mode,Frequency_Hz",("Mode",),modes)
    freq={i[0]:row["Frequency_Hz"] for i,row in freq0.items()}
    if any(f<=0 for f in freq.values()) or any(freq[i+1]<freq[i]*(1-1e-10) for i in range(1,nmodes)):
        raise ValueError(f"{cid}: nonpositive or unordered frequencies")
    pairs={(m,i) for m in range(1,nmodes+1) for i in range(1,n+1)}
    trans=table("ModeTranslations","Mode,Node,UX_eig,UY_eig,UZ_eig",("Mode","Node"),pairs)
    rot=table("ModeRotations","Mode,Node,ROTX_eig,ROTY_eig,ROTZ_eig",("Mode","Node"),pairs)
    for data,fields in ((trans,FIELDS),(rot,("ROTX_eig","ROTY_eig","ROTZ_eig"))):
        if any(abs(data[(m,i)][v])>1e-10 for m in range(1,nmodes+1) for i in (1,n) for v in fields):
            raise ValueError(f"{cid}: nonzero fixed-anchor modal displacement")
    shape={m:{i:trans[(m,i)] for i in range(1,n+1)} for m in range(1,nmodes+1)}
    bends=table("Bends","Bend,Node,Local_arc_s_m",("Bend",),{(i,) for i in range(1,5)})
    for row in bends.values():
        node=int(row["Node"])
        if row["Node"] != node or node not in nodes or abs(row["Local_arc_s_m"]-nodes[node]["Local_arc_s_m"])>1e-7:
            raise ValueError(f"{cid}: bend station/node mismatch")
    p=folder/f"{cid}M_Metadata.csv";hashes[str(p)]=sha256(p);meta=read_metrics(p)
    expected=dict(requested_modes=nmodes,result_sets=nmodes,explicit_nodes=n,elements=spec["elements"],
        quarter_bend_chords=spec["narc"],max_straight_element_m=spec["maxel_m"],leg_straight_m=spec["leg_m"],
        top_straight_m=4.,bend_radius_m=1.4,E_Pa=213.233e9,prestress_requested=0.,pressure_load_stiffness=0.,
        lumped_mass=0.,mass_normalization_requested=1.,keyopt3=3.,keyopt4=2.,wetting_frame_acceleration_Z_m_s2=9.81)
    if any(not math.isclose(meta[k],v,rel_tol=1e-12,abs_tol=1e-12) for k,v in expected.items()):
        raise ValueError(f"{cid}: metadata differs from contract")
    w=weights(nodes)
    classified=[dict(mode=m,frequency_Hz=freq[m],xy_fraction=translation_xy_fraction(shape[m],w)) for m in range(1,nmodes+1)]
    in_plane=[x for x in classified if x["xy_fraction"] is not None and x["xy_fraction"]>=.8]
    if len(in_plane)<6:
        raise ValueError(f"{cid}: fewer than six predominantly in-plane modes extracted")
    return dict(nodes=nodes,shapes=shape,frequencies=freq,weights=w,classification=classified,
                first_six_in_plane=in_plane[:6],metadata=meta)


def match_refinement(coarse, fine, limits):
    mapping={}
    for i,row in coarse["nodes"].items():
        matches=[j for j,r in fine["nodes"].items() if all(abs(row[v]-r[v])<=1e-8 for v in ("X_m","Y_m","Z_m"))]
        if len(matches)!=1:
            raise ValueError("coarse/fine geometry correspondence is not unique")
        mapping[i]=matches[0]
    candidates=[]
    for c in coarse["first_six_in_plane"]:
        scores=[]
        for f in fine["classification"]:
            if f["xy_fraction"] is None or f["xy_fraction"]<.8:
                continue
            b={i:fine["shapes"][f["mode"]][j] for i,j in mapping.items()}
            scores.append((weighted_mac(coarse["shapes"][c["mode"]],b,coarse["weights"]),f["mode"]))
        scores.sort(reverse=True)
        score,m=scores[0]
        gap=score-scores[1][0] if len(scores)>1 else 1.
        f0=c["frequency_Hz"];f1=fine["frequencies"][m]
        change=abs(f1-f0)/abs(f0)
        candidates.append(dict(coarse_mode=c["mode"],fine_mode=m,coarse_Hz=f0,fine_Hz=f1,
            MAC=score,MAC_gap=gap,relative_frequency_change=change,
            passed=score>=limits["length_weighted_translation_MAC_minimum"] and
                   gap>=limits["ambiguous_MAC_gap"] and change<=limits["frequency_relative_limit"]))
    if len({x["fine_mode"] for x in candidates})!=len(candidates):
        for x in candidates:x["passed"]=False
    return candidates


def inspect_log(path, marker, hashes):
    if not path.is_file():return dict(completion=False,errors=[],warnings=[],missing=True)
    hashes[str(path)]=sha256(path);text=path.read_text(errors="replace")
    errors=re.findall(r"^.*(?:\*{3}\s*(?:ERROR|FATAL)|B4_\w*INVALID|B4_DYNAMIC_COLD_FAILED).*$",text,re.M)
    warnings=re.findall(r"^.*\*{3}\s*WARNING.*$",text,re.M)
    return dict(completion=marker in {s.strip() for s in text.splitlines()},errors=errors,warnings=warnings,missing=False)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--run-dir",required=True,type=Path)
    args=p.parse_args();hashes={};models={};reports={};logs={};errors=[];paired=[]
    try:
        path=SOURCES/"cases.json";hashes[str(path)]=sha256(path)
        if hashes[str(path)]!=CONTRACT_SHA:raise ValueError("modal contract changed")
        contract=json.loads(path.read_text())
        for name,h in contract["input_sha256"].items():
            if sha256(SOURCES/name)!=h:raise ValueError(f"prepared source changed: {name}")
            supplied=args.run_dir/name
            if supplied.is_file() and sha256(supplied)!=h:raise ValueError(f"run source changed: {name}")
        for cid,spec in contract["models"].items():
            data=load_model(args.run_dir,cid,spec,contract["modes"],hashes);models[cid]=data
            balance_path=args.run_dir/f"{cid}C_LoadBalance.csv";hashes[str(balance_path)]=sha256(balance_path)
            balance=read_metrics(balance_path)
            if balance["force_balance_screen"]!=1 or balance["moment_balance_screen"]!=1:
                raise ValueError(f"{cid}: exported cold balance flag failed")
            reports[cid]=dict(first_six_in_plane=data["first_six_in_plane"],classification=data["classification"],
                modal_metadata=data["metadata"],cold_balance_reported_pass=True)
            for suffix,marker in (("C","B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS"),("M","B4_MODAL_EXPORTS_COMPLETE_REVIEW_CHECKS")):
                logs[cid+suffix]=inspect_log(args.run_dir/f"{cid}{suffix}_solver.out",marker,hashes)
        paired=match_refinement(models["D32"],models["D64"],contract["mesh_screen"])
    except (OSError,ValueError,KeyError,TypeError,IndexError,OverflowError,ZeroDivisionError) as exc:
        errors.append(str(exc))
    numerical=not errors and len(reports)==3 and len(paired)==6 and all(x["passed"] for x in paired)
    logpass=len(logs)==6 and all(x["completion"] and not x["errors"] for x in logs.values())
    status=("modal_numerical_screens_pass_review_pending" if numerical and logpass else
            "modal_numerical_screens_pass_logs_pending" if numerical else "modal_review_required")
    now=datetime.now(timezone.utc)
    report=dict(created_utc=now.isoformat(),status=status,numerical_screens_pass=numerical,models=reports,
        mesh_comparison=paired,solver_logs=logs,errors=errors,input_sha256=hashes,
        reviewer_source_sha256=sha256(Path(__file__)),
        limitations=["Normalization is solver-requested, not independently audited from the full mass matrix.",
            "MAC is length-weighted nodal translation correlation; ambiguous/degenerate matches require review.",
            "Cold balance flags are read here, not independently reconstructed for these new geometries.",
            "The modal basis excludes prestress and does not establish a transient response.",
            "Secondary files and full cold-state review remain separate."])
    output=ROOT/"runs/stage4/modal-review"/f"modal_report_{now.strftime('%Y%m%dT%H%M%S%f')}.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x") as stream:stream.write(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(status)
    for cid,item in reports.items():
        print(cid+" first six in-plane: "+", ".join(f"mode {x['mode']}: {x['frequency_Hz']:.6g} Hz" for x in item["first_six_in_plane"]))
    for row in paired:print(f"D32 mode {row['coarse_mode']} -> D64 mode {row['fine_mode']}: MAC {row['MAC']:.6f}, frequency change {100*row['relative_frequency_change']:.6g}%: {'PASS' if row['passed'] else 'REVIEW'}")
    for e in errors:print("ERROR "+e)
    for cid,item in logs.items():
        if item["errors"] or item["warnings"] or not item["completion"]:print(f"{cid}: log review required")
    print(f"Report: {output}")
    return 0 if numerical and logpass else 1


if __name__=="__main__":raise SystemExit(main())
