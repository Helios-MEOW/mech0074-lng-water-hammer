"""Checks independent of the project's eventual route and FE package."""

import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from src.coupling.compare_designs import compare_histories
from src.coupling.modal_response import forcing_spectrum, write_response
from src.coupling.stage4 import map_pressures, modal_coordinate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/stage4"


def test_cli_reads_local_pressure_and_preserves_travel_delays(tmp_path):
    output = tmp_path / "history.csv"
    args = [
        sys.executable,
        "-m",
        "src.coupling.stage4",
        EXAMPLES / "bends.csv",
        EXAMPLES / "pressure.csv",
        output,
    ]
    subprocess.run(args, cwd=ROOT, check=True)
    with output.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 41 * 4
    for bend, peak_time, signs in [
        ("B1", 0.016, [1, -1, 0]),
        ("B2", 0.013, [-1, 1, 0]),
        ("B3", 0.009, [1, 1, 0]),
        ("B4", 0.006, [-1, -1, 0]),
    ]:
        peak = max(
            (r for r in rows if r["bend_id"] == bend),
            key=lambda r: abs(float(r["fx_n"])),
        )
        assert float(peak["time_s"]) == pytest.approx(peak_time)
        np.testing.assert_allclose(
            [float(peak[k]) for k in ("fx_n", "fy_n", "fz_n")],
            np.array(signs) * 49506.844663,
            atol=1e-5,
            rtol=0,
        )
    assert subprocess.run(args, cwd=ROOT, capture_output=True).returncode != 0


def test_uniform_pressure_force_and_moment_with_offset_ends(tmp_path):
    # First two bends form an offset from y=0 to y=3. End forces have a nonzero couple.
    geom = tmp_path / "offset.csv"
    geom.write_text("\n".join((EXAMPLES / "bends.csv").read_text().splitlines()[:3]) + "\n")
    pressure = tmp_path / "uniform.csv"
    pressure.write_text("time_s,station_m,dp_pa\n1,5,100000\n0,2,0\n0,5,0\n1,2,100000\n")
    _, _, points, loads = map_pressures(geom, pressure)
    thrust = 100000 * np.pi * 0.79394**2 / 4
    forces = np.vstack((loads[-1], [-thrust, 0, 0], [thrust, 0, 0]))
    points = np.vstack((points, [0, 0, 0], [4, 3, 0]))
    for origin in ([0, 0, 0], [1, -3, 2]):
        np.testing.assert_allclose(forces.sum(axis=0), 0, atol=1e-9)
        np.testing.assert_allclose(np.cross(points - origin, forces).sum(axis=0), 0, atol=1e-9)


@pytest.mark.parametrize(
    "fault",
    ["missing", "duplicate", "offset", "wrong_station", "nonfinite", "direction"],
)
def test_bad_handoffs_fail(tmp_path, fault):
    geom = tmp_path / "bends.csv"
    p = tmp_path / "pressure.csv"
    geom.write_text((EXAMPLES / "bends.csv").read_text())
    lines = (EXAMPLES / "pressure.csv").read_text().splitlines()
    if fault == "missing":
        lines.pop()
    elif fault == "duplicate":
        lines.append(lines[-1])
    elif fault == "offset":
        lines[1] = "0,2,700000"
    elif fault == "wrong_station":
        lines = [line.replace(",5,", ",5.1,") for line in lines]
    elif fault == "nonfinite":
        lines[-1] = "0.04,12,nan"
    else:
        geom.write_text(geom.read_text().replace("2,0,0,1,0,0,0,1,0", "2,0,0,2,0,0,0,1,0", 1))
    p.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError):
        map_pressures(geom, p)


