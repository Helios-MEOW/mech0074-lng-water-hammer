"""Owner-run parser/checker regression tests; no ANSYS installation required."""
import tempfile
import unittest
from pathlib import Path

from scripts.stage4.check_verification import compare_cases, equilibrium, indexed, read_rows, scaled_change


class VerificationCheckerTests(unittest.TestCase):
    def test_rejects_nonfinite_and_malformed_exports(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"data.csv"
            for content in ("Node,U\n1,nan\n", "Node,U\n1,2,3\n", "Node,U\n1\n", "Node,U\n"):
                with self.subTest(content=content):
                    path.write_text(content)
                    with self.assertRaises(ValueError):
                        read_rows(path,"Node,U")

    def test_rejects_duplicate_or_fractional_node_ids(self):
        for rows in ([{"Node":1.},{"Node":1.}], [{"Node":1.5}], [{"Node":2.}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                indexed(rows,("Node",),{(1,)})

    def test_equilibrium_includes_offset_force_moment(self):
        nodes = {(1,):dict(X_m=0.,Y_m=0.,Z_m=0.),(2,):dict(X_m=2.,Y_m=0.,Z_m=0.)}
        anchors = {(1,):dict(FX_N=0.,FY_N=-3.,FZ_N=0.,MX_Nm=0.,MY_Nm=0.,MZ_Nm=-6.),
                   (2,):dict(FX_N=0.,FY_N=3.,FZ_N=0.,MX_Nm=0.,MY_Nm=0.,MZ_Nm=0.)}
        force,moment,_,_ = equilibrium(nodes,anchors)
        self.assertEqual(force,0.)
        self.assertEqual(moment,0.)
        anchors[(1,)]["MZ_Nm"] = 0.
        self.assertEqual(equilibrium(nodes,anchors)[1],6.)

    def test_near_zero_uses_absolute_change(self):
        self.assertEqual(scaled_change(0.,0.,1e-9),(0.,True))
        self.assertEqual(scaled_change(-1.,1.,1e-9),(2.,False))

    def test_missing_results_cannot_pass_mesh_screen(self):
        comparisons = compare_cases({}, {"screening_tolerances":{"mesh_relative_change":.01}})
        self.assertTrue(comparisons)
        self.assertTrue(all(not c["usable"] and not c["pass_screen"] for c in comparisons))


if __name__ == "__main__":
    unittest.main()
