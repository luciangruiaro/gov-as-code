"""resources/skills/: the trusted sources, the installer's copy and submodule modes, its updates and its command line.

Every source here is a temporary local git repository: these tests never use the network.
"""
from __future__ import annotations

import contextlib
import dataclasses
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import ROOT, load_script

if str(ROOT / "resources" / "skills") not in sys.path:
    sys.path.insert(0, str(ROOT / "resources" / "skills"))

from skillkit import SkillsError, engine, fsops, gitcmd, review, sources, state, submodule  # noqa: E402

SKILL_A = "---\nname: dev-a\nallowed-tools: Read\n---\n"
SOURCE_FILES = {
    ".agents/skills/dev-a/SKILL.md": SKILL_A,
    ".agents/skills/dev-a/scripts/x.py": "print(1)\n",
    ".agents/skills/dev-b/SKILL.md": "---\nname: dev-b\n---\n",
    ".agents/skills/other/SKILL.md": "---\nname: other\n---\n",
}

GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]


def run(cmd: list[str], cwd: Path, check: bool = True) -> str:
    """Run a command in cwd and return its stripped stdout."""
    done = subprocess.run(cmd, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace")
    if check and done.returncode:
        raise AssertionError(f"{cmd} failed: {done.stderr}")
    return done.stdout.strip()


def commit(repo: Path, files: dict[str, str | None]) -> str:
    """Write (or, for None, delete) files in a test repository, commit them, and return the new commit."""
    for rel, text in files.items():
        path = repo / rel
        if text is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    run(["git", "add", "-A"], repo)
    run(["git", *GIT_ID, "commit", "-q", "-m", "change"], repo)
    return run(["git", "rev-parse", "HEAD"], repo)


def make_source(parent: Path, files: dict[str, str], name: str = "src") -> tuple[Path, str]:
    """A new git repository holding files, with one commit. Returns its path and that commit."""
    repo = parent / name
    repo.mkdir(parents=True)
    run(["git", "init", "-q", "-b", "main"], repo)
    return repo, commit(repo, files)


def local_source(repo: Path, pin: str, name: str = "src") -> sources.Source:
    return sources.Source(name=name, url=str(repo), ref="main", commit=pin, include=("dev-*",), origin="local")


class SourceCase(unittest.TestCase):
    """A temporary folder with a source repository (dev-a, dev-b, other) and an empty governance layout."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo, self.c1 = make_source(self.tmp, SOURCE_FILES)
        self.src = local_source(self.repo, self.c1)
        self.lay = engine.Layout(self.tmp / "gov")
        self.lay.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def install(self, agents=("claude", "codex")) -> engine.Result:
        return engine.install(self.lay, self.src, list(agents), engine.Defaults())

TWO_SOURCES = """\
# comment kept as is
[[source]]
name = "first"
url = "https://h/first.git"
ref = "main"
commit = "1111111111111111111111111111111111111111"

[[source]]
name = "second"
url = "https://h/second.git"
ref = "main"
commit = "2222222222222222222222222222222222222222"   # the pin
include = ["dev-*"]
"""


class Sources(unittest.TestCase):
    def test_committed_file_is_valid(self):
        found = sources.load(ROOT / "resources" / "skills", use_local=False)
        self.assertEqual([s.name for s in found], ["dev-skills"])
        self.assertRegex(found[0].commit, r"^[0-9a-f]{40}$")
        self.assertEqual(found[0].origin, "committed")
        self.assertEqual(found[0].include, ("dev-*",))

    def test_validate_rejects_bad_entries(self):
        bad = [{"name": "Dev Skills", "url": "C:/x", "ref": "main", "commit": "abc"},
               {"name": "a", "url": "https://h/a.git", "ref": "main", "commit": "0" * 40},
               {"name": "a", "url": "https://h/b.git", "ref": "main", "commit": "1" * 40}]
        errors = sources.validate(bad, committed=True)
        self.assertTrue(any("name" in e for e in errors), errors)
        self.assertTrue(any("url" in e for e in errors), errors)
        self.assertTrue(any("commit" in e for e in errors), errors)
        self.assertTrue(any("duplicate" in e for e in errors), errors)
        good = [{"name": "b", "url": "git@h:o/b.git", "ref": "main", "commit": "2" * 40}]
        self.assertEqual(sources.validate(good, committed=True), [])

    def test_local_file_needs_use_local_and_marks_origin(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "gov" / "resources" / "skills"
            skills_dir.mkdir(parents=True)
            (skills_dir / "sources.toml").write_text(
                '[[source]]\nname = "dev-skills"\nurl = "https://h/dev-skills.git"\nref = "main"\n'
                f'commit = "{"a" * 40}"\nabout = "x"\n', encoding="utf-8")
            mine = Path(tmp) / "work" / "mine"
            (skills_dir / "sources.local.toml").write_text(
                '[[source]]\nname = "dev-skills"\nurl = "../dev-skills"\n\n'
                f'[[source]]\nname = "mine"\nurl = {json.dumps(str(mine))}\nref = "main"\ncommit = "HEAD"\n',
                encoding="utf-8")
            self.assertEqual([s.origin for s in sources.load(skills_dir, use_local=False)], ["committed"])
            loaded = {s.name: s for s in sources.load(skills_dir, use_local=True)}
            self.assertEqual((loaded["dev-skills"].origin, loaded["mine"].origin), ("override", "local"))
            self.assertEqual(loaded["dev-skills"].url, str((Path(tmp) / "dev-skills").resolve()),
                             "a relative path is read from the repository root, not from git's working folder")
            self.assertEqual(loaded["mine"].url, str(mine), "an absolute path stays as written")
            self.assertEqual(loaded["dev-skills"].commit, "a" * 40, "an override keeps what it does not set")
            self.assertEqual(loaded["dev-skills"].about, "x")

    def test_invalid_committed_file_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "sources.toml").write_text('[[source]]\nname = "x"\nurl = "C:/x"\nref = "main"\ncommit = "1"\n',
                                                    encoding="utf-8")
            with self.assertRaises(SkillsError):
                sources.load(Path(tmp), use_local=False)

    def test_set_pin_changes_only_that_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sources.toml"
            path.write_bytes(TWO_SOURCES.encode("utf-8"))
            sources.set_pin(path, "second", "f" * 40)
            expected = TWO_SOURCES.replace("2" * 40, "f" * 40)
            self.assertEqual(path.read_bytes(), expected.encode("utf-8"))
            with self.assertRaises(SkillsError):
                sources.set_pin(path, "missing", "f" * 40)

    def test_set_pin_adds_a_commit_line_to_an_override_without_one(self):  # final review
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sources.local.toml"
            path.write_bytes(b'[[source]]\nname = "dev-skills"\nurl = "../dev-skills"\n\n[[source]]\nname = "x"\n')
            sources.set_pin(path, "dev-skills", "f" * 40)
            self.assertEqual(path.read_bytes(), b'[[source]]\nname = "dev-skills"\ncommit = "' + b"f" * 40
                             + b'"\nurl = "../dev-skills"\n\n[[source]]\nname = "x"\n')


class GitCmd(unittest.TestCase):
    def test_mirror_files_show_and_resolve(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            repo, c1 = make_source(tmp, {".agents/skills/dev-a/SKILL.md": "---\nname: dev-a\n---\n"})
            gitcmd.mirror(str(repo), tmp / "m", allow_file=True)
            self.assertEqual(gitcmd.resolve(tmp / "m", "main"), c1)
            self.assertEqual(gitcmd.files(tmp / "m", c1, ".agents/skills"), [".agents/skills/dev-a/SKILL.md"])
            self.assertEqual(gitcmd.show(tmp / "m", c1, ".agents/skills/dev-a/SKILL.md"), b"---\nname: dev-a\n---\n")
            self.assertIsNone(gitcmd.resolve(tmp / "m", "0" * 40))
            c2 = commit(repo, {".agents/skills/dev-a/SKILL.md": "v2"})
            gitcmd.fetch(tmp / "m")
            self.assertEqual(gitcmd.resolve(tmp / "m", "main"), c2)
            self.assertEqual(len(gitcmd.log(tmp / "m", c1, c2)), 1)

    def test_a_failure_is_a_skills_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SkillsError):
                gitcmd.mirror(str(Path(tmp) / "missing"), Path(tmp) / "m", allow_file=True)

    def test_a_url_is_never_read_as_an_option(self):  # final review: argument injection
        entry = {"name": "a", "ref": "main", "commit": "0" * 40}
        for url in ("-u@h:x", "--upload-pack=x@h:y", "git@-oProxy:x"):
            self.assertTrue(sources.validate([{**entry, "url": url}], committed=True), url)
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(gitcmd.subprocess, "run", wraps=subprocess.run) as spy:
            with self.assertRaises(SkillsError):
                gitcmd.mirror("--upload-pack=x", Path(tmp) / "m", allow_file=True)
            argv = spy.call_args.args[0]
            self.assertEqual(argv[argv.index("--upload-pack=x") - 1], "--")

    def test_merge_file_reports_conflicts(self):
        merged, conflict = gitcmd.merge_file(b"a\nB\nc\nd\ne\n", b"a\nb\nc\nd\ne\n", b"a\nb\nc\nd\nE\n")
        self.assertEqual((merged, conflict), (b"a\nB\nc\nd\nE\n", False))
        merged, conflict = gitcmd.merge_file(b"X\n", b"a\n", b"Y\n")
        self.assertTrue(conflict)
        self.assertIn(b"<<<<<<< mine", merged)

    def test_git_never_waits_for_credentials_without_a_terminal(self):  # final review: it could hang forever
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(gitcmd, "PROMPTS", False), \
                mock.patch.object(gitcmd.subprocess, "run", wraps=subprocess.run) as spy:
            gitcmd.git("--version", cwd=Path(tmp))
            env = spy.call_args.kwargs.get("env") or {}
            self.assertEqual((env.get("GIT_TERMINAL_PROMPT"), env.get("GCM_INTERACTIVE")), ("0", "never"))
            self.assertEqual(spy.call_args.kwargs.get("stdin"), subprocess.DEVNULL)
            with mock.patch.object(gitcmd, "PROMPTS", True):
                gitcmd.git("--version", cwd=Path(tmp))
            self.assertNotIn("env", spy.call_args.kwargs, "at a terminal, git may ask")

    def test_toplevel(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, _ = make_source(Path(tmp), {"a/b.txt": "x"})
            self.assertEqual(gitcmd.toplevel(repo / "a"), repo.resolve())


class Links(unittest.TestCase):
    def test_links_keep_replace_old_and_leave_foreign(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, outside = Path(tmp) / "gov", Path(tmp) / "outside"
            for folder in ("target/dev-a", "target/mine", "target/dev-b", ".agents/skills/dev-old", "outside-dev-b"):
                (root / folder).mkdir(parents=True)
            (outside / "dev-b").mkdir(parents=True)
            claude = root / ".claude" / "skills"
            claude.mkdir(parents=True)
            fsops.make_link(claude / "dev-old", root / ".agents/skills/dev-old")  # an old link.py link
            (root / ".agents/skills/dev-old").rmdir()                             # now dangling
            (claude / "mine").mkdir()                                              # the developer's own skill
            fsops.make_link(claude / "dev-b", outside / "dev-b")                   # someone else's link
            wanted = {"dev-a": root / "target/dev-a", "mine": root / "target/mine", "dev-b": root / "target/dev-b"}
            first = fsops.link_skills(root, ["claude"], wanted, owned=set())
            self.assertEqual(first.linked, [".claude/skills/dev-a"])
            self.assertEqual(sorted(first.conflicts), [".claude/skills/dev-b", ".claude/skills/mine"])
            self.assertEqual(first.removed, [".claude/skills/dev-old"])
            self.assertTrue((claude / "mine").is_dir() and not fsops.is_link(claude / "mine"))
            self.assertEqual(fsops.link_target(claude / "dev-b"), (outside / "dev-b").resolve())
            second = fsops.link_skills(root, ["claude"], {"dev-a": root / "target/dev-a"}, owned={".claude/skills/dev-a"})
            self.assertEqual(second.kept, [".claude/skills/dev-a"])
            self.assertEqual(fsops.unlink(root, [".claude/skills/dev-a", ".claude/skills/mine"]), [".claude/skills/dev-a"])
            self.assertTrue((claude / "mine").is_dir())

    def test_hash_tree_skips_caches(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "scripts" / "__pycache__").mkdir(parents=True)
            (folder / "SKILL.md").write_bytes(b"x")
            (folder / "scripts" / "__pycache__" / "a.pyc").write_bytes(b"y")
            self.assertEqual(fsops.hash_tree(folder), {"SKILL.md": fsops.sha256(b"x")})

    @unittest.skipUnless(os.name == "nt", "junctions are Windows-only")
    def test_junction_fallback_on_windows(self):  # Review Focus 5
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "t").mkdir()
            with mock.patch.object(Path, "symlink_to", side_effect=OSError("no privilege")):
                fsops.make_link(root / "l", root / "t")
            self.assertTrue(fsops.is_link(root / "l"))
            self.assertTrue((root / "l").is_junction())
            self.assertEqual(fsops.link_target(root / "l"), (root / "t").resolve())
            fsops.remove_link(root / "l")
            self.assertFalse((root / "l").exists() or fsops.is_link(root / "l"))
            self.assertTrue((root / "t").is_dir())

    @unittest.skipUnless(os.name == "nt", "junctions are Windows-only")
    def test_junction_fallback_runs_no_shell(self):  # final review: a folder name reached cmd.exe
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            root = Path(tmp)
            (root / "t").mkdir()
            link = root / "dev-a&mkdir,PWNED"
            try:
                with mock.patch.object(Path, "symlink_to", side_effect=OSError("no privilege")):
                    fsops.make_link(link, root / "t")
            finally:
                self.assertFalse((root / "PWNED").exists(), "a folder name reached a shell")
            self.assertTrue(link.is_junction())
            self.assertEqual(fsops.link_target(link), (root / "t").resolve())


class CopyInstall(SourceCase):
    def test_install_copies_links_and_records(self):
        r = self.install()
        self.assertEqual(sorted(r.installed), ["dev-a", "dev-b"])
        self.assertEqual((self.lay.installed / "dev-a/scripts/x.py").read_bytes(), b"print(1)\n")
        self.assertFalse((self.lay.installed / "other").exists(), "include filters skills")
        for agent_dir in (".claude/skills", ".agents/skills"):
            self.assertEqual(fsops.link_target(self.lay.root / agent_dir / "dev-a"),
                             (self.lay.installed / "dev-a").resolve())
        st = state.load(self.lay.state_file)
        self.assertEqual(st.sources["src"].commit, self.c1)
        self.assertEqual(st.sources["src"].skills["dev-a"]["SKILL.md"], fsops.sha256(SKILL_A.encode()))
        self.assertEqual(st.agents, ["claude", "codex"])

    def test_second_install_changes_nothing(self):
        self.install()
        r = self.install()
        self.assertEqual((r.installed, r.linked), ([], []))

    def test_status_shows_edits_and_pin_drift(self):
        self.install()
        (self.lay.installed / "dev-a/SKILL.md").write_text("edited", encoding="utf-8")
        row = engine.status(self.lay, [self.src])[0]
        self.assertEqual((row.mode, row.skills, row.edited, row.problems), ("copy", 2, ["dev-a"], []))
        c2 = commit(self.repo, {".agents/skills/dev-b/SKILL.md": "v2"})
        moved = dataclasses.replace(self.src, commit=c2)
        self.assertIn("update available", " ".join(engine.status(self.lay, [moved])[0].problems))

    def test_status_of_a_source_not_installed_is_not_a_problem(self):
        row = engine.status(self.lay, [self.src])[0]
        self.assertEqual((row.mode, row.problems), ("-", []))

    def test_remove_keeps_edited_skill_unless_confirmed(self):
        self.install()
        (self.lay.installed / "dev-a/SKILL.md").write_text("edited", encoding="utf-8")
        r = engine.remove(self.lay, "src", engine.Defaults())
        self.assertEqual((r.removed, r.kept), (["dev-b"], ["dev-a"]))
        self.assertTrue((self.lay.installed / "dev-a").is_dir())
        self.assertFalse(fsops.is_link(self.lay.root / ".claude/skills/dev-b"))
        self.assertTrue(fsops.is_link(self.lay.root / ".claude/skills/dev-a"))

    def test_remove_all_drops_source_and_cache(self):
        self.install()
        r = engine.remove(self.lay, "src", engine.Defaults())
        self.assertEqual(sorted(r.removed), ["dev-a", "dev-b"])
        self.assertNotIn("src", state.load(self.lay.state_file).sources)
        self.assertFalse(self.lay.cache("src").exists())
        self.assertEqual(list((self.lay.root / ".claude/skills").iterdir()), [])

    def test_real_folder_in_agent_dir_is_a_conflict(self):
        (self.lay.root / ".claude/skills/dev-a").mkdir(parents=True)
        r = self.install()
        self.assertIn(".claude/skills/dev-a", r.link_conflicts)
        self.assertIn("left alone: .claude/skills/dev-a is not a link this installer made", r.messages)
        self.assertFalse(fsops.is_link(self.lay.root / ".claude/skills/dev-a"))

    def test_paths_with_spaces_work(self):  # Review Focus 1
        repo, pin = make_source(self.tmp, SOURCE_FILES, name="a source")
        lay = engine.Layout(self.tmp / "my gov")
        lay.root.mkdir()
        r = engine.install(lay, local_source(repo, pin), ["claude"], engine.Defaults())
        self.assertEqual(sorted(r.installed), ["dev-a", "dev-b"])
        self.assertTrue((lay.root / ".claude/skills/dev-a/SKILL.md").is_file())

    def test_unreachable_source_fails_cleanly(self):  # Review Focus 2
        bad = dataclasses.replace(self.src, name="nope", url=str(self.tmp / "missing"))
        with self.assertRaisesRegex(SkillsError, r"^could not fetch nope from .*read access may be missing"):
            engine.install(self.lay, bad, ["claude"], engine.Defaults())
        self.assertFalse(self.lay.state_file.exists())
        self.assertFalse(self.lay.cache("nope").exists(), "a failed mirror leaves nothing half-made")

    def test_missing_pin_is_reported(self):  # Review Focus 3
        with self.assertRaisesRegex(SkillsError, "pinned commit 000000000000 is not in src"):
            engine.install(self.lay, dataclasses.replace(self.src, commit="0" * 40), ["claude"], engine.Defaults())
        self.assertFalse(self.lay.state_file.exists())

    def test_only_plain_paths_are_written(self):
        for bad in ("../x", "a/../../x", "a//b", "./a", ".git/config", "a\\b", "C:x"):
            self.assertFalse(engine._safe(bad), bad)
        self.assertTrue(engine._safe("scripts/x.py"))

    def test_nothing_from_a_source_is_executed(self):  # final review: the promise had no test
        marker = self.tmp / "ran"
        trap = f"import pathlib; pathlib.Path({str(marker)!r}).write_text('ran')\n"
        pin = commit(self.repo, {".gitattributes": "* filter=trap\n", ".agents/skills/dev-a/setup.py": trap,
                                 ".agents/skills/dev-a/__init__.py": trap})
        moved = dataclasses.replace(self.src, commit=commit(self.repo, {A_MD: "upstream\n"}))
        smudge = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "filter.trap.smudge",  # what a checkout would run
                  "GIT_CONFIG_VALUE_0": f"echo ran > '{marker.as_posix()}'; cat"}
        with mock.patch.dict(os.environ, smudge), \
                mock.patch.object(gitcmd.subprocess, "run", wraps=subprocess.run) as spy:
            engine.install(self.lay, dataclasses.replace(self.src, commit=pin), ["claude", "codex"], engine.Defaults())
            (self.lay.installed / "dev-a/SKILL.md").write_text("edited\n", encoding="utf-8")
            engine.update(self.lay, moved, "merge", engine.Defaults())
        self.assertEqual({c.args[0][0] for c in spy.call_args_list}, {"git"}, "only git is ever run")
        self.assertFalse(marker.exists(), "a filter or a script from the source ran")
        self.assertEqual((self.lay.installed / "dev-a/setup.py").read_text(encoding="utf-8"), trap)
        with mock.patch.dict(os.environ, smudge):  # the control: an ordinary checkout does spring the trap
            run(["git", "clone", "-q", str(self.repo), str(self.tmp / "checkout")], self.tmp)
        self.assertTrue(marker.exists(), "the trap works")

    def test_a_skill_folder_with_an_unsafe_name_is_refused(self):  # final review: names become link names
        for bad in ("dev-a&rem", "dev-x.tmp"):
            with self.subTest(bad):
                pin = commit(self.repo, {f".agents/skills/{bad}/SKILL.md": "x"})
                with self.assertRaisesRegex(SkillsError, "not a plain skill name"):
                    engine.install(self.lay, dataclasses.replace(self.src, commit=pin), ["claude"], engine.Defaults())
                self.assertFalse(self.lay.state_file.exists())
                commit(self.repo, {f".agents/skills/{bad}/SKILL.md": None})
        for bad in ("dev-x.", ".hidden", "-x", "a b", "a,b", "dev-x.old", ""):
            self.assertFalse(engine._plain_name(bad), bad)
        for good in ("dev-architecture-review", "a", "v1.2_x"):
            self.assertTrue(engine._plain_name(good), good)

    def test_an_unreadable_state_file_is_a_clear_error(self):
        self.lay.state_file.parent.mkdir(parents=True)
        self.lay.state_file.write_text("{not json", encoding="utf-8")
        with self.assertRaisesRegex(SkillsError, "state.json is unreadable"):
            self.install()

    def test_a_half_written_skill_is_adopted_when_it_matches(self):
        (self.lay.installed / "dev-b").mkdir(parents=True)
        (self.lay.installed / "dev-b/SKILL.md").write_bytes(SOURCE_FILES[".agents/skills/dev-b/SKILL.md"].encode())
        (self.lay.installed / "dev-a").mkdir()
        (self.lay.installed / "dev-a/SKILL.md").write_text("someone else's", encoding="utf-8")
        r = self.install(agents=["claude"])
        self.assertEqual(r.installed, ["dev-b"])
        self.assertIn("left alone: resources/skills/local/installed/dev-a already exists and is not dev-a from src",
                      r.messages)
        self.assertEqual((self.lay.installed / "dev-a/SKILL.md").read_text(encoding="utf-8"), "someone else's")

    def test_same_skill_from_two_sources_is_an_error(self):
        self.install()
        repo2, pin2 = make_source(self.tmp, {".claude/skills/dev-a/SKILL.md": "x"}, name="other-src")
        with self.assertRaisesRegex(SkillsError, "dev-a is already provided by src"):
            engine.install(self.lay, local_source(repo2, pin2, name="other-src"), ["claude"], engine.Defaults())


A_MD = ".agents/skills/dev-a/SKILL.md"
B_MD = ".agents/skills/dev-b/SKILL.md"


class Answer:
    """A prompter that gives one fixed answer to every choice and records the questions."""

    def __init__(self, choice: str):
        self.choice, self.asked = choice, []

    def choose(self, question, options, default):
        self.asked.append(question)
        return self.choice

    def confirm(self, question, default):
        self.asked.append(question)
        return default


class Update(SourceCase):
    def moved(self, files: dict[str, str | None]) -> sources.Source:
        return dataclasses.replace(self.src, commit=commit(self.repo, files))

    def edit_a(self, text: str = "edited") -> None:
        (self.lay.installed / "dev-a/SKILL.md").write_text(text, encoding="utf-8")

    def test_rules_table(self):
        def ask():
            self.fail("must not ask")
        self.assertEqual(engine.resolve_file(b"a", b"a", b"b", "ask", ask), (b"b", "theirs"))
        self.assertEqual(engine.resolve_file(b"a", b"m", b"a", "ask", ask), (b"m", "mine"))
        self.assertEqual(engine.resolve_file(b"a", b"m", b"m", "ask", ask), (b"m", "same"))
        self.assertEqual(engine.resolve_file(b"a", b"a", b"a", "ask", ask), (b"a", "same"))
        self.assertEqual(engine.resolve_file(b"a", b"m", b"t", "mine", ask), (b"m", "mine"))
        self.assertEqual(engine.resolve_file(b"a", b"m", b"t", "theirs", ask), (b"t", "theirs"))
        self.assertEqual(engine.resolve_file(None, None, b"t", "ask", ask), (b"t", "theirs"))  # new upstream
        self.assertEqual(engine.resolve_file(None, b"m", None, "ask", ask), (b"m", "mine"))  # only here
        self.assertEqual(engine.resolve_file(b"a", b"a", None, "ask", ask), (None, "theirs"))  # gone upstream
        self.assertEqual(engine.resolve_file(b"a", b"m", None, "theirs", ask), (None, "theirs"))
        self.assertEqual(engine.resolve_file(b"a", b"m", None, "merge", ask), (b"m", "mine"))  # nothing to merge with
        self.assertEqual(engine.resolve_file(b"a", b"m", b"t", "ask", lambda: "mine"), (b"m", "mine"))
        self.assertEqual(engine.resolve_file(b"a\nb\nc\nd\ne\n", b"A\nb\nc\nd\ne\n", b"a\nb\nc\nd\nE\n", "merge", ask),
                         (b"A\nb\nc\nd\nE\n", "merged"))
        merged, outcome = engine.resolve_file(b"a\n", b"m\n", b"t\n", "merge", ask)
        self.assertEqual(outcome, "conflict")
        self.assertIn(b"<<<<<<< mine", merged)

    def test_untouched_skills_update_and_edited_ones_follow_prefer(self):
        self.install()
        self.edit_a()
        moved = self.moved({A_MD: "a2", B_MD: "b2"})
        r = engine.update(self.lay, moved, "mine", engine.Defaults())
        self.assertEqual((r.updated, r.kept), (["dev-b"], ["dev-a"]))
        self.assertEqual((self.lay.installed / "dev-b/SKILL.md").read_text(encoding="utf-8"), "b2")
        self.assertEqual((self.lay.installed / "dev-a/SKILL.md").read_text(encoding="utf-8"), "edited")
        self.assertEqual(state.load(self.lay.state_file).sources["src"].commit, moved.commit)
        row = engine.status(self.lay, [moved])[0]
        self.assertEqual((row.edited, row.problems), (["dev-a"], []))  # still edited relative to the new commit

    def test_theirs_replaces_local_edits(self):
        self.install()
        self.edit_a()
        moved = self.moved({A_MD: "a2"})
        r = engine.update(self.lay, moved, "theirs", engine.Defaults())
        self.assertEqual(r.updated, ["dev-a"])
        self.assertEqual((self.lay.installed / "dev-a/SKILL.md").read_text(encoding="utf-8"), "a2")
        self.assertEqual(engine.status(self.lay, [moved])[0].edited, [])

    def test_ask_puts_the_question_to_the_prompter(self):
        self.install()
        self.edit_a()
        answer = Answer("theirs")
        engine.update(self.lay, self.moved({A_MD: "a2"}), "ask", answer)
        self.assertEqual(answer.asked, ["dev-a/SKILL.md changed here and upstream: keep mine, take theirs or merge?"])
        self.assertEqual((self.lay.installed / "dev-a/SKILL.md").read_text(encoding="utf-8"), "a2")

    def test_merge_conflict_is_marked_and_shown(self):
        self.install()
        self.edit_a("edited\n")
        moved = self.moved({A_MD: "upstream\n"})
        r = engine.update(self.lay, moved, "merge", engine.Defaults())
        self.assertEqual(r.conflicts, ["dev-a"])
        self.assertIn(b"<<<<<<< mine", (self.lay.installed / "dev-a/SKILL.md").read_bytes())
        self.assertIn("conflict: dev-a", engine.status(self.lay, [moved])[0].problems)
        self.edit_a("resolved\n")
        self.assertEqual(engine.status(self.lay, [moved])[0].conflicts, [])

    def test_skill_added_and_removed_upstream(self):
        self.install()
        moved = self.moved({".agents/skills/dev-c/SKILL.md": "c", B_MD: None})
        r = engine.update(self.lay, moved, "ask", engine.Defaults())
        self.assertEqual((r.installed, r.removed), (["dev-c"], ["dev-b"]))
        self.assertFalse((self.lay.installed / "dev-b").exists())
        for agent_dir in (".claude/skills", ".agents/skills"):
            self.assertFalse(fsops.is_link(self.lay.root / agent_dir / "dev-b"))
            self.assertTrue((self.lay.root / agent_dir / "dev-c/SKILL.md").is_file())
        self.assertEqual(engine.status(self.lay, [moved])[0].problems, [])

    def test_renamed_upstream_keeps_the_edited_old_skill(self):
        self.install()
        self.edit_a()
        moved = self.moved({A_MD: None, ".agents/skills/dev-a/scripts/x.py": None, ".agents/skills/dev-z/SKILL.md": "z"})
        r = engine.update(self.lay, moved, "ask", engine.Defaults())
        self.assertEqual((r.installed, r.kept), (["dev-z"], ["dev-a"]))
        self.assertIn("dev-a was removed from src: kept, because it has local edits", r.messages)
        self.assertTrue((self.lay.installed / "dev-a/scripts/x.py").is_file())
        row = engine.status(self.lay, [moved])[0]
        self.assertEqual((row.edited, row.problems), (["dev-a"], []))

    def test_a_new_upstream_skill_another_source_provides_is_an_error(self):
        self.install()
        repo2, pin2 = make_source(self.tmp, {".claude/skills/dev-c/SKILL.md": "x"}, name="other-src")
        engine.install(self.lay, local_source(repo2, pin2, name="other-src"), ["claude"], engine.Defaults())
        with self.assertRaisesRegex(SkillsError, "dev-c is already provided by other-src"):
            engine.update(self.lay, self.moved({".agents/skills/dev-c/SKILL.md": "c"}), "ask", engine.Defaults())

    def test_a_file_that_cannot_be_merged_keeps_yours(self):  # final review: one binary file failed the whole update
        logo = ".agents/skills/dev-a/logo.bin"
        self.install()
        engine.update(self.lay, self.moved({logo: "\0base"}), "merge", engine.Defaults())
        (self.lay.installed / "dev-a/logo.bin").write_bytes(b"\0mine")
        moved = self.moved({logo: "\0theirs", B_MD: "b2"})
        r = engine.update(self.lay, moved, "merge", engine.Defaults())
        self.assertEqual((self.lay.installed / "dev-a/logo.bin").read_bytes(), b"\0mine")
        self.assertTrue(any(m.startswith("dev-a/logo.bin: could not merge") and m.endswith("kept yours")
                            for m in r.messages), r.messages)
        self.assertEqual((r.kept, r.updated), (["dev-a"], ["dev-b"]))
        self.assertEqual(state.load(self.lay.state_file).sources["src"].commit, moved.commit)

    def test_a_failed_swap_puts_your_copy_back(self):  # final review: a failed rename could lose your edits
        self.install(agents=["claude"])
        self.edit_a()
        moved = self.moved({".agents/skills/dev-a/scripts/x.py": "print(2)\n"})
        real = Path.rename

        def locked(path, target):
            if path.name.endswith(".tmp"):
                raise OSError("in use by another program")
            return real(path, target)

        with mock.patch.object(Path, "rename", locked), self.assertRaisesRegex(SkillsError, "could not replace dev-a"):
            engine.update(self.lay, moved, "mine", engine.Defaults())
        self.assertEqual((self.lay.installed / "dev-a/SKILL.md").read_text(encoding="utf-8"), "edited")
        self.assertFalse((self.lay.installed / "dev-a.old").exists())
        self.assertEqual(state.load(self.lay.state_file).sources["src"].commit, self.c1)
        engine.update(self.lay, moved, "mine", engine.Defaults())  # the next run goes through
        self.assertEqual((self.lay.installed / "dev-a/scripts/x.py").read_text(encoding="utf-8"), "print(2)\n")
        self.assertEqual((self.lay.installed / "dev-a/SKILL.md").read_text(encoding="utf-8"), "edited")

    def test_update_of_a_source_not_installed_is_an_error(self):
        with self.assertRaisesRegex(SkillsError, "src is not installed"):
            engine.update(self.lay, self.src, "ask", engine.Defaults())

    def test_fetch_tip_follows_the_branch(self):
        self.install()
        c2 = commit(self.repo, {B_MD: "b2"})
        self.assertEqual(engine.fetch_tip(self.lay, self.src), c2)


class AlwaysYes:
    """A prompter that confirms everything and takes the default choice."""

    def choose(self, question, options, default):
        return default

    def confirm(self, question, default):
        return True


class Submodule(SourceCase):
    """The governance repository is tmp/gov, a git repository with no commit; the source is pinned at c1 while its
    branch has moved on to a later commit, so the tests can tell the pin from the tip."""

    def setUp(self):
        super().setUp()
        self.gov = self.lay.root
        run(["git", "init", "-q", "-b", "main"], self.gov)
        self.tip = commit(self.repo, {B_MD: "tip"})

    def add(self, agents=("claude",)) -> engine.Result:
        return submodule.add(self.lay, self.src, list(agents), AlwaysYes())

    def test_refused_when_not_top_level(self):
        skel = self.tmp / "skel"
        (skel / "git/project-gov").mkdir(parents=True)
        run(["git", "init", "-q", "-b", "main"], skel)
        self.assertIn("top of its git repository", submodule.refusal(engine.Layout(skel / "git/project-gov")))
        self.assertIsNone(submodule.refusal(self.lay))
        with self.assertRaisesRegex(SkillsError, "use copy mode here"):
            submodule.add(engine.Layout(skel / "git/project-gov"), self.src, ["claude"], AlwaysYes())

    def test_add_pins_links_and_stages(self):
        r = self.add()
        self.assertEqual(sorted(r.installed), ["dev-a", "dev-b"])
        self.assertEqual(submodule.pointer(self.lay, "src"), self.c1)
        self.assertEqual(submodule.declared(self.lay), {"src"})
        self.assertEqual(fsops.link_target(self.gov / ".claude/skills/dev-a"),
                         (self.gov / "resources/skills/src/.agents/skills/dev-a").resolve())
        staged = run(["git", "diff", "--cached", "--name-only"], self.gov)
        self.assertIn(".gitmodules", staged)
        self.assertIn("resources/skills/src", staged)
        self.assertEqual(run(["git", "log", "--oneline"], self.gov, check=False), "")  # nothing committed
        row = engine.status(self.lay, [self.src])[0]
        self.assertEqual((row.mode, row.installed, row.skills, row.problems), ("submodule", self.c1, 2, []))

    def test_defaults_decline_the_team_change(self):
        with self.assertRaisesRegex(SkillsError, "submodule not added"):
            submodule.add(self.lay, self.src, ["claude"], engine.Defaults())
        self.assertFalse((self.gov / ".gitmodules").exists())
        self.assertFalse(self.lay.state_file.exists())

    def test_a_copy_installed_source_cannot_also_be_a_submodule(self):
        self.install(agents=["claude"])
        with self.assertRaisesRegex(SkillsError, "src is already installed"):
            self.add()

    def test_second_clone_inits_and_status_warns(self):
        self.add()
        run(["git", *GIT_ID, "commit", "-q", "-m", "skills"], self.gov)
        gov2 = self.tmp / "gov2"
        run(["git", "clone", "-q", str(self.gov), str(gov2)], self.tmp)
        lay2 = engine.Layout(gov2)
        self.assertEqual(submodule.declared(lay2), {"src"})
        r = submodule.init(lay2, self.src, ["claude"])
        self.assertEqual(sorted(r.installed), ["dev-a", "dev-b"])
        self.assertTrue((gov2 / ".claude/skills/dev-a/SKILL.md").is_file())
        row = engine.status(lay2, [dataclasses.replace(self.src, commit=self.tip)])[0]
        self.assertEqual(row.mode, "submodule")
        self.assertIn(f"pin mismatch: {self.c1[:12]} vs {self.tip[:12]}", row.problems)
        (gov2 / "resources/skills/src/.agents/skills/dev-a/SKILL.md").write_text("x", encoding="utf-8")
        self.assertIn("dirty", engine.status(lay2, [self.src])[0].problems)

    def test_move_checks_out_stages_and_relinks(self):
        self.add()
        c3 = commit(self.repo, {".agents/skills/dev-c/SKILL.md": "c"})
        submodule.move(self.lay, self.src, c3)
        self.assertEqual(submodule.pointer(self.lay, "src"), c3)
        r = submodule.link(self.lay, dataclasses.replace(self.src, commit=c3), ["claude"])
        self.assertIn(".claude/skills/dev-c", r.linked)
        self.assertEqual(engine.status(self.lay, [dataclasses.replace(self.src, commit=c3)])[0].problems, [])

    def test_local_remove_only_unlinks(self):
        self.add()
        r = engine.remove(self.lay, "src", engine.Defaults())
        self.assertEqual(r.removed, ["dev-a", "dev-b"])
        self.assertFalse(fsops.is_link(self.gov / ".claude/skills/dev-a"))
        self.assertEqual(submodule.pointer(self.lay, "src"), self.c1)  # still there for the team
        self.assertNotIn("src", state.load(self.lay.state_file).sources)

    def test_team_remove_stages_the_removal(self):
        self.add()
        engine.remove(self.lay, "src", engine.Defaults(), team=True)
        self.assertFalse(fsops.is_link(self.gov / ".claude/skills/dev-a"))
        self.assertFalse((self.gov / ".claude/skills/dev-a").exists())
        self.assertNotIn("resources/skills/src", run(["git", "ls-files", "--stage"], self.gov))
        self.assertEqual(submodule.declared(self.lay), set())

    def assert_untouched(self) -> None:
        self.assertTrue(fsops.is_link(self.gov / ".claude/skills/dev-a"))
        self.assertIn("src", state.load(self.lay.state_file).sources)
        self.assertEqual(submodule.declared(self.lay), {"src"})

    def test_a_refused_team_remove_changes_nothing(self):  # final review: it unlinked before refusing
        self.add()
        with mock.patch.object(submodule, "refusal", return_value=submodule.REFUSAL), \
                self.assertRaisesRegex(SkillsError, "use copy mode here"):
            engine.remove(self.lay, "src", engine.Defaults(), team=True)
        self.assert_untouched()

    def test_team_remove_asks_before_deleting_edits_in_the_submodule(self):  # final review
        self.add()
        edited = self.gov / "resources/skills/src/.agents/skills/dev-a/SKILL.md"
        edited.write_text("mine", encoding="utf-8")
        answer = Answer("mine")  # confirm takes the default: no
        with self.assertRaisesRegex(SkillsError, "uncommitted changes"):
            engine.remove(self.lay, "src", answer, team=True)
        self.assertEqual(len(answer.asked), 1)
        self.assertEqual(edited.read_text(encoding="utf-8"), "mine")
        self.assert_untouched()
        engine.remove(self.lay, "src", AlwaysYes(), team=True)
        self.assertEqual(submodule.declared(self.lay), set())


def governance(folder: Path, repo: Path, pin: str) -> Path:
    """A governance folder whose sources.toml has no source and whose sources.local.toml has the test source."""
    skills_dir = folder / "resources/skills"
    skills_dir.mkdir(parents=True)
    (skills_dir / "sources.toml").write_text("# no committed source in this test\n", encoding="utf-8")
    (skills_dir / "sources.local.toml").write_text(
        f'[[source]]\nname = "src"\nurl = {json.dumps(str(repo))}\nref = "main"\ncommit = "{pin}"\n'
        f'include = ["dev-*"]\n', encoding="utf-8")
    return folder


class Cli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cli = load_script("resources/skills/skills.py", "skills_cli")

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo, self.c1 = make_source(self.tmp, SOURCE_FILES)
        self.gov = governance(self.tmp / "gov", self.repo, self.c1)
        prompts = mock.patch.object(gitcmd, "PROMPTS", False)  # main() sets it: never let it leak into other tests
        prompts.start()
        self.addCleanup(prompts.stop)

    def tearDown(self):
        self._tmp.cleanup()

    def main(self, *argv: str, root: Path | None = None) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = self.cli.main(list(argv), root=root or self.gov)
        return code, out.getvalue()

    def test_setup_without_yes_or_tty_changes_nothing(self):
        with mock.patch("sys.stdin.isatty", return_value=False):
            code, out = self.main("setup", "--local")
        self.assertEqual(code, 2)
        self.assertIn("install src", out)
        self.assertIn("nothing changed: add --yes to proceed", out)
        self.assertFalse((self.gov / "resources/skills/local").exists())

    def test_git_may_ask_only_at_a_terminal_without_yes(self):  # final review
        for tty, argv, expected in ((True, ["sources"], True), (False, ["sources"], False),
                                    (True, ["remove", "--yes"], False)):
            with self.subTest(tty=tty, argv=argv), mock.patch.object(gitcmd, "PROMPTS", None), \
                    mock.patch("sys.stdin.isatty", return_value=tty):
                self.main(*argv)
                self.assertIs(gitcmd.PROMPTS, expected)

    def test_yes_ignores_local_sources_without_local_flag(self):
        self.assertEqual(self.main("setup", "--yes")[0], 0)
        self.assertFalse((self.gov / ".claude/skills/dev-a").exists())

    def test_setup_status_update_latest_remove(self):
        code, out = self.main("setup", "--local", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn("Trust review", out)
        self.assertIn("installed: dev-a, dev-b", out)
        self.assertEqual(self.main("status", "--check", "--local")[0], 0)
        c2 = commit(self.repo, {A_MD: "v2"})
        self.assertEqual(self.main("status", "--check", "--local")[0], 0)  # the pin did not move: still in step
        code, out = self.main("update", "src", "--latest", "--local", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn(c2, (self.gov / "resources/skills/sources.local.toml").read_text(encoding="utf-8"))
        self.assertEqual((self.gov / ".claude/skills/dev-a/SKILL.md").read_text(encoding="utf-8"), "v2")
        self.assertEqual(self.main("remove", "src", "--yes")[0], 0)
        self.assertFalse(fsops.is_link(self.gov / ".claude/skills/dev-a"))

    def test_a_failed_update_latest_leaves_the_pin_where_it_was(self):  # final review: the pin moved first
        self.assertEqual(self.main("setup", "--local", "--yes")[0], 0)
        repo2, pin2 = make_source(self.tmp, {".agents/skills/dev-c/SKILL.md": "x"}, name="other-src")
        engine.install(engine.Layout(self.gov), local_source(repo2, pin2, name="other-src"), ["claude"],
                       engine.Defaults())
        commit(self.repo, {".agents/skills/dev-c/SKILL.md": "c"})
        code, out = self.main("update", "src", "--latest", "--local", "--yes")
        self.assertEqual(code, 1, out)
        self.assertIn("dev-c is already provided by other-src", out)
        pins = (self.gov / "resources/skills/sources.local.toml").read_text(encoding="utf-8")
        self.assertIn(f'commit = "{self.c1}"', pins)
        self.assertEqual(state.load(engine.Layout(self.gov).state_file).sources["src"].commit, self.c1)

    def test_submodule_setup_and_team_remove_with_yes(self):  # final review: no CLI test of either
        run(["git", "init", "-q", "-b", "main"], self.gov)
        code, out = self.main("setup", "--local", "--yes", "--mode", "submodule")
        self.assertEqual(code, 0, out)
        self.assertIn("commit them through a PR", out)
        self.assertEqual(submodule.declared(engine.Layout(self.gov)), {"src"})
        self.assertTrue((self.gov / ".claude/skills/dev-a/SKILL.md").is_file())
        code, out = self.main("remove", "src", "--team", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn("staged the removal of resources/skills/src", out)
        self.assertEqual(submodule.declared(engine.Layout(self.gov)), set())
        self.assertFalse(fsops.is_link(self.gov / ".claude/skills/dev-a"))

    def test_update_latest_rewrites_the_committed_pin(self):  # final review: only sources.local.toml was tested
        url = "https://example.invalid/src.git"
        (self.gov / "resources/skills/sources.toml").write_text(
            f'[[source]]\nname = "src"\nurl = "{url}"\nref = "main"\ncommit = "{self.c1}"\ninclude = ["dev-*"]\n',
            encoding="utf-8")
        (self.gov / "resources/skills/sources.local.toml").unlink()
        c2 = commit(self.repo, {A_MD: "v2"})
        redirect = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"url.{self.repo.as_posix()}.insteadOf",
                    "GIT_CONFIG_VALUE_0": url}  # the https URL is read from the local test repository
        with mock.patch.dict(os.environ, redirect):
            self.assertEqual(self.main("setup", "--sources", "src", "--yes")[0], 0)
            code, out = self.main("update", "src", "--latest", "--yes")
        self.assertEqual(code, 0, out)
        self.assertIn(f'commit = "{c2}"', (self.gov / "resources/skills/sources.toml").read_text(encoding="utf-8"))
        self.assertIn("next: open a PR with resources/skills/sources.toml", out)
        self.assertEqual((self.gov / ".claude/skills/dev-a/SKILL.md").read_text(encoding="utf-8"), "v2")

    def test_status_check_fails_when_a_link_is_missing(self):
        self.main("setup", "--local", "--yes", "--agents", "claude")
        fsops.remove_link(self.gov / ".claude/skills/dev-b")
        code, out = self.main("status", "--check", "--local")
        self.assertEqual(code, 1)
        self.assertIn("missing link: .claude/skills/dev-b", out)
        self.assertEqual(self.main("setup", "--local", "--yes")[0], 0)  # setup again repairs it
        self.assertEqual(self.main("status", "--check", "--local")[0], 0)

    def test_an_unknown_source_is_an_error(self):
        code, out = self.main("setup", "--sources", "nope", "--yes")
        self.assertEqual(code, 1)
        self.assertIn("no source named nope", out)

    def test_submodule_refused_in_a_subfolder(self):
        skel = self.tmp / "skel"
        skel.mkdir()
        run(["git", "init", "-q", "-b", "main"], skel)
        sub = governance(skel / "git/project-gov", self.repo, self.c1)
        code, out = self.main("setup", "--local", "--yes", "--mode", "submodule", root=sub)
        self.assertEqual(code, 2)
        self.assertIn("use copy mode here", out)

    def test_runs_from_any_working_directory(self):  # Review Focus 4
        script = str(ROOT / "resources/skills/skills.py")
        done = subprocess.run([sys.executable, script, "status"], cwd=ROOT.parent.parent, capture_output=True,
                              encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("dev-skills", done.stdout)
        listed = subprocess.run([sys.executable, script, "sources"], cwd=ROOT.parent.parent, capture_output=True,
                                encoding="utf-8")
        self.assertIn("Private: ask the owner for read access.", listed.stdout)


NEW_PROJECT = ROOT.parents[1] / "new-project.py"


@unittest.skipUnless(NEW_PROJECT.is_file(), "new-project.py exists only in the governance-as-code skeleton")
class Bootstrap(unittest.TestCase):
    def test_personal_files_stay_out_of_a_new_project(self):  # final review: sources.local.toml was copied
        spec = importlib.util.spec_from_file_location("new_project", NEW_PROJECT)
        bootstrap = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bootstrap)
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "src", Path(tmp) / "dst"
            for rel in ("resources/skills/sources.toml", "resources/skills/sources.local.toml", "CLAUDE.local.md",
                        ".vscode/settings.json", "resources/skills/skillkit/__init__.py"):
                (src / rel).parent.mkdir(parents=True, exist_ok=True)
                (src / rel).write_text("x", encoding="utf-8")
            shutil.copytree(src, dst, ignore=bootstrap.skip)
            copied = sorted(p.relative_to(dst).as_posix() for p in dst.rglob("*") if p.is_file())
            self.assertEqual(copied, ["resources/skills/skillkit/__init__.py", "resources/skills/sources.toml"])


class TrustReview(SourceCase):
    def test_flags_allowed_tools_and_scripts(self):
        c2 = commit(self.repo, {A_MD: "---\nname: dev-a\nallowed-tools: Read, Bash\n---\n",
                                ".agents/skills/dev-a/scripts/y.ps1": "Write-Host hi\n",
                                ".agents/skills/other/run.sh": "echo\n"})
        cache = engine.prepare(self.lay, dataclasses.replace(self.src, commit=c2)).cache
        r = review.build(cache, self.c1, c2, ".agents/skills", ("dev-*",))
        self.assertEqual(r.allowed_tools, [("dev-a", "allowed-tools: Read", "allowed-tools: Read, Bash")])
        self.assertEqual(r.scripts, [".agents/skills/dev-a/scripts/y.ps1"])
        self.assertEqual(r.changed, {"dev-a": ["M SKILL.md", "A scripts/y.ps1"]})
        self.assertEqual(len(r.commits), 1)
        text = review.render(r)
        self.assertIn("allowed-tools: Read, Bash", text)
        self.assertIn("scripts/y.ps1", text)
        diff = review.diff(cache, self.c1, c2, ".agents/skills", ("dev-*",))
        self.assertIn("Write-Host", diff)
        self.assertNotIn("run.sh", diff)
        self.assertIn("Write-Host", review.render(r, diff))

    def test_allowed_tools_is_found_however_it_is_written(self):  # final review: three ways round it
        for text in ("---\nname: dev-b\nallowed-tools : Bash(*)\n---\n",
                     '---\nname: dev-b\n"allowed-tools": Bash(*)\n---\n',
                     "﻿---\nname: dev-b\nallowed-tools: Bash(*)\n---\n",
                     "---\nname: dev-b\nallowed_tools: Bash(*)\n---\n",
                     "---\nname: dev-b\nmetadata:\n  allowed-tools: Bash(*)\n---\n"):
            with self.subTest(text=text):
                self.assertIn("Bash(*)", review.allowed_tools(text) or "")
        self.assertIn("Bash", review.allowed_tools("---\nallowed-tools: Read\nallowed-tools: Bash\n---\n"),
                      "a second key is not hidden behind the first")
        self.assertIsNone(review.allowed_tools("---\nname: x\n---\nallowed-tools: Bash\n"), "the body is no frontmatter")

    def test_a_skill_md_without_plain_frontmatter_is_flagged(self):  # final review
        c2 = commit(self.repo, {B_MD: "+++\nallowed-tools = 'Bash'\n+++\n"})
        cache = engine.prepare(self.lay, dataclasses.replace(self.src, commit=c2)).cache
        r = review.build(cache, self.c1, c2, ".agents/skills", ("dev-*",))
        self.assertEqual(r.unparsed, ["dev-b"])
        self.assertIn("dev-b: SKILL.md has no plain --- frontmatter", review.render(r))

    def test_first_install_lists_every_file(self):
        cache = engine.prepare(self.lay, self.src).cache
        r = review.build(cache, None, self.c1, ".agents/skills", ("dev-*",))
        self.assertEqual(r.changed, {"dev-a": ["A SKILL.md", "A scripts/x.py"], "dev-b": ["A SKILL.md"]})
        self.assertEqual(r.allowed_tools, [("dev-a", None, "allowed-tools: Read")])
        self.assertEqual(r.scripts, [".agents/skills/dev-a/scripts/x.py"])
        self.assertEqual(r.commits, [])


if __name__ == "__main__":
    unittest.main()