@pytest.mark.parametrize("zeta", [0, 0.05])
def test_modal_coordinate_against_step_response(zeta):
    t = np.linspace(0, 0.8, 241)
    f = np.zeros((len(t), 1, 3))
    f[:, 0, 0] = 80
    phi = [[1, 0, 0]]
    omega = 2 * np.pi * 4
    wd = omega * np.sqrt(1 - zeta**2)
    exact = (
        80
        / (5 * omega**2)
        * (1 - np.exp(-zeta * omega * t) * (np.cos(wd * t) + zeta * omega / wd * np.sin(wd * t)))
    )
    projected, q = modal_coordinate(t, f, phi, 5, 4, zeta)
    np.testing.assert_allclose(projected, 80)
    np.testing.assert_allclose(q, exact, atol=1e-12)


def test_opposed_loads_select_modes_and_mode_scaling():
    t = np.linspace(0, 0.2, 201)
    f = np.zeros((len(t), 2, 3))
    f[:, 0, 0] = np.sin(20 * t)
    f[:, 1, 0] = -f[:, 0, 0]
    phi = np.array([[1, 0, 0], [1, 0, 0]])
    g, q = modal_coordinate(t, f, phi, 4, 5, 0.02)
    np.testing.assert_allclose([g, q], 0)
    phi[1, 0] = -1
    g, q = modal_coordinate(t, f, phi, 4, 5, 0.02)
    np.testing.assert_allclose(g, 2 * f[:, 0, 0])
    _, q2 = modal_coordinate(t, f, 3 * phi, 36, 5, 0.02)
    np.testing.assert_allclose(q, 3 * q2, atol=1e-13)


def test_modal_solver_rejects_irregular_time():
    with pytest.raises(ValueError, match="equally spaced"):
        modal_coordinate([0, 0.1, 0.25], np.zeros((3, 1, 3)), [[1, 0, 0]], 1, 4, 0.02)


@pytest.mark.parametrize("n", [63, 64])
def test_forcing_spectrum_known_harmonic(n):
    t = np.arange(n) / n
    force = 11 + 7.5 * np.cos(2 * np.pi * 5 * t)
    hz, amplitude = forcing_spectrum(t, force)
    np.testing.assert_allclose(hz[np.argmax(amplitude)], 5)
    np.testing.assert_allclose(amplitude[hz == 5], 7.5)
    np.testing.assert_allclose(amplitude[hz != 5], 0, atol=1e-13)
    if n % 2 == 0:
        _, nyquist = forcing_spectrum(t, np.cos(np.pi * np.arange(n)))
        np.testing.assert_allclose(nyquist[-1], 1)


def test_modal_export_checks_identity_and_sums_signed_modes(tmp_path):
    modes = tmp_path / "modes.csv"
    # Both equally normalised shapes participate, with a different frequency.
    fixture = (
        (EXAMPLES / "modes.csv").read_text().replace("0,0,0.5", "0,0.5,0").replace("0,0,1", "0,1,0")
    )
    # Reverse all rows so neither mode order nor bend row order matches the fixture.
    header, *lines = fixture.splitlines()
    modes.write_text("\n".join([header, *reversed(lines)]))

    def run(which):
        output = tmp_path / f"{which}.csv"
        write_response(EXAMPLES / "bends.csv", EXAMPLES / "pressure.csv", modes, output, which)
        with output.open() as stream:
            return list(csv.DictReader(stream))

    histories, motion, spectra = run("modal"), run("displacement"), run("spectrum")
    assert len(histories) == 82 and len(motion) == 164 and len(spectra) == 42
    q = {(row["mode_id"], row["time_s"]): float(row["q_m"]) for row in histories}
    assert max(abs(z) for (key, _), z in q.items() if key == "demo-z") > 0
    for row in motion:
        if row["bend_id"] == "B4":
            np.testing.assert_allclose(
                [float(row["ux_m"]), float(row["uy_m"]), float(row["uz_m"])],
                [-q["demo-x", row["time_s"]], 0.5 * q["demo-z", row["time_s"]], 0],
            )


