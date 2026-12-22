<div align="center">

# Governance as Code

**Version the project, not only the code.**

One workspace where people and coding agents share the requirements, the decisions and the rules.

[![Agents: Claude Code, Codex, GitHub Copilot](https://img.shields.io/badge/Agents-Claude_Code%2C_Codex%2C_GitHub_Copilot-c73a52?style=flat-square&labelColor=2c2d2f)](git/project-gov/AGENTS.md)
[![Decisions: ADRs in Git](https://img.shields.io/badge/Decisions-ADRs_in_Git-c73a52?style=flat-square&logo=git&logoColor=white&labelColor=2c2d2f)](git/project-gov/architecture/decisions/README.md)
[![Requirements: Word, mirrored as Markdown](https://img.shields.io/badge/Requirements-Word%2C_mirrored_as_Markdown-1cb9c8?style=flat-square&logo=markdown&logoColor=white&labelColor=2c2d2f)](git/project-gov/prd/sync/SYNC.md)
[![Python 3.12+, standard library only](https://img.shields.io/badge/Python-3.12%2B%2C_standard_library_only-1cb9c8?style=flat-square&logo=python&logoColor=white&labelColor=2c2d2f)](#quick-start)

[Quick start](#quick-start) ·
[How it works](#how-it-works) ·
[Does it fit?](#does-it-fit-your-project) ·
[The workspace](#the-workspace) ·
[Philosophy](#philosophy) ·
[Demos](#the-demos) ·
[Make it yours](#make-it-yours) ·
[Contributing](CONTRIBUTING.md)

</div>

<p>
<a href="docs/demos/README.md">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/hero-dark.webp">
  <img src="docs/images/hero-light.webp" alt="The demos' opening page: the title Governance as Code beside an example run. One sentence changes in the client's Word document, and the tools find the three decisions behind it: the database, the API and the page">
</picture>
</a>
</p>

Your code has a history, a review and a way back. The requirements, the decisions and the
rules behind it usually don't: they live in a chat, on a slide or in someone's memory.
**Governance as code** puts them in Git too. People and coding agents work from the same
files, and every change has a date, a reason and a diff.

This repository is the skeleton that a new project starts from. It makes a **workspace**: one
folder that holds the team's shared drive and its Git repositories side by side, with the
templates, the rules for agents and a set of tested tools. A small fictional product shows the
whole loop, and there is no client content here.

## Quick start

You need Git and Python 3.12 or newer. The tools use only Python's standard library, and the
one that reads Word documents also needs pandoc 3 or newer. This page says `py -3.12`: on macOS
and Linux, type `python3` instead, and on Windows with only a newer Python, `py -3`.

To see it work first, follow [the walkthrough](docs/walkthrough.md). It takes one small product
round the whole loop, in the clone that step 1 makes.

1. Get the skeleton:

   ```text
   git clone https://github.com/luciangruiaro/gov-as-code.git
   cd gov-as-code
   ```

2. Start your project's workspace beside it:

   ```text
   py -3.12 git/project-gov/tools/workspace/new_project.py --name "Acme Portal" --slug acme --dest ../acme-workspace
   ```

   It copies `shared/` and `git/project-gov/`, calls the second one `acme-gov`, and leaves the
   samples out. It commits nothing, and it ends with a list of next steps. Add `--dry-run` to see
   the plan first, or `--help` for the other options.

   Here `shared/` is a plain folder on your machine, which is enough for a try. When your team has
   a synced drive, add `--shared "<a folder on it>"`: the tool fills that folder, and links it into
   the workspace.

3. Open `../acme-workspace/git/acme-gov` with your coding agent, and write your first record:

   ```text
   Help me write down one decision we have already made. Use architecture/decisions/_template.md.
   ```

   The page on [decisions](git/project-gov/architecture/decisions/README.md#ratify-a-decision) says
   how to ratify it. From then on it binds.

4. Give your agent the skills, which take it from an idea to a merge the way your team works:

   ```text
   Scaffold the skills: follow resources/skills/README.md
   ```

   It installs the latest version on your machine. The skills come from `dev-skills`, a private
   repository: ask its owner for read access, or
   [name a source of your own](git/project-gov/resources/skills/README.md#add-a-source).
   Everything else works without them.

Then put the client's requirements in `shared/PRD/`, and
[mirror them into Git](git/project-gov/prd/sync/SYNC.md). From there on, each change in Word finds
the decisions that it touches.

## How it works

A client changes one sentence in Word. This is how the change reaches the code:

```mermaid
flowchart LR
    prd["<b>Requirements</b><br/>in Word, where<br/>the client works"] -->|"sync.py"| mirror["<b>Mirror</b><br/>Markdown in Git,<br/>so a change is a diff"]
    mirror -->|"impact.py"| sheet["<b>Worksheet</b><br/>the decisions<br/>the change touches"]
    sheet -->|"a person<br/>answers"| adr["<b>Decisions</b><br/>records (ADRs)<br/>that bind"]
    adr -->|"people and agents<br/>build inside them"| code["<b>Code</b><br/>the product<br/>repositories"]
    code -->|"feedback, reviews, the daily digest"| prd

    classDef stage fill:#ffffff,stroke:#c73a52,stroke-width:2px,color:#2c2d2f
    classDef open fill:#f4f4f4,stroke:#2c2d2f,stroke-width:1px,color:#2c2d2f
    classDef aside fill:#ffffff,stroke:#1cb9c8,stroke-width:2px,color:#2c2d2f
    class adr stage
    class prd,code open
    class mirror,sheet aside
```

1. **The requirements stay in Word.** A script mirrors them into Markdown, so Git shows
   exactly what changed.
2. **A script finds what the change touches.** Every requirement has an id, and every decision
   names the ids it rests on.
3. **A person decides.** An agent may draft the options, but only a person answers.
4. **The decision guides the code.** Each product repository lists the decisions it keeps, in
   the file its agents read first. Reviews check the code against them, and a rule that must hold
   every time becomes a check.
5. **What the team learns starts the next round:** feedback from users, reviews, and a daily
   digest of what moved.

## Does it fit your project?

It fits a team that builds software with coding agents, for someone whose requirements keep
changing. It asks for upkeep in return: someone answers each worksheet, ratifies each decision and
keeps the map current.

| If… | Then… |
|---|---|
| the project is already running | make the workspace, clone your repositories into its `git/` folder, and [add each one to the map](git/project-gov/WORKSPACE.md#4-repositories) |
| the requirements aren't in Word | [keep them in Markdown](git/project-gov/prd/README.md#without-a-word-document), and leave the sync out |
| you are two or three people | one person can hold several roles. Start with the decision records, and add a part when you miss it |
| the skeleton improves later | your project is a copy, so nothing in it changes. Compare the two, and take over what you want |

## The workspace

A workspace is one folder on your machine, in two layers, because the work has two speeds:

![Two layers. On top, the live layer: a shared folder with ideas, feedback, transcripts, proposals and PRDs, synced to everyone. A mirror copies the PRD into the versioned layer, Git, where a governance timeline logs every difference. A version map ties a decision and its commit to the code that follows it: decision 7 at commit 3f2a1c9 to code v2.0](docs/images/two-layers.svg)

| Folder | What it holds | In your project |
|---|---|---|
| [`shared/`](shared/README.md) | What changes by the hour: the requirements in Word, calls, decks, ideas, and mirrors of the backlog and of users' feedback | A folder on the team's synced drive |
| [`git/project-gov/`](git/project-gov/README.md) | What is agreed: requirements, decisions, rules, plans and reviews, with the tools that keep them in step | `<slug>-gov`, a repository of its own |
| [`git/`](git/README.md) | The product itself: every other repository, cloned beside the governance one | `<slug>-be`, `<slug>-fe` and the others it needs |

[`WORKSPACE.md`](git/project-gov/WORKSPACE.md) is the map. It says what lives where, who writes
it and how it flows.

## Philosophy

| Idea | In brief |
|---|---|
| [Attention is what runs out](PHILOSOPHY.md#execution-got-cheap-attention-did-not) | Machinery decides where it can, and asks where it must |
| [English for judgement, code for guarantees](PHILOSOPHY.md#english-for-judgement-code-for-guarantees) | Write a rule in Markdown first. When it has to hold every time, make it a check |
| [Everything in one place](PHILOSOPHY.md#everything-the-project-knows-in-one-place) | If it matters to the project, it's a file in the workspace |
| [A decision becomes a rule](PHILOSOPHY.md#how-a-decision-becomes-a-rule) | A person approves it once. Agents build inside it, and reviews check against it |
| [Answers need context](PHILOSOPHY.md#an-answer-is-only-as-good-as-the-machinery-behind-it) | When every agent reads the same files, their answers agree and name their source |
| [Start small](PHILOSOPHY.md#start-small) | One decision record, one skill, one daily digest |

[The philosophy](PHILOSOPHY.md) tells the whole story, with a drawing for each idea. If your
product has an AI feature, or gets one, [the developer loop, rewired](docs/developer-loop.md) says
how to build, evaluate and trace it with the same discipline.

## The demos

Four drawings explain themselves step by step. Click through them on your own, or present them
to a team: open `docs/demos/index.html` from your clone in a browser. They need no server and no
network.

<table>
  <tr>
    <td width="50%"><img src="docs/images/governance-map.svg" alt="The governance map: seven stages with the role that leads each, above the shared drive, the governance repository and the product repositories, with what comes in on the left and what goes out on the right"></td>
    <td width="50%"><img src="docs/images/skills-flow.svg" alt="The skills flow: explore, plan, build, verify, document and deliver, each with its skills and what it leaves behind"></td>
  </tr>
  <tr>
    <td valign="top"><b>The governance map.</b> The whole workspace on one page. Follow one change from a user's comment to the release.</td>
    <td valign="top"><b>The skills flow.</b> The way from an idea to a merge: what each skill leaves behind, and where a person decides.</td>
  </tr>
  <tr>
    <td><img src="docs/images/evaluation-loop.svg" alt="The evaluation loop: a ring of nine steps around an AI feature, from change, cases and run to gate, ship and trace"></td>
    <td><img src="docs/images/trace.svg" alt="A trace of one run, walked back from a wrong answer to the step that caused it"></td>
  </tr>
  <tr>
    <td valign="top"><b>The evaluation loop.</b> Every change to an AI feature runs on the same cases. A regression stops at the gate.</td>
    <td valign="top"><b>Trace a run.</b> Four recorded runs of one AI feature. Walk each failure back to its cause, and turn it into a test.</td>
  </tr>
</table>

[The demos page](docs/demos/README.md) lists the keys, and how to link to a step.

## What works today

| Part | State |
|---|---|
| The folders, the templates, the naming rules, and a README for each part | Complete |
| One set of rules for every agent tool, in [`AGENTS.md`](git/project-gov/AGENTS.md) | Complete |
| The sync from Word and its impact, the indexes, the digest's collector, the chat sender (Google Chat), the bootstrap | Implemented and tested |
| The scan that keeps the code graphs fresh | Implemented and tested, and optional: it needs Graphify and GitNexus |
| The backlog's mirror, the feedback's mirror, the code sync, the dashboard | Stubs: each has its command line and its full contract, ready for your project's own systems |
| Pipelines | None. People and their agents run the checks, until a repository adds a pipeline of its own |
| The `dev-*` skills | Not in this repository: your agent installs them from [their source](git/project-gov/resources/skills/README.md) |

[The tools' page](git/project-gov/tools/README.md) lists every command.

## Make it yours

| To set | Edit |
|---|---|
| Names, repositories, the backlog handler (Jira, Azure DevOps, GitHub Issues, Linear or another), requirement ids, the digest | [`workspace.toml`](git/project-gov/workspace.toml): every tool reads it |
| Tokens and webhooks | `.env`, copied from [`.env.example`](git/project-gov/.env.example). It stays on your machine |
| Your brand | [`resources/ui-kit/`](git/project-gov/resources/ui-kit/README.md): replace two files, and every HTML page follows |
| Where your skills come from | [`resources/skills/sources.toml`](git/project-gov/resources/skills/sources.toml): your agent installs the latest from each source |
| What agents may and may not do | [`AGENTS.md`](git/project-gov/AGENTS.md): one file for all of them |

## The sample

Every example here is fictional and marked `SAMPLE`. A new project starts without them:
`--keep-samples` keeps them all, except Hello World's code. Together they show one product from end
to end:

- **Requirements:** a request-approval portal, in Word and mirrored in Git.
- **Decisions:** five draft records that cite them, and an answered worksheet.
- **Code:** its first release, Hello World, as three small repositories in `git/`: a Postgres
  database, a Python API and a React page.
- **Working material:** brainstorms, a plan, an investigation, backlog tickets, feedback, a
  stand-up note, an idea and a proposal.

## Contributing

An improvement that every project would want belongs here. Check it with the tests:

```text
cd git/project-gov
py -3.12 -m unittest discover -s tests
```

They end with `OK`. [CONTRIBUTING.md](CONTRIBUTING.md) says where things live, how to change
each part, and what to keep in step.

The repository is laid out like the workspace it creates:

```text
shared/            the template of the synced drive
git/project-gov/   the template of the governance repository
git/project-db/    Hello World, the sample product: its database,
git/project-be/      its API
git/project-fe/      and its page
docs/              the developer loop, the walkthrough, the demos and every drawing
PHILOSOPHY.md      the ideas, with a drawing for each
AGENTS.md          the rules for agents working here, which CLAUDE.md imports
```
