@AGENTS.md

## Claude Code notes
- **Skills.** Claude Code reads skills only from `.claude/skills/`, and `.claude/` is gitignored here. After cloning, run `py -3.12 resources/skills/skills.py setup`: it installs the skills from the trusted sources and links them into that folder. `update` keeps them current (`resources/skills/README.md`).
- **Settings.** `.claude/settings.json` and the rest of `.claude/` are personal and stay on your machine.
- **Code graphs.** `AGENTS.md` ("Code intelligence") is the instruction; this file adds nothing to it. GitNexus reaches you through its MCP server, and Graphify through its CLI and the `/graphify` skill. Never run `graphify claude install` here: it would append a second copy of the section to this file.
