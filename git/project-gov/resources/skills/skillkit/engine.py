"""Copy mode: mirror a source, write its skills into local/installed/, link them into each agent's folder, record it.

Everything a source brings is read from git objects at the pinned commit and written as plain files: nothing from a
source is ever executed. Each skill is written to <skill>.tmp and renamed into place, and the state is saved only
after every skill and link is in place, so a failed run leaves the last good state as it was.
"""
from __future__ import annotations

import fnmatch
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Protocol

from . import SkillsError, fsops, gitcmd, state
from .sources import PIN, Source

SKILL_FOLDERS = (".agents/skills", ".claude/skills", "skills")
MARKER = b"<<<<<<< "


@dataclass(frozen=True)
class Layout:
    """Where everything lives, from the root of the governance repository."""
    root: Path

    @property
    def skills_dir(self) -> Path:
        return self.root / "resources" / "skills"

    @property
    def local(self) -> Path:
        return self.skills_dir / "local"

    def cache(self, name: str) -> Path:
        return self.local / "cache" / name

    @property
    def installed(self) -> Path:
        return self.local / "installed"

    @property
    def state_file(self) -> Path:
        return self.local / "state.json"


class Prompter(Protocol):
    def choose(self, question: str, options: list[str], default: str) -> str: ...

    def confirm(self, question: str, default: bool) -> bool: ...


class Defaults:
    """A prompter that takes every default: the safe answer, used when nobody is there to ask."""

    def choose(self, question: str, options: list[str], default: str) -> str:
        return default

    def confirm(self, question: str, default: bool) -> bool:
        return default


@dataclass
class Result:
    installed: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    merged: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    linked: list[str] = field(default_factory=list)
    link_conflicts: list[str] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)


@dataclass
class Prepared:
    cache: Path
    commit: str
    skills_path: str
    skills: list[str]


@dataclass
class StatusRow:
    name: str
    mode: str
    pinned: str
    installed: str
    skills: int
    edited: list[str]
    conflicts: list[str]
    agents: list[str]
    override: bool
    problems: list[str]


# --- fetching a source -------------------------------------------------------------------------------------------

def _mirror(url: str, cache: Path, allow_file: bool) -> None:
    tmp = cache.with_name(cache.name + ".tmp")
    fsops.rmtree(tmp)
    try:
        gitcmd.mirror(url, tmp, allow_file)
    except SkillsError:
        fsops.rmtree(tmp)
        raise
    tmp.rename(cache)


def _refresh(cache: Path, url: str, allow_file: bool) -> None:
    if gitcmd.git("config", "--get", "remote.origin.url", cwd=cache).decode("utf-8").strip() != url:
        gitcmd.git("remote", "set-url", "origin", url, cwd=cache)
    gitcmd.fetch(cache, allow_file=allow_file)


SKILL_NAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9_-])?$")


def _plain_name(name: str) -> bool:
    """A skill name safe as a folder and link name everywhere: letters, digits, '.', '_' and '-', starting with a
    letter or digit, not ending with '.', and never ending like the installer's own .tmp and .old folders."""
    return bool(SKILL_NAME.match(name)) and not name.endswith((".tmp", ".old"))


def select_skills(repo: Path, commit: str, source: Source) -> tuple[str, list[str]]:
    """The source's skills folder at commit (source.path, or the first of SKILL_FOLDERS that holds */SKILL.md)
    and the skills in it that include selects. A selected skill whose name is not plain is refused."""
    candidates = (source.path.strip("/"),) if source.path else SKILL_FOLDERS
    for path in candidates:
        depth = path.count("/") + 2
        names = sorted({p.split("/")[depth - 1] for p in gitcmd.files(repo, commit, path)
                        if p.startswith(path + "/") and p.count("/") == depth and p.endswith("/SKILL.md")})
        if names:
            chosen = [n for n in names if any(fnmatch.fnmatchcase(n, glob) for glob in source.include)]
            bad = [n for n in chosen if not _plain_name(n)]
            if bad:
                raise SkillsError(f"{source.name}: refusing {', '.join(map(repr, bad))}: not a plain skill name "
                                  f"(letters, digits, '.', '_' and '-' only)")
            return path, chosen
    raise SkillsError(f"{source.name} has no skills at {commit[:12]}: no */SKILL.md in {', '.join(candidates)}")


