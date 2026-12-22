"""Instruction files agree with the validators and deny lists they describe."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.codex.ode_evidence import validate_ode_report  # noqa: E402
from scripts.codex.write_literature_report import validate_report  # noqa: E402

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


class EdgeReportTemplate(unittest.TestCase):
    """The literature-reviewer's edge template, filled in as it reads, passes the Write hook's validator."""

    def report(self, doi):
        body = (AGENTS / "literature-reviewer.md").read_text(encoding="utf-8")
        start = body.index("## Edge: {A} -> {B}\n")
        template = body[start:body.index("The Write hook validates the report.", start)]
        self.assertNotIn('"none"', template)
        footer = {"verdict": "supported", "interaction_type": "activation", "confidence": "medium",
                  "supporting_pmids": ["12345678"], "excluded_pmids": ["87654321"],
                  "edge": ["TNF", "activation", "NFKB1"], "neko_session_id": "session_1"}
        text = template.replace("{A}", "TNF").replace("{B}", "NFKB1")
        text = re.sub(r"\*\*Verdict:\*\* [^\n]+", "**Verdict:** supported", text)
        text = re.sub(r"\*\*Interaction type:\*\* [^\n]+", "**Interaction type:** activation", text)
        text = re.sub(r"\*\*Confidence:\*\* [^\n]+", "**Confidence:** medium", text)
        text = text.replace("- PMID #### (DOI: 10.xxxx/... or none): [organism", f"- PMID 12345678 (DOI: {doi}): [organism")
        text = text.replace("- PMID #### (DOI: 10.xxxx/... or none): [reason", f"- PMID 87654321 (DOI: {doi}): [reason")
        return text.rstrip("\n") + "\n\n```yaml\n" + json.dumps(footer) + "\n```\n"

    def test_template_with_bare_none_validates(self):
        validate_report(self.report("none"), "TNF", "NFKB1", "session_1")

    def test_quoted_none_is_refused(self):
        with self.assertRaises(Exception):
            validate_report(self.report('"none"'), "TNF", "NFKB1", "session_1")


if __name__ == "__main__":
    unittest.main()
