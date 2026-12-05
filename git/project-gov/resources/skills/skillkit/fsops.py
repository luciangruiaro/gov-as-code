"""Files and links: hashing installed skills, and linking them into each agent's skills folder.

A link is a relative symlink, or a directory junction on Windows without the symlink privilege (it needs none).
The installer only ever replaces or removes links it owns, plus the leftovers of the old tools/skills/link.py:
links inside this repository that are dangling or point into .agents/skills/. Real folders are never touched.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import stat
from dataclasses import dataclass, field
from pathlib import Path

from . import SkillsError

AGENT_DIRS = {"claude": ".claude/skills", "codex": ".agents/skills"}
DEFAULT_AGENTS = ["claude", "codex"]
SKIPPED = {"__pycache__"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_tree(folder: Path) -> dict[str, str]:
    """Every file under folder (POSIX relative path) with the SHA-256 of its bytes."""
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): sha256(p.read_bytes()) for p in sorted(folder.rglob("*"))
            if p.is_file() and not SKIPPED & set(p.relative_to(folder).parts)}


def is_link(path: Path) -> bool:
    return path.is_symlink() or path.is_junction()


def make_link(link: Path, target: Path) -> None:
    """A relative symlink; on Windows without the symlink privilege, a junction made through the Windows API, so a
    folder name never reaches a shell."""
    link.parent.mkdir(parents=True, exist_ok=True)
    try:
        link.symlink_to(os.path.relpath(target, link.parent), target_is_directory=True)
        return
    except (OSError, ValueError) as exc:  # ValueError: relpath across two Windows drives
        if os.name != "nt":
            raise SkillsError(f"could not link {link}: {exc}") from exc
    import _winapi  # Windows only
    try:
        _winapi.CreateJunction(str(target.resolve()), str(link))
    except OSError as exc:
        raise SkillsError(f"could not link {link}: {exc}") from exc


def remove_link(link: Path) -> None:
    try:
        link.unlink()
    except OSError:
        os.rmdir(link)  # a junction on Windows


def rmtree(path: Path) -> None:
    """Delete a folder and everything in it, read-only files included (git makes its objects read-only).

    A link is removed as a link, never followed. A missing path is fine.
    """
    if is_link(path):
        remove_link(path)
        return
    if not path.exists():
        return

    def writable_then_retry(func, failed, _exc):
        os.chmod(failed, stat.S_IWRITE)
        func(failed)

    shutil.rmtree(path, onexc=writable_then_retry)


def link_target(link: Path) -> Path | None:
    """Where a link points, as an absolute path, even when the target is gone. None when link is not a link."""
    if not is_link(link):
        return None
    raw = os.readlink(link)
    if raw.startswith("\\\\?\\"):
        raw = raw[4:]
    target = Path(raw)
    return (target if target.is_absolute() else link.parent / target).resolve()


def _inside(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def _leftover(link: Path, root: Path) -> bool:
    """A link the old link.py made: inside this repository, and dangling or pointing into .agents/skills/."""
    target = link_target(link)
    if target is None or not _inside(target, root):
        return False
    return not target.exists() or _inside(target, root / ".agents" / "skills")


@dataclass
class LinkResult:
    linked: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    replaced: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


def link_skills(root: Path, agents: list[str], skills: dict[str, Path], owned: set[str]) -> LinkResult:
    """Give every agent folder a link to each skill. owned: the root-relative link paths this installer made."""
    root = root.resolve()
    result = LinkResult()
    wanted: set[str] = set()
    for agent in agents:
        folder = root / AGENT_DIRS[agent]
        for name, target in sorted(skills.items()):
            rel = f"{AGENT_DIRS[agent]}/{name}"
            wanted.add(rel)
            link = folder / name
            if is_link(link):
                if link_target(link) == target.resolve():
                    result.kept.append(rel)
                    continue
                if rel not in owned and not _leftover(link, root):
                    result.conflicts.append(rel)
                    continue
                remove_link(link)
                make_link(link, target)
                result.replaced.append(rel)
            elif link.exists():
                result.conflicts.append(rel)
            else:
                make_link(link, target)
                result.linked.append(rel)
        if folder.is_dir():
            for entry in sorted(folder.iterdir()):
                rel = f"{AGENT_DIRS[agent]}/{entry.name}"
                if rel in wanted or not is_link(entry):
                    continue
                if rel in owned or (_leftover(entry, root) and not entry.exists()):
                    remove_link(entry)
                    result.removed.append(rel)
    return result


def unlink(root: Path, paths: list[str]) -> list[str]:
    """Remove the given root-relative paths that are links. Returns the ones removed."""
    removed = []
    for rel in paths:
        link = root / rel
        if is_link(link):
            remove_link(link)
            removed.append(rel)
    return removed
