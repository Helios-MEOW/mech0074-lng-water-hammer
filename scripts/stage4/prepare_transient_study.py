"""Owner-local modal preflight, illustrative pressure histories and native transient batch."""
from __future__ import annotations
import argparse
import csv
import json
import math
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from scripts.stage4 import check_modal_handoff as modal
from scripts.stage4.check_gravity import read_metrics
from scripts.stage4.check_verification import sha256
from scripts.stage4.transient_inputs import moc, bend_geometry, rayleigh, uniform_load_balance

ROOT=Path(__file__).resolve().parents[2]
NATIVE=ROOT/'models/ansys/transient'
NETWORK=ROOT/'configs/stage4/illustrative-network.json'
AREA=math.pi*.79394**2/4
TINIT=.001


def write_json(path,value):
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def write_csv(path,header,rows):
    with path.open('w',newline='',encoding='utf-8') as stream:
        w=csv.writer(stream);w.writerow(header)
        for row in rows:w.writerow([f'{x:.14e}' if isinstance(x,float) else x for x in row])


def preflight(folder):
    hashes={};repairs=[];models={};logs={}
    current=modal.SOURCES/'cases.json'
    if sha256(current)!=modal.CONTRACT_SHA:raise ValueError('current modal contract changed')
    for name,h in json.loads(current.read_text())['input_sha256'].items():
        if sha256(modal.SOURCES/name)!=h:raise ValueError(f'modal source changed: {name}')
    run_contract=folder/'cases.json';contract_sha=sha256(run_contract)
    if contract_sha not in (modal.CONTRACT_SHA,modal.LEGACY_CONTRACT_SHA):
        raise ValueError('unsupported modal-run contract')
    legacy=contract_sha==modal.LEGACY_CONTRACT_SHA
    contract=json.loads(run_contract.read_text());hashes[str(run_contract)]=contract_sha
    for name,h in contract['input_sha256'].items():
        p=folder/name;hashes[str(p)]=sha256(p)
        if hashes[str(p)]!=h:raise ValueError(f'modal run input changed: {name}')
    for cid,spec in contract['models'].items():
        models[cid]=modal.load_model(folder,cid,spec,contract['modes'],hashes,legacy,repairs)
        p=folder/f'{cid}C_LoadBalance.csv';hashes[str(p)]=sha256(p)
        b=read_metrics(p)
        if b['force_balance_screen']!=1 or b['moment_balance_screen']!=1:
            raise ValueError(f'{cid}: exported cold balance flags failed')
        for suffix,marker in [('C','B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS'),
                              ('M','B4_MODAL_EXPORTS_COMPLETE_REVIEW_CHECKS')]:
            item=modal.inspect_log(folder/f'{cid}{suffix}_solver.out',marker,hashes)
            logs[cid+suffix]=item
            if not item['completion'] or item['errors'] or item['warnings']:
                raise ValueError(f'{cid}{suffix}: modal preflight requires clean completed case logs')
    paired=modal.match_refinement(models['D32'],models['D64'],contract['mesh_screen'])
    report=dict(status='pass' if all(x['passed'] for x in paired) else 'modal_mesh_review_required',
        mesh_comparison=paired,models={k:dict(first_six_in_plane=v['first_six_in_plane'],
        classification=v['classification']) for k,v in models.items()},input_sha256=hashes,
        documented_export_recoveries=repairs,solver_logs=logs,
        cold_balance_scope='exported flags read, not an independent balance reconstruction',
        normalization_scope='solver-requested mass normalization; full mass matrix not independently audited')
    return models,contract,report


def case_specs(long_case=None):
    base=dict(model='D32',cells=400,closure_s=.02,dt_s=.0005,zeta=.01,duration_s=1.,zero=False)
    settings=[('Z0',dict(zero=True,duration_s=.1)),('B32',{}),('M64',dict(model='D64')),
      ('H800',dict(cells=800)),('T250',dict(dt_s=.00025)),('D005',dict(zeta=.005)),
      ('D020',dict(zeta=.02)),('S200',dict(closure_s=.2)),('L8',dict(model='L832'))]
    result=[dict(base,case_id=cid,**change) for cid,change in settings]
    if long_case:
        selected=next(c for c in result if c['case_id']==long_case)
        # Long record remains a declared numerical illustration; choice is not auto-optimised.
        result=[result[0],dict(selected,case_id=long_case+'L',duration_s=5.,cells=800,dt_s=.00025)]
    return result


