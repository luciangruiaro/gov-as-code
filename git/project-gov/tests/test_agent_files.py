"""The agent files agree: one set of rules, skills that come from the listed sources, and no block a tool wrote."""
from __future__ import annotations

import json
import tomllib
import unittest
from pathlib import Path

from support import ROOT

SKILLS = ROOT / "resources" / "skills"
LOCAL = {".claude", ".agents"}  # the agents' own folders, gitignored


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def hard_rules(text: str) -> str:
    return text.split("<!-- HARD-RULES:BEGIN -->", 1)[1].split("<!-- HARD-RULES:END -->", 1)[0]


class AgentFiles(unittest.TestCase):
    def test_copilot_repeats_the_hard_rules_exactly(self):
        self.assertEqual(hard_rules(read("AGENTS.md")), hard_rules(read(".github/copilot-instructions.md")))

    def test_claude_md_imports_agents_md(self):
        self.assertEqual(read("CLAUDE.md").splitlines()[0], "@AGENTS.md")

    def test_no_tool_writes_its_own_block_into_the_agent_files(self):
        rc = json.loads(read(".gitnexusrc"))
        self.assertIs(rc.get("skipAgentsMd"), True, "gitnexus analyze would rewrite AGENTS.md and CLAUDE.md")
        for name in ("AGENTS.md", "CLAUDE.md"):
            with self.subTest(file=name):
                self.assertNotIn("<!-- gitnexus:start -->", read(name))
                self.assertNotIn("\n## graphify\n", read(name))

    def test_agents_md_tells_agents_to_use_the_code_graphs(self):
        self.assertIn("## Code intelligence", read("AGENTS.md"))
        self.assertIn("tools/repos/scan.py", read("AGENTS.md"))


class Skills(unittest.TestCase):
    sources = tomllib.loads((SKILLS / "sources.toml").read_text(encoding="utf-8"))["source"]

    def test_none_is_committed(self):
        found = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("SKILL.md")
                 if not LOCAL & set(p.relative_to(ROOT).parts)]
        self.assertEqual(found, [], "skills come from the sources in resources/skills/sources.toml")

    def test_every_source_is_complete_and_followed_at_its_latest(self):
        for source in self.sources:
            with self.subTest(source=source.get("name")):
                self.assertTrue(source["name"] and source["url"].startswith("https://") and source["about"])
                self.assertNotRegex(source["ref"], r"^[0-9a-f]{7,40}$", "ref is a branch, never a commit")
                self.assertNotIn("commit", source)

    def test_the_readme_lists_every_source(self):
        for source in self.sources:
            with self.subTest(source=source["name"]):
                self.assertIn(source["name"], read("resources/skills/README.md"))
                self.assertIn(source["url"].removesuffix(".git"), read("resources/skills/README.md"))

    def test_agents_md_points_to_the_sources(self):
        self.assertIn("(resources/skills/README.md)", read("AGENTS.md"))


if __name__ == "__main__":
    unittest.main()
