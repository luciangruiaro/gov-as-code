"""The agent files agree: one set of hard rules, the installer named, and no skill committed in this repository.

Skills come from trusted sources through resources/skills/skills.py; none is committed here.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from support import ROOT

if str(ROOT / "resources" / "skills") not in sys.path:
    sys.path.insert(0, str(ROOT / "resources" / "skills"))

from skillkit import sources  # noqa: E402

SKILLS_DIR = ROOT / "resources" / "skills"


def hard_rules(path) -> str:
    text = path.read_text(encoding="utf-8")
    return text.split("<!-- HARD-RULES:BEGIN -->", 1)[1].split("<!-- HARD-RULES:END -->", 1)[0]


def is_submodule_path(path: Path) -> bool:
    """Whether path is inside a submodule under resources/skills/ (a folder there with a .git entry)."""
    return any((parent / ".git").exists() for parent in path.parents if SKILLS_DIR in parent.parents)


class AgentFiles(unittest.TestCase):
    def test_copilot_repeats_the_hard_rules_exactly(self):
        self.assertEqual(hard_rules(ROOT / "AGENTS.md"), hard_rules(ROOT / ".github" / "copilot-instructions.md"))

    def test_claude_md_imports_agents_md(self):
        first = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(first, "@AGENTS.md")

    def test_no_skill_is_committed(self):
        local = {".claude", ".agents", "local", "__pycache__"}
        found = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("SKILL.md")
                 if not local & set(p.relative_to(ROOT).parts) and not is_submodule_path(p)]
        self.assertEqual(found, [], "skills come from trusted sources: resources/skills/skills.py setup")

    def test_skills_readme_names_every_source(self):
        readme = (SKILLS_DIR / "README.md").read_text(encoding="utf-8")
        for source in sources.load(SKILLS_DIR, use_local=False):
            with self.subTest(source=source.name):
                self.assertIn(source.name, readme)

    def test_agents_md_points_to_the_installer(self):
        self.assertIn("resources/skills/skills.py setup", (ROOT / "AGENTS.md").read_text(encoding="utf-8"))

    def test_no_tool_writes_its_own_block_into_the_agent_files(self):
        rc = json.loads((ROOT / ".gitnexusrc").read_text(encoding="utf-8"))
        self.assertIs(rc.get("skipAgentsMd"), True, "gitnexus analyze would rewrite AGENTS.md and CLAUDE.md")
        for name in ("AGENTS.md", "CLAUDE.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(file=name):
                self.assertNotIn("<!-- gitnexus:start -->", text)
                self.assertNotIn("\n## graphify\n", text)

    def test_agents_md_tells_agents_to_use_the_code_graphs(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("## Code intelligence", text)
        self.assertIn("tools/repos/scan.py", text)


if __name__ == "__main__":
    unittest.main()
