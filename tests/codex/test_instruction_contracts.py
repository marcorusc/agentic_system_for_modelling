"""Instruction files agree with the validators and deny lists they describe."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.codex.ode_evidence import validate_ode_report  # noqa: E402

AGENTS = ROOT / ".claude" / "agents"
# Each modelling specialist and the destructive tools its server may expose.
DESTRUCTIVE = {
    "network-curator": ("neko-agent", ("delete_session", "clean_generated_files")),
    "boolean-dynamics-modeler": ("maboss-agent", ("delete_session", "clean_generated_files")),
    "multicellular-configurator": ("physicell-agent", ("delete_session", "clean_generated_files")),
    "ode-modeler": ("biomass-agent", ("clean_generated_files", "close_session")),
}


def frontmatter(name):
    text = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
    return text.split("---\n", 2)[1]


class DestructiveToolsDenied(unittest.TestCase):
    def test_every_modelling_agent_denies_session_deletion_and_cleanup(self):
        for agent, (server, tools) in DESTRUCTIVE.items():
            denied = frontmatter(agent).split("disallowedTools:\n", 1)[1]
            denied = denied.split("permissionMode:", 1)[0]
            for tool in tools:
                with self.subTest(agent=agent, tool=tool):
                    self.assertIn(f"  - mcp__{server}__{tool}\n", denied)


class OdeReportFormatDoc(unittest.TestCase):
    def test_documented_template_validates(self):
        text = (ROOT / "docs" / "ode-contract.md").read_text(encoding="utf-8")
        section = text.split("### Report format\n", 1)[1]
        start = section.index("````markdown\n") + len("````markdown\n")
        template = section[start:section.index("\n````\n", start) + 1]
        result = validate_ode_report(template, "CLAIM_ID")
        self.assertEqual(result["kind"], "mechanism")
        self.assertEqual(result["quantities"][0]["source"], result["sources"][0]["pmid"])

    def test_reviewer_points_at_the_section(self):
        agent = (AGENTS / "literature-reviewer.md").read_text(encoding="utf-8")
        self.assertIn('"Report format" under "ODE claim evidence"', agent)


if __name__ == "__main__":
    unittest.main()
