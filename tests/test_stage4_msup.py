"""Owner-run checker tests; they do not replace native MAPDL validation."""
import tempfile
import unittest
from pathlib import Path

from scripts.stage4.check_msup import compare_grids, index_rows, numeric_rows


class ModalReviewTests(unittest.TestCase):
    def test_equal_peaks_do_not_hide_phase_error(self):
        reference = {(i, 0): {"U_increment_max_m": value} for i, value in enumerate([0.0, 1.0, 0.0])}
        delayed = {(i, 0): {"U_increment_max_m": value} for i, value in enumerate([0.0, 0.0, 1.0])}
        report = compare_grids(reference, delayed, ("U_increment_max_m",), 0.001)
        self.assertEqual(report[0]["peak_error"], 0.0)
        self.assertFalse(report[0]["passed"])

    def test_cold_offset_cannot_hide_wrong_dynamic_stress(self):
        reference = {(i, 0): {"Sigma_max_Pa": value} for i, value in enumerate([1e9, 1e9+1e5])}
        candidate = {(i, 0): {"Sigma_max_Pa": value} for i, value in enumerate([1e9, 1e9+2e5])}
        report = compare_grids(reference, candidate, ("Sigma_max_Pa",), 0.001)
        self.assertTrue(report[0]["passed"])
        self.assertFalse(report[1]["passed"])

    def test_zero_reference_uses_declared_absolute_scale(self):
        reference = {(0, 1): {"FX_N": 0.0}, (1, 1): {"FX_N": 0.0}}
        candidate = {(0, 1): {"FX_N": 0.0}, (1, 1): {"FX_N": 0.5}}
        self.assertTrue(all(x["passed"] for x in compare_grids(reference, candidate, ("FX_N",), 0.001)))
        candidate[(1, 1)]["FX_N"] = 2.0
        self.assertFalse(compare_grids(reference, candidate, ("FX_N",), 0.001)[0]["passed"])

    def test_anchor_identity_is_not_silently_remapped(self):
        with self.assertRaises(ValueError):
            compare_grids({(0, 1): {"FX_N": 1.0}}, {(0, 2): {"FX_N": 1.0}}, ("FX_N",), 0.001)

    def test_duplicate_and_incomplete_grids_are_rejected(self):
        rows = [{"Time_s": 0.0}, {"Time_s": 0.1}, {"Time_s": 0.2}]
        self.assertEqual(len(index_rows(rows, "History", 2, 0.1)), 3)
        with self.assertRaises(ValueError):
            index_rows(rows + [rows[1]], "History", 2, 0.1)
        with self.assertRaises(ValueError):
            index_rows(rows[:-1], "History", 2, 0.1)

    def test_off_grid_times_are_not_interpolated(self):
        with self.assertRaises(ValueError):
            index_rows([{"Time_s": 0.0}, {"Time_s": 0.1001}], "History", 1, 0.1)

    def test_nonfinite_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "history.csv"
            p.write_text("Time_s,U_m\n0,nan\n")
            with self.assertRaises(ValueError):
                numeric_rows(p, ("Time_s", "U_m"))


if __name__ == "__main__":
    unittest.main()
