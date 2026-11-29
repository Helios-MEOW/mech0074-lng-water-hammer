"""Reproduce the two compact B32 clips used in the recording slides.

Presentation layout extracted from the executed 29-Nov-2026 rendering recipe.
No solve, time interpolation, field smoothing or change to the native checks.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from animate_native import load_native, display_positions, tube_geometry, FIELDS, identity
from response_suite.runner import DEFAULT_CONFIG, REPO_ROOT, _git_revision


def render(d, OUT, metadata):
    import pyvista as pv
    ref, pos = display_positions(d['xyz'], d['u'], 10, 'incremental')
    for field in ['du','sigma_max']:
        print('Rendering compact',field,flush=True)
        v=d['fields'][field]; title,label,cmap,signed=FIELDS[field]
        lim=float(np.abs(v).max()); clim=(-lim,lim) if signed else (0,lim)
        cell=v.shape[1]==len(d['connections'])
        def surface(i):
            vv,ff=tube_geometry(pos[i],d['radius'],48)
            m=pv.PolyData(vv,faces=ff)
            (m.cell_data if cell else m.point_data)['value']=np.repeat(v[i],48)
            return m
        p=pv.Plotter(off_screen=True,window_size=(900,700),shape=(3,1),row_weights=[.07,.77,.16],border=False)
        p.set_background('white');p.subplot(1,0)
        mesh=surface(0)
        a=p.add_mesh(mesh,scalars='value',preference='cell' if cell else 'point',cmap=cmap,clim=clim,lighting=False,show_scalar_bar=False)
        vv,ff=tube_geometry(ref,d['radius'],48)
        p.add_silhouette(pv.PolyData(vv,faces=ff),color='#64748b',line_width=2,opacity=.8)
        anchors=ref[np.asarray(d['spec']['anchors'])-1]
        p.add_points(anchors,color='black',point_size=12,render_points_as_spheres=True)
        labels=anchors+np.array([[-.7,-.7,.2],[.7,-.7,.2]])
        for aa,bb in zip(anchors,labels):p.add_mesh(pv.Line(aa,bb),color='#334155',line_width=2)
        p.add_point_labels(labels,['Anchor 1','Anchor 2'],font_size=22,font_family='arial',text_color='#321a50',shape_color='white',shape_opacity=1,show_points=False,always_visible=True)
        lo=np.minimum(pos.min(axis=(0,1)),labels.min(axis=0))-d['radius']
        hi=np.maximum(pos.max(axis=(0,1)),labels.max(axis=0))+d['radius']
        bounds=np.column_stack([lo,hi]).ravel();centre=(lo+hi)/2
        p.camera_position=[centre+2*np.linalg.norm(hi-lo)*np.array([1,-1,1])/np.sqrt(3),centre,[0,1,0]]
        p.enable_parallel_projection();p.reset_camera(bounds=bounds);p.camera.zoom(1.04)
        p.add_axes(xlabel='x',ylabel='y',zlabel='z',color='#321a50',label_size=(.12,.06),viewport=(.02,.04,.22,.35))
        p.subplot(2,0)
        p.add_scalar_bar(title='',mapper=a.mapper,vertical=False,position_x=.15,position_y=.14,width=.70,height=.40,label_font_size=23,n_labels=5,font_family='arial',bold=False,color='#321a50',fmt='%.3g',interactive=False)
        label_actor=p.add_text('Displacement (mm)' if field=='du' else 'Nominal longitudinal stress (MPa)',position=(.5,.84),viewport=True,font_size=14,font='arial',color='#321a50')
        label_actor.prop.justification_horizontal='center'
        label_actor.prop.justification_vertical='center'
        p.open_movie(str(OUT/(field+'.mp4')),framerate=30,quality=9,codec='libx264',pixelformat='yuv420p',macro_block_size=2)
        p.show(auto_close=False,interactive=False)
        peak=int(np.argmax(np.abs(v).max(axis=1)))
        for i,t in enumerate(d['time']):
            mesh.copy_from(surface(i));p.subplot(0,0)
            p.add_text(f'B32   Physical time: {t:.4f} s',position='upper_edge',font_size=22,color='#321a50',font='arial',name='clock')
            p.subplot(1,0);p.write_frame()
            if i==peak:p.screenshot(str(OUT/(field+'_sampled_peak.png')))
        p.close()
        metadata['clips'].append({'field':field,'colour_limits':clim,'peak_frame':peak,'sampled_peak_time_s':float(d['time'][peak]),'movie':field+'.mp4'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-dir', type=Path, required=True)
    parser.add_argument('--evidence-root', type=Path, required=True)
    parser.add_argument('--config', type=Path, default=DEFAULT_CONFIG)
    parser.add_argument('--prefix', default='B32a01')
    parser.add_argument('--output', type=Path, required=True, help='New output folder')
    parser.add_argument('--gif', action='store_true', help='Also create looping GIFs using ffmpeg')
    args = parser.parse_args()
    output = args.output.resolve()
    if not args.prefix or Path(args.prefix).name != args.prefix or '/' in args.prefix or '\\' in args.prefix:
        parser.error('prefix must be a filename prefix, not a path')
    for root in (args.export_dir.resolve(), args.evidence_root.resolve()):
        if output == root or root in output.parents:
            parser.error('output must be outside the evidence/export folders')
    if output.exists():
        parser.error('output already exists; use a new folder')
    ffmpeg = shutil.which('ffmpeg') if args.gif else None
    if args.gif and ffmpeg is None:
        parser.error('--gif requires ffmpeg on PATH')
    # Validate all native exports against the pinned B32 histories before rendering.
    d = load_native(args.export_dir.resolve(), args.prefix,
                    args.evidence_root.resolve(), 'B32', args.config.resolve())
    output.mkdir(parents=True, exist_ok=False)
    metadata = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'rendering', 'command': [sys.executable, *sys.argv],
        'source_revision': _git_revision(REPO_ROOT),
        'native_renderer_origin_revision': 'dfa9558eac439ff217edcfe3df1ad992bf4a1bd3',
        'evidence_commit': d['evidence_commit'],
        'python': platform.python_version(),
        'packages': {p: importlib.metadata.version(p) for p in
                     ('numpy', 'pyvista', 'vtk', 'imageio', 'imageio-ffmpeg')},
        'source_files': [identity(Path(__file__)), identity(Path(__file__).with_name('animate_native.py')),
                         identity(Path(__file__).with_name('native_animation_geometry.py')),
                         identity(args.config)],
        'deformation_scale': 10, 'motion_components': ['x', 'y', 'z'],
        'frames': len(d['time']), 'physical_time_s': [float(d['time'][0]), float(d['time'][-1])],
        'fps': 30, 'playback_seconds': len(d['time']) / 30,
        'inputs': d['provenance'], 'clips': [],
        'limitations': [
            'B32 only; no S200 or individual-mode animation.',
            'Physical translations combined simultaneously; display magnification only.',
            'Stress is an element-end longitudinal envelope, not a resolved wall contour.',
            'Sampled extrema are not full-rate peaks; GIF repetition is not another simulated cycle.',
            'Single-phase continuation and unresolved timestep waveform sensitivity remain.'
        ]
    }
    record = output / 'provenance.json'
    try:
        record.write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
        render(d, output, metadata)
        if args.gif:
            metadata['ffmpeg_version'] = subprocess.check_output(
                [ffmpeg, '-version'], text=True).splitlines()[0]
            for clip in metadata['clips']:
                name = clip['field']
                command = [ffmpeg, '-nostdin', '-n', '-i', str(output / (name + '.mp4')),
                    '-filter_complex', '[0:v]split[a][b];[a]palettegen=max_colors=256:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3',
                    '-loop', '0', str(output / (name + '.gif'))]
                subprocess.run(command, check=True)
                clip['gif_command'] = command
        metadata['status'] = 'completed'
        metadata['outputs'] = [identity(p) for p in sorted(output.iterdir()) if p != record]
        return 0
    except Exception as exc:
        metadata['status'] = 'failed'
        metadata['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        record.write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    raise SystemExit(main())
