"""Owner-run parser/checker regression tests; no ANSYS installation required."""
import tempfile
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.stage4.check_verification import collect, compare_cases, equilibrium, indexed, read_rows, scaled_change, require_completed_static_set


class VerificationCheckerTests(unittest.TestCase):
    def test_unknown_commit_keeps_snapshot_hash_gate(self):
        # Isolate provenance from numerical checks. These mocked responses do not
        # stand in for an ANSYS run or test numerical acceptance of a real model.
        source = Path(__file__).resolve().parents[1]/"models/ansys/verification"
        comparisons = [dict(kind="mesh",case_a="L16",case_b="L32",pass_screen=True),
                       dict(kind="interpolation",case_a="L64",case_b="C64",pass_screen=True)]
        for fault in (None,"modified_macro","missing_macro","changed_contract"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as td:
                folder = Path(td)
                for name in ("run_verification.mac","b4_verify_case.mac","cases.json"):
                    shutil.copyfile(source/name,folder/name)
                macro = folder/"b4_verify_case.mac"
                if fault == "modified_macro":
                    macro.write_bytes(macro.read_bytes()+b"\n! changed input\n")
                elif fault == "missing_macro":
                    macro.unlink()
                elif fault == "changed_contract":
                    (folder/"cases.json").write_text("{}")
                with patch("scripts.stage4.check_verification.inspect_case",return_value={"screens_pass":True}), \
                     patch("scripts.stage4.check_verification.compare_cases",return_value=comparisons):
                    if fault == "changed_contract":
                        with self.assertRaises(ValueError):
                            collect(folder,None,"test fixture")
                        continue
                    report = collect(folder,None,"test fixture")
                self.assertIsNone(report["source_commit"])
                self.assertEqual(report["source_commit_basis"],"not_recorded")
                self.assertEqual(report["input_snapshot_hashes_match"],fault is None)
                self.assertEqual(report["numerical_screens_pass"],fault is None)
                if fault is not None:
                    self.assertTrue(report["provenance_errors"])

    def test_completed_saved_set_does_not_require_pre_post1_cnvg_flag(self):
        meta = {"solver_cnvg_raw":0.,"result_sets":1.,"result_load_step":1.,
                "result_substep":1.,"result_time":1.,"result_set_verified":1.}
        log = "*** LOAD STEP     1   SUBSTEP     1  COMPLETED.    CUM ITER = 1\n"
        self.assertIsNone(require_completed_static_set(log,meta))
        for changed in (dict(meta,result_time=.5),dict(meta,result_sets=0.),
                        dict(meta,result_substep=2.),dict(meta,result_time=float("nan"))):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                require_completed_static_set(log,changed)
        for bad_log in ("Solution is done!",log+"*** ERROR ***",log+"B4_VERIFY_CASE_RESULT_SET_INVALID"):
            with self.subTest(bad_log=bad_log), self.assertRaises(ValueError):
                require_completed_static_set(bad_log,meta)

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
