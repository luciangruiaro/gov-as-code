"""The git command line, called with a list of arguments (never a shell). Every failure is a SkillsError.

Blob contents are read from git objects (cat-file), never from a working tree, so line-ending settings on the
developer's machine never change what is installed.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from . import SkillsError

FILE_PROTOCOL = ["-c", "protocol.file.allow=always"]
PROMPTS = False  # may git ask for credentials? skills.py turns it on only at a terminal, without --yes
NO_PROMPT = {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}


def _run(args: list[str], cwd: Path, allow_file: bool = False) -> subprocess.CompletedProcess:
    """Run git in cwd. With nobody to answer, git fails fast instead of waiting for credentials."""
    cmd = ["git", *(FILE_PROTOCOL if allow_file else []), *args]
    if not cwd.is_dir():
        raise SkillsError(f"git {args[0]}: no folder {cwd}")
    quiet = {} if PROMPTS else {"env": {**os.environ, **NO_PROMPT}, "stdin": subprocess.DEVNULL}
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, **quiet)
    except FileNotFoundError as exc:
        raise SkillsError("git is not installed or not on the PATH") from exc


def _message(data: bytes) -> str:
    text = data.decode("utf-8", errors="replace").strip()
    return text.splitlines()[-1] if text else "no message"


def git(*args: str, cwd: Path, allow_file: bool = False) -> bytes:
    """Run git and return its stdout; raise SkillsError with git's last message line when it fails."""
    done = _run(list(args), cwd, allow_file)
    if done.returncode:
        raise SkillsError(f"git {args[0]}: {_message(done.stderr)}")
    return done.stdout


def mirror(url: str, dest: Path, allow_file: bool) -> None:
    """A bare mirror of url at dest: every branch and tag, no working tree."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    # "--": a URL that starts with "-" is never read as an option
    git("clone", "--mirror", "--quiet", "--", url, str(dest), cwd=dest.parent, allow_file=allow_file)


def fetch(repo: Path, allow_file: bool = False) -> None:
    git("fetch", "--prune", "--quiet", "origin", cwd=repo, allow_file=allow_file)


def resolve(repo: Path, rev: str) -> str | None:
    """The full commit rev names in repo, or None when it does not exist there."""
    done = _run(["rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"], repo)
    return done.stdout.decode("ascii").strip() if done.returncode == 0 else None


def files(repo: Path, commit: str, path: str) -> list[str]:
    """Every file under path at commit, as repository-relative POSIX paths."""
    out = git("ls-tree", "-r", "--name-only", "-z", commit, "--", path, cwd=repo)
    return [p for p in out.decode("utf-8").split("\0") if p]


def show(repo: Path, commit: str, path: str) -> bytes:
    """The bytes of path at commit, exactly as stored."""
    return git("cat-file", "blob", f"{commit}:{path}", cwd=repo)


def diff_names(repo: Path, old: str, new: str, pathspecs: list[str]) -> list[tuple[str, str]]:
    """(status, path) for each file that differs between two commits: A added, M modified, D deleted."""
    out = git("diff", "--no-renames", "--name-status", "-z", old, new, "--", *pathspecs, cwd=repo)
    parts = out.decode("utf-8").split("\0")
    return [(parts[i], parts[i + 1]) for i in range(0, len(parts) - 1, 2) if parts[i]]


def diff(repo: Path, old: str, new: str, pathspecs: list[str]) -> str:
    """The full text diff between two commits, limited to pathspecs."""
    return git("diff", "--no-renames", old, new, "--", *pathspecs, cwd=repo).decode("utf-8", errors="replace")


def log(repo: Path, old: str, new: str) -> list[str]:
    out = git("log", "--oneline", f"{old}..{new}", cwd=repo)
    return [line for line in out.decode("utf-8", errors="replace").splitlines() if line]


def merge_file(mine: bytes, base: bytes, theirs: bytes) -> tuple[bytes, bool]:
    """A three-way merge of one file. Returns the merged bytes and whether they hold conflict markers."""
    with tempfile.TemporaryDirectory(prefix="skills-merge-") as tmp:
        folder = Path(tmp)
        for name, data in (("mine", mine), ("base", base), ("upstream", theirs)):
            (folder / name).write_bytes(data)
        done = _run(["merge-file", "-p", "-L", "mine", "-L", "base", "-L", "upstream", "mine", "base", "upstream"],
                    folder)
    if done.returncode < 0 or done.returncode > 127:
        raise SkillsError(f"git merge-file: {_message(done.stderr)}")
    return done.stdout, done.returncode > 0


def toplevel(path: Path) -> Path:
    """The top folder of the git repository that holds path."""
    return Path(git("rev-parse", "--show-toplevel", cwd=path).decode("utf-8").strip()).resolve()
