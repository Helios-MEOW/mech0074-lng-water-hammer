"""Owner-run regressions for combined-state accounting; no ANSYS required."""
import math
import tempfile
import unittest
from pathlib import Path

from scripts.stage4.check_cold_baseline import disposition, superposition_screen
from scripts.stage4.check_loop_pressure import (
    AREA, MODULUS, NU, inspect_logs, pressure_predictions,
)


class ColdBaselineTests(unittest.TestCase):
    def test_signed_superposition_allows_cancellation(self):
        thermal = {(1,): {"UY": -25., "UZ": 0.}}
        gravity = {(1,): {"UY": 0., "UZ": -20.}}
        pressure = {(1,): {"UY": .2, "UZ": 0.}}
        total = {(1,): {"UY": -24.8, "UZ": -20.}}
        self.assertTrue(superposition_screen("sum", total, [thermal, gravity, pressure],
                                             ("UY", "UZ"), 1e-6, 1e-8)["pass"])
        total[(1,)]["UY"] = 25.2
        self.assertFalse(superposition_screen("wrong sign", total, [thermal, gravity, pressure],
                                              ("UY", "UZ"), 1e-6, 1e-8)["pass"])

    def test_missing_component_and_unmatched_locations_rejected(self):
        values = {(1,): {"F": 1.}}
        for components in ([], [{(2,): {"F": 1.}}]):
            with self.subTest(components=components), self.assertRaises(ValueError):
                superposition_screen("bad", values, components, ("F",), .01, 1.)

    def test_pressure_decomposition_includes_common_ambient(self):
        full = pressure_predictions(700000., 101325.)
        gauge = pressure_predictions(598675., 0.)
        ambient = pressure_predictions(101325., 101325.)
        for a, b, c in zip(full, gauge, ambient):
            self.assertTrue(math.isclose(a, b+c, rel_tol=1e-12, abs_tol=1e-12))
        self.assertLess(full[0], gauge[0])

    def test_equal_pressures_do_not_give_zero_wall_state(self):
        thrust, lame, strain, _ = pressure_predictions(101325., 101325.)
        self.assertTrue(math.isclose(thrust, -101325.*AREA, rel_tol=1e-12))
        self.assertAlmostEqual(lame, -101325., places=7)
        self.assertTrue(math.isclose(strain, -(1-2*NU)*101325./MODULUS, rel_tol=1e-12))
        with self.assertRaises(ValueError):
            pressure_predictions(float("nan"), 0.)

    def test_cold_log_needs_matching_completion_marker(self):
        meta = dict(result_sets=1., result_load_step=1., result_substep=1.,
                    result_time=1., result_set_verified=1., solver_cnvg_raw=0.)
        completed = "*** LOAD STEP 1 SUBSTEP 1 COMPLETED.\n"
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            path = folder/"OL32_solver.out"
            path.write_text(completed+"B4_LOOP_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS\n")
            self.assertFalse(inspect_logs(folder,"OL32",meta,{},
                marker_prefix="B4_COLD_CASE")["completion_verified"])
            path.write_text(completed+"B4_COLD_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS\n")
            result = inspect_logs(folder,"OL32",meta,{},marker_prefix="B4_COLD_CASE")
            self.assertTrue(result["completion_verified"])
            self.assertEqual(result["solver_releases"], [])
            path.write_text(path.read_text()+"B4_COLD_CASE_RESULT_SET_INVALID\n")
            self.assertFalse(inspect_logs(folder,"OL32",meta,{},
                marker_prefix="B4_COLD_CASE")["completion_verified"])

    def test_three_complete_logs_still_need_engineering_review(self):
        logs = {c:dict(completion_verified=True,errors=[]) for c in ("PH32","OL32","OX32")}
        self.assertEqual(disposition(True,logs),"cold_numerical_screens_pass_review_pending")
        del logs["PH32"]
        self.assertEqual(disposition(True,logs),"cold_numerical_screens_pass_solver_logs_pending")
        self.assertEqual(disposition(False,logs),"cold_numerical_review_required")


if __name__ == "__main__":
    unittest.main()
