from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from scripts.capture import recover
from scripts.capture.transcripts import project_slug

ROOT = Path(__file__).resolve().parents[2]
AID = "agent-1"
REPORT = "# Curation report\n\nAll done."


def events(session="sess-1", report=REPORT):
    ev = [{"type": "user", "timestamp": "2026-10-05T00:00:00Z", "message": {"content": "Curate"}}]
    if session:
        ev += [
            {"type": "assistant", "timestamp": "2026-10-05T00:00:01Z", "message": {"id": "one", "usage": {"input_tokens": 1, "output_tokens": 1}, "content": [
                {"type": "tool_use", "id": "call", "name": "mcp__neko-agent__create_session", "input": {}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "call",
                                                      "content": f"Session created: {session}"}]}},
        ]
    ev.append({"type": "assistant", "timestamp": "2026-10-05T00:00:10Z", "message": {"id": "two", "usage": {"input_tokens": 1, "output_tokens": 1}, "content": [
        {"type": "tool_use", "id": "hand", "name": "SubagentHandback", "input": {"message": report}}]}})
    return ev


class RecoverTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.root, self.troot = base / "proj", base / "projects"
        self.root.mkdir()
        self.troot.mkdir()

    def place(self, main="uuid-1", session="sess-1", aid=AID):
        d = self.troot / project_slug(self.root) / main / "subagents"
        d.mkdir(parents=True, exist_ok=True)
        path = d / f"agent-{aid}.jsonl"
        path.write_text("".join(json.dumps(e) + "\n" for e in events(session)), encoding="utf-8")
        return path

    def run_recover(self, specialist="network-curator", agent=AID, session=None):
        return recover.recover(self.root, specialist, agent, session, self.troot)

    def test_recovers_missing_network_curator_capture(self):
        self.place()
        result = self.run_recover()
        self.assertEqual(result["status"], "recorded")
        self.assertEqual(result["session_id"], "sess-1")
        cap = self.root / result["capture_path"]
        self.assertTrue(cap.is_dir())
        index = json.loads((self.root / "runs/index.json").read_text())
        self.assertTrue(any(r.get("capture_path") == result["capture_path"] for r in index["runs"]))
        report = self.root / "runs/network-curator/sess-1/report.md"
        self.assertEqual(report.read_bytes(), (cap / "final_report.md").read_bytes())

    def test_already_recorded_is_noop(self):
        self.place()
        self.run_recover()
        snap = {p: p.read_bytes() for p in (self.root / "runs").rglob("*") if p.is_file()}
        result = self.run_recover()
        self.assertEqual(result["status"], "already-recorded")
        self.assertEqual(result["session_id"], "sess-1")
        self.assertEqual({p: p.read_bytes() for p in (self.root / "runs").rglob("*") if p.is_file()}, snap)

    def test_indexed_capture_with_missing_report_recreates_it(self):
        self.place()
        self.run_recover()
        report = self.root / "runs/network-curator/sess-1/report.md"
        expected = report.read_bytes()
        report.unlink()
        result = self.run_recover()
        self.assertEqual(result["status"], "recorded")
        self.assertEqual(report.read_bytes(), expected)

    def test_session_mismatch_refused_without_recording(self):
        self.place()
        with self.assertRaisesRegex(ValueError, "binds session sess-1, not other.*check --agent-id; nothing was recorded"):
            self.run_recover(session="other")
        self.assertFalse((self.root / "runs").exists())

    def test_session_given_but_none_bound_refused(self):
        self.place(session=None)
        with self.assertRaisesRegex(ValueError, "binds no session"):
            self.run_recover(session="sess-1")
        self.assertFalse((self.root / "runs").exists())

    def test_no_and_two_transcript_matches_fail(self):
        with self.assertRaisesRegex(ValueError, "no transcript"):
            self.run_recover()
        self.place("uuid-1")
        self.place("uuid-2")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.run_recover()
        self.assertFalse((self.root / "runs").exists())

    def test_unknown_specialist_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown specialist"):
            self.run_recover(specialist="not-a-specialist")

    def test_bad_agent_id_rejected(self):
        for bad in ("../x", "a/b", "", "a" * 129):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "agent id"):
                self.run_recover(agent=bad)

    def test_unbound_invocation_reported(self):
        self.place(session=None)
        result = self.run_recover()
        self.assertEqual(result["status"], "unbound")
        self.assertIsNone(result["session_id"])
        self.assertTrue((self.root / result["capture_path"]).is_dir())
        self.assertIsNone(result["report_md"])

    def test_reviewer_run_is_recorded_from_its_own_final_message(self):
        # a reviewer has no session: session=None events are a brief and a handback report
        self.place(session=None)
        for role in ("scientific-reviewer", "reproducibility-auditor"):
            result = self.run_recover(specialist=role)
            self.assertEqual((result["status"], result["session_id"]), ("recorded", None))
            self.assertEqual(result["capture_path"], f"runs/{role}/{AID}")
            folder = self.root / result["capture_path"]
            self.assertEqual((folder / "report.md").read_text(), REPORT + "\n")
            self.assertEqual((folder / "task.txt").read_text(), "Curate\n")
            meta = json.loads((folder / "invocation.json").read_text())
            self.assertEqual((meta["record_type"], meta["specialist"], meta["invocation_id"]), ("review", role, AID))
            self.assertEqual(result["review"], {"path": f"runs/{role}/{AID}/report.md",
                                                "sha256": meta["report_sha256"]})
            self.assertEqual(self.run_recover(specialist=role)["review"], result["review"])  # identical retry
            with self.assertRaisesRegex(ValueError, "no session"):
                self.run_recover(specialist=role, session="sess-1")
        self.assertFalse((self.root / "runs/orchestrator").exists())  # never filed as an unbound specialist run
        # a transcript that changed after recording is refused, never silently re-recorded
        self.place(session=None).write_text("".join(
            json.dumps(e) + "\n" for e in events(None, report="# Different verdict")), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            self.run_recover(specialist="scientific-reviewer")

    def test_request_echo_events_do_not_duplicate_tool_calls(self):
        # Claude Code also logs each API request; those events repeat earlier tool blocks
        path = self.place()
        echo = {"type": "api-request-blob", "message": {"content": [
            block for event in events() for block in event["message"]["content"] if isinstance(block, dict)]}}
        rows = events()
        path.write_text("".join(json.dumps(e) + "\n" for e in rows[:3] + [echo] + rows[3:]), encoding="utf-8")
        result = self.run_recover()
        folder = self.root / result["capture_path"]
        calls = json.loads((folder / "tool_calls.json").read_text())
        self.assertEqual([(c["type"], c.get("id", c.get("tool_use_id"))) for c in calls],
                         [("tool_use", "call"), ("tool_result", "call"), ("tool_use", "hand")])
        self.assertEqual(json.loads((folder / "invocation.json").read_text())["usage"]["tool_calls"], 2)
        self.assertEqual(len((folder / "transcript.jsonl").read_text().splitlines()), 5)  # the trace keeps every event

    def test_reviewer_recorded_by_the_stop_hook_is_recovered_after_the_hook_event_is_appended(self):
        # Claude Code appends the SubagentStop hook's own result to the agent transcript after the hook
        # (the recorder) has run. That trailing event is not part of the run: recover re-verifies the capture.
        path = self.place(session=None)
        first = self.run_recover(specialist="scientific-reviewer")
        stored = {p.name: p.read_bytes() for p in (self.root / first["capture_path"]).iterdir()}
        hook = {"type": "attachment", "timestamp": "2026-10-05T00:00:11Z", "attachment": {
            "type": "hook_success", "hookName": "SubagentStop", "hookEvent": "SubagentStop",
            "stdout": json.dumps({"status": "review"}), "stderr": "", "exitCode": 0}}
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(hook) + "\n")
        again = self.run_recover(specialist="scientific-reviewer")
        self.assertEqual(again["review"], first["review"])
        self.assertEqual({p.name: p.read_bytes() for p in (self.root / first["capture_path"]).iterdir()}, stored)
        # any other trailing event, or a hook event that is not last, is still a changed transcript
        other = {"type": "attachment", "attachment": {"type": "hook_success", "hookEvent": "PostToolUse"}}
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(other) + "\n")
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            self.run_recover(specialist="scientific-reviewer")
        path.write_text("".join(json.dumps(e) + "\n" for e in [*events(None), hook,
                                {"type": "assistant", "message": {"content": [{"type": "text", "text": "more"}]}}]),
                        encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            self.run_recover(specialist="scientific-reviewer")

    def cut_off(self, last_text=None, aid=AID):
        """A reviewer transcript that stopped on a tool call: the turn limit was reached before any report."""
        ev = [{"type": "user", "timestamp": "2026-10-05T00:00:00Z", "message": {"content": "Review X sha256 abc"}}]
        if last_text:
            ev.append({"type": "assistant", "timestamp": "2026-10-05T00:00:01Z", "message": {"content": [
                {"type": "text", "text": last_text}]}})
        ev += [{"type": "assistant", "timestamp": "2026-10-05T00:00:02Z", "message": {"content": [
                    {"type": "tool_use", "id": "r1", "name": "Read", "input": {"file_path": "a.md"}}]}},
               {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "r1", "content": "text"}]}}]
        d = self.troot / project_slug(self.root) / "uuid-1" / "subagents"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"agent-{aid}.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev), encoding="utf-8")

    def test_a_reviewer_cut_off_before_its_report_is_kept_as_a_trace_but_is_no_review(self):
        # with no text at all, and with interim narration that must not pass for a report
        for number, last_text in enumerate((None, "Let me read the next file.")):
            aid = f"agent-cut-{number}"
            self.cut_off(last_text, aid)
            for role in ("scientific-reviewer", "reproducibility-auditor"):
                with self.assertRaisesRegex(ValueError, "ended without a final report") as caught:
                    self.run_recover(specialist=role, agent=aid)
                self.assertIn(f"runs/{role}/{aid}", str(caught.exception))
                self.assertIn("dispatch a new", str(caught.exception))
                folder = self.root / "runs" / role / aid
                meta = json.loads((folder / "invocation.json").read_text())
                self.assertEqual(meta["record_type"], "incomplete-review")
                self.assertNotIn("report_sha256", meta)
                self.assertFalse((folder / "report.md").exists())  # nothing a stage_review could cite
                self.assertTrue((folder / "transcript.jsonl").is_file())
                self.assertTrue((folder / "tool_calls.json").is_file())
                self.assertEqual((folder / "last_output.md").read_text(), (last_text or "") + "\n")
                with self.assertRaisesRegex(ValueError, "ended without a final report"):  # identical retry
                    self.run_recover(specialist=role, agent=aid)

    def test_a_reviewer_with_an_empty_final_message_is_no_review(self):
        d = self.troot / project_slug(self.root) / "uuid-1" / "subagents"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"agent-{AID}.jsonl").write_text("".join(json.dumps(e) + "\n" for e in (
            {"type": "user", "message": {"content": "Review X"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "  \n"}]}})), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ended without a final report"):
            self.run_recover(specialist="scientific-reviewer")

    def test_cut_off_reviewer_cli_fails_without_a_review_reference(self):
        self.cut_off()
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)}
        done = subprocess.run([sys.executable, str(ROOT / "scripts/capture/recover.py"), "--specialist",
                               "reproducibility-auditor", "--agent-id", AID, "--transcript-root", str(self.troot)],
                              env=env, text=True, capture_output=True)
        self.assertEqual(done.returncode, 1)
        self.assertNotIn("review:", done.stdout)
        self.assertNotIn("RECOVERED", done.stdout)
        self.assertTrue(done.stderr.startswith("RECOVER FAILED: the reproducibility-auditor run"), done.stderr)

    def test_reviewer_cli_prints_the_reference_for_the_review_record(self):
        self.place(session=None)
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)}
        done = subprocess.run([sys.executable, str(ROOT / "scripts/capture/recover.py"), "--specialist",
                               "scientific-reviewer", "--agent-id", AID, "--transcript-root", str(self.troot)],
                              env=env, text=True, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertEqual(lines[-1], "RECOVERED scientific-reviewer review recorded")
        reference = json.loads(lines[-2].removeprefix("review: "))
        self.assertEqual(reference["path"], f"runs/scientific-reviewer/{AID}/report.md")

    def test_cli_last_line_and_exit_codes(self):
        self.place()
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root)}
        cmd = [sys.executable, str(ROOT / "scripts/capture/recover.py"), "--specialist", "network-curator",
               "--agent-id", AID, "--transcript-root", str(self.troot)]
        ok = subprocess.run(cmd, env=env, text=True, capture_output=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(ok.stdout.splitlines()[-1], "RECOVERED network-curator sess-1 recorded")
        again = subprocess.run(cmd, env=env, text=True, capture_output=True)
        self.assertEqual(again.stdout.splitlines()[-1], "RECOVERED network-curator sess-1 already-recorded")
        bad = subprocess.run(cmd[:-3] + ["nope", "--transcript-root", str(self.troot)], env=env, text=True,
                             capture_output=True)
        self.assertEqual(bad.returncode, 1)
        self.assertTrue(bad.stderr.startswith("RECOVER FAILED: "), bad.stderr)
        mismatch = subprocess.run(cmd + ["--session", "other"], env=env, text=True, capture_output=True)
        self.assertEqual(mismatch.returncode, 1)
        self.assertIn("RECOVER FAILED:", mismatch.stderr)

    def test_main_in_process(self):
        self.place()
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root)}), \
                redirect_stdout(out), redirect_stderr(err):
            code = recover.main(["--specialist", "network-curator", "--agent-id", AID,
                                 "--transcript-root", str(self.troot)])
        self.assertEqual(code, 0, err.getvalue())


if __name__ == "__main__":
    unittest.main()
