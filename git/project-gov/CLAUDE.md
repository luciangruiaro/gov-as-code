@AGENTS.md

## Claude Code notes
- **Skills.** Claude Code reads skills only from `.claude/skills/`, and `.claude/` is gitignored here. To scaffold or update them, follow `resources/skills/README.md`, then start a new session.
- **Settings.** `.claude/settings.json` and the rest of `.claude/` are personal and stay on your machine.
- **Code graphs.** `AGENTS.md` ("Code intelligence") is the instruction; this file adds nothing to it. GitNexus reaches you through its MCP server, and Graphify through its CLI and the `/graphify` skill. Never run `graphify claude install` here: it would append a second copy of the section to this file.
