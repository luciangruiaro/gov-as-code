"""Submodule mode: a source pinned as a git submodule at resources/skills/<name>, the same for the whole team.

The submodule's pointer (its gitlink) is the team's pin, changed only through a PR. This module stages changes and
never commits them. It needs the governance repository at the top of its own git repository: in the skeleton, where
it is a subfolder, use copy mode. Its skills are linked straight from the submodule's working tree.
"""
from __future__ import annotations

from . import SkillsError, engine, gitcmd, state
from .sources import Source

REFUSAL = "submodule mode needs the governance repository at the top of its git repository; use copy mode here"
TEAM_QUESTION = "This adds a submodule for the whole team; commit it through a PR. Continue?"
RESERVED = {"local", "skillkit"}  # folders of resources/skills/ that a submodule must not take


def rel_path(name: str) -> str:
    return f"resources/skills/{name}"


def refusal(layout: engine.Layout) -> str | None:
    """Why submodule mode cannot be used here, or None when it can."""
    try:
        top = gitcmd.toplevel(layout.root)
    except SkillsError:
        return REFUSAL
    return None if top == layout.root.resolve() else REFUSAL


def declared(layout: engine.Layout) -> set[str]:
    """The source names that .gitmodules declares at resources/skills/<name>."""
    if not (layout.root / ".gitmodules").is_file():
        return set()
    try:
        out = gitcmd.git("config", "-f", ".gitmodules", "--get-regexp", r"^submodule\..*\.path$", cwd=layout.root)
    except SkillsError:
        return set()
    names = set()
    for line in out.decode("utf-8").splitlines():
        parts = line.partition(" ")[2].strip().split("/")
        if len(parts) == 3 and parts[:2] == ["resources", "skills"]:
            names.add(parts[2])
    return names


def pointer(layout: engine.Layout, name: str) -> str | None:
    """The commit the repository's index points the submodule at, or None."""
    out = gitcmd.git("ls-files", "-s", "--", rel_path(name), cwd=layout.root).decode("utf-8")
    for line in out.splitlines():
        meta, _, path = line.partition("\t")
        fields = meta.split()
        if len(fields) == 3 and fields[0] == "160000" and path == rel_path(name):
            return fields[1]
    return None


def _checkout(layout: engine.Layout, name: str):
    """The submodule's folder when it is checked out (a repository of its own), else None."""
    sub = layout.root / rel_path(name)
    return sub if (sub / ".git").exists() else None


def _usable(layout: engine.Layout, source: Source) -> None:
    reason = refusal(layout)
    if reason:
        raise SkillsError(reason)
    if source.name in RESERVED:
        raise SkillsError(f"{source.name} cannot be a submodule: resources/skills/{source.name} is the installer's own")


def link(layout: engine.Layout, source: Source, agents: list[str]) -> engine.Result:
    """Record the skills at the submodule's checkout and link them into each agent's folder."""
    sub = _checkout(layout, source.name)
    if sub is None:
        raise SkillsError(f"{rel_path(source.name)} is not checked out: run setup")
    head = gitcmd.resolve(sub, "HEAD")
    skills_path, skills = engine.select_skills(sub, head, source)
    st = state.load(layout.state_file)
    if source.name in st.sources and st.sources[source.name].mode != "submodule":
        raise SkillsError(f"{source.name} is already installed in copy mode: remove it first")
    engine.check_owners(st, source, skills)
    st.sources[source.name] = state.Installed(mode="submodule", url=source.url, commit=head,
                                              skills_path=skills_path, skills={skill: {} for skill in skills})
    result = engine.Result(installed=list(skills))
    engine.relink(layout, st, agents, result)
    state.save(layout.state_file, st)
    return result


