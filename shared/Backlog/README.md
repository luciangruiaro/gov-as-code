# Backlog

The team's backlog as Markdown, one file per ticket, so that people and agents can read it
without opening the tool that holds it. It is a **one-way mirror**: the tool stays the
source, and this folder follows it.

| | |
|---|---|
| **Source** | The project's backlog handler: Jira, Azure DevOps, GitHub Issues, Linear or any other. `[backlog] system` in the governance repository's `workspace.toml` names it |
| **Written by** | `tools/mirrors/backlog.py`, on a schedule. Nobody edits these files by hand |
| **Read by** | The team, the agents that plan or verify work, and the daily digest |

## One layout, whichever tool is behind it

The folder is named after what it holds, not after a product. When the project changes its
tool, everything that reads the backlog keeps working, because each tool's own states fall
into the same three groups:

| Folder | Holds | Jira | Azure DevOps | GitHub Issues | Linear |
|---|---|---|---|---|---|
| `current/` | What the team is working on now | The active sprint | The current iteration | The current milestone | The current cycle |
| `upcoming/` | What is waiting | The backlog | Later iterations and the backlog | Open issues outside the current milestone | The backlog |
| `done/` | What is finished or dropped | Status category *Done* | *Completed* or *Removed* | Closed issues | *Completed* or *Canceled* |

## What is in it

| Path | What |
|---|---|
| [`index.md`](index.md) | Every ticket by group: current and upcoming in the backlog's own order, done with the newest first |
| `<group>/<KEY-n>.md` | One ticket. `KEY` is the `project_key` in `workspace.toml`, and `n` is the ticket's number in its own tool |
| `_STATUS.md` | The last pulls: when, by whom (role) and what changed. The tool writes it |

Every ticket file has the same shape: a title line (`# KEY-n: summary`), a table of fields
(type, status, sprint, assignee's role, points, epic, labels, parent, updated, link), then
**Description**, **Acceptance criteria** and **Comments**. The tool writes a file only when
its content changed, so the drive's modified dates show what moved.

## Rules

1. **Never edit these files.** Change the ticket in its tool: the next pull rewrites the file.
2. **Text only.** Attachments stay in the tool, because screenshots are where data leaks.
3. **One pull at a time.** Look at `_STATUS.md` before you run one by hand.
4. **A ticket is a claim, and the code is the witness.** "Done" here gets checked against the
   code, for example with the `dev-spec` skill.

> [!NOTE]
> The pull tool ships as a stub: a full contract and no code. A project implements it for the
> handler it uses, and the contract in the tool's docstring says how.

<!-- SAMPLE:BEGIN -->
> The three `PRJ-…` tickets are a SAMPLE: they show the format the tool writes. A new project
> drops them.
<!-- SAMPLE:END -->
