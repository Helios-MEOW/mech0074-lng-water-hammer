"""Owner-run regression tests; no ANSYS, reference results or simulations."""
import tempfile
import unittest
from pathlib import Path

from scripts.stage4.check_loop_pressure import (
    disposition, field_screen, inspect_logs, pressure_balance, screen,
    terminal_reaction_screen,
)


class LoopPressureTests(unittest.TestCase):
    def test_zero_prediction_uses_absolute_floor_and_signed_difference(self):
        self.assertFalse(screen("zero", [(1, 2e-8, 0.)], .01, 1e-8)["pass"])
        self.assertTrue(screen("negative", [(1, -101., -100.)], .01, .1)["pass"])
        self.assertFalse(screen("sign", [(1, 100., -100.)], .01, .1)["pass"])

    def test_empty_and_nonfinite_samples_are_not_passes(self):
        for pairs in ([], [(1, float("nan"), 0.)], [(1, 0., float("inf"))]):
            with self.subTest(pairs=pairs), self.assertRaises(ValueError):
                screen("invalid", pairs, .01, 1.)

    def test_axial_wall_force_requires_pressure_offset(self):
        thermal = {(1, 1): {"N_N": 100.}}
        pressure = {(1, 1): {"N_N": 1010.}}
        correct = field_screen("wall", pressure, thermal, ("N_N",), .001, .1, .1, {"N_N": 1000.})
        omitted = field_screen("wall", pressure, thermal, ("N_N",), .001, .1, .1)
        self.assertTrue(correct["pass"])
        self.assertFalse(omitted["pass"])

    def test_terminal_reaction_shift_uses_negative_applied_force(self):
        old = {(1,): dict(FX_N=4., FY_N=0., FZ_N=0.)}
        new = {(1,): dict(FX_N=-96., FY_N=-3., FZ_N=0.)}
        terminal = {(1, 2): dict(FX_N=100., FY_N=3., FZ_N=0.)}
        self.assertTrue(terminal_reaction_screen(new, old, terminal)["pass"])
        new[(1,)]["FY_N"] = 3.
        self.assertFalse(terminal_reaction_screen(new, old, terminal)["pass"])

    def test_end_load_moment_requires_its_lever_arm(self):
        nodes = {(1,): dict(X_m=0., Y_m=0., Z_m=0.),
                 (2,): dict(X_m=2., Y_m=0., Z_m=0.)}
        anchors = {(1,): dict(FX_N=0., FY_N=-3., FZ_N=0., MX_Nm=0., MY_Nm=0., MZ_Nm=-6.)}
        corrections = {2: (0., 3., 0.)}
        self.assertEqual(pressure_balance(nodes, anchors, [], 0., corrections), ((0., 0., 0.), (0., 0., 0.)))
        anchors[(1,)]["MZ_Nm"] = 0.
        self.assertEqual(pressure_balance(nodes, anchors, [], 0., corrections)[1], (0., 0., 6.))

    def test_unmatched_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            field_screen("ids", {(1,): {"U": 0.}}, {(2,): {"U": 0.}}, ("U",), .01, 1.)

    def test_log_completion_allows_raw_zero_but_rejects_error(self):
        meta = dict(result_sets=1., result_load_step=1., result_substep=1.,
                    result_time=1., result_set_verified=1., solver_cnvg_raw=0.)
        text = ("RELEASE 2024 R1\n*** LOAD STEP 1 SUBSTEP 1 COMPLETED.\n"
                "B4_LOOP_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS\n")
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            path = folder/"PP32_solver.out"
            self.assertFalse(inspect_logs(folder, "PP32", meta, {})["completion_verified"])
            path.write_text(text)
            self.assertTrue(inspect_logs(folder, "PP32", meta, {})["completion_verified"])
            for bad in (text+"*** ERROR ***", text+"B4_LOOP_CASE_RESULT_SET_INVALID",
                        text.replace("COMPLETED.", "STOPPED.")):
                path.write_text(bad)
                self.assertTrue(inspect_logs(folder, "PP32", meta, {})["errors"])

    def test_completed_log_without_release_keeps_version_unknown(self):
        meta = dict(result_sets=1., result_load_step=1., result_substep=1.,
                    result_time=1., result_set_verified=1., solver_cnvg_raw=0.)
        text = ("*** LOAD STEP 1 SUBSTEP 1 COMPLETED.\n"
                "B4_LOOP_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS\n")
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            (folder/"PP32_solver.out").write_text(text)
            result = inspect_logs(folder, "PP32", meta, {})
            self.assertTrue(result["completion_verified"])
            self.assertEqual(result["errors"], [])
            self.assertEqual(result["solver_releases"], [])
            self.assertIn("solver release banner (version unconfirmed)", result["missing"])
            (folder/"PP32_solver.out").write_text(text+"*** ERROR ***")
            self.assertFalse(inspect_logs(folder, "PP32", meta, {})["completion_verified"])

    def test_completed_warning_log_still_requires_review(self):
        meta = dict(result_sets=1., result_load_step=1., result_substep=1.,
                    result_time=1., result_set_verified=1., solver_cnvg_raw=0.)
        text = ("*** WARNING ***\nNo vertical acceleration input.\n"
                "*** LOAD STEP 1 SUBSTEP 1 COMPLETED.\n"
                "B4_LOOP_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS\n")
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            (folder/"PT32_solver.out").write_text(text)
            result = inspect_logs(folder, "PT32", meta, {})
            self.assertTrue(result["completion_verified"])
            self.assertEqual(result["errors"], [])
            self.assertTrue(result["warnings"])

    def test_missing_logs_cannot_be_labelled_completed_review(self):
        self.assertEqual(disposition(True, {}), "numerical_screens_pass_solver_logs_pending")
        self.assertEqual(disposition(False, {}), "incomplete_or_numerical_review_required")
        logs = {cid: dict(completion_verified=True, errors=[]) for cid in ("PT32", "PG32", "PP32", "PX32")}
        self.assertEqual(disposition(True, logs), "numerical_screens_pass_review_pending")
        logs["PP32"]["errors"] = ["solver error"]
        self.assertEqual(disposition(True, logs), "numerical_screens_pass_solver_log_failure")


if __name__ == "__main__":
    unittest.main()
