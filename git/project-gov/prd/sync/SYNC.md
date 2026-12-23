# Syncing the master PRD, and reviewing the decisions it touches

Follow these steps when the client or the team has changed the master PRD. An agent follows them
when asked to sync the PRD, and so can a person.

```mermaid
flowchart LR
    word["<b>Word PRD</b><br/>people edit"] -->|"sync.py"| mirror["<b>Mirror</b><br/>prd/"]
    mirror -->|"git diff"| ids["<b>Changed ids</b><br/>FR-001, OI-002…"]
    ids -->|"impact.py"| sheet["<b>Worksheet</b><br/>one question<br/>per id"]
    sheet -->|"people answer"| adr["<b>ADRs</b><br/>the law"]
    %% GitHub's zoom buttons cover the bottom-right corner: a blank box keeps it free
    adr ~~~ room["#nbsp;"]
    style room fill:none,stroke:none

    classDef stage fill:#ffffff,stroke:#c73a52,stroke-width:2px,color:#2c2d2f
    classDef open fill:#f4f4f4,stroke:#2c2d2f,stroke-width:1px,color:#2c2d2f
    classDef aside fill:#ffffff,stroke:#1cb9c8,stroke-width:2px,color:#2c2d2f
    class adr stage
    class word open
    class mirror,ids,sheet aside
```

