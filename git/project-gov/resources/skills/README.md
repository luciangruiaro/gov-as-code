# Skills

A skill is how this project works, written down: a plain-English procedure that people and
coding agents run the same way. None is committed here. They come from the sources in
[`sources.toml`](sources.toml), always at the latest version, and your agent installs them
on your machine.

| Source | Gives you | Access |
|---|---|---|
| [`dev-skills`](https://github.com/luciangruiaro/dev-skills) | The `dev-*` skills: brainstorm, map, plan, debug, test, review, document, commit and more | Private: ask the owner for read access |

## Scaffold them

From this repository's root, ask your coding agent:

> Scaffold the skills: follow `resources/skills/README.md`.

For each source in `sources.toml`, the agent:

1. Clones the source's `ref` into a temporary folder outside this repository.
2. Runs the source's installer once for each folder your agents read, first with `--check`,
   which shows what would change and writes nothing.
3. Deletes the clone, and says which skills are new and which changed.

| Agent | Reads skills from |
|---|---|
| Claude Code | `.claude/skills/` |
| Codex, GitHub Copilot | `.agents/skills/` |

By hand, for Claude Code, the same steps are:

```text
git clone --depth 1 --branch main https://github.com/luciangruiaro/dev-skills.git ../dev-skills-tmp
py -3 ../dev-skills-tmp/tools/pack/pack.py install --dest .claude/skills --check
py -3 ../dev-skills-tmp/tools/pack/pack.py install --dest .claude/skills
```

Delete `../dev-skills-tmp`, then restart the agent's session so that it lists the skills.

## Keep them current

Ask the same thing again. The installer updates what changed and leaves the rest alone. It
only ever writes folders named `dev-*`, so a skill of your own can sit beside them, such as
`.claude/skills/my-skill/`. Both skill folders are gitignored.

## Change what a skill does here

- **For this project:** the skills read [`AGENTS.md`](../../AGENTS.md) first. "Where things
  land" tells them where their output goes, and "Architecture review" how to judge a change.
- **One setting:** put it in `.dev-skills/<skill>.toml` at this repository's root, with only
  the keys you change. An update never touches it.
- **For everyone:** change the skill in its source, never in the installed copy.

## Add a source

Add a `[[source]]` to `sources.toml` and a row to the table above, in a pull request: a
source is something the whole team agrees to trust. When a source has no installer, leave
`install` out, and the agent copies each of its folders that holds a `SKILL.md`.
