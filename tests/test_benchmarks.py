"""Hand-calculation regressions for the ideal 100 m pipe and filled cantilevers."""

import json
from pathlib import Path

import numpy as np
import pytest

from src.verification.benchmarks import cantilever_frequencies_hz, pressure_reference

CASE = json.loads((Path(__file__).resolve().parents[1] / "configs/teaching_case.json").read_text())
HYDRAULIC = dict(
    length_m=CASE["verification"]["hydraulic_length_m"],
    density_kg_m3=CASE["fluid"]["density_kg_m3"],
    wave_speed_m_s=1100.0,  # Explicit rigid-wall verification assumption
    velocity_drop_m_s=CASE["fluid"]["initial_velocity_m_s"],
    closure_s=CASE["valve"]["closure_time_s"],
)
BEAM = dict(
    outer_diameter_m=CASE["pipe"]["outer_diameter_m"],
    inner_diameter_m=CASE["pipe"]["inner_diameter_m"],
    youngs_modulus_pa=CASE["solid"]["youngs_modulus_at_111K_Pa"],
    solid_density_kg_m3=CASE["solid"]["density_kg_m3"],
    fluid_density_kg_m3=CASE["fluid"]["density_kg_m3"],
)


@pytest.mark.parametrize(
    ("station", "arrival"), [(10, 9 / 110), (25, 3 / 44), (50, 1 / 22), (100, 0)]
)
def test_coursework_pressure(station, arrival):
    reference = pressure_reference(station_m=station, **HYDRAULIC)
    assert reference.first_arrival_s == pytest.approx(arrival)
    assert reference.rise_pa == pytest.approx(750750)
    assert reference.one_way_s == pytest.approx(1 / 11)
    assert reference.period_s == pytest.approx(4 / 11)
    assert reference.fundamental_hz == pytest.approx(2.75)


def test_stationary_fluid_instantaneous_closure():
    reference = pressure_reference(
        station_m=0, **(HYDRAULIC | dict(closure_s=0, velocity_drop_m_s=0))
    )
    assert reference.rise_pa == 0
    assert reference.first_arrival_s == reference.one_way_s


@pytest.mark.parametrize(
    "overrides",
    [
        {"wave_speed_m_s": None},
        {"wave_speed_m_s": 0},
        {"length_m": -1},
        {"station_m": 101},
        {"density_kg_m3": float("nan")},
        {"velocity_drop_m_s": -1},
        {"closure_s": 0.19},
    ],
)
def test_rejects_invalid_or_slow_closure(overrides):
    with pytest.raises(ValueError):
        pressure_reference(**(HYDRAULIC | {"station_m": 50} | overrides))


# Rounded reference values evaluated using tabulated cantilever roots.
# The implementation obtains its roots independently by bracketing the equation.
@pytest.mark.parametrize(
    ("length", "expected"),
    [
        (4, [34.818310, 218.202623, 610.973663, 1197.264532, 1979.164057, 2956.528396]),
        (10, [5.570930, 34.912420, 97.755786, 191.562325, 316.666249, 473.044543]),
        (20, [1.392732, 8.728105, 24.438947, 47.890581, 79.166562, 118.261136]),
    ],
)
def test_six_cantilever_frequencies(length, expected):
    np.testing.assert_allclose(
        cantilever_frequencies_hz(length_m=length, **BEAM), expected, rtol=0, atol=1e-6
    )


def test_fluid_is_added_mass_only():
    empty = np.array(cantilever_frequencies_hz(length_m=10, **(BEAM | {"fluid_density_kg_m3": 0})))
    filled = cantilever_frequencies_hz(length_m=10, **BEAM)
    # Independently calculated line masses: wall 192.443136 kg/m; filled 417.699279 kg/m.
    np.testing.assert_allclose(
        np.array(filled) / empty, np.sqrt(192.443136 / 417.699279), rtol=1e-8
    )


@pytest.mark.parametrize(
    "overrides",
    [
        {"outer_diameter_m": 0.5},
        {"inner_diameter_m": -0.1},
        {"length_m": 0},
        {"youngs_modulus_pa": float("inf")},
        {"fluid_density_kg_m3": -1},
    ],
)
def test_rejects_invalid_section_or_material(overrides):
    with pytest.raises(ValueError):
        cantilever_frequencies_hz(**(BEAM | {"length_m": 4} | overrides))
