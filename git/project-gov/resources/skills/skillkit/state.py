"""The installer's record of what it put on this machine: resources/skills/local/state.json (gitignored).

For each installed source: its mode, URL and commit, where its skills live in the source, and, for every installed
file, the SHA-256 of its upstream bytes ("" for a file that exists only here). Those hashes are what tells an edited
skill from an untouched one, and they are the base of a three-way update. links lists the links this installer made,
as paths relative to the repository root: only those, plus the old link.py's leftovers, are ever replaced or removed.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import SkillsError

VERSION = 1


@dataclass
class Installed:
    mode: str  # copy | submodule
    url: str
    commit: str
    skills_path: str
    skills: dict[str, dict[str, str]] = field(default_factory=dict)
    conflicts: list[str] = field(default_factory=list)


@dataclass
class State:
    agents: list[str] = field(default_factory=list)
    sources: dict[str, Installed] = field(default_factory=dict)
    links: list[str] = field(default_factory=list)


def load(path: Path) -> State:
    """The state saved at path, or an empty state when there is none yet."""
    if not path.is_file():
        return State()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return State(agents=list(data.get("agents", [])),
                     sources={name: Installed(**entry) for name, entry in data.get("sources", {}).items()},
                     links=list(data.get("links", [])))
    except (ValueError, TypeError, AttributeError) as exc:
        raise SkillsError(f"{path.name} is unreadable ({exc}): move it away and run setup again") from exc


def save(path: Path, state: State) -> None:
    """Write the state in one step: a temporary file, then a rename over the old one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps({"version": VERSION, **asdict(state)}, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    os.replace(tmp, path)
