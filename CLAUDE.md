@AGENTS.md

## Claude Code notes
- **One source.** `AGENTS.md` is the instruction set, and this file only imports it. When you work inside `git/project-gov/`, that folder's `CLAUDE.md` imports its own `AGENTS.md` the same way.
- **Skills.** When `gitnexus analyze` installs GitNexus's skills, they land in `.claude/skills/gitnexus/` (local and gitignored). The project's own skills come from the sources in `git/project-gov/resources/skills/`; its README says how to scaffold them. The `/graphify` skill is installed per user, in `~/.claude/skills/graphify/`.
- **Never run `graphify claude install` here.** It would append a second copy of the code-graph section to this file. `AGENTS.md` already has it.
