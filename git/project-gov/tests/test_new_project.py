"""The bootstrap (tools/workspace/new_project.py): what it copies, what it leaves behind, and the workspace it makes.

Skeleton only: the bootstrap leaves itself and this file out of every new project."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from support import ROOT, load_script

SCRIPT = ROOT / "tools" / "workspace" / "new_project.py"
PLACEHOLDERS = re.compile(r"Project Name|Client Name|\bproject-(?:gov|be|fe|db|data|devops|test)\b")

bootstrap = load_script("tools/workspace/new_project.py", "new_project")


class Template(unittest.TestCase):
    def test_finds_both_layers(self):
        self.assertEqual(bootstrap.TEMPLATE_GOV, ROOT)
        self.assertTrue((bootstrap.TEMPLATE_SHARED / "PRD").is_dir())

    def test_every_sample_exists(self):
        sides = {"gov": bootstrap.TEMPLATE_GOV, "shared": bootstrap.TEMPLATE_SHARED}
        found = {entry: any(sides[entry.split(":")[0]].glob(entry.split(":")[1])) for entry in bootstrap.SAMPLES}
        self.assertEqual([entry for entry, there in found.items() if not there], [])

    def test_the_sample_prd_may_move_to_a_new_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            gov, shared = Path(tmp) / "gov", Path(tmp) / "shared"
            name = "Product Requirements Document (Master) - Project Name v0.3"
            prd = [gov / "prd" / f"{name}.md", shared / "PRD" / f"{name}.docx"]
            for path in prd:
                path.parent.mkdir(parents=True)
                path.write_text("x", encoding="utf-8")
            self.assertEqual(bootstrap.sample_paths(gov, shared), prd)

    def test_personal_and_skeleton_files_stay_behind(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "src", Path(tmp) / "dst"
            for rel in ("AGENTS.md", "CLAUDE.local.md", ".env", ".env.example", ".vscode/settings.json",
                        ".claude/skills/dev-plan/SKILL.md", "resources/local/note.md", "tools/workspace/index.py",
                        "tools/workspace/new_project.py", "tests/test_new_project.py", "tests/test_docs.py"):
                (src / rel).parent.mkdir(parents=True, exist_ok=True)
                (src / rel).write_text("x", encoding="utf-8")
            shutil.copytree(src, dst, ignore=bootstrap.skip)
            copied = sorted(p.relative_to(dst).as_posix() for p in dst.rglob("*") if p.is_file())
        self.assertEqual(copied, [".env.example", "AGENTS.md", "tools/workspace/index.py"])


class Placeholders(unittest.TestCase):
    def test_the_map_is_dated_on_the_day_the_project_starts(self):
        args = argparse.Namespace(name="Demo", client="Demo Ltd", slug="demo", shared_name="shared")
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "WORKSPACE.md"
            page.write_text("**Refreshed:** 2026-01-02.\n", encoding="utf-8")
            bootstrap.replace_placeholders(Path(tmp), args, "2026-02-03", [])
            self.assertEqual(page.read_text(encoding="utf-8"), "**Refreshed:** 2026-02-03.\n")


class NewWorkspace(unittest.TestCase):
    """One real run into a temporary folder: what a new project starts with."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.dest = Path(cls.tmp.name) / "workspace"
        cls.gov = cls.dest / "git" / "acme-gov"
        cls.done = cls.start("--no-git")

    @classmethod
    def start(cls, *flags: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--name", "Acme Portal", "--slug", "acme", "--client",
                               "Acme Ltd", "--dest", str(cls.dest), *flags], capture_output=True, encoding="utf-8")

    def texts(self):
        for path in sorted(self.dest.rglob("*")):
            if path.is_file() and bootstrap.is_text(path):
                yield path.relative_to(self.dest).as_posix(), path.read_text(encoding="utf-8")

    def test_it_makes_both_layers(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        self.assertTrue((self.gov / "AGENTS.md").is_file())
        self.assertTrue((self.dest / "shared" / "PRD").is_dir())
        self.assertFalse((self.gov / "tools" / "workspace" / "new_project.py").exists())

    def test_no_sample_is_left(self):
        self.assertEqual([rel for rel, text in self.texts()
                          if rel.endswith((".md", "workspace.toml")) and "SAMPLE" in text], [])

    def test_the_sample_app_stays_behind(self):
        self.assertEqual(sorted(p.name for p in (self.dest / "git").iterdir()), ["acme-gov"])
        settings = tomllib.loads((self.gov / "workspace.toml").read_text(encoding="utf-8"))
        self.assertEqual([repo["slug"] for repo in settings["repo"]],
                         ["acme-be", "acme-fe", "acme-data", "acme-devops", "acme-test"])
        self.assertEqual([p.name for p in (self.gov / "architecture" / "decisions").glob("ADR-*.md")],
                         ["ADR-001-adopt-governance-as-code.md"])

    def test_no_placeholder_is_left(self):
        left = [f"{rel}: {hit.group()}" for rel, text in self.texts() if (hit := PLACEHOLDERS.search(text))]
        self.assertEqual(left, [])

    def test_nothing_calls_itself_the_template(self):
        self.assertEqual([rel for rel, text in self.texts() if "SKELETON:" in text], [])

    def test_the_generated_files_are_current(self):
        for tool in ("tools/workspace/index.py", "tools/architecture/adr_index.py"):
            check = subprocess.run([sys.executable, tool, "--check"], cwd=self.gov, capture_output=True, encoding="utf-8")
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_its_own_checks_of_links_and_scripts_pass(self):
        check = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_links.py"],
                               cwd=self.gov, capture_output=True, encoding="utf-8")
        self.assertEqual(check.returncode, 0, check.stderr)

    def test_a_folder_in_use_is_refused(self):
        again = self.start("--no-git")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("not empty", again.stderr)