def add(layout: engine.Layout, source: Source, agents: list[str], prompter: engine.Prompter) -> engine.Result:
    """Add the source as a submodule at its pin, stage it, and link its skills. Asks first: it changes the
    repository for everyone."""
    _usable(layout, source)
    st = state.load(layout.state_file)
    if source.name in st.sources:
        raise SkillsError(f"{source.name} is already installed ({st.sources[source.name].mode} mode): remove it first")
    if (layout.root / rel_path(source.name)).exists():
        raise SkillsError(f"{rel_path(source.name)} already exists")
    prep = engine.prepare(layout, source)  # the pin and the skills are checked before the repository changes
    engine.check_owners(st, source, prep.skills)
    if not prompter.confirm(TEAM_QUESTION, False):
        raise SkillsError("submodule not added: it changes the repository for the whole team, and that was not confirmed")
    gitcmd.git("submodule", "--quiet", "add", "-b", source.ref, "--", source.url, rel_path(source.name),
               cwd=layout.root, allow_file=source.origin != "committed")
    move(layout, source, prep.commit)
    result = link(layout, source, agents)
    result.messages.append(f"staged .gitmodules and {rel_path(source.name)}: commit them through a PR")
    return result


def init(layout: engine.Layout, source: Source, agents: list[str]) -> engine.Result:
    """In a clone where the team already declared the submodule: check it out at its pointer and link it."""
    _usable(layout, source)
    gitcmd.git("submodule", "--quiet", "update", "--init", "--", rel_path(source.name),
               cwd=layout.root, allow_file=source.origin != "committed")
    return link(layout, source, agents)


def move(layout: engine.Layout, source: Source, commit: str) -> None:
    """Check the submodule out at commit (fetching it if needed) and stage the new pointer."""
    sub = _checkout(layout, source.name)
    if sub is None:
        raise SkillsError(f"{rel_path(source.name)} is not checked out: run setup")
    target = gitcmd.resolve(sub, commit)
    if target is None:
        gitcmd.fetch(sub, allow_file=source.origin != "committed")
        target = gitcmd.resolve(sub, commit)
    if target is None:
        raise SkillsError(f"pinned commit {commit[:12]} is not in {source.name}")
    gitcmd.git("checkout", "--quiet", "--detach", target, cwd=sub)
    gitcmd.git("add", "--", rel_path(source.name), cwd=layout.root)


def problems(layout: engine.Layout, source: Source) -> list[str]:
    """What status reports for a submodule: a pointer that is not the pin, a checkout off its pointer, local edits."""
    sub = _checkout(layout, source.name)
    if sub is None:
        return ["not checked out: run setup"]
    found = []
    ptr = pointer(layout, source.name)
    pin = gitcmd.resolve(sub, source.commit) or source.commit
    if ptr and ptr != pin:
        found.append(f"pin mismatch: {ptr[:12]} vs {pin[:12]}")
    head = gitcmd.resolve(sub, "HEAD")
    if ptr and head != ptr:
        found.append(f"checked out at {(head or '?')[:12]}, not at its pointer {ptr[:12]}: run git submodule update")
    if gitcmd.git("status", "--porcelain", cwd=sub).strip():
        found.append("dirty")
    return found


def remove(layout: engine.Layout, name: str, prompter: engine.Prompter, team: bool) -> engine.Result:
    """Unlink the source's skills. With team, also take the submodule out of the repository (staged, not committed).
    Every check runs before anything changes; uncommitted changes in the submodule are deleted only when confirmed."""
    st = state.load(layout.state_file)
    if team:
        reason = refusal(layout)
        if reason:
            raise SkillsError(reason)
        sub = _checkout(layout, name)
        if sub is not None and gitcmd.git("status", "--porcelain", cwd=sub).strip() and not prompter.confirm(
                f"{rel_path(name)} has uncommitted changes, and remove --team deletes them. Delete them?", False):
            raise SkillsError(f"nothing removed: {rel_path(name)} has uncommitted changes; commit or copy them first")
    inst = st.sources.pop(name)
    result = engine.Result(removed=sorted(inst.skills))
    engine.relink(layout, st, st.agents, result)
    if team:
        gitcmd.git("submodule", "--quiet", "deinit", "-f", "--", rel_path(name), cwd=layout.root)
        gitcmd.git("rm", "-q", "-f", "--", rel_path(name), cwd=layout.root)
        result.messages.append(f"staged the removal of {rel_path(name)}: commit it through a PR")
    else:
        result.messages.append(f"{rel_path(name)} stays in the repository for the team; remove --team takes it out")
    state.save(layout.state_file, st)
    return result
