"""Tests of the documentation-site generator (scripts/site/generate.py)."""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "site"))

import generate  # noqa: E402

FRONTMATTER = """---
name: demo-agent
description: Does one thing: carefully.
model: inherit
mcpServers:
  - demo-agent:
      type: stdio
      command: "uvx"
      args: ["--from", "pkg==1.0"]
tools:
  - Read
  - 'mcp__neko-agent__*'
disallowedTools:
  - Bash
maxTurns: 100
skills:
  - neko-workflow
hooks:
  PreToolUse:
    - matcher: "Write"
      hooks:
        - type: command
          command: "python3 \\"$CLAUDE_PROJECT_DIR/.claude/scripts/specialist_report_guard.py\\" demo || exit 2"
---

You are a demo.

```text
a fenced block inside the body
```
"""


class FrontmatterTest(unittest.TestCase):
    def test_scalars_and_lists_are_read_and_nested_blocks_skipped(self):
        meta = generate.parse_frontmatter(FRONTMATTER)
        self.assertEqual(meta["name"], "demo-agent")
        self.assertEqual(meta["description"], "Does one thing: carefully.")
        self.assertEqual(meta["maxTurns"], "100")
        self.assertEqual(meta["tools"], ["Read", "mcp__neko-agent__*"])
        self.assertEqual(meta["disallowedTools"], ["Bash"])
        self.assertEqual(meta["skills"], ["neko-workflow"])
        self.assertNotIn("mcpServers", meta)
        self.assertNotIn("hooks", meta)

    def test_text_without_frontmatter_gives_an_empty_mapping(self):
        self.assertEqual(generate.parse_frontmatter("# Title\n"), {})


class RegionTest(unittest.TestCase):
    PAGE = "intro\n<!-- BEGIN GENERATED: card -->\nold\n<!-- END GENERATED: card -->\noutro\n"

    def test_only_the_marked_region_is_replaced(self):
        out = generate.replace_region(self.PAGE, "card", "new")
        self.assertEqual(out, "intro\n<!-- BEGIN GENERATED: card -->\nnew\n<!-- END GENERATED: card -->\noutro\n")

    def test_a_missing_region_raises_with_its_key(self):
        with self.assertRaises(KeyError) as caught:
            generate.replace_region(self.PAGE, "tools", "x")
        self.assertIn("tools", str(caught.exception))


class TemporaryRepository(unittest.TestCase):
    """A small copy of the files the generator reads."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="site-generate-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for rel in (".claude/agents", ".claude/skills", ".claude/settings.json", ".claude/scripts",
                    "skills", "scripts", "website", "mkdocs.yml"):
            src = ROOT / rel
            dst = self.tmp / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir():
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(src, dst)


class RenderTest(TemporaryRepository):
    def test_the_definition_block_survives_a_fence_in_the_body(self):
        agent = self.tmp / ".claude/agents/demo-agent.md"
        agent.write_text(FRONTMATTER)
        block = generate.agent_definition(self.tmp, "demo-agent")
        self.assertTrue(block.startswith('??? note "Full agent definition'))
        self.assertIn("    ````markdown", block)
        self.assertIn("    a fenced block inside the body", block)
        self.assertNotIn("mcpServers", block)

    def test_the_card_names_the_server_from_the_tool_pattern(self):
        (self.tmp / ".claude/agents/demo-agent.md").write_text(FRONTMATTER)
        card = generate.agent_card(self.tmp, "demo-agent")
        self.assertIn("NeKo", card)
        self.assertIn("`neko-workflow`", card)
        self.assertIn("100", card)

    def test_a_script_without_a_docstring_is_listed_with_an_empty_description(self):
        (self.tmp / "scripts/zz_no_doc.py").write_text("x = 1\n")
        table = generate.scripts_table(self.tmp)
        self.assertIn("| `scripts/zz_no_doc.py` |  |", table)

    def test_a_page_without_its_markers_is_reported(self):
        page = self.tmp / "website/agents/network-curator.md"
        page.write_text("# network-curator\n")
        with self.assertRaises(KeyError) as caught:
            generate.render_all(self.tmp)
        self.assertIn("network-curator.md", str(caught.exception))


class CommittedPagesTest(TemporaryRepository):
    def test_the_committed_pages_are_current(self):
        self.assertEqual(generate.main(["--check", "--root", str(ROOT)]), 0)

    def test_a_configured_checkout_does_not_make_the_check_fail(self):
        agent = self.tmp / ".claude/agents/network-curator.md"
        text = agent.read_text()
        self.assertIn('command: "uvx"', text)
        agent.write_text(text.replace('command: "uvx"', 'command: "/home/someone/.local/bin/uvx"\n      env:\n        TMPDIR: "/tmp/x"'))
        self.assertEqual(generate.main(["--check", "--root", str(self.tmp)]), 0)

    def test_a_changed_agent_definition_makes_the_check_fail(self):
        agent = self.tmp / ".claude/agents/network-curator.md"
        agent.write_text(agent.read_text() + "\nOne more instruction.\n")
        self.assertEqual(generate.main(["--check", "--root", str(self.tmp)]), 1)

    def test_the_version_pins_quoted_in_the_pages_match_the_dependency_file(self):
        pins = tomllib.loads((ROOT / "setup" / "dependencies.toml").read_text(encoding="utf-8"))
        expected = {pins["package"]: pins["version"], **pins["dependency_pins"]}
        wrong = []
        for page in sorted((ROOT / "website").rglob("*.md")):
            if page.name in {"DESIGN.md", "PLAN.md", "STYLE.md"}:
                continue
            for name, version in re.findall(r"([A-Za-z0-9_.-]+)==([0-9][A-Za-z0-9.]*)", page.read_text(encoding="utf-8")):
                if name in expected and version.rstrip(".") != expected[name]:
                    wrong.append(f"{page.relative_to(ROOT).as_posix()}: {name}=={version}")
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
