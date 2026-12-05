"""The trust review shown before a source is installed or moved: what changed, and what deserves a careful read.

It lists the commits, the files changed in each selected skill, every change to a skill's allowed-tools line (what an
agent may run without asking), and every script added or changed. The installer never runs anything from a source,
but an agent that loads a skill may: those are the lines to read before you trust a new commit.
"""
from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import gitcmd

SCRIPTS = (".py", ".sh", ".ps1", ".js", ".ts")


@dataclass
class Review:
    commits: list[str] = field(default_factory=list)
    changed: dict[str, list[str]] = field(default_factory=dict)
    allowed_tools: list[tuple[str, str | None, str | None]] = field(default_factory=list)
    scripts: list[str] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)  # skills whose SKILL.md has no plain frontmatter
    first: bool = False  # a first install: no earlier commit to compare with


def pathspecs(skills_path: str, include: tuple[str, ...]) -> list[str]:
    return [f":(glob){skills_path}/{glob}/**" for glob in include]


KEY = re.compile(r"""^\s*["']?allowed[-_]tools["']?\s*:""", re.IGNORECASE)


def frontmatter(text: str) -> list[str] | None:
    """The lines between a SKILL.md's opening and closing ---, a BOM ignored; None when it has no plain frontmatter."""
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return lines[1:i]
    return None


def allowed_tools(text: str) -> str | None:
    """Every allowed-tools entry of a SKILL.md frontmatter, however its key is written (quoted, spaced, nested, with
    an underscore), continuation lines joined; None when there is none. Generous on purpose: a person reads it."""
    lines = frontmatter(text) or []
    found = []
    for i, line in enumerate(lines):
        if KEY.match(line):
            parts = [line.strip()]
            for more in lines[i + 1:]:
                if KEY.match(more) or not more.startswith((" ", "\t", "- ")):
                    break
                parts.append(more.strip())
            found.append(" ".join(parts))
    return " | ".join(found) or None


def _text_at(cache: Path, commit: str, path: str) -> str:
    return gitcmd.show(cache, commit, path).decode("utf-8", errors="replace")


def build(cache: Path, old: str | None, new: str, skills_path: str, include: tuple[str, ...]) -> Review:
    """The review of moving from old to new (old None: a first install, where every file counts as added)."""
    if old is None:
        entries = [("A", path) for path in gitcmd.files(cache, new, skills_path)]
    else:
        entries = gitcmd.diff_names(cache, old, new, pathspecs(skills_path, include))
    r = Review(commits=gitcmd.log(cache, old, new) if old else [], first=old is None)
    prefix = skills_path + "/"
    for status, path in entries:
        skill, _, inner = path[len(prefix):].partition("/")
        if not path.startswith(prefix) or not inner or not any(fnmatch.fnmatchcase(skill, g) for g in include):
            continue
        r.changed.setdefault(skill, []).append(f"{status} {inner}")
        if status != "D" and path.endswith(SCRIPTS):
            r.scripts.append(path)
        if inner == "SKILL.md":
            before = allowed_tools(_text_at(cache, old, path)) if old and status != "A" else None
            after_text = _text_at(cache, new, path) if status != "D" else None
            after = allowed_tools(after_text) if after_text is not None else None
            if before != after:
                r.allowed_tools.append((skill, before, after))
            if after_text is not None and frontmatter(after_text) is None:
                r.unparsed.append(skill)
    r.scripts.sort()
    return r


def diff(cache: Path, old: str, new: str, skills_path: str, include: tuple[str, ...]) -> str:
    return gitcmd.diff(cache, old, new, pathspecs(skills_path, include))


def _clean(text: str) -> str:
    """Text from a source, safe to print: control characters (terminal escapes) become '?'."""
    return "".join(c if c in "\n\t" or (c >= " " and c != "\x7f") else "?" for c in text)


def render(r: Review, full_diff: str | None = None) -> str:
    out = ["Trust review", "  First install: every file is new." if r.first else f"  Commits: {len(r.commits)}"]
    out += [f"    {_clean(line)}" for line in r.commits]
    if not r.changed:
        out.append("  No selected skill changed.")
    else:
        out.append("  Changed:")
        out += [f"    {skill}: {_clean(', '.join(files))}" for skill, files in sorted(r.changed.items())]
    if r.allowed_tools:
        out.append("  allowed-tools changed (what an agent may run without asking you):")
        out += [f"    {skill}: {_clean(old or '(none)')}  ->  {_clean(new or '(none)')}"
                for skill, old, new in r.allowed_tools]
    if r.unparsed:
        out.append("  Read these yourself (allowed-tools could not be checked):")
        out += [f"    {_clean(skill)}: SKILL.md has no plain --- frontmatter" for skill in r.unparsed]
    if r.scripts:
        out.append("  Scripts added or changed (the installer never runs them; an agent may, so read them):")
        out += [f"    {_clean(path)}" for path in r.scripts]
    text = "\n".join(out)
    return text + "\n\n" + _clean(full_diff) if full_diff else text
