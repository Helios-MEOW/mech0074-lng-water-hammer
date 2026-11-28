"""Display geometry only: joined pipe rings and full-vector nodal motion.

No FE recovery, smoothing of nodal coordinates, or physical section rotations.
The surface is a circular display skin around the exported nodal centreline.
"""
from __future__ import annotations

import numpy as np


def display_positions(xyz, u, scale, motion):
    """All three translation components move every node for every colour field."""
    if motion == "incremental":
        reference = xyz + u[0]
        return reference, reference[None, :, :] + scale * (u - u[0])
    if motion == "total":
        return xyz, xyz[None, :, :] + scale * u
    raise ValueError("Motion must be incremental or total")


def tube_geometry(centres, radius, sides=48):
    """One shared ring per node; each strip belongs to one original element.

    Parallel transport gives continuous display-ring orientations. These are
    graphics frames, not the structural model's cross-section rotations.
    Returns vertices and padded VTK quad connectivity, in element-major order.
    """
    centres = np.asarray(centres, dtype=float)
    if (centres.ndim != 2 or centres.shape[1] != 3 or len(centres) < 2
            or not np.isfinite(centres).all() or not np.isfinite(radius)
            or radius <= 0 or not isinstance(sides, int) or sides < 8):
        raise ValueError("Invalid display centreline, radius or ring resolution")
    chords = np.diff(centres, axis=0)
    lengths = np.linalg.norm(chords, axis=1)
    if np.any(lengths <= 1e-12):
        raise ValueError("Display centreline contains coincident nodes")
    chords = chords / lengths[:, None]
    tangents = np.empty_like(centres)
    tangents[0], tangents[-1] = chords[0], chords[-1]
    tangents[1:-1] = chords[:-1] + chords[1:]
    norms = np.linalg.norm(tangents, axis=1)
    if np.any(norms <= 1e-10):
        raise ValueError("Display centreline reverses direction at a node")
    tangents /= norms[:, None]
    normal = np.empty_like(tangents)
    seed = np.eye(3)[int(np.argmin(np.abs(tangents[0])))]
    normal[0] = seed - np.dot(seed, tangents[0]) * tangents[0]
    normal[0] /= np.linalg.norm(normal[0])
    for i in range(1, len(centres)):
        a, b = tangents[i - 1], tangents[i]
        cosine = float(np.clip(np.dot(a, b), -1, 1))
        if cosine < -1 + 1e-10:
            raise ValueError("Display ring transport encountered opposite tangents")
        cross = np.cross(a, b)
        previous = normal[i - 1]
        moved = (previous + np.cross(cross, previous)
                 + np.cross(cross, np.cross(cross, previous)) / (1 + cosine))
        moved -= np.dot(moved, b) * b
        normal[i] = moved / np.linalg.norm(moved)
    binormal = np.cross(tangents, normal)
    angle = np.arange(sides) * (2 * np.pi / sides)
    radial = (normal[:, None, :] * np.cos(angle)[None, :, None]
              + binormal[:, None, :] * np.sin(angle)[None, :, None])
    vertices = (centres[:, None, :] + radius * radial).reshape(-1, 3)
    i = np.arange(len(centres) - 1)[:, None]
    j = np.arange(sides)[None, :]
    a = i * sides + j
    b = i * sides + (j + 1) % sides
    quads = np.stack([np.full_like(a, 4), a, b, b + sides, a + sides], axis=-1)
    return vertices, quads.reshape(-1)