class KeptSamples(unittest.TestCase):
    def test_the_samples_stay_and_the_notes_about_the_template_go(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "workspace"
            done = subprocess.run([sys.executable, str(SCRIPT), "--name", "Demo", "--slug", "demo", "--dest", str(dest),
                                   "--keep-samples", "--no-git"], capture_output=True, encoding="utf-8")
            self.assertEqual(done.returncode, 0, done.stderr)
            gov, pages = dest / "git" / "demo-gov", sorted(dest.rglob("*.md"))
            kept = [p.name for p in bootstrap.sample_paths(gov, dest / "shared")]
            self.assertEqual(kept, [p.name for p in bootstrap.sample_paths(bootstrap.TEMPLATE_GOV, bootstrap.TEMPLATE_SHARED)])
            self.assertEqual([p.name for p in pages if "SKELETON:" in p.read_text(encoding="utf-8")], [])


class ExistingDrive(unittest.TestCase):
    def test_the_team_keeps_its_files_and_gets_no_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            drive, dest = Path(tmp) / "drive", Path(tmp) / "workspace"
            theirs = "Our own page about Project Name.\n- SAMPLE: our own line\n"
            page = drive / "Team" / "README.md"
            page.parent.mkdir(parents=True)
            page.write_text(theirs, encoding="utf-8")
            done = subprocess.run([sys.executable, str(SCRIPT), "--name", "Demo", "--slug", "demo", "--dest", str(dest),
                                   "--shared", str(drive), "--no-git"], capture_output=True, encoding="utf-8")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(page.read_text(encoding="utf-8"), theirs)
            self.assertTrue((dest / "shared" / "PRD" / "README.md").is_file(), "the drive is linked in and filled")
            self.assertTrue((drive / "PRD" / "README.md").is_file())
            self.assertEqual(bootstrap.sample_paths(dest / "git" / "demo-gov", dest / "shared"), [])


class DryRun(unittest.TestCase):
    def plan(self, dest: str) -> subprocess.CompletedProcess:
        """A dry run from the skeleton's root, where the README runs the script."""
        return subprocess.run([sys.executable, str(SCRIPT), "--name", "Demo", "--slug", "demo", "--dest", dest,
                               "--dry-run"], cwd=bootstrap.SKELETON, capture_output=True, encoding="utf-8")

    def test_it_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "ws"
            done = self.plan(str(dest))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("dry run: nothing changed", done.stdout)
            self.assertFalse(dest.exists())

    def test_a_folder_beside_the_skeleton_is_fine(self):
        done = self.plan("../demo-workspace-of-a-dry-run")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(str(bootstrap.SKELETON.parent / "demo-workspace-of-a-dry-run"), done.stdout)

    def test_a_folder_inside_the_skeleton_is_refused(self):
        for dest in ("workspace", "git/workspace", "docs/../workspace"):
            done = self.plan(dest)
            self.assertNotEqual(done.returncode, 0, dest)
            self.assertIn("outside the skeleton", done.stderr)


if __name__ == "__main__":
    unittest.main()
