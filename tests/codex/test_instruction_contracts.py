"""Instruction files agree with the validators and deny lists they describe."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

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


if __name__ == "__main__":
    unittest.main()
