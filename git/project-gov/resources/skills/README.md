# resources/skills/: skills from trusted sources

No skill is committed in this repository. Skills come from **trusted sources**: git repositories listed in [`sources.toml`](sources.toml), each pinned to one commit. The installer, [`skills.py`](skills.py), fetches a source at its pin, puts its skills where each coding agent looks, and keeps them current. It uses the standard library and the git command line only, and it never runs anything a source contains.

```
resources/skills/
├── README.md            this file
├── sources.toml         the trusted sources and their pins (committed: change it through a PR)
├── sources.local.toml   your own sources and overrides (gitignored; used only with --local)
├── skills.py            the installer's command line
├── skillkit/            the installer's library
└── local/               what the installer made on this machine (gitignored): cache/, installed/, state.json
```

## Recommended sources

| Source | Provides | Access | Pin |
|---|---|---|---|
| `dev-skills` | Generic SDLC workflow skills (`dev-*`): brainstorm, map, plan, debug, dig, refactor, test scope, architecture review, spec verify, doc audit, group and commit, bump version, install. This repository's `AGENTS.md` ("Architecture review", "Where things land") configures them. | Private: ask the owner for read access. | the `commit` in `sources.toml` |

`py -3.12 resources/skills/skills.py sources` lists them, with any local ones.

## Set up

```
py -3.12 resources/skills/skills.py setup
```

It shows each source, asks which ones you want, in which mode and for which agents, prints a trust review (below), and installs. An agent, or anyone without a terminal, runs the same with the defaults:

```
py -3.12 resources/skills/skills.py setup --yes
```

The defaults are the recommended sources, copy mode, and both agent folders. Flags answer the questions instead: `--sources dev-skills`, `--none` (install nothing), `--mode copy|submodule`, `--agents claude,codex`. Without a terminal and without `--yes`, every command that would change something prints its plan, changes nothing, and exits 2. Without a terminal, git never waits for a password either: a source you cannot read fails at once. Running `setup` again is safe: it repairs links and installs what is missing. `status` shows where things stand; `status --check` exits 1 when anything is out of step.

## Modes

- **copy** (the default): for you only. The installer keeps a mirror of the source in `local/cache/`, writes each skill once to `local/installed/<skill>/`, and links it into the agent folders. `local/state.json` records the commit and the hash of every file, so it can tell your edits from upstream changes.
- **submodule**: for the whole team. The installer adds the source as a git submodule at `resources/skills/<source>/`, checks out the pin and stages it. It commits nothing: the next step is a PR. A clone that already has the submodule gets it checked out and linked by `setup`. Submodule mode is refused when this folder is not the top of its git repository, as in the governance-as-code skeleton: there it would publish a pointer to a private repository in a public one.

## Agents

| Agent | Folder (gitignored) |
|---|---|
| `claude`: Claude Code | `.claude/skills/` |
| `codex`: Codex and other `AGENTS.md` readers | `.agents/skills/` |

Each folder gets a link per skill (a symlink, or a directory junction on Windows), all pointing at the same copy, so an edit made through one agent is seen by all. GitHub Copilot reads both folders: if you use only Copilot, choose one of them (`--agents claude`) so it does not list every skill twice. The installer never touches a real folder, or a link it did not make: it reports a conflict and leaves it alone.

## Update

```
py -3.12 resources/skills/skills.py update               # bring every installed source to its pin
py -3.12 resources/skills/skills.py update dev-skills --latest   # move the pin to the tip of the source's branch
```

`--latest` fetches the tip of the source's `ref`, prints the trust review, and, once you accept, rewrites that source's `commit` line in `sources.toml` and installs it. The new pin reaches the team only through a PR with that one-line change.

In copy mode, each file is compared three ways: the version you installed, your copy now, and the new upstream version.

| Situation | Result |
|---|---|
| You did not change it | It takes the upstream version. |
| Upstream did not change it | Your version stays. |
| Both changed it | `--prefer` decides: `ask` (the default at a terminal), `mine` (the default without one), `theirs`, or `merge`. |
| New upstream | It is added. |
| Gone upstream | It is deleted if you did not change it. A whole skill gone upstream that you edited is kept, unless you choose `theirs`. |

`merge` runs `git merge-file`. When it conflicts, the file keeps `<<<<<<< mine` markers, and `status` shows the skill as a conflict until you remove them. In submodule mode, `update` moves the submodule and stages the new pointer; edits inside a submodule are git's business, and `status` calls it dirty.

## Trust

- **A pin changes only through a PR.** `sources.toml` names each source's URL (https or ssh only) and its full commit. Changing either changes what the whole team trusts.
- **Read the review before you accept.** On a first install and on `update --latest`, the installer prints the commits, the files changed in each skill, every change to a skill's `allowed-tools` line (what an agent may run without asking you; found however its key is written), every `SKILL.md` without a plain `---` frontmatter (which it cannot check, so read it) and every script added or changed (`.py`, `.sh`, `.ps1`, `.js`, `.ts`). `--diff` adds the full diff.
- **Nothing from a source is executed.** Files are read from git objects and written as plain files. A skill folder named with anything but letters, digits, `.`, `_` and `-` is refused. An agent that loads a skill may run its scripts: that is what the review is for.
- **`--yes` never widens trust.** It takes the committed sources at their pins. Your own sources and overrides in `sources.local.toml` are used only with `--local`, and `status` always shows an active override.

## Test a local checkout

To try a change to a source before it is pushed, override it in `sources.local.toml`:

```toml
[[source]]
name = "dev-skills"          # the same name overrides the committed entry, key by key
url = "../dev-skills"        # a relative path is read from this repository's root
commit = "main"              # any branch, tag or commit of that checkout
```

Then run `py -3.12 resources/skills/skills.py setup --local --yes`, and `update --local` after each commit. Only committed work is seen: the installer reads git objects, never the checkout's files. An override may set only `url`, `ref`, `commit`, `include` and `path`.

## Your own skills

A real folder in an agent folder (`.claude/skills/my-skill/`) is yours. The folders are gitignored, and the installer leaves anything it did not make alone. This replaces the old `local-*` convention.

## Remove

```
py -3.12 resources/skills/skills.py remove dev-skills
```

It removes the source's links and installed copies, and asks before deleting a skill you edited (`--yes` keeps it). For a submodule it only unlinks on your machine; `--team` also runs `git submodule deinit` and `git rm`, staged for a PR, and asks first when the submodule holds uncommitted changes (`--yes` keeps them, and removes nothing).

## Moving from `.agents/skills/`

Projects created before this change committed their skills in `.agents/skills/` and linked them with `tools/skills/link.py`. To move:
1. Delete `.agents/skills/` and `tools/skills/`, and remove the `[skills]` block from `workspace.toml`.
2. Copy this folder from the skeleton, and add `.agents/` and `resources/skills/local/` to `.gitignore`.
3. Run `py -3.12 resources/skills/skills.py setup`. The old links in `.claude/skills/` point into the deleted folder, so the installer replaces them on its own.
