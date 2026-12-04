"""Owner-run synthetic regression checks. No ANSYS or coursework simulation."""
import csv
import hashlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/stage4"))
from response_suite.analysis import (Case, EvidenceError, Series, check_clock, compare_series,
                                     entity_rows, load_case, match_locations, matching_indices, read_table)
from response_suite.style import axis_label, clean_label

SETTINGS = {"relative_tolerance": 0.01, "time_atol_s": 1e-10, "coordinate_atol_m": 1e-7,
            "absolute_tolerances_SI": {"m": 1e-7, "N": 1, "N m": 1, "Pa": 100}}


def series(values, times=None, unit="m"):
    if times is None:
        times = np.linspace(0, 1, len(values))
    return Series("test.du", "Test_displacement", r"\Delta u_x", unit, "mm", 1000,
                  np.asarray(times, dtype=float), np.asarray(values, dtype=float), True)


class ComparisonTests(unittest.TestCase):
    def test_largest_waveform_error_is_located_separately_from_peak(self):
        metric, _ = compare_series(series([0, 2, .5, 0], [0, 1, 2, 3]),
                                   series([0, 2, 1, 0], [0, 1, 2, 3]), SETTINGS, "convergence")
        self.assertEqual(metric["peak_error_percent"], 0)
        self.assertEqual(metric["baseline_peak_time_s"], 1)
        self.assertEqual(metric["max_difference_time_s"], 2)
        self.assertEqual(metric["baseline_at_max_difference_SI"], .5)
        self.assertEqual(metric["reference_at_max_difference_SI"], 1)

    def test_identical_histories_have_no_distinguished_error_time(self):
        metric, _ = compare_series(series([0, 1, 0]), series([0, 1, 0]), SETTINGS, "convergence")
        self.assertIsNone(metric["max_difference_time_s"])
        self.assertIsNone(metric["baseline_at_max_difference_SI"])
        self.assertIsNone(metric["reference_at_max_difference_SI"])

    def test_known_amplitude_error(self):
        metric, difference = compare_series(series([0, 0.99, 0]), series([0, 1, 0]), SETTINGS, "convergence")
        self.assertAlmostEqual(metric["waveform_error_percent"], 1)
        self.assertAlmostEqual(metric["peak_error_percent"], 1)
        np.testing.assert_allclose(difference, [0, -0.01, 0])

    def test_same_peak_can_hide_timing_error(self):
        metric, _ = compare_series(series([0, 1, 0, 0]), series([0, 0, 1, 0]), SETTINGS, "convergence")
        self.assertEqual(metric["peak_error_percent"], 0)
        self.assertEqual(metric["waveform_error_percent"], 100)
        self.assertEqual(metric["screen"], "review_required")
        self.assertNotEqual(metric["peak_time_difference_s"], 0)

    def test_fine_grid_peak_is_not_decimated_away(self):
        metric, _ = compare_series(series([0, 1, 0]), series([0, 2, 1, 0, 0]), SETTINGS, "convergence")
        self.assertEqual(metric["max_absolute_difference_SI"], 0)
        self.assertEqual(metric["reference_abs_peak_SI"], 2)
        self.assertEqual(metric["peak_error_percent"], 50)
        self.assertEqual(metric["screen"], "review_required")

    def test_zero_reference_uses_absolute_tolerance(self):
        metric, _ = compare_series(series([0, 5e-8, 0]), series([0, 0, 0]), SETTINGS, "convergence")
        self.assertIsNone(metric["waveform_error_percent"])
        self.assertIsNone(metric["peak_time_difference_s"])
        self.assertEqual(metric["normalization"], "absolute_tolerance_only")
        self.assertEqual(metric["screen"], "within_declared_screen")

    def test_large_response_against_zero_fails(self):
        metric, _ = compare_series(series([0, 1e-3, 0]), series([0, 0, 0]), SETTINGS, "convergence")
        self.assertEqual(metric["screen"], "review_required")

    def test_design_is_not_given_a_convergence_pass(self):
        metric, _ = compare_series(series([0, 1, 0]), series([0, 2, 0]), SETTINGS, "design")
        self.assertEqual(metric["screen"], "not_a_convergence_test")

    def test_nested_clocks_and_non_nested_rejection(self):
        np.testing.assert_array_equal(matching_indices(np.array([0, .5, 1]), np.linspace(0, 1, 5), 1e-10), [0, 2, 4])
        with self.assertRaises(EvidenceError):
            matching_indices(np.array([0, .4, 1]), np.linspace(0, 1, 5), 1e-10)
        with self.assertRaises(EvidenceError):
            matching_indices(np.array([0, .5, 1]), np.array([.001, .501, 1.001]), 1e-10)

    def test_duplicate_or_missing_times_are_rejected(self):
        with self.assertRaises(EvidenceError):
            check_clock(np.array([0, .5, .5]), np.array([0, .5, 1]), 1e-10)
        with self.assertRaises(EvidenceError):
            check_clock(np.array([0, 1]), np.array([0, .5, 1]), 1e-10)

    def test_numeric_entity_ids_do_not_hide_duplicates(self):
        data = np.array([[0, 17, 1], [.5, 17, 2], [.5, 17, 3]])
        with self.assertRaises(EvidenceError):
            entity_rows(data, [17], np.array([0, .5, 1]), 1e-10)

    def test_physical_coordinates_control_mesh_correspondence(self):
        b = Case("B32", {}, {}, {"bend1": np.array([1., 2., 0.])}, [])
        r = Case("M64", {}, {}, {"bend1": np.array([1., 2., 0.])}, [])
        match_locations(b, r, "convergence", 1e-7)
        r.coordinates["bend1"][1] += 2
        with self.assertRaises(EvidenceError):
            match_locations(b, r, "convergence", 1e-7)
        match_locations(b, r, "design", 1e-7)

    def test_hash_and_nonfinite_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.csv"
            path.write_bytes(b"Time_s,q\r\n0,1\r\n1,2\r\n")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            read_table(path, ["Time_s", "q"], {"sha256": digest})
            path.write_bytes(b"Time_s,q\r\n0,1\r\n1,NaN\r\n")
            with self.assertRaises(EvidenceError):
                read_table(path, ["Time_s", "q"], {"sha256": digest})
            with self.assertRaises(EvidenceError):
                read_table(path, ["Time_s", "q"], {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()})

    def test_incremental_resultant_is_norm_of_vector_difference(self):
        # Total force rotates without changing its magnitude. The load increment
        # is nonzero; subtracting scalar magnitudes would lose it.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "case"
            folder.mkdir()
            spec = {"folder": "case", "run_id": "BT", "cold_id": "BC", "steps": 1,
                    "dt_s": 1., "duration_s": 1., "initialization_offset_s": .001,
                    "bends": [2, 3, 4, 5], "anchors": [1, 6], "files": {}}

            def write(name, header, rows):
                stream = io.StringIO(newline="")
                writer = csv.writer(stream)
                writer.writerow(header)
                writer.writerows(rows)
                raw = stream.getvalue().encode()
                (folder / name).write_bytes(raw)
                spec["files"][name] = {"sha256": hashlib.sha256(raw).hexdigest()}

            write("BT_History.csv", ["Time_s", "U_increment_max_m", "U_total_max_m", "Sigma_min_Pa", "Sigma_max_Pa"], [[0, 0, 0, -1, 1], [1, 0, 0, -1, 1]])
            write("BT_BendMotion.csv", ["Time_s", "Node", "UX_m", "UY_m", "UZ_m", "dUX_m", "dUY_m", "dUZ_m"], [[t, n, 0, 0, 0, 0, 0, 0] for t in [0, 1] for n in [2, 3, 4, 5]])
            write("BT_Anchors.csv", ["Time_s", "Node", "FX_N", "FY_N", "FZ_N", "MX_Nm", "MY_Nm", "MZ_Nm"], [[t, n, 1-t, t, 0, 0, 0, 0] for t in [0, 1] for n in [1, 6]])
            write("BC_NodeDisplacements.csv", ["Node", "X_m", "Y_m", "Z_m", "UX_m", "UY_m", "UZ_m"], [[n, n, 0, 0, 0, 0, 0] for n in range(1, 7)])
            write("BT_RunStatus.csv", ["Metric", "Value"], [["transient_steps", 1], ["result_sets", 3], ["structural_dt_s", 1], ["duration_s", 1], ["initialization_offset_s", .001]])
            case = load_case(root, "B32", spec, SETTINGS)
            self.assertAlmostEqual(case.series["anchor1.df_norm"].values[-1], 2**.5)
            np.testing.assert_array_equal(case.series["anchor1.f_norm"].values, [1, 1])

    def test_plain_labels_and_intentional_math_subscripts(self):
        self.assertEqual(clean_label("B32T_History\n  peak\x00_value"), "B32T History peak value")
        self.assertIn("u_x", axis_label(r"\Delta u_x", "mm"))
        self.assertIn(r"\mathrm{kN\,m}", axis_label("M", "kN m"))

    def test_local_figure_export_smoke(self):
        from response_suite.plots import save_comparison
        b = series([0, 1, 0])
        r = series([0, 1.01, 0])
        metric, difference = compare_series(b, r, SETTINGS, "convergence")
        base = SimpleNamespace(name="B32", spec={"label": "Baseline_B32", "nonpositive_pressure_time_s": .2}, series={b.key: b})
        ref = SimpleNamespace(name="M64", spec={"label": "Finer_M64", "nonpositive_pressure_time_s": .2}, series={r.key: r})
        pair = {"id": "test_mesh", "title": "Mesh_comparison", "kind": "convergence"}
        with tempfile.TemporaryDirectory() as tmp:
            files = save_comparison(base, ref, b.key, metric, difference, pair, Path(tmp), ["pdf", "svg", "png"], 100, .01)
            self.assertEqual(len(files), 3)
            self.assertTrue(all((Path(tmp) / f).stat().st_size > 0 for f in files))
            svg = next(Path(tmp) / f for f in files if f.endswith(".svg")).read_text()
            self.assertNotIn("Baseline_B32", svg)
            self.assertIn("Baseline B32", svg)


if __name__ == "__main__":
    unittest.main()
