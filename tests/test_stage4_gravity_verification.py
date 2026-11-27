"""Owner-run regression checks of gravity reporting; no ANSYS required."""
import tempfile
import unittest
from pathlib import Path

from scripts.stage4.check_gravity import (
    QOIS, compare, force_moment_residual, read_metrics, require_gravity_log,
)


class GravityVerificationTests(unittest.TestCase):
    def test_weight_moment_requires_reaction_lever_arm(self):
        nodes = {(1,): dict(X_m=0.,Y_m=0.,Z_m=0.),
                 (2,): dict(X_m=1.,Y_m=0.,Z_m=0.)}
        anchors = {k: dict(FX_N=0.,FY_N=0.,FZ_N=3.,MX_Nm=3.,MY_Nm=0.,MZ_Nm=0.)
                   for k in nodes}
        masses = [(3., (.5,1.,0.))]
        self.assertEqual(force_moment_residual(nodes,anchors,masses,2.), ((0.,0.,0.),(0.,0.,0.)))
        anchors[(2,)]["MY_Nm"] = 1.
        self.assertEqual(force_moment_residual(nodes,anchors,masses,2.)[1], (0.,1.,0.))
        for row in anchors.values():
            row["FZ_N"] = -3.
        self.assertEqual(force_moment_residual(nodes,anchors,masses,2.)[0][2], -12.)

    def test_metrics_reject_duplicate_nonfinite_and_malformed_rows(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"metrics.csv"
            for text in ("Metric,Value\nx,1\nx,2\n", "Metric,Value\nx,nan\n",
                         "Metric,Value\nx,1,2\n", "Metric,Value\nx\n", "Metric,Value\n"):
                with self.subTest(text=text):
                    path.write_text(text)
                    with self.assertRaises(ValueError):
                        read_metrics(path)

    def test_completed_gravity_log_allows_raw_zero_but_rejects_failure(self):
        meta = dict(result_sets=1.,result_load_step=1.,result_substep=1.,
                    result_time=1.,result_set_verified=1.,solver_cnvg_raw=0.)
        text = ("Stage 4 G64 gravity and contained-liquid weight diagnostic\n"
                "*** LOAD STEP 1 SUBSTEP 1 COMPLETED.\n"
                "B4_GRAVITY_EXPORTS_COMPLETE_REVIEW_CHECKS\n")
        require_gravity_log(text,meta,"G64")
        for bad in (text.replace("COMPLETED.","STOPPED."), text+"*** ERROR ***",
                    text+"B4_GRAVITY_RESULT_SET_INVALID", text.replace("G64","G32")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                require_gravity_log(bad,meta,"G64")

    def test_comparison_uses_fine_reference_and_requires_valid_cases(self):
        q = {key:100. for key in QOIS}
        results = {"G32":dict(screens_pass=True,qoi=dict(q,top_uz_m=101.)),
                   "G64":dict(screens_pass=True,qoi=q)}
        row = next(r for r in compare(results) if r["quantity"]=="top_uz_m")
        self.assertEqual(row["change"],.01)
        self.assertTrue(row["pass"])
        results["G64"]["screens_pass"] = False
        self.assertTrue(all(not r["pass"] for r in compare(results)))
        self.assertTrue(all(not r["pass"] for r in compare({})))

    def test_near_zero_does_not_hide_finite_difference(self):
        q = {key:0. for key in QOIS}
        results = {"G32":dict(screens_pass=True,qoi=dict(q,top_uz_m=2e-9)),
                   "G64":dict(screens_pass=True,qoi=q)}
        row = next(r for r in compare(results) if r["quantity"]=="top_uz_m")
        self.assertTrue(row["absolute_comparison"])
        self.assertFalse(row["pass"])


if __name__ == "__main__":
    unittest.main()