The Word document on the shared drive, in `PRD/`, is the source
([`WORKSPACE.md`](../../WORKSPACE.md#5-the-shared-drive) section 5). Its mirror sits in
[`prd/`](../README.md) under the same name, with `.md`, and Git keeps every synced version. The
mirror ends with a change log: one row per sync, with the date the Word file was saved, its
version and what changed. Change the Word document, then sync. Never edit the mirror by hand.

**Before you begin:** you need pandoc 3 or newer, and the shared drive linked in beside `git/`.
Run everything from this repository's root. On macOS and Linux, type `python3` where this says
`py -3.12`, and on Windows with only a newer Python, `py -3`.

## 1. Convert

```text
py -3.12 prd/sync/sync.py                        # convert the newest master and rewrite the mirror
py -3.12 prd/sync/sync.py --check                # only say whether the mirror is current (exit 1 if not)
py -3.12 prd/sync/sync.py --log "what changed"   # add a change-log row (step 5)
py -3.12 prd/sync/sync.py --source FILE          # convert another copy of the master
```

`sync.py` picks the newest `*Master*.docx` in `PRD/`: the highest version in the file name, then
the latest saved. `workspace.toml` sets the folder and the pattern (`[shared]`, `[prd]`).

It rewrites the mirror and its images in `prd/assets/master/`, and keeps the change log. It then
prints the file it used, with any warning: tracked changes shown as accepted, comments left out,
raw HTML left in the text. When the version in the Word file's name changes, the mirror is
renamed with it.

If it stops, report its message and stop. A master kept as a Google Doc (`.gdoc`) has no content
on disk: download it as Word (File › Download › Microsoft Word), and pass that file with
`--source`.

## 2. Read what changed

1. Run `git status --short -- prd/`. If nothing is listed, the mirror was already current: say
   so and stop.
2. Run `git diff --word-diff -- prd/` to see the change inside each line. Tables keep one row
   per line, so a changed requirement is one changed line.
3. If the mirror was renamed, because the version is new, stage `prd/` first so that Git pairs
   the old name with the new one: `git add -A -- prd/`, then
   `git diff --staged -M --word-diff -- prd/`. Staging is not committing, and
   `git reset -q -- prd/` undoes it.

Changes to formatting alone, such as table padding after a pandoc upgrade, go in a commit of
their own.

## 3. Check it may go into Git

The mirror follows the hard rules in [`AGENTS.md`](../../AGENTS.md#hard-rules). Read the new and
changed text for:

- a person's name (committed files name roles);
- customer or end-user data;
- contract (SOW) text quoted word for word (cite sections only);
- links to private documents, credentials or tokens;
- conversion faults: a broken table, a missing image, an empty section, a warning from step 1.

Don't fix any of these in the mirror, because the next sync would undo it. Report them, so that
the Word document is corrected, and wait for a decision.

## 4. Find the decisions it touches

```text
py -3.12 prd/sync/impact.py            # report: ids added, removed or changed, and every line that cites them
py -3.12 prd/sync/impact.py --write    # also start resources/audits/<date>_prd-adr-alignment.md
py -3.12 prd/sync/impact.py --base HEAD~1   # after the sync is committed: compare with the sync before it
```

`impact.py` compares the mirror as committed at `--base` with the mirror on disk. The base is
`HEAD` unless you name another: the last committed sync. It collects the requirement ids on the
lines that changed (`FR-`, `NFR-`, `GR-`, `CFG-`, `SM-`, `TRG-` and `OI-`), then lists every line
in `architecture/` and `resources/work/` that cites one. `workspace.toml` sets both the ids
(`[prd] id_pattern`) and the places (`[prd] cited_in`). The script uses no language model, and
without `--write` it changes nothing.

With `--write` it starts the **alignment worksheet**. Each changed id gets one question: what it
said before, what it says now, what cites it, the decision needed, the options, a
recommendation, where the answer lands, and a blank **Answer**. An agent may draft the options
and the recommendation. Only the design authority writes an answer. A second worksheet on the same
day ends in `-2`, so none is ever overwritten.

Once the questions are answered, land them: amend or supersede ADRs, add backlog entries, close
questions, propose deviation rows. The sync itself changes only the mirror.

## 5. Log and report

Add the change-log row with `py -3.12 prd/sync/sync.py --log "…"`. Write one line on what
changed, by id where there are ids, such as `FR-001 reworded; FR-005 added; OI-002 closed`. Then
tell whoever asked, in plain words:

- the file converted, its version and when it was saved;
- what changed, by id: added, removed or reworded, and status changes such as draft to agreed;
- what the change touches here: the worksheet from step 4, or "no decision cites a changed id".

## 6. Commit when asked

Stage the mirror (with a renamed mirror's old name), `prd/assets/master/` and the worksheet, and
nothing else. The message is `docs(prd): sync the master PRD to v0.2`, with the version from the
file name, and the change-log line as its body. Answering the worksheet and changing ADRs are
commits of their own (`docs(adr): …`).

<!-- SAMPLE:BEGIN (tools/workspace/new_project.py drops this section with the samples) -->
## Try it on the sample

The skeleton ships a fictional master PRD, built from
[`../templates/sample-master-prd.md`](../templates/sample-master-prd.md), and its mirror at v0.2.
One decision, [ADR-002](../../architecture/decisions/ADR-002-sample-single-sign-on.md), cites
`FR-001`, `NFR-002` and `OI-001`. Work on a copy of the repository, and commit it as it is, because
`impact.py` compares the mirror with the last commit.

1. In the sample's Markdown, reword the `FR-001` row, add an `FR-005` row and delete the `OI-002`
   row.
2. Build v0.3 of the Word document, as the client would send it:

   ```text
   pandoc prd/templates/sample-master-prd.md -o "../../shared/PRD/Product Requirements Document (Master) - Project Name v0.3.docx"
   ```

3. Convert it. The mirror is renamed to v0.3 and keeps its change log:

   ```text
   py -3.12 prd/sync/sync.py
   ```

4. Read what changed. Git shows `FR-001` reworded, `FR-005` added and `OI-002` gone:

   ```text
   git add -A -- prd/
   git diff --staged -M --word-diff -- prd/
   ```

5. Ask what it touches. `FR-001` leads to ADR-002, and the worksheet starts with one question per
   changed id:

   ```text
   py -3.12 prd/sync/impact.py --write
   ```

An answered worksheet looks like
[`2026-01-20_prd-adr-alignment.md`](../../resources/audits/2026-01-20_prd-adr-alignment.md).
<!-- SAMPLE:END -->
