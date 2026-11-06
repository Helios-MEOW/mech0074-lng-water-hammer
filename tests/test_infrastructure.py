"""Infrastructure tests: these do not execute or validate scientific solvers."""

import hashlib
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("verify", ROOT / "scripts/verify_references.py")
VERIFY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VERIFY)


class References(unittest.TestCase):
    def test_supplied_snapshot(self):
        self.assertEqual(VERIFY.verify(ROOT / "references"), [])

    def test_detects_corruption_missing_and_extra(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            snapshot = root / "CFD_Course-main"
            snapshot.mkdir()
            (snapshot / "a").write_bytes(b"changed")
            (snapshot / "extra").write_bytes(b"extra")
            manifest = {
                "CFD_Course-main/a": hashlib.sha256(b"original").hexdigest(),
                "CFD_Course-main/missing": hashlib.sha256(b"missing").hexdigest(),
            }
            (root / "SHA256.json").write_text(json.dumps(manifest))
            self.assertEqual(
                set(VERIFY.verify(root)),
                {
                    "modified: CFD_Course-main/a",
                    "missing: CFD_Course-main/missing",
                    "unexpected: CFD_Course-main/extra",
                },
            )


class Launchers(unittest.TestCase):
    def invoke(self, kind, args, env=None):
        return subprocess.run(
            ["bash", str(ROOT / f"scripts/run_{kind}.sh"), *args],
            env=env,
            capture_output=True,
            text=True,
        )

    def test_missing_arguments(self):
        for kind in ("lammps", "ovito"):
            with self.subTest(kind=kind):
                self.assertEqual(self.invoke(kind, []).returncode, 2)

    def test_missing_input(self):
        for kind in ("lammps", "ovito"):
            self.assertEqual(self.invoke(kind, ["/nonexistent/input"]).returncode, 2)

    def test_missing_executable(self):
        for kind, var in (("lammps", "LAMMPS_EXECUTABLE"), ("ovito", "OVITO_PYTHON")):
            env = dict(os.environ, **{var: "/nonexistent/executable"})
            self.assertEqual(self.invoke(kind, [str(Path(__file__))], env).returncode, 127)

    def test_arguments_directory_and_exit_status(self):
        with tempfile.TemporaryDirectory(prefix="launcher test ") as d:
            work = Path(d)
            case = work / "case space"
            case.mkdir()
            source = case / "input space"
            source.write_text("fixture")
            fake = work / "fake solver"
            fake.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$PWD" "$@"\nexit 23\n')
            fake.chmod(0o755)
            for kind, var in (("lammps", "LAMMPS_EXECUTABLE"), ("ovito", "OVITO_PYTHON")):
                with self.subTest(kind=kind):
                    env = dict(os.environ, **{var: str(fake)})
                    result = self.invoke(kind, [str(source), "two words", "$(false)"], env)
                    self.assertEqual(result.returncode, 23)
                    expected = [str(case)] + (["-in"] if kind == "lammps" else [])
                    expected += [source.name, "two words", "$(false)"]
                    self.assertEqual(result.stdout.splitlines(), expected)


if __name__ == "__main__":
    unittest.main()