def _fetched(layout: Layout, source: Source, always: bool) -> Path:
    """The source's mirror, made or brought up to date. A full pin already in the mirror needs no network."""
    allow = source.origin != "committed"
    cache = layout.cache(source.name)
    try:
        if not cache.is_dir():
            _mirror(source.url, cache, allow)
        elif always or not (PIN.match(source.commit) and gitcmd.resolve(cache, source.commit)):
            _refresh(cache, source.url, allow)
    except SkillsError as exc:
        raise SkillsError(f"could not fetch {source.name} from {source.url}: read access may be missing ({exc})") from exc
    return cache


def fetch_tip(layout: Layout, source: Source) -> str:
    """Fetch the source and return the commit at the tip of its ref (what update --latest moves to)."""
    tip = gitcmd.resolve(_fetched(layout, source, always=True), f"refs/heads/{source.ref}")
    if tip is None:
        raise SkillsError(f"{source.name} has no branch {source.ref}")
    return tip


def prepare(layout: Layout, source: Source) -> Prepared:
    """Mirror or fetch the source, resolve its pin, find its skills folder and the skills that include selects."""
    cache = _fetched(layout, source, always=False)
    commit = gitcmd.resolve(cache, source.commit)
    if commit is None:
        raise SkillsError(f"pinned commit {source.commit[:12]} is not in {source.name}")
    skills_path, chosen = select_skills(cache, commit, source)
    return Prepared(cache, commit, skills_path, chosen)


# --- writing skills ---------------------------------------------------------------------------------------------

def _safe(rel: str) -> bool:
    """A plain relative path: no empty, ., .. or .git part, no backslash or drive colon."""
    return "\\" not in rel and ":" not in rel and all(p not in ("", ".", "..", ".git") for p in rel.split("/"))


def blobs(cache: Path, commit: str, skills_path: str, skill: str) -> dict[str, bytes]:
    """Every file of one skill at commit, by its path inside the skill folder."""
    prefix = f"{skills_path}/{skill}/"
    found: dict[str, bytes] = {}
    for path in gitcmd.files(cache, commit, prefix[:-1]):
        rel = path[len(prefix):]
        if not path.startswith(prefix) or not _safe(rel):
            raise SkillsError(f"refusing {path}: not a plain path inside {skill}")
        if fsops.SKIPPED & set(rel.split("/")):
            continue
        found[rel] = gitcmd.show(cache, commit, path)
    return found


def hashes(files: dict[str, bytes]) -> dict[str, str]:
    return {rel: fsops.sha256(data) for rel, data in sorted(files.items())}


def _staged(dest: Path, files: dict[str, bytes]) -> Path:
    tmp = dest.with_name(dest.name + ".tmp")
    fsops.rmtree(tmp)
    tmp.mkdir(parents=True)
    for rel, data in files.items():
        out = tmp / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    return tmp


def write_skill(dest: Path, files: dict[str, bytes]) -> None:
    """Write a skill to <dest>.tmp, then rename it to dest; an existing dest is swapped out and deleted. When the swap
    fails, the existing dest is put back as it was."""
    tmp = _staged(dest, files)
    old = dest.with_name(dest.name + ".old")
    try:
        if dest.exists():
            fsops.rmtree(old)
            dest.rename(old)
        try:
            tmp.rename(dest)
        except OSError:
            if old.exists() and not dest.exists():
                old.rename(dest)
            raise
    except OSError as exc:
        fsops.rmtree(tmp)
        raise SkillsError(f"could not replace {dest.name}: {exc} (close any program using it, then run again)") from exc
    fsops.rmtree(old)


def read_tree(folder: Path) -> dict[str, bytes]:
    """Every file under folder, by POSIX relative path, skipping the same caches as fsops.hash_tree."""
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*"))
            if p.is_file() and not fsops.SKIPPED & set(p.relative_to(folder).parts)}


def has_markers(folder: Path) -> bool:
    """Whether any file under folder still holds a line that starts a conflict."""
    return any(line.startswith(MARKER) for p in folder.rglob("*") if p.is_file()
               for line in p.read_bytes().splitlines())


