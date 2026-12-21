"""No module under scripts/ may exit 0 silently when run directly.

An agent that runs a library module as if it were a validator must not read "exit 0, no output" as a pass.
Every module is therefore either a command (its own ``__main__`` block) or carries the library guard, which
exits non-zero and says that nothing was validated.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = "is a library module: running it does nothing and validates nothing."
ENTRY_POINT = re.compile(r"""^if __name__ == ["']__main__["']:""", re.M)
# The calibration bundle runtime is copied into jobs byte for byte; compare.py is only imported by run.py there.
BUNDLE_RUNTIME = {"scripts/jobs/runtime/compare.py"}


def modules() -> list[Path]:
    return sorted(path for path in (ROOT / "scripts").rglob("*.py")
                  if path.name != "__init__.py" and "__pycache__" not in path.parts)


class ScriptEntryPointTests(unittest.TestCase):
    def test_every_module_is_a_command_or_guarded(self):
        missing = [path.relative_to(ROOT).as_posix() for path in modules()
                   if path.relative_to(ROOT).as_posix() not in BUNDLE_RUNTIME
                   and not ENTRY_POINT.search(path.read_text(encoding="utf-8"))]
        self.assertEqual(missing, [], "add a command entry point, or the library guard: "
                         'if __name__ == "__main__": raise SystemExit("<path> ' + GUARD + '")')

    def test_guard_names_its_own_file(self):
        for path in modules():
            text = path.read_text(encoding="utf-8")
            if GUARD in text:
                with self.subTest(path=path):
                    self.assertIn(f'raise SystemExit("{path.relative_to(ROOT).as_posix()} {GUARD}', text)

    def test_guarded_modules_fail_when_run_directly(self):
        guarded = [path for path in modules() if GUARD in path.read_text(encoding="utf-8")]
        self.assertGreater(len(guarded), 30)
        for pythonpath in (None, str(ROOT)):  # with the repo importable the guard itself must fire
            env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
            if pythonpath:
                env["PYTHONPATH"] = pythonpath
            for path in guarded:
                with self.subTest(path=path.relative_to(ROOT).as_posix(), pythonpath=bool(pythonpath)):
                    done = subprocess.run([sys.executable, "-B", str(path), "some-report.md"], cwd=ROOT, env=env,
                                          capture_output=True, text=True, timeout=60)
                    self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
                    self.assertTrue(done.stderr.strip())
                    self.assertEqual(done.stdout, "")


if __name__ == "__main__":
    unittest.main()