def write_case(folder,case,spec,model,damping_model,network,hydraulic):
    cid=case['case_id'];runid=cid+'T';bends=bend_geometry(spec,network)
    f=damping_model['first_six_in_plane']
    alpha,beta=rayleigh(case['zeta'],f[0]['frequency_Hz'],f[5]['frequency_Hz'])
    times=hydraulic['time_s'];p=hydraulic['pressure_increment_Pa'];factor=0. if case['zero'] else 1.
    table_lines=['! Time-indexed incremental forces; no pressure-SFE increment.',
        '! TABLE expressions interpolate by physical coordinate; raw checks use ARRAY copies.',
        '*DIM,BNODE,ARRAY,4','*DIM,TCHK,ARRAY,NHYD','*DIM,FCHK,ARRAY,NHYD','TABLE_OK = 1']
    for b in bends:
        ib=b['bend'];node=b['node'];table_lines.append(f'BNODE({ib}) = {node}')
        for axis,index in [('X',0),('Y',1)]:
            tab=f'F{ib}{axis}';filename=f'{runid}_B{ib}{axis}'
            force=[factor*AREA*row[ib-1]*b['direction'][index] for row in p]
            write_csv(folder/(filename+'.csv'),['Solver_time_s','Force_N'],zip((t+TINIT for t in times),force))
            table_lines.extend([f'*DIM,{tab},TABLE,NHYD,1,1,TIME',f'*TREAD,{tab},{filename},csv,,1',
                '*VLEN,NHYD',f'*VFUN,TCHK(1),COPY,{tab}(1,0)',
                '*VLEN,NHYD',f'*VFUN,FCHK(1),COPY,{tab}(1,1)'])
            # VFUN reads stored vector entries; scalar TABLE expressions instead interpolate.
            # Check raw time/force columns and evaluate the table at a physical time.
            for j in sorted({0,len(times)//3,len(times)-1}):
                table_lines.extend([f'*IF,ABS(TCHK({j+1})-{times[j]+TINIT:.14e}),GT,1E-10,THEN',
                    '  TABLE_OK = 0','*ENDIF',
                    f'*IF,ABS(FCHK({j+1})-({force[j]:.14e})),GT,1E-5,THEN','  TABLE_OK = 0','*ENDIF',
                    f'TQ = {times[j]+TINIT:.14e}',f'FQ = {tab}(TQ)',
                    f'*IF,ABS(FQ-({force[j]:.14e})),GT,1E-5,THEN','  TABLE_OK = 0','*ENDIF'])
            table_lines.append(f'F,{node},F{axis},%{tab}%')
    (folder/f'{runid}_tables.mac').write_text('\n'.join(table_lines)+'\n')
    steps=round(case['duration_s']/case['dt_s'])
    if not math.isclose(steps*case['dt_s'],case['duration_s'],abs_tol=1e-12):
        raise ValueError('duration must be an integer number of structural steps')
    script=f'''FINISH
/CLEAR,NOSTART
CASEID = '{cid}C'
RUNID = '{runid}'
CASENUM = 20
NARC = {spec['narc']}
MAXEL = {spec['maxel_m']}
LVERT = {spec['leg_m']}
WTOP = 4
TCOLD = 111
GRAV = 9.81
PTARG = {network['initial_internal_absolute_pressure_Pa']}
POUT = {network['external_absolute_pressure_Pa']}
CUTMODE = 0
NSTEPS = {steps}
DTSTRUCT = {case['dt_s']}
TEND = {case['duration_s']}
NHYD = {len(times)}
RAYALPHA = {alpha:.14e}
RAYBETA = {beta:.14e}
ZERORUN = {int(case['zero'])}
ZERO_OK = 0
/INPUT,b4_dynamic_cold,mac
*IF,RESOK,EQ,1,THEN
  /INPUT,b4_full_transient,mac
*ELSE
  /COM,B4_TRANSIENT_COLD_RESULT_INVALID
*ENDIF
'''
    (folder/f'run_{cid}.mac').write_text(script)
    write_csv(folder/f'{runid}_Pressure.csv',['Time_s','B1_increment_Pa','B2_increment_Pa','B3_increment_Pa','B4_increment_Pa','Valve_increment_Pa'],
        ((t,*row,pressure) for t,row,pressure in zip(times,p,hydraulic['valve_increment_Pa'])))
    modes=model['first_six_in_plane']
    # Generalized force uses signed mass-normalized translations at actual bend nodes.
    def forcing_rows():
        for t,pressures in zip(times,p):
            out=[]
            for mode in modes:
                shape=model['shapes'][mode['mode']]
                out.append(sum(factor*AREA*pressures[j]*sum(shape[b['node']][v]*b['direction'][a]
                    for a,v in enumerate(modal.FIELDS)) for j,b in enumerate(bends)))
            yield (t,*out)
    write_csv(folder/f'{runid}_ModalForcing.csv',['Time_s']+[f"Q_mode_{m['mode']}_N_per_sqrt_kg" for m in modes],forcing_rows())
    damping=[dict(mode=m['mode'],frequency_Hz=m['frequency_Hz'],
        zeta=alpha/(4*math.pi*m['frequency_Hz'])+beta*math.pi*m['frequency_Hz'])
        for m in model['classification']]
    return dict(case,runid=runid,steps=steps,bends=bends,hydraulics=hydraulic['summary'],
        uniform_pressure_balance=uniform_load_balance(model['nodes'],bends,AREA),
        Rayleigh_alpha_per_s=alpha,Rayleigh_beta_s=beta,damping_by_mode=damping,
        damping_calibration_Hz=[f[0]['frequency_Hz'],f[5]['frequency_Hz']],
        force_factor=factor,pressure_increment_applied_as='compact bend nodal forces only; native surface pressure remains steady',
        nominal_stress_scope='total longitudinal axial+bending stress at element ends; excludes transient hoop/radial increment and elbow ovalisation')


def git(*args):
    try:return subprocess.check_output(['git',*args],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError):return None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modal-dir',required=True,type=Path)
    parser.add_argument('--run-dir',required=True,type=Path)
    parser.add_argument('--long-case',choices=['B32','S200','L8'],help='later explicit choice: 5 s at N=800 and dt=0.00025 s')
    args=parser.parse_args();folder=args.run_dir.resolve()
    if folder.exists():parser.error('use a new run folder; existing evidence is not overwritten')
    folder.mkdir(parents=True)
    try:
        models,contract,review=preflight(args.modal_dir.resolve())
        write_json(folder/'modal_preflight.json',review)
        for row in review['mesh_comparison']:
            print(f"Mode {row['coarse_mode']} -> {row['fine_mode']}: MAC={row['MAC']:.6f}, frequency change={100*row['relative_frequency_change']:.5g}%")
        if review['status']!='pass':raise ValueError('modal mesh preflight requires review; see modal_preflight.json')
        network=json.loads(NETWORK.read_text())
        shutil.copy2(modal.SOURCES/'b4_dynamic_cold.mac',folder/'b4_dynamic_cold.mac')
        for name in ('b4_full_transient.mac','b4_transient_export.mac','b4_thermal_summary.mac','pack_exports.ps1'):shutil.copy2(NATIVE/name,folder/name)
        shutil.copy2(NETWORK,folder/'illustrative-network.json')
        thermal_cases=[]
        for model_id,thermal_id in [('D32','TH6'),('L832','TH8')]:
            spec=contract['models'][model_id]
            thermal_lines=['FINISH','/CLEAR,NOSTART',f"CASEID = '{thermal_id}'",'CASENUM = 30',
                f"NARC = {spec['narc']}",f"MAXEL = {spec['maxel_m']}",f"LVERT = {spec['leg_m']}",
                'WTOP = 4','TCOLD = 111','GRAV = 0','PTARG = 0','POUT = 0','CUTMODE = 0',
                '/INPUT,b4_dynamic_cold,mac','*IF,RESOK,EQ,1,THEN',
                '/INPUT,b4_thermal_summary,mac','*ENDIF']
            (folder/f'run_{thermal_id}.mac').write_text('\n'.join(thermal_lines)+'\n')
            thermal_cases.append(dict(case_id=thermal_id,model=model_id,
                scope='thermal-only static control; no gravity or pressure'))
        cases=[];cache={}
        for case in case_specs(args.long_case):
            spec=contract['models'][case['model']];model=models[case['model']]
            stations=[b['network_s_m'] for b in bend_geometry(spec,network)]
            key=(case['cells'],case['closure_s'],case['duration_s'],tuple(stations))
            if key not in cache:cache[key]=moc(network,case['cells'],case['closure_s'],case['duration_s'],stations)
            damping_model=models['D32'] if case['model']=='D64' else model
            cases.append(write_case(folder,case,spec,model,damping_model,network,cache[key]))
            print(f"Prepared {case['case_id']}: {case['duration_s']:g} s, {cases[-1]['steps']} structural steps")
        (folder/'run_remaining.mac').write_text('\n'.join(f"/INPUT,run_{c['case_id']},mac" for c in thermal_cases+cases[1:])+'\n')
        (folder/'run_transient_study.mac').write_text('''! Fresh disposable MAPDL session. Preserve the whole completed run folder.
/INPUT,run_Z0,mac
*IF,ZERO_OK,EQ,1,THEN
  /INPUT,run_remaining,mac
  /COM,B4_TRANSIENT_STUDY_SEQUENCE_FINISHED_REVIEW_LOGS
*ELSE
  /COM,B4_ZERO_SURGE_CONTROL_FAILED_STUDY_NOT_STARTED
*ENDIF
''')
        record=dict(created_utc=datetime.now(timezone.utc).isoformat(),status='prepared_not_executed',
            source_commit=git('rev-parse','HEAD'),git_status=git('status','--porcelain'),python=platform.python_version(),
            cases=cases,thermal_cases=thermal_cases,modal_preflight='modal_preflight.json',source_network_sha256=sha256(NETWORK),
            source_sha256={str(p.relative_to(ROOT)):sha256(p) for p in [Path(__file__),ROOT/'scripts/stage4/transient_inputs.py',
                ROOT/'scripts/stage4/check_modal_handoff.py',NATIVE/'b4_full_transient.mac',NATIVE/'b4_transient_export.mac',NATIVE/'b4_thermal_summary.mac',NATIVE/'pack_exports.ps1']},
            input_sha256={p.name:sha256(p) for p in sorted(folder.iterdir()) if p.is_file()},
            scope='illustrative lossless single-phase model, unprestressed linear structure; no physical-validity claim after phase breakdown',
            comparisons=dict(mesh=['B32','M64'],hydraulic=['B32','H800'],timestep=['B32','T250'],
                damping=['B32','D005','D020'],design=['B32','S200','L8']),
            response_tolerance_relative=.01,zero_surge_displacement_tolerance_m=1e-7,
            physical_phase_threshold_Pa=None,physical_phase_stability_verified=False)
        write_json(folder/'study_manifest.json',record)
        for case in cases:
            t=case['hydraulics']['first_nonpositive_absolute_s']
            if t is not None and not case['zero']:
                print(f"{case['case_id']}: FORMAL single-phase continuation; network pressure becomes nonpositive at {t:.6g} s")
        print(f"Ready for owner ANSYS execution: {folder}")
        print('/INPUT,run_transient_study,mac')
        print('Return the compact export ZIP; keep native .rst files for later animations.')
        return 0
    except (OSError,ValueError,KeyError,TypeError,IndexError,OverflowError) as exc:
        write_json(folder/'preparation_failure.json',dict(error=str(exc),status='not_ready_no_solver_executed'))
        print(f'PREPARATION STOPPED: {exc}\nDetails: {folder}')
        return 1


if __name__=='__main__':raise SystemExit(main())
