"""Owner-run contract/math checks, independent of a solver or rendering backend."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/stage4"))
from animate_native import EvidenceError, frame_block, integer, require_close, stress_endpoints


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


if __name__ == "__main__":
    unittest.main()