def _check_agents(agents: list[str]) -> None:
    unknown = [a for a in agents if a not in fsops.AGENT_DIRS]
    if unknown:
        raise SkillsError(f"unknown agent {', '.join(unknown)}: choose from {', '.join(fsops.AGENT_DIRS)}")


def skill_folder(layout: Layout, name: str, inst: state.Installed, skill: str) -> Path:
    """Where an installed skill's files are: its copy, or its folder inside the submodule."""
    if inst.mode == "submodule":
        return layout.skills_dir / name / inst.skills_path / skill
    return layout.installed / skill


def missing_links(layout: Layout, st: state.State, name: str, inst: state.Installed) -> list[str]:
    missing = []
    for skill in sorted(inst.skills):
        target = skill_folder(layout, name, inst, skill).resolve()
        missing += [f"missing link: {fsops.AGENT_DIRS[a]}/{skill}" for a in st.agents
                    if fsops.link_target(layout.root / fsops.AGENT_DIRS[a] / skill) != target]
    return missing


def relink(layout: Layout, st: state.State, agents: list[str], result: Result) -> None:
    """Link every installed skill into each agent's folder; drop the links this installer no longer needs."""
    _check_agents(agents)
    wanted = {skill: skill_folder(layout, name, inst, skill) for name, inst in st.sources.items()
              for skill in inst.skills}
    owned = set(st.links)
    done = fsops.link_skills(layout.root, agents, wanted, owned)
    current = set(done.linked + done.kept + done.replaced)
    fsops.unlink(layout.root, sorted(owned - current - set(done.removed)))
    st.links = sorted(current)
    st.agents = list(agents)
    result.linked += done.linked + done.replaced
    result.link_conflicts += done.conflicts
    result.messages += [f"left alone: {p} is not a link this installer made" for p in done.conflicts]
    result.messages += [f"removed an old link: {p}" for p in done.removed if p not in owned]


# --- commands ---------------------------------------------------------------------------------------------------

def relink_all(layout: Layout, agents: list[str]) -> Result:
    """Repair the links of every installed source, for these agents (setup's last step)."""
    st = state.load(layout.state_file)
    result = Result()
    if st.sources or st.links:
        relink(layout, st, agents, result)
        state.save(layout.state_file, st)
    return result


def install(layout: Layout, source: Source, agents: list[str], prompter: Prompter) -> Result:
    """Install a source in copy mode, or repair it: skills already installed are never rewritten (that is update)."""
    _check_agents(agents)
    st = state.load(layout.state_file)
    prep = prepare(layout, source)
    check_owners(st, source, prep.skills)
    result = Result()
    inst = st.sources.get(source.name)
    if inst is None:
        inst = state.Installed(mode="copy", url=source.url, commit=prep.commit, skills_path=prep.skills_path)
        wanted = prep.skills
    elif inst.mode != "copy":
        raise SkillsError(f"{source.name} is installed as a submodule: remove it first to switch to copy mode")
    else:
        wanted = sorted(inst.skills)
        if inst.commit != prep.commit:
            result.messages.append(f"{source.name} is installed at {inst.commit[:12]}: "
                                   f"run update to move it to {prep.commit[:12]}")
    if not wanted:
        result.messages.append(f"{source.name}: no skill matches include {', '.join(source.include)}")
    layout.installed.mkdir(parents=True, exist_ok=True)
    for skill in wanted:
        dest = layout.installed / skill
        if skill in inst.skills and dest.is_dir():
            continue
        files = blobs(prep.cache, inst.commit, inst.skills_path, skill)
        upstream = hashes(files)
        if dest.exists() and fsops.hash_tree(dest) != upstream:
            result.messages.append(f"left alone: {dest.relative_to(layout.root).as_posix()} already exists "
                                   f"and is not {skill} from {source.name}")
            continue
        if not dest.exists():
            write_skill(dest, files)
        inst.skills[skill] = upstream
        result.installed.append(skill)
    st.sources[source.name] = inst
    relink(layout, st, agents, result)
    state.save(layout.state_file, st)
    return result


PREFER = ("ask", "mine", "theirs", "merge")


