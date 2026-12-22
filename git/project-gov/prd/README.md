# The product requirements, versioned

The master PRD lives in Word on the shared drive, where the client reads, comments on and agrees
it. This folder holds its Markdown mirror, and the tools that turn a change in it into the list
of decisions it touches.

| Path | What it is |
|---|---|
| `Product Requirements Document (Master) - <Product> vN.N.md` | The mirror. `sync/sync.py` generates it: never edit it by hand |
| `assets/master/` | The mirror's images, taken from the Word file |
| [`sync/SYNC.md`](sync/SYNC.md) | The procedure: convert, read the diff, check it, find the decisions, log, commit |
| [`sync/sync.py`](sync/sync.py) | Word to Markdown with pandoc, keeping the change log at the end of the mirror |
| [`sync/impact.py`](sync/impact.py) | The requirement ids that changed, everything that cites them, and an alignment worksheet |
| [`templates/`](templates/README.md) | The template to start a master PRD from |

## Why a mirror

The client works in Word. The team and the agents work in Git, where every version is kept,
every change is a diff that people can review, and a changed requirement can be traced to each
decision that rests on it. The mirror joins the two worlds. It runs one way, so the two copies
never compete.

## Without a Word document

Some projects keep their requirements in Markdown from the start. There is nothing to mirror then,
and `impact.py` works on the file as it is:

1. Keep them here, in `Requirements (Master).md`. The tools find the file by the word `Master`.
2. In [`AGENTS.md`](../AGENTS.md#hard-rules), rewrite hard rule 1: people edit this file, and it is
   the source. Copy the rule to `.github/copilot-instructions.md`, because a test compares the two.
3. Before you commit a change to it, run `py -3.12 prd/sync/impact.py --write`.

Leave out `sync.py`. It looks for a Word document, and stops with a message when there is none.

## Requirement ids are the contract

An ADR, a question or a plan cites a requirement by its id, such as `FR-001`. Keep ids stable,
never reuse one, and give each requirement its own table row. A change is then one line in the
diff, and `impact.py` can follow it to everything that cites the id.
