"""Analytical reference values for the benchmarks in docs/verification.md."""

from dataclasses import dataclass
from math import cos, cosh, isfinite, pi, sqrt

from scipy.optimize import brentq


def _positive(name: str, value: float) -> None:
    if value is None or not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")


@dataclass(frozen=True)
class PressureReference:
    """Lossless reference for a velocity decrease at the downstream valve."""

    rise_pa: float
    first_arrival_s: float
    one_way_s: float
    period_s: float
    fundamental_hz: float


def pressure_reference(
    *,
    length_m: float,
    station_m: float,
    density_kg_m3: float,
    wave_speed_m_s: float,
    velocity_drop_m_s: float,
    closure_s: float,
) -> PressureReference:
    """Return the Joukowsky increment and wave timing for rapid closure.

    Station is measured from the constant-pressure reservoir. First arrival is
    the incident wavefront arrival, including at the reflecting reservoir.
    """
    _positive("length_m", length_m)
    _positive("density_kg_m3", density_kg_m3)
    _positive("wave_speed_m_s", wave_speed_m_s)
    if not isfinite(station_m) or not 0 <= station_m <= length_m:
        raise ValueError("station_m must lie on the pipe")
    if not isfinite(velocity_drop_m_s) or velocity_drop_m_s < 0:
        raise ValueError("velocity_drop_m_s must be finite and nonnegative")
    one_way_s = length_m / wave_speed_m_s
    if not isfinite(closure_s) or not 0 <= closure_s <= 2 * one_way_s:
        raise ValueError("closure_s must be in the rapid-closure range [0, 2L/c]")
    return PressureReference(
        density_kg_m3 * wave_speed_m_s * velocity_drop_m_s,
        (length_m - station_m) / wave_speed_m_s,
        one_way_s,
        4 * one_way_s,
        1 / (4 * one_way_s),
    )


def cantilever_frequencies_hz(
    *,
    length_m: float,
    outer_diameter_m: float,
    inner_diameter_m: float,
    youngs_modulus_pa: float,
    solid_density_kg_m3: float,
    fluid_density_kg_m3: float,
) -> tuple[float, ...]:
    """First six in-plane Euler–Bernoulli frequencies for a filled uniform tube.

    Only the wall contributes EI. Fluid contributes distributed translational
    mass. beta solves cos(beta) cosh(beta) = -1 for a clamped-free beam.
    """
    for name, value in (
        ("length_m", length_m),
        ("outer_diameter_m", outer_diameter_m),
        ("inner_diameter_m", inner_diameter_m),
        ("youngs_modulus_pa", youngs_modulus_pa),
        ("solid_density_kg_m3", solid_density_kg_m3),
    ):
        _positive(name, value)
    if inner_diameter_m >= outer_diameter_m:
        raise ValueError("inner diameter must be smaller than outer diameter")
    if not isfinite(fluid_density_kg_m3) or fluid_density_kg_m3 < 0:
        raise ValueError("fluid density must be finite and nonnegative")
    area_wall = pi * (outer_diameter_m**2 - inner_diameter_m**2) / 4
    area_bore = pi * inner_diameter_m**2 / 4
    inertia = pi * (outer_diameter_m**4 - inner_diameter_m**4) / 64
    mass_per_m = area_wall * solid_density_kg_m3 + area_bore * fluid_density_kg_m3
    scale_hz = sqrt(youngs_modulus_pa * inertia / mass_per_m) / (2 * pi * length_m**2)
    return tuple(
        brentq(lambda beta: cos(beta) + 1 / cosh(beta), n * pi, (n + 1) * pi) ** 2 * scale_hz
        for n in range(6)
    )
