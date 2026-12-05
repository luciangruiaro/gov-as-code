"""The trusted sources: sources.toml (committed, reviewed in a PR) and sources.local.toml (a developer's own, gitignored).

A committed source must name an https, ssh or user@host: git URL and pin a full 40-hex commit. A local entry may use
any URL (a local checkout included) and any revision. A local entry whose name matches a committed source overrides
only the keys it sets (url, ref, commit, include, path); the rest come from the committed entry.
"""
from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from . import SkillsError

COMMITTED = "sources.toml"
LOCAL = "sources.local.toml"
NAME = re.compile(r"^[a-z][a-z0-9-]*$")
REMOTE_URL = re.compile(r"^(https://|ssh://|[\w.][\w.-]*@[\w.][\w.-]*:)")  # never starts with '-': not an option
PIN = re.compile(r"^[0-9a-f]{40}$")
OVERRIDABLE = {"url", "ref", "commit", "include", "path"}


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    ref: str
    commit: str
    include: tuple[str, ...] = ("*",)
    path: str | None = None
    recommended: bool = False
    about: str = ""
    access: str = ""
    origin: str = "committed"  # committed | local | override


def validate(entries: list[dict], committed: bool) -> list[str]:
    """Every problem in a list of [[source]] tables, as readable lines. Empty when the list is valid."""
    errors: list[str] = []
    seen: set[str] = set()
    for i, entry in enumerate(entries, 1):
        name = entry.get("name")
        label = f"source {i} ({name!r})"
        if not isinstance(name, str) or not NAME.match(name):
            errors.append(f"{label}: name must be kebab-case (a-z, 0-9, -)")
        elif name in seen:
            errors.append(f"{label}: duplicate name")
        else:
            seen.add(name)
        url, commit, ref = entry.get("url"), entry.get("commit"), entry.get("ref")
        if not isinstance(url, str) or not url or (committed and not REMOTE_URL.match(url)):
            errors.append(f"{label}: url must be an https://, ssh:// or user@host: git URL" if committed
                          else f"{label}: url is required")
        if not isinstance(commit, str) or not commit or (committed and not PIN.match(commit)):
            errors.append(f"{label}: commit must be a full 40-hex commit" if committed else f"{label}: commit is required")
        if not isinstance(ref, str) or not ref:
            errors.append(f"{label}: ref must not be empty")
        include = entry.get("include", ["*"])
        if not isinstance(include, list) or not all(isinstance(x, str) and x for x in include):
            errors.append(f"{label}: include must be a list of folder globs")
    return errors


def _read(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise SkillsError(f"{path.name}: {exc}") from exc
    entries = data.get("source", [])
    if not isinstance(entries, list):
        raise SkillsError(f"{path.name}: use [[source]] tables")
    return entries


def _source(entry: dict, origin: str) -> Source:
    return Source(name=entry["name"], url=entry["url"], ref=entry["ref"], commit=entry["commit"],
                  include=tuple(entry.get("include", ["*"])), path=entry.get("path"),
                  recommended=bool(entry.get("recommended", False)), about=entry.get("about", ""),
                  access=entry.get("access", ""), origin=origin)


SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*://")


def _local_url(url: str, skills_dir: Path) -> str:
    """A relative path in sources.local.toml is read from the repository root (where every command runs),
    not from whatever folder git happens to run in."""
    if REMOTE_URL.match(url) or SCHEME.match(url) or Path(url).is_absolute():
        return url
    return str((skills_dir.parents[1] / url).resolve())


def load(skills_dir: Path, use_local: bool) -> list[Source]:
    """The committed sources, plus the local ones and local overrides when use_local is true."""
    committed = _read(skills_dir / COMMITTED)
    errors = validate(committed, committed=True)
    if errors:
        raise SkillsError(f"{COMMITTED} is invalid:\n  " + "\n  ".join(errors))
    found = {e["name"]: _source(e, "committed") for e in committed}
    if not use_local:
        return list(found.values())
    for entry in _read(skills_dir / LOCAL):
        name = entry.get("name")
        if name in found:
            extra = set(entry) - OVERRIDABLE - {"name"}
            if extra:
                raise SkillsError(f"{LOCAL}: an override of {name} may set only {', '.join(sorted(OVERRIDABLE))}")
            changes = {k: (tuple(v) if k == "include" else v) for k, v in entry.items() if k in OVERRIDABLE}
            if isinstance(changes.get("url"), str):
                changes["url"] = _local_url(changes["url"], skills_dir)
            found[name] = replace(found[name], origin="override", **changes)
            continue
        errors = validate([entry], committed=False)
        if errors:
            raise SkillsError(f"{LOCAL} is invalid:\n  " + "\n  ".join(errors))
        found[name] = replace(_source(entry, "local"), url=_local_url(entry["url"], skills_dir))
    return list(found.values())


BLOCK = re.compile(r"^\[\[source\]\]\s*$", re.MULTILINE)
COMMIT_LINE = re.compile(r'^(commit\s*=\s*")([^"]*)(".*)$', re.MULTILINE)


def set_pin(path: Path, name: str, commit: str) -> None:
    """Rewrite the commit of one [[source]] block, leaving every other byte of the file as it was. A block with no
    commit line (an override that sets only url, say) gets one after its name line."""
    text = path.read_bytes().decode("utf-8")
    starts = [m.start() for m in BLOCK.finditer(text)] + [len(text)]
    for start, end in zip(starts, starts[1:]):
        block = text[start:end]
        named = re.search(rf'^name\s*=\s*"{re.escape(name)}"[^\r\n]*', block, re.MULTILINE)
        if not named:
            continue
        line = COMMIT_LINE.search(block)
        if line:
            new_block = block[:line.start()] + line.group(1) + commit + line.group(3) + block[line.end():]
        else:
            newline = "\r\n" if "\r\n" in text else "\n"
            new_block = block[:named.end()] + f'{newline}commit = "{commit}"' + block[named.end():]
        path.write_bytes((text[:start] + new_block + text[end:]).encode("utf-8"))
        return
    raise SkillsError(f"{path.name}: no source named {name}")