def resolve_file(base: bytes | None, mine: bytes | None, theirs: bytes | None, prefer: str,
                 ask: Callable[[], str]) -> tuple[bytes | None, str]:
    """One file of a three-way update. Returns what to write (None: no file) and the outcome:
    same, theirs, mine, merged or conflict. Only a file changed on both sides follows prefer (ask: ask())."""
    if mine == theirs:
        return mine, "same"
    if mine == base:
        return theirs, "theirs"
    if theirs == base:
        return mine, "mine"
    choice = ask() if prefer == "ask" else prefer
    if choice == "theirs":
        return theirs, "theirs"
    if choice == "merge" and mine is not None and theirs is not None:
        merged, conflict = gitcmd.merge_file(mine, base or b"", theirs)
        return merged, "conflict" if conflict else "merged"
    return mine, "mine"


def check_owners(st: state.State, source: Source, skills: list[str]) -> None:
    """Each skill name has one owner on this machine: refuse a skill another installed source provides."""
    owners = {skill: name for name, inst in st.sources.items() if name != source.name for skill in inst.skills}
    for skill in skills:
        if skill in owners:
            raise SkillsError(f"{skill} is already provided by {owners[skill]}")


def _bucket(result: Result, skill: str, outcomes: set[str]) -> None:
    for outcome, bucket in (("conflict", result.conflicts), ("merged", result.merged), ("mine", result.kept),
                            ("theirs", result.updated)):
        if outcome in outcomes:
            bucket.append(skill)
            return


def update(layout: Layout, source: Source, prefer: str, prompter: Prompter) -> Result:
    """Bring an installed source to source.commit, file by file: untouched files follow upstream, local edits stay,
    and a file changed on both sides follows prefer. Skills added upstream are installed; skills gone upstream are
    removed, unless they have local edits (kept unless prefer is theirs, or ask is answered yes)."""
    if prefer not in PREFER:
        raise SkillsError(f"--prefer must be one of {', '.join(PREFER)}")
    st = state.load(layout.state_file)
    inst = st.sources.get(source.name)
    if inst is None:
        raise SkillsError(f"{source.name} is not installed: run setup first")
    if inst.mode != "copy":
        raise SkillsError(f"{source.name} is installed as a submodule")
    prep = prepare(layout, source)
    check_owners(st, source, prep.skills)
    result = Result()
    same_commit = (prep.commit, prep.skills_path) == (inst.commit, inst.skills_path)
    if same_commit:
        result.messages.append(f"{source.name} is already at {prep.commit[:12]}")
    record: dict[str, dict[str, str]] = {}
    conflicts: set[str] = set()
    for skill in sorted(set(inst.skills) | set(prep.skills)):
        folder = layout.installed / skill
        if skill not in prep.skills:
            edited = folder.is_dir() and fsops.hash_tree(folder) != inst.skills[skill]
            question = f"{skill} was removed from {source.name} but has local edits; delete it?"
            if edited and not (prefer == "theirs" or (prefer == "ask" and prompter.confirm(question, False))):
                record[skill] = {rel: "" for rel in fsops.hash_tree(folder)}
                result.kept.append(skill)
                result.messages.append(f"{skill} was removed from {source.name}: kept, because it has local edits")
            else:
                fsops.rmtree(folder)
                result.removed.append(skill)
            continue
        if skill not in inst.skills or not folder.is_dir():
            files = blobs(prep.cache, prep.commit, prep.skills_path, skill)
            upstream = hashes(files)
            if folder.exists() and fsops.hash_tree(folder) != upstream:
                result.messages.append(f"left alone: {folder.relative_to(layout.root).as_posix()} already exists "
                                       f"and is not {skill} from {source.name}")
                continue
            if not folder.exists():
                write_skill(folder, files)
            record[skill] = upstream
            result.installed.append(skill)
            continue
        if same_commit:
            record[skill] = inst.skills[skill]
            continue
        base = blobs(prep.cache, inst.commit, inst.skills_path, skill)
        theirs = blobs(prep.cache, prep.commit, prep.skills_path, skill)
        mine = read_tree(folder)
        written: dict[str, bytes] = {}
        outcomes: set[str] = set()
        for rel in sorted(set(base) | set(mine) | set(theirs)):
            def ask(rel: str = rel) -> str:
                return prompter.choose(f"{skill}/{rel} changed here and upstream: keep mine, take theirs or merge?",
                                       ["mine", "theirs", "merge"], "mine")
            try:
                content, outcome = resolve_file(base.get(rel), mine.get(rel), theirs.get(rel), prefer, ask)
            except SkillsError as exc:  # git merge-file refuses binary files: one file must not stop the update
                content, outcome = mine.get(rel), "mine"
                result.messages.append(f"{skill}/{rel}: could not merge ({exc}): kept yours")
            outcomes.add(outcome)
            if content is not None:
                written[rel] = content
        if written != mine:
            write_skill(folder, written)
        record[skill] = {rel: fsops.sha256(data) for rel, data in sorted(theirs.items())}
        record[skill].update({rel: "" for rel in written if rel not in theirs})
        if "conflict" in outcomes:
            conflicts.add(skill)
        _bucket(result, skill, outcomes)
    inst.conflicts = sorted(conflicts | {s for s in inst.conflicts
                                         if s in record and has_markers(layout.installed / s)})
    inst.skills, inst.commit, inst.skills_path, inst.url = record, prep.commit, prep.skills_path, source.url
    relink(layout, st, st.agents, result)
    state.save(layout.state_file, st)
    return result


