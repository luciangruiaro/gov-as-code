"""Install the team's trusted skills into this repository's agent folders, and keep them current.

    py -3.12 resources/skills/skills.py [status [--check]]       what is installed, against the pins
    py -3.12 resources/skills/skills.py sources                  the trusted sources, with access notes
    py -3.12 resources/skills/skills.py setup [--yes]            choose sources, mode and agents; install and link
    py -3.12 resources/skills/skills.py update [NAME] [--latest] [--prefer ask|mine|theirs|merge] [--diff]
    py -3.12 resources/skills/skills.py remove [NAME] [--team]

Sources come from sources.toml (committed: what the team trusts, pinned to a commit) and, with --local, from
sources.local.toml (yours, gitignored). Without a terminal and without --yes, a command that would change something
prints its plan and changes nothing (exit 2). --yes takes the defaults, which never widen trust: committed sources at
their pins, plus local ones only with --local. Nothing from a source is ever executed. See README.md beside this file.
Exit codes: 0 done, 1 error or --check found a problem, 2 nothing changed (confirmation needed, or refused).
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from skillkit import SkillsError, engine, fsops, gitcmd, review, sources, state, submodule  # noqa: E402

PROCEED = "nothing changed: add --yes to proceed"


class Interactive:
    """Asks on the terminal. An empty answer, or a closed input, takes the default."""

    def choose(self, question: str, options: list[str], default: str) -> str:
        while True:
            answer = self._ask(f"{question} [{' / '.join(options)}] (default {default}): ")
            if not answer:
                return default
            matches = [o for o in options if o == answer] or [o for o in options if o.startswith(answer)]
            if len(matches) == 1:
                return matches[0]
            print(f"  answer one of: {', '.join(options)}")

    def confirm(self, question: str, default: bool) -> bool:
        answer = self._ask(f"{question} [{'Y/n' if default else 'y/N'}] ")
        return default if not answer else answer in ("y", "yes")

    @staticmethod
    def _ask(prompt: str) -> str:
        try:
            return input(prompt).strip().lower()
        except EOFError:
            return ""


class TeamConfirmed(engine.Defaults):
    """--mode submodule given with --yes: that explicit choice is the confirmation of the team change."""

    def confirm(self, question: str, default: bool) -> bool:
        return True


@dataclass
class Ctx:
    layout: engine.Layout
    interactive: bool  # a terminal, and no --yes: ask
    allowed: bool  # interactive or --yes: changes may go ahead
    prompter: engine.Prompter


def short(commit: str) -> str:
    return commit[:12] if sources.PIN.match(commit) else commit


def report(result: engine.Result) -> None:
    for attr, label in (("installed", "installed"), ("updated", "updated"), ("kept", "kept your edits"),
                        ("merged", "merged"), ("conflicts", "conflict (fix the <<<<<<< markers)"),
                        ("removed", "removed")):
        items = getattr(result, attr)
        if items:
            print(f"{label}: {', '.join(items)}")
    if result.linked:
        print(f"linked: {len(result.linked)}")
    for message in result.messages:
        print(message)


def merge(total: engine.Result, part: engine.Result) -> None:
    for name in total.__dataclass_fields__:
        getattr(total, name).extend(getattr(part, name))


def parse_agents(text: str) -> list[str]:
    agents = [a.strip() for a in text.split(",") if a.strip()]
    unknown = [a for a in agents if a not in fsops.AGENT_DIRS]
    if unknown:
        raise SkillsError(f"unknown agent {', '.join(unknown)}: choose from {', '.join(fsops.AGENT_DIRS)}")
    return agents


def by_name(layout: engine.Layout, use_local: bool) -> dict[str, sources.Source]:
    return {s.name: s for s in sources.load(layout.skills_dir, use_local)}


def unknown_source(name: str, use_local: bool) -> SkillsError:
    hint = "" if use_local else " (a source from sources.local.toml needs --local)"
    return SkillsError(f"no source named {name}: run `skills.py sources`{hint}")


# --- commands ---------------------------------------------------------------------------------------------------

def cmd_sources(args, ctx: Ctx) -> int:
    listed = sources.load(ctx.layout.skills_dir, use_local=True)
    if not listed:
        print("no trusted source yet: see resources/skills/README.md")
    for s in listed:
        tags = [t for t, on in (("recommended", s.recommended), ("local", s.origin == "local"),
                                ("local override, needs --local", s.origin == "override")) if on]
        print(s.name + (f" ({', '.join(tags)})" if tags else ""))
        print(f"  {s.url}  {s.ref} @ {short(s.commit)}  include: {', '.join(s.include)}")
        if s.about:
            print(f"  {s.about}")
        if s.access:
            print(f"  Access: {s.access}")
    return 0


def cmd_status(args, ctx: Ctx) -> int:
    listed = sources.load(ctx.layout.skills_dir, use_local=True)  # read-only: an active override is shown as one
    rows = engine.status(ctx.layout, listed)
    if not rows:
        print("no trusted source yet: see resources/skills/README.md")
        return 0
    header = ("source", "mode", "pinned", "installed", "skills", "edited", "agents", "problems")
    table = [header] + [(r.name + (" (override)" if r.override else ""), r.mode, short(r.pinned),
                         short(r.installed) or "-", str(r.skills) if r.mode != "-" else "-",
                         ",".join(r.edited) or "-", ",".join(r.agents) or "-", "; ".join(r.problems) or "-")
                        for r in rows]
    widths = [max(len(row[i]) for row in table) for i in range(len(header))]
    for row in table:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())
    return 1 if args.check and any(r.problems for r in rows) else 0


def cmd_setup(args, ctx: Ctx) -> int:
    layout = ctx.layout
    if args.none:
        print("no skills chosen: nothing installed. Run setup again whenever you want them.")
        return 0
    available = by_name(layout, args.local)
    st = state.load(layout.state_file)
    declared = submodule.declared(layout)
    if args.sources:
        names = [n.strip() for n in args.sources.split(",") if n.strip()]
        for name in names:
            if name not in available:
                raise unknown_source(name, args.local)
        chosen = [available[n] for n in names]
    else:
        keep = [s for s in available.values() if s.name in st.sources or s.name in declared]
        offer = [s for s in available.values() if s not in keep]
        if ctx.interactive:
            chosen = keep + [s for s in offer if ctx.prompter.confirm(
                f"Install {s.name}? {s.about} [{s.access or 'no access note'}]", s.recommended or s.origin == "local")]
        else:
            chosen = keep + [s for s in offer if s.recommended or s.origin == "local"]
    new = [s for s in chosen if s.name not in st.sources and s.name not in declared]
    refused = submodule.refusal(layout)
    if args.mode == "submodule" and refused and new:
        print(refused)
        return 2
    mode = args.mode or "copy"
    if not args.mode and new and ctx.interactive and not refused:
        mode = ctx.prompter.choose("Mode: copy (just you) or submodule (the whole team, through a PR)?",
                                   ["copy", "submodule"], "copy")
    agents = parse_agents(args.agents) if args.agents else (st.agents or list(fsops.DEFAULT_AGENTS))
    if not args.agents and ctx.interactive:
        agents = parse_agents(ctx.prompter.choose("Link the skills for which agents?",
                                                  ["claude,codex", "claude", "codex"], ",".join(agents)))
    print("Plan:")
    for s in chosen:
        if s.name in st.sources:
            print(f"  repair {s.name} ({st.sources[s.name].mode})")
        elif s.name in declared:
            print(f"  check out {s.name} (a submodule the team already has)")
        else:
            print(f"  install {s.name} at {short(s.commit)} ({mode}{', local' if s.origin != 'committed' else ''})")
    if not chosen:
        print("  no source chosen")
    print(f"  link for: {', '.join(agents) or 'no agent'}")
    if not ctx.allowed:
        print(PROCEED)
        return 2
    total = engine.Result()
    for s in chosen:
        if s.name in st.sources:
            part = (engine.install(layout, s, agents, ctx.prompter) if st.sources[s.name].mode == "copy"
                    else submodule.link(layout, s, agents))
        elif s.name in declared:
            part = submodule.init(layout, s, agents)
        else:
            prep = engine.prepare(layout, s)
            print(f"{s.name} at {prep.commit[:12]}:")
            print(review.render(review.build(prep.cache, None, prep.commit, prep.skills_path, s.include)))
            if not ctx.prompter.confirm(f"Install {s.name}?", True):
                print(f"skipped {s.name}")
                continue
            if mode == "submodule":
                part = submodule.add(layout, s, agents, TeamConfirmed() if args.yes else ctx.prompter)
            else:
                part = engine.install(layout, s, agents, ctx.prompter)
        merge(total, part)
    merge(total, engine.relink_all(layout, agents))
    report(total)
    return 0


def cmd_update(args, ctx: Ctx) -> int:
    layout = ctx.layout
    st = state.load(layout.state_file)
    available = by_name(layout, args.local)
    names = [args.name] if args.name else sorted(n for n in st.sources if n in available)
    for name in names:
        if name not in st.sources:
            raise SkillsError(f"{name} is not installed: run setup first")
        if name not in available:
            raise unknown_source(name, args.local)
    if not names:
        print("nothing installed: run setup first")
        return 0
    plans: list[tuple[sources.Source, str | None]] = []  # (source, tip to move the pin to, or None)
    for name in names:
        s, inst = available[name], st.sources[name]
        if not args.latest:
            print(f"{name}: bring it to its pin {short(s.commit)}")
            plans.append((s, None))
            continue
        tip = engine.fetch_tip(layout, s)
        cache = layout.cache(name)
        current = (submodule.pointer(layout, name) if inst.mode == "submodule" else None) or inst.commit
        if tip == current and gitcmd.resolve(cache, s.commit) == tip:
            print(f"{name} is already at the tip of {s.ref} ({tip[:12]})")
            continue
        skills_path = engine.select_skills(cache, tip, s)[0]
        found = review.build(cache, current, tip, skills_path, s.include)
        print(f"{name}: {short(current)} -> {tip[:12]} (tip of {s.ref})")
        print(review.render(found, review.diff(cache, current, tip, skills_path, s.include) if args.diff else None))
        plans.append((s, tip))
    if plans and not ctx.allowed:
        print(PROCEED)
        return 2
    prefer = args.prefer or ("ask" if ctx.interactive else "mine")
    total = engine.Result()
    for s, tip in plans:
        if tip is not None:
            if not ctx.prompter.confirm(f"Move {s.name} to {tip[:12]}?", True):
                print(f"left {s.name} where it is")
                continue
            s = dataclasses.replace(s, commit=tip)  # the pin file changes only once the update has succeeded
        if st.sources[s.name].mode == "submodule":
            submodule.move(layout, s, s.commit)
            part = submodule.link(layout, s, st.agents or list(fsops.DEFAULT_AGENTS))
            part.messages.append(f"staged the new pointer of {submodule.rel_path(s.name)}: commit it through a PR")
        else:
            part = engine.update(layout, s, prefer, ctx.prompter)
        if tip is not None:
            pin_file = sources.COMMITTED if s.origin == "committed" else sources.LOCAL
            sources.set_pin(layout.skills_dir / pin_file, s.name, tip)
            if s.origin == "committed":
                part.messages.append(f"next: open a PR with resources/skills/{sources.COMMITTED}")
        merge(total, part)
    report(total)
    return 0


def cmd_remove(args, ctx: Ctx) -> int:
    st = state.load(ctx.layout.state_file)
    if args.name and args.name not in st.sources:
        raise SkillsError(f"{args.name} is not installed")
    names = [args.name] if args.name else sorted(st.sources)
    if not names:
        print("nothing installed")
        return 0
    print("Plan:")
    for name in names:
        team = args.team and st.sources[name].mode == "submodule"
        print(f"  remove {name} ({st.sources[name].mode}{', and take it out of the repository' if team else ''})")
    if not ctx.allowed:
        print(PROCEED)
        return 2
    total = engine.Result()
    for name in names:
        if ctx.interactive and not args.name and not ctx.prompter.confirm(f"Remove {name}?", True):
            continue
        merge(total, engine.remove(ctx.layout, name, ctx.prompter, team=args.team))
    report(total)
    return 0


COMMANDS = {"sources": cmd_sources, "status": cmd_status, "setup": cmd_setup, "update": cmd_update,
            "remove": cmd_remove}


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="skills.py", description="Install and update the team's trusted skills.")
    sub = p.add_subparsers(dest="command")
    sub.add_parser("sources", help="list the trusted sources")
    status = sub.add_parser("status", help="what is installed, against the pins (the default)")
    status.add_argument("--check", action="store_true", help="exit 1 when anything is out of step")
    status.add_argument("--local", action="store_true", help="accepted for symmetry: status always shows overrides")
    setup = sub.add_parser("setup", help="choose sources, mode and agents; install and link")
    which = setup.add_mutually_exclusive_group()
    which.add_argument("--sources", help="comma-separated source names")
    which.add_argument("--none", action="store_true", help="install nothing")
    setup.add_argument("--mode", choices=["copy", "submodule"])
    setup.add_argument("--agents", help=f"comma-separated: {', '.join(fsops.AGENT_DIRS)}")
    update = sub.add_parser("update", help="bring installed skills to their pins, or --latest to the tip")
    update.add_argument("name", nargs="?")
    update.add_argument("--latest", action="store_true", help="move the pin to the tip of the source's ref")
    update.add_argument("--prefer", choices=list(engine.PREFER), help="for files changed here and upstream")
    update.add_argument("--diff", action="store_true", help="print the full diff in the review")
    remove = sub.add_parser("remove", help="remove a source's links and installed skills")
    remove.add_argument("name", nargs="?")
    remove.add_argument("--team", action="store_true", help="also take a submodule out of the repository (staged)")
    for command in (setup, update, remove):
        command.add_argument("--yes", action="store_true", help="take the defaults; never widens trust")
    for command in (setup, update):
        command.add_argument("--local", action="store_true", help="use sources.local.toml too")
    p.set_defaults(command="status", check=False, local=False, yes=False)
    return p


def main(argv: list[str] | None = None, root: Path | None = None) -> int:
    args = parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # upstream text must not crash a narrow console encoding
    layout = engine.Layout(Path(root) if root else Path(__file__).resolve().parents[2])
    interactive = bool(sys.stdin and sys.stdin.isatty()) and not args.yes
    gitcmd.PROMPTS = interactive  # with nobody to answer, git must not wait for credentials
    ctx = Ctx(layout, interactive, interactive or args.yes, Interactive() if interactive else engine.Defaults())
    try:
        return COMMANDS[args.command](args, ctx)
    except SkillsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
