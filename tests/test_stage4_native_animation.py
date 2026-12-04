"""Owner-run contract/math checks, independent of a solver or rendering backend."""
import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/stage4"))
from animate_native import EvidenceError, frame_block, integer, require_close, stress_endpoints
from native_animation_geometry import display_positions, tube_geometry


class NativeAnimationTests(unittest.TestCase):
    def test_axial_and_rotated_bending_stress(self):
        # Area=2, I=4, radius=2: N/A=5; moments (3,4) give amplitude=2.5.
        forces = np.array([[[10., 3., 4., 10., 0., 5.]]])
        low, high, moment = stress_endpoints(forces, 2, 4, 2)
        np.testing.assert_allclose(low, [[[2.5, 2.5]]])
        np.testing.assert_allclose(high, [[[7.5, 7.5]]])
        np.testing.assert_allclose(moment, [[[5, 5]]])

    def test_compression_remains_signed(self):
        low, high, _ = stress_endpoints(np.array([[[-10., 0., 0., -20., 0., 0.]]]), 2, 4, 2)
        np.testing.assert_allclose(low, [[[-5, -10]]])
        np.testing.assert_allclose(high, [[[-5, -10]]])

    def test_missing_frame_rejected(self):
        with self.assertRaises(EvidenceError):
            frame_block(np.array([[0., 1., 2.]]), np.array([0., 1.]), np.array([1]), "test")

    def test_duplicate_entity_rejected(self):
        with self.assertRaises(EvidenceError):
            frame_block(np.array([[0., 1., 2.], [0., 1., 3.]]), np.array([0.]), np.array([1, 2]), "test")

    def test_shifted_solver_clock_rejected(self):
        with self.assertRaises(EvidenceError):
            frame_block(np.array([[0.001, 1., 2.], [1.001, 1., 3.]]),
                        np.array([0., 1.]), np.array([1]), "test")

    def test_nonfinite_and_fractional_values_rejected(self):
        with self.assertRaises(EvidenceError):
            require_close([np.nan], [0.], "non-finite")
        with self.assertRaises(EvidenceError):
            integer([1.5], "node ID")

    def test_combined_xyz_motion_and_cold_reference(self):
        xyz = np.array([[1., 2., 3.], [4., 5., 6.]])
        u = np.array([[[.1, .2, .3], [.2, .3, .4]],
                      [[.4, -.2, .8], [.1, .5, -.1]]])
        reference, positions = display_positions(xyz, u, 2, "incremental")
        np.testing.assert_allclose(reference, [[1.1, 2.2, 3.3], [4.2, 5.3, 6.4]])
        np.testing.assert_allclose(positions[1], [[1.7, 1.4, 4.3], [4.0, 5.7, 5.4]])

    def test_display_skin_preserves_node_centres_and_radius(self):
        centres = np.array([[0., 0., 0.], [1., .1, .2], [1.8, .6, .4]])
        vertices, _ = tube_geometry(centres, .1, 16)
        rings = vertices.reshape(3, 16, 3)
        np.testing.assert_allclose(rings.mean(axis=1), centres, atol=1e-14)
        np.testing.assert_allclose(np.linalg.norm(rings - centres[:, None], axis=2), .1)

    def test_display_skin_has_only_two_open_ends(self):
        centres = np.array([[0., 0., 0.], [1., 0., 0.], [1.5, .7, .1], [1.7, 1.5, .3]])
        vertices, faces = tube_geometry(centres, .1, 16)
        edges = Counter()
        for quad in faces.reshape(-1, 5)[:, 1:]:
            for a, b in zip(quad, np.roll(quad, -1)):
                edges[tuple(sorted([int(a), int(b)]))] += 1
        self.assertEqual(len(vertices), 4 * 16)
        self.assertTrue(all(count in {1, 2} for count in edges.values()))
        boundary = [edge for edge, count in edges.items() if count == 1]
        self.assertEqual(len(boundary), 2 * 16)
        self.assertTrue(all((a < 16 and b < 16) or (a >= 48 and b >= 48) for a, b in boundary))

    def test_degenerate_display_geometry_rejected(self):
        with self.assertRaises(ValueError):
            tube_geometry([[0., 0., 0.], [0., 0., 0.]], .1)
        with self.assertRaises(ValueError):
            tube_geometry([[0., 0., 0.], [1., 0., 0.], [0., 0., 0.]], .1)


if __name__ == "__main__":
    unittest.main()