def status(layout: Layout, sources: list[Source]) -> list[StatusRow]:
    """One row per source: what is installed against the pin, local edits, conflicts, missing links."""
    st = state.load(layout.state_file)
    rows = []
    for source in sources:
        override = source.origin == "override"
        inst = st.sources.get(source.name)
        if inst is None:
            rows.append(StatusRow(source.name, "-", source.commit, "", 0, [], [], [], override, []))
            continue
        if inst.mode == "submodule":
            from . import submodule  # submodule builds on this module
            problems = submodule.problems(layout, source) + missing_links(layout, st, source.name, inst)
            rows.append(StatusRow(source.name, inst.mode, source.commit, submodule.pointer(layout, source.name) or "",
                                  len(inst.skills), [], [], list(st.agents), override, problems))
            continue
        cache = layout.cache(source.name)
        pinned = (gitcmd.resolve(cache, source.commit) if cache.is_dir() else None) or source.commit
        problems = ["update available: run update"] if pinned != inst.commit else []
        edited, conflicts = [], []
        for skill, recorded in sorted(inst.skills.items()):
            folder = layout.installed / skill
            if not folder.is_dir():
                problems.append(f"missing skill: {skill} (run setup to restore it)")
                continue
            if fsops.hash_tree(folder) != recorded:
                edited.append(skill)
            if skill in inst.conflicts and has_markers(folder):
                conflicts.append(skill)
        problems += missing_links(layout, st, source.name, inst)
        problems += [f"conflict: {skill}" for skill in conflicts]
        rows.append(StatusRow(source.name, inst.mode, source.commit, inst.commit, len(inst.skills), edited,
                              conflicts, list(st.agents), override, problems))
    return rows


def remove(layout: Layout, name: str, prompter: Prompter, team: bool = False) -> Result:
    """Remove a source's skills and links. An edited skill is kept unless the prompter confirms deleting it.
    A submodule source is only unlinked here, unless team asks to take it out of the repository as well."""
    st = state.load(layout.state_file)
    inst = st.sources.get(name)
    if inst is None:
        raise SkillsError(f"{name} is not installed")
    if inst.mode == "submodule":
        from . import submodule
        return submodule.remove(layout, name, prompter, team)
    result = Result()
    for skill, recorded in sorted(inst.skills.items()):
        folder = layout.installed / skill
        if folder.is_dir() and fsops.hash_tree(folder) != recorded \
                and not prompter.confirm(f"{skill} has local edits; delete them?", False):
            result.kept.append(skill)
            continue
        links = [link for link in st.links if PurePosixPath(link).name == skill]
        fsops.unlink(layout.root, links)
        st.links = [link for link in st.links if link not in links]
        fsops.rmtree(folder)
        del inst.skills[skill]
        result.removed.append(skill)
    inst.conflicts = [skill for skill in inst.conflicts if skill in inst.skills]
    if inst.skills:
        result.messages.append(f"{name} stays installed for the skills you kept: {', '.join(result.kept)}")
    else:
        del st.sources[name]
        fsops.rmtree(layout.cache(name))
    state.save(layout.state_file, st)
    return result
