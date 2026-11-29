"""Owner-local PIPE288 movies from compact native POST1 exports; never solves.

Read the native-animation guide before interpreting tube colour as a stress field.
This renderer connects actual element endpoints; it does not recover the cubic
intra-element solution or a resolved pipe-wall surface.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import io
import json
import platform
import re
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from response_suite.analysis import EvidenceError, load_case, read_table
from response_suite.runner import DEFAULT_CONFIG, REPO_ROOT, _git_revision
from response_suite.style import clean_label
from native_animation_geometry import display_positions, tube_geometry


FIELDS = {
    "du": ("Cold-relative displacement", "Displacement magnitude (mm)", "viridis", False),
    "ut": ("Total displacement", "Displacement magnitude (mm)", "viridis", False),
    "dx": ("Cold-relative x displacement", "Signed x displacement (mm)", "coolwarm", True),
    "dy": ("Cold-relative y displacement", "Signed y displacement (mm)", "coolwarm", True),
    "dz": ("Cold-relative z displacement", "Signed z displacement (mm)", "coolwarm", True),
    "sigma_max": ("Upper longitudinal stress envelope", "Nominal longitudinal stress (MPa)", "coolwarm", True),
    "sigma_min": ("Lower longitudinal stress envelope", "Nominal longitudinal stress (MPa)", "coolwarm", True),
    "bending": ("Bending moment envelope", "Bending moment magnitude (kN m)", "viridis", False),
}


def identity(path: Path) -> dict:
    raw = path.read_bytes()
    return {"file": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def require_close(actual, expected, description, *, atol=1e-9, rtol=1e-6):
    actual, expected = np.asarray(actual), np.asarray(expected)
    if (actual.shape != expected.shape or not np.isfinite(actual).all()
            or not np.isfinite(expected).all()
            or not np.allclose(actual, expected, rtol=rtol, atol=atol)):
        raise EvidenceError(f"Native animation cross-check failed: {description}")


def integer(values, description):
    values = np.asarray(values)
    if not np.isfinite(values).all() or np.any(values != np.floor(values)):
        raise EvidenceError(f"Non-integer {description}")
    return values.astype(np.int64)


def frame_block(table, times, ids, description):
    """Require complete time-major, entity-minor blocks; never silently reorder."""
    if len(table) != len(times) * len(ids):
        raise EvidenceError(f"Missing/extra rows in {description}")
    blocks = table.reshape(len(times), len(ids), table.shape[1])
    require_close(blocks[:, :, 0], np.broadcast_to(times[:, None], blocks[:, :, 0].shape),
                  description + " times", atol=1e-9, rtol=0)
    require_close(blocks[:, :, 1], np.broadcast_to(ids, blocks[:, :, 1].shape),
                  description + " IDs", atol=0, rtol=0)
    return blocks[:, :, 2:]


def stress_endpoints(forces, area, inertia, radius):
    """PIPE288 local SMISC N, My, Mz at both ends, in SI units."""
    ends = forces.reshape(*forces.shape[:-1], 2, 3)
    axial = ends[..., 0] / area
    bending_moment = np.linalg.norm(ends[..., 1:3], axis=-1)
    bending_stress = radius * bending_moment / inertia
    return axial - bending_stress, axial + bending_stress, bending_moment


def load_native(folder: Path, prefix: str, evidence_root: Path, case_name: str, config_path: Path):
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if case_name not in config["cases"]:
        raise EvidenceError("Case is absent from pinned comparison configuration")
    spec = config["cases"][case_name]
    case = load_case(evidence_root, case_name, spec, config["settings"])
    provenance = []

    def source(suffix):
        path = folder / (prefix + suffix)
        provenance.append(identity(path))
        return path

    complete = source("_complete.txt").read_text(encoding="utf-8-sig").strip()
    if complete != "B4_ANIMATION_EXPORT_COMPLETE":
        raise EvidenceError("Missing native export completion marker")
    meta_path = source("_meta.csv")
    rows = list(csv.reader(io.StringIO(meta_path.read_text(encoding="utf-8-sig"))))
    if not rows or rows[0] != ["Metric", "Value"] or any(len(r) != 2 for r in rows[1:]):
        raise EvidenceError("Malformed animation metadata")
    meta = {k.strip(): v.strip() for k, v in rows[1:]}
    if len(meta) != len(rows) - 1 or meta.pop("source_run", None) != spec["run_id"]:
        raise EvidenceError("Duplicate metadata or wrong source run")
    meta = {k: float(v) for k, v in meta.items()}
    if not all(np.isfinite(v) for v in meta.values()):
        raise EvidenceError("Non-finite animation metadata")
    stride = int(integer(meta["stride_steps"], "frame stride"))
    if stride < 1 or spec["steps"] % stride:
        raise EvidenceError("Frame stride must be positive and divide the native step count")
    steps = np.arange(0, spec["steps"] + 1, stride)
    times = steps * spec["dt_s"]
    for key, value in {"frames": len(steps), "transient_steps": spec["steps"],
                       "structural_dt_s": spec["dt_s"],
                       "initialization_offset_s": spec["initialization_offset_s"]}.items():
        require_close(meta[key], value, key, atol=1e-10, rtol=0)
    # Section constants are explicit from the model source, also exported from DB.
    section = {"outer_radius_m": 0.813 / 2,
               "steel_area_m2": np.pi * (0.813**2 - 0.79394**2) / 4,
               "second_moment_m4": np.pi * (0.813**4 - 0.79394**4) / 64}
    for key, value in section.items():
        require_close(meta[key], value, key, atol=1e-12, rtol=1e-9)

    def read(suffix, columns):
        path = source(suffix)
        # Newly exported files are hashed for this run; reference CSVs are pinned.
        return read_table(path, columns, {"sha256": provenance[-1]["sha256"]})[0]

    frames = read("_frames.csv", ["Frame", "Step", "SolverTime_s", "Time_s"])
    expected_frames = np.column_stack([np.arange(len(steps)), steps,
                                      times + spec["initialization_offset_s"], times])
    require_close(frames, expected_frames, "frame map", atol=1e-9, rtol=0)
    nodes = read("_nodes.csv", ["Node", "X_m", "Y_m", "Z_m"])
    elements = read("_elements.csv", ["Element", "NodeI", "NodeJ"])
    nids, eids = integer(nodes[:, 0], "node IDs"), integer(elements[:, 0], "element IDs")
    require_close(nids, np.arange(1, len(nodes) + 1), "contiguous unique node IDs", atol=0, rtol=0)
    require_close(eids, np.arange(1, len(elements) + 1), "contiguous unique element IDs", atol=0, rtol=0)
    require_close(meta["nodes"], len(nodes), "node count", atol=0, rtol=0)
    require_close(meta["elements"], len(elements), "element count", atol=0, rtol=0)
    # This exporter supports the existing single-chain B4 loop only.
    if len(elements) != len(nodes) - 1:
        raise EvidenceError("Expected one open chain of pipe elements")
    connections = integer(elements[:, 1:3], "element endpoints")
    require_close(connections, np.column_stack([nids[:-1], nids[1:]]),
                  "loop connectivity", atol=0, rtol=0)
    xyz = nodes[:, 1:4]
    cold_name = spec["cold_id"] + "_NodeDisplacements.csv"
    cold, _ = read_table(evidence_root / spec["folder"] / cold_name,
                        ["Node", "X_m", "Y_m", "Z_m", "UX_m", "UY_m", "UZ_m"],
                        spec["files"][cold_name])
    require_close(nodes, cold[:, :4], "geometry against reviewed cold export", atol=1e-7, rtol=0)
    motion = read("_motion.csv", ["Time_s", "Node", "UX_m", "UY_m", "UZ_m"])
    forces = read("_forces.csv", ["Time_s", "Element", "NI_N", "MYI_Nm", "MZI_Nm", "NJ_N", "MYJ_Nm", "MZJ_Nm"])
    u = frame_block(motion, times, nids, "motion")
    f = frame_block(forces, times, eids, "element resultants")
    du = u - u[0]
    require_close(u[0], cold[:, 4:7], "initial displacement against cold state", atol=1e-7)
    require_close(np.linalg.norm(u, axis=2).max(axis=1),
                  case.series["global.ut"].values[steps], "total displacement maxima")
    require_close(np.linalg.norm(du, axis=2).max(axis=1),
                  case.series["global.du"].values[steps], "incremental displacement maxima")
    for bend, nid in enumerate(spec["bends"], 1):
        for j, axis in enumerate("xyz"):
            require_close(du[:, nid - 1, j], case.series[f"bend{bend}.du_{axis}"].values[steps],
                          f"bend {bend} signed {axis} displacement")
    low, high, moment = stress_endpoints(f, meta["steel_area_m2"],
                                       meta["second_moment_m4"], meta["outer_radius_m"])
    require_close(low.min(axis=(1, 2)), case.series["global.sigma_min"].values[steps],
                  "minimum longitudinal stress", atol=100)
    require_close(high.max(axis=(1, 2)), case.series["global.sigma_max"].values[steps],
                  "maximum longitudinal stress", atol=100)
    fields = {"du": np.linalg.norm(du, axis=2) * 1e3,
              "ut": np.linalg.norm(u, axis=2) * 1e3,
              **{key: du[:, :, j] * 1e3 for j, key in enumerate(["dx", "dy", "dz"])},
              "sigma_max": high.max(axis=2) * 1e-6,
              "sigma_min": low.min(axis=2) * 1e-6,
              "bending": moment.max(axis=2) * 1e-3}
    return {"case": case_name, "spec": spec, "time": times, "steps": steps,
            "xyz": xyz, "connections": connections - 1, "u": u, "du": du,
            "fields": fields, "radius": meta["outer_radius_m"],
            "provenance": provenance + case.provenance,
            "evidence_commit": config["evidence_commit"]}


def render(data, field, args, output):
    import pyvista as pv

    values = data["fields"][field]
    title, label, cmap, signed = FIELDS[field]
    limit = max(float(np.abs(values).max()), 1e-12)
    clim = (-limit, limit) if signed else (0.0, limit)
    xyz, u = data["xyz"], data["u"]
    reference, positions = display_positions(xyz, u, args.scale, args.motion)
    if args.motion == "incremental":
        reference_label = "cold state"
    else:
        reference_label = "installation geometry"
    cell_field = values.shape[1] == len(data["connections"])
    sides = 48

    def surface(frame):
        vertices, faces = tube_geometry(positions[frame], data["radius"], sides)
        skin = pv.PolyData(vertices, faces=faces)
        target = skin.cell_data if cell_field else skin.point_data
        # One element scalar per circumferential quad, or one node scalar per
        # ring vertex. Never average neighbouring element stress values.
        target["value"] = np.repeat(values[frame], sides)
        return skin

    mesh = surface(0)
    # Separate viewports keep the camera-fitted scene out of the text bands.
    # There is still only one pipe scene; the other rows hold annotations.
    row_weights = [0.12, 0.74, 0.14]
    plot = pv.Plotter(off_screen=True, window_size=(1920, 1080),
                      shape=(3, 1), row_weights=row_weights, border=False)
    plot.set_background("white")
    plot.subplot(1, 0)
    pipe_actor = plot.add_mesh(mesh, scalars="value", preference="cell" if cell_field else "point",
                               cmap=cmap, clim=clim, smooth_shading=False, lighting=False,
                               show_scalar_bar=False)
    rv, rf = tube_geometry(reference, data["radius"], sides)
    plot.add_silhouette(pv.PolyData(rv, faces=rf), color="#64748b",
                        line_width=2, opacity=0.8)
    anchor_points = reference[np.asarray(data["spec"]["anchors"]) - 1]
    plot.add_points(anchor_points, color="black", point_size=16, render_points_as_spheres=True)
    label_points = anchor_points + np.array([[-0.7, -0.7, 0.2], [0.7, -0.7, 0.2]])
    for start, end in zip(anchor_points, label_points):
        plot.add_mesh(pv.Line(start, end), color="#334155", line_width=2)
    plot.add_point_labels(label_points, ["Anchor 1", "Anchor 2"], font_size=22,
                          font_family="times", text_color="black", shape_color="white",
                          shape_opacity=0.9, show_points=False, always_visible=True)

    def text_at(text, x, y, size=16, align="left", color="#202020", name=None):
        actor = plot.add_text(text, position=(x, y), viewport=True, font="times",
                              font_size=size, color=color, name=name)
        actor.prop.justification_horizontal = align
        actor.prop.justification_vertical = "center"
        return actor

    plot.subplot(0, 0)
    text_at(clean_label(f"{data['case']}: {title}"), 0.5, 0.76, 23, "center")
    text_at(f"Combined x, y, z motion | amplification x{args.scale:g}",
            0.96, 0.40, 16, "right")
    plot.subplot(2, 0)
    # Explicitly reuse the pipe mapper so colours and physical limits agree.
    plot.add_scalar_bar(title="", mapper=pipe_actor.mapper, vertical=False,
                         position_x=0.25, position_y=0.26, width=0.50, height=0.30,
                         label_font_size=22, n_labels=5, font_family="times",
                         bold=False, color="black", fmt="%.3g", interactive=False)
    # Interpretation and validity captions belong on the presentation slide.
    # Keep the colour-bar title clear of its ticks in the smaller footer.
    text_at(label, 0.5, 0.76, 20, "center")
    plot.subplot(1, 0)
    plot.add_axes(xlabel="x", ylabel="y", zlabel="z", color="black",
                  label_size=(0.32, 0.14), viewport=(0.025, 0.04, 0.16, 0.36))
    lower = np.minimum(positions.min(axis=(0, 1)),
                       np.minimum(reference.min(axis=0), label_points.min(axis=0))) - data["radius"]
    upper = np.maximum(positions.max(axis=(0, 1)),
                       np.maximum(reference.max(axis=0), label_points.max(axis=0))) + data["radius"]
    bounds = np.column_stack([lower, upper]).ravel()
    axis_title_size, axis_tick_size = 28, 22
    bounds_actor = plot.show_bounds(
        bounds=bounds, xtitle="x (m)", ytitle="y (m)", ztitle="z (m)",
        color="#334155", font_size=axis_tick_size, font_family="times", bold=False,
        location="outer", all_edges=False, use_3d_text=False, use_2d=False,
        n_xlabels=3, n_ylabels=3, n_zlabels=2, fmt="%.1f")
    for axis in range(3):
        bounds_actor.GetTitleTextProperty(axis).SetFontSize(axis_title_size)
        bounds_actor.GetLabelTextProperty(axis).SetFontSize(axis_tick_size)
    # Older VTK also scales 2D text through ScreenSize; 9.6 uses FontSize
    # directly. Set both explicitly rather than relying on PyVista's version-
    # dependent defaults. Keep 3D axes: use_2d=True would hide the z axis.
    axis_screen_size = axis_tick_size / 12.0 * 10.0 if pv.vtk_version_info < (9, 6, 0) else 10.0
    bounds_actor.SetScreenSize(axis_screen_size)
    centre = (lower + upper) / 2
    if args.azimuth is not None or args.elevation is not None or args.view == "iso":
        azimuth = args.azimuth if args.azimuth is not None else -60.0
        elevation = args.elevation if args.elevation is not None else 35.0
        az, el = np.deg2rad([azimuth, elevation])
        direction = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        up = [0, 0, 1]
    elif args.view == "upright-iso":
        # Equal-axis viewing direction gives true isometric foreshortening.
        # Project global +y vertically so the XY loop's legs appear upright.
        # This changes only the camera: model coordinates and loads stay fixed.
        direction = np.array([1.0, -1.0, 1.0]) / np.sqrt(3.0)
        up = [0, 1, 0]
    else:
        direction = {"xy": np.array([0, 0, 1]), "xz": np.array([0, -1, 0]),
                     "yz": np.array([1, 0, 0])}[args.view]
        up = [0, 1, 0] if args.view == "xy" else [0, 0, 1]
    plot.camera_position = [centre + 2 * np.linalg.norm(upper - lower) * direction, centre, up]
    plot.enable_parallel_projection()
    plot.reset_camera(bounds=bounds)
    plot.camera.zoom(0.90)
    camera_position = [list(v) for v in plot.camera_position]
    peak_frame = int(np.argmax(np.max(np.abs(values), axis=1)))
    movie = output / (field + ".mp4")
    slowdown = 1.0 / (args.fps * (data["time"][1] - data["time"][0]))
    try:
        # ImageIO defaults to multiples of 16 and rescales 1080 to 1088.
        # Preserve full HD with the even dimensions required by yuv420p.
        # This controls ImageIO's resize policy, not H.264's internal block size.
        plot.open_movie(str(movie), framerate=args.fps, quality=9, codec="libx264",
                        pixelformat="yuv420p", macro_block_size=2)
        plot.show(auto_close=False, interactive=False)
        for frame, time in enumerate(data["time"]):
            mesh.copy_from(surface(frame))
            plot.subplot(0, 0)
            text_at(f"Physical time: {time:.4f} s | Playback slowed {slowdown:.3g}x",
                    0.04, 0.40, 16, name="clock")
            plot.subplot(1, 0)
            plot.write_frame()
            if frame == peak_frame:
                plot.screenshot(str(output / (field + "_sampled_peak.png")), scale=2)
    finally:
        plot.close()
    return {"field": field, "movie": movie.name, "colour_range": list(clim),
            "units": label, "peak_frame": peak_frame,
            "peak_physical_time_s": float(data["time"][peak_frame]),
            "frames": len(values), "playback_slowdown": float(slowdown),
            "encoding": {"requested_frame_size_px": [1920, 1080], "codec": "libx264",
                         "pixel_format": "yuv420p", "imageio_macro_block_size": 2},
            "camera_position": camera_position,
            "camera_controls": {"view": args.view, "azimuth_deg": args.azimuth,
                                "elevation_deg": args.elevation},
            "layout": {"rows": ["header", "pipe", "colour_bar"],
                       "row_weights": row_weights, "axis_title_font_size": axis_title_size,
                       "axis_tick_font_size": axis_tick_size,
                       "axis_screen_size": axis_screen_size},
            "external_caption_context": {
                "reference_outline": reference_label,
                "colour_values": "Unamplified physical values",
                "stress_surface": "Element-end envelope, not a resolved wall-stress contour" if cell_field else None,
                "nonpositive_pressure_time_s": data["spec"]["nonpositive_pressure_time_s"],
                "interpretation": "Illustrative single-phase model; full record includes formal continuation; phase stability unverified",
                "numerical_status": "Provisional; timestep review pending",
                "placement": "Reference, provisional and phase-event captions omitted from figure at owner's request"},
            "motion_components": ["x", "y", "z"], "field_controls_colour_only": True,
            "display_surface": "Shared rings at native nodes; 48 quads per element; lighting off",
            "range_basis": "All exported frames, not all native result sets",
            "association": "element-end envelope" if cell_field else "nodal values"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-dir", type=Path, required=True)
    parser.add_argument("--prefix", default="B32a01")
    parser.add_argument("--case", default="B32")
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--fields", nargs="+", choices=FIELDS, default=["du", "sigma_max", "dz"])
    parser.add_argument("--motion", choices=["incremental", "total"], default="incremental")
    parser.add_argument("--scale", type=float, default=10)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--view", choices=["upright-iso", "iso", "xy", "xz", "yz"],
                        default="upright-iso", help="Camera preset; default: upright-iso")
    parser.add_argument("--azimuth", type=float, help="Camera degrees about +z, from +x; overrides view")
    parser.add_argument("--elevation", type=float, help="Camera degrees above the xy plane; overrides view")
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if (not re.fullmatch(r"[A-Za-z0-9-]+", args.prefix) or not np.isfinite(args.scale)
            or args.scale <= 0 or args.fps < 1 or args.fps > 120):
        parser.error("Use a simple export prefix, positive finite scale and 1–120 fps")
    if args.azimuth is not None and not np.isfinite(args.azimuth):
        parser.error("Camera azimuth must be finite")
    if args.elevation is not None and (not np.isfinite(args.elevation) or abs(args.elevation) >= 89.9):
        parser.error("Custom elevation must be between -89.9 and 89.9 degrees; use --view xy for top view")
    output = None
    manifest = {}
    try:
        data = load_native(args.export_dir.resolve(), args.prefix, args.evidence_root.resolve(),
                           args.case, args.config.resolve())
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        output = (args.output or REPO_ROOT / "runs/visualisation" / ("animation-" + stamp)).resolve()
        for source in (args.export_dir.resolve(), args.evidence_root.resolve()):
            if output == source or output.is_relative_to(source):
                raise EvidenceError("Write animation outputs outside input/evidence folders")
        output.mkdir(parents=True, exist_ok=False)
        versions = {"python": platform.python_version()}
        for package in ["numpy", "pyvista", "vtk", "matplotlib", "imageio", "imageio-ffmpeg"]:
            try:
                versions[package] = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                versions[package] = "not installed"
        manifest = {"status": "export_cross_checks_pass_render_pending", "case": args.case,
                    "source_revision": _git_revision(REPO_ROOT), "versions": versions,
                    "command": sys.argv, "inputs": data["provenance"],
                    "evidence_commit": data["evidence_commit"],
                    "source_files": [identity(Path(__file__)), identity(args.config),
                                     identity(REPO_ROOT / "scripts/stage4/response_suite/analysis.py"),
                                     identity(REPO_ROOT / "scripts/stage4/response_suite/style.py"),
                                     identity(REPO_ROOT / "scripts/stage4/native_animation_geometry.py"),
                                     identity(REPO_ROOT / "models/ansys/transient/export_B32_animation.mac")],
                    "validation_scope": "Selected frames matched pinned CSVs; not convergence acceptance",
                    "native_file_identity": "Source run recorded by macro; large RST/DB not hashed",
                    "geometry": "Actual nodal positions with all xyz translations; shared display rings; no intra-element FE recovery",
                    "motion": args.motion, "deformation_scale": args.scale,
                    "limitations": ["Timestep-sensitive channels remain under review.",
                                    "Illustrative single-phase continuation; phase stability unverified.",
                                    "No intra-element cubic recovery or pipe-wall stress reconstruction.",
                                    "Frame decimation is for visualisation only; peaks may occur between frames."],
                    "movies": []}
        path = output / "provenance.json"
        path.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
        if not args.check_only:
            for field in dict.fromkeys(args.fields):
                print(f"Rendering {field} from {len(data['time'])} native frames", flush=True)
                manifest["movies"].append(render(data, field, args, output))
                path.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
            manifest["status"] = "rendered_provisional_review_required"
        path.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
        print(json.dumps({"output": str(output), "status": manifest["status"],
                          "frames": len(data["time"]), "movies": len(manifest["movies"])}, indent=2))
        return 0
    except Exception as exc:
        if output is not None and output.is_dir() and manifest:
            manifest.update(status="failed_do_not_use_partial_movies", error=str(exc))
            (output / "provenance.json").write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
        print(f"Animation stopped: {exc}", file=sys.stderr)
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
