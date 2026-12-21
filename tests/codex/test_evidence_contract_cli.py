"""Running scripts/evidence_contract.py must revalidate the named reports, never exit 0 on nothing."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.codex.test_literature_report_writer import VALID_REPORT
from tests.codex.test_ode_evidence import report as ode_report

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "evidence_contract.py"


class EvidenceContractCliTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.edge = self.root / "evidence/reports/session-1/GAB1__AKT1.md"
        self.edge.parent.mkdir(parents=True)
        self.edge.write_text(VALID_REPORT, encoding="utf-8")

    def run_cli(self, *arguments, cwd=None):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *map(str, arguments)],
                              capture_output=True, text=True, timeout=60, cwd=cwd or self.root)

    def test_no_report_is_a_usage_error_not_a_pass(self):
        for arguments in ([], ["--root", str(self.root)]):
            with self.subTest(arguments=arguments):
                done = subprocess.run([sys.executable, str(SCRIPT), *arguments], capture_output=True, text=True, timeout=60)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("validated nothing", done.stderr)

    def test_missing_report_fails(self):
        done = self.run_cli("evidence/reports/session-1/GAB1__ERK1.md")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("INVALID evidence/reports/session-1/GAB1__ERK1.md", done.stdout)
        self.assertIn("0 of 1 reports valid", done.stdout)

    def test_valid_edge_report_passes_by_relative_or_absolute_path(self):
        for argument in ("evidence/reports/session-1/GAB1__AKT1.md", self.edge):
            with self.subTest(argument=argument):
                done = self.run_cli(argument)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("VALID evidence/reports/session-1/GAB1__AKT1.md", done.stdout)
                self.assertIn("session-1: GAB1 -> AKT1", done.stdout)
                self.assertIn("1 of 1 reports valid", done.stdout)

    def test_project_reached_through_a_symlink_and_working_directory_paths(self):
        link = self.root.parent / (self.root.name + "-link")
        try:
            link.symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are not available")
        self.addCleanup(link.unlink)
        relative = "evidence/reports/session-1/GAB1__AKT1.md"
        cases = (("--root", link, relative), ("--root", link, link / relative), ("--root", self.root, link / relative))
        for case in cases:
            with self.subTest(case=case):
                done = subprocess.run([sys.executable, str(SCRIPT), *map(str, case)], capture_output=True, text=True,
                                      timeout=60, cwd=self.root.parent)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(f"VALID {relative}", done.stdout)
        done = self.run_cli("session-1/GAB1__AKT1.md", cwd=self.edge.parent.parent)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(f"VALID {relative}", done.stdout)

    def test_symlinked_report_and_unreadable_content_fail(self):
        alias = self.edge.with_name("GAB1__ERK1.md")
        try:
            alias.symlink_to(self.edge.name)
        except OSError:
            self.skipTest("symlinks are not available")
        binary = self.edge.with_name("GAB1__SOS1.md")
        binary.write_bytes(b"\xff\xfe not utf-8")
        for path in (alias, binary, self.edge.parent):
            with self.subTest(path=path):
                done = self.run_cli(path)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("INVALID", done.stdout)

    def test_content_and_identity_violations_fail(self):
        wrong_session = self.root / "evidence/reports/session-2/GAB1__AKT1.md"
        wrong_edge = self.root / "evidence/reports/session-1/candidates/AKT1__GAB1.md"
        broken = self.root / "evidence/reports/session-1/GAB1__SOS1.md"
        outside = self.root / "notes/GAB1__AKT1.md"
        for path, content in ((wrong_session, VALID_REPORT), (wrong_edge, VALID_REPORT),
                              (broken, VALID_REPORT.split("```yaml")[0]), (outside, VALID_REPORT)):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            with self.subTest(path=path):
                done = self.run_cli(path)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("INVALID", done.stdout)

    def test_one_invalid_report_fails_the_whole_run(self):
        done = self.run_cli(self.edge, "evidence/reports/session-1/GAB1__ERK1.md")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("VALID evidence/reports/session-1/GAB1__AKT1.md", done.stdout)
        self.assertIn("1 of 2 reports valid", done.stdout)

    def test_ode_claim_report_uses_the_ode_contract(self):
        claim = self.root / "evidence/reports/session-1/ode/binding.md"
        claim.parent.mkdir(parents=True)
        claim.write_text(ode_report(), encoding="utf-8")
        done = self.run_cli(claim)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("VALID evidence/reports/session-1/ode/binding.md", done.stdout)
        claim.write_text(VALID_REPORT, encoding="utf-8")
        done = self.run_cli(claim)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_validation_never_writes(self):
        before = sorted(str(p) for p in self.root.rglob("*"))
        content = self.edge.read_bytes()
        self.run_cli(self.edge, "evidence/reports/session-1/GAB1__ERK1.md")
        self.assertEqual(sorted(str(p) for p in self.root.rglob("*")), before)
        self.assertEqual(self.edge.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