@pytest.mark.parametrize("fault", ["missing", "duplicate", "mass", "station"])
def test_rejects_mismatched_mode_handoff(tmp_path, fault):
    header, *lines = (EXAMPLES / "modes.csv").read_text().splitlines()
    if fault == "missing":
        lines.pop()
    elif fault == "duplicate":
        lines.append(lines[0])
    elif fault == "mass":
        lines[2] = lines[2].replace("1000", "100")
    else:
        lines[1] = lines[1].replace("B2", "unknown")
    modes = tmp_path / "bad_modes.csv"
    modes.write_text("\n".join([header, *lines]))
    output = tmp_path / "out.csv"
    with pytest.raises(ValueError):
        write_response(EXAMPLES / "bends.csv", EXAMPLES / "pressure.csv", modes, output, "modal")
    assert not output.exists()


def test_extra_gauges_do_not_change_bend_clocks(tmp_path):
    p = tmp_path / "pressure.csv"
    p.write_text((EXAMPLES / "pressure.csv").read_text() + "0.0002,100,250000\n")
    original = map_pressures(EXAMPLES / "bends.csv", EXAMPLES / "pressure.csv")
    actual = map_pressures(EXAMPLES / "bends.csv", p)
    np.testing.assert_array_equal(actual[0], original[0])
    np.testing.assert_array_equal(actual[3], original[3])


def test_comparison_uses_simultaneous_components_and_retains_sign(tmp_path):
    output = tmp_path / "peaks.csv"
    compare_histories(EXAMPLES / "structural_histories.csv", output)
    with output.open() as stream:
        rows = list(csv.DictReader(stream))
    np.testing.assert_allclose(
        [float(r["peak_magnitude"]) for r in rows], [0.005, 0.008, 150, 4.5e6]
    )
    assert float(rows[-1]["a"]) == -4.5e6
    assert rows[2]["location_id"] == "anchor-A"
    np.testing.assert_allclose([float(r["time_s"]) for r in rows], [0, 0.02, 0.02, 0.01])


@pytest.mark.parametrize("fault", ["missing_metric", "missing_time", "duplicate", "stress_vector"])
def test_comparison_rejects_incomplete_or_ambiguous_exports(tmp_path, fault):
    lines = (EXAMPLES / "structural_histories.csv").read_text().splitlines()
    if fault == "missing_metric":
        lines = [line for line in lines if "support" not in line]
    elif fault == "missing_time":
        lines.append(lines[2].replace("loop-crown", "second-location"))
    elif fault == "duplicate":
        lines.append(lines[-1])
    else:
        lines[-1] = lines[-1][:-2] + ",1,0"
    source = tmp_path / "hist.csv"
    source.write_text("\n".join(lines))
    with pytest.raises(ValueError):
        compare_histories(source, tmp_path / "peaks.csv")


def test_comparison_checks_coverage_across_designs(tmp_path):
    header, *baseline = (EXAMPLES / "structural_histories.csv").read_text().splitlines()
    alternative = [line.replace("demo-only", "alternative") for line in baseline]
    source = tmp_path / "two.csv"
    source.write_text("\n".join([header, *baseline, *alternative]))
    output = tmp_path / "peaks.csv"
    compare_histories(source, output)
    assert len(output.read_text().splitlines()) == 9
    alternative = [line.replace("anchor-A", "unknown") for line in alternative]
    source.write_text("\n".join([header, *baseline, *alternative]))
    with pytest.raises(ValueError, match="matching location IDs"):
        compare_histories(source, tmp_path / "unmatched.csv")


def test_teaching_case_free_thermal_contraction():
    teaching_case = json.loads((ROOT / "configs/teaching_case.json").read_text())
    temperature = teaching_case["temperature"]
    strain = teaching_case["solid"]["thermal_expansion_coefficient_per_K"] * (
        temperature["final_K"] - temperature["initial_K"]
    )
    # mm per metre, calculated independently with the printed values on p. 4.
    assert 1000 * strain == pytest.approx(-2.548)
