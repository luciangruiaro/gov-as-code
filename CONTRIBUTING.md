# Contributing

Every new project starts as a copy of this repository, so a change here reaches all the
projects that follow. Before you make one, ask: **would every project want this?** What only
one project needs belongs in that project's own governance repository.

You need Git, Python 3.12 or newer, and pandoc 3 or newer. Changing the sample product also
takes Node 20 or newer and a container runtime, such as Docker. On macOS and Linux, type `python3`
where this page says `py -3.12`, and on Windows with only a newer Python, `py -3`.

[Where things live](#where-things-live) ·
[Check a change](#check-a-change) ·
[Write a page](#write-a-page) ·
[Change a drawing](#change-a-drawing) ·
[Change a demo](#change-a-demo) ·
[Commit](#commit)

## Where things live

| To change | Edit | Keep in step |
|---|---|---|
| The synced drive's folders | [`shared/`](shared/README.md) | Each folder has a README, and a row in [`WORKSPACE.md`](git/project-gov/WORKSPACE.md#5-the-shared-drive) |
| The rules every project inherits | [`git/project-gov/AGENTS.md`](git/project-gov/AGENTS.md) | The hard rules appear again in `.github/copilot-instructions.md`, word for word |
| The rules for this repository | [`AGENTS.md`](AGENTS.md) | `CLAUDE.md` only imports it |
| A tool | [`git/project-gov/tools/`](git/project-gov/tools/README.md), in the folder of its job | Its test in `tests/`, and its row in the tools' README |
| The sync from Word, and its impact | [`git/project-gov/prd/sync/`](git/project-gov/prd/sync/SYNC.md) | `SYNC.md`, and [the walkthrough](docs/walkthrough.md), which quotes their output |
| The bootstrap | `git/project-gov/tools/workspace/new_project.py` | Its test, and the quick start in the [README](README.md) |
| A sample | The sample itself, marked `SAMPLE` | The list `SAMPLES` in the bootstrap, so that a new project starts without it |
| Hello World | [`git/project-db/`](git/project-db/README.md), [`git/project-be/`](git/project-be/README.md), [`git/project-fe/`](git/project-fe/README.md) | The four decisions it keeps, ADR-004 to ADR-007 |
| The brand | [`git/project-gov/resources/ui-kit/`](git/project-gov/resources/ui-kit/README.md) | `project-fe`'s copy of the two files, the drawings and the Mermaid diagrams. The checks name each one that still wears the old colours |
| The ideas | [`PHILOSOPHY.md`](PHILOSOPHY.md), [`docs/developer-loop.md`](docs/developer-loop.md) | The table in the README |

## Check a change

From `git/project-gov`, rebuild the generated indexes and run the tests:

```text
py -3.12 tools/workspace/index.py
py -3.12 tools/architecture/adr_index.py
py -3.12 -m unittest discover -s tests
```

The last command ends with `OK`. Besides the tools, the tests check what a reader would trip
over:

- every link and every heading it points to exists, and so does every script a page tells you
  to run;
- both files that state the hard rules say the same;
- every page takes its colours from the UI kit;
- every drawing has a title and a description, and appears on a page;
- a new project starts with no sample and no placeholder in it.

If you changed Hello World, run its own checks too:

| From | Run | It ends with |
|---|---|---|
| `git/project-be` | `py -3.12 -m unittest discover -s tests` | `OK` |
| `git/project-fe` | `npm test` | `ok: the kit matches, no raw colours, dependencies within budget` |

## What every change keeps

1. **No client content, ever.** No names, data or documents from a real client. Every example
   is fictional and marked `SAMPLE`.
2. **The two layers stay in step.** The table above says what goes with what.
3. **A tool can be trusted.** It uses only Python's standard library, gives the same output for
   the same input, and has a test.
4. **A page matches the code.** It says what works today, and labels what is still a stub.
5. **Nothing links out of `git/project-gov/` to this repository's own pages.** A new project gets
   that folder and `shared/`, and nothing else. The exception is a note between `SKELETON:BEGIN`
   and `SKELETON:END`, which says that a page is the template: the bootstrap always drops it.

## Write a page

- Open with the reader's situation, and end with where to go next.
- Prefer short sentences, plain words and the active voice. Call the reader "you".
- Give each thing one name, and use it everywhere.
- Put a command in a block of its own, and say what it prints when it works.
- Give every picture alt text that says what it shows, and put the facts in the text too.
- Keep the bottom-right corner of a Mermaid diagram empty: GitHub lays its zoom buttons over it.
  Where the last box would sit there, put a blank one after it, as the diagram in
  [the sync's page](git/project-gov/prd/sync/SYNC.md) does.

## Change a drawing

A drawing is an SVG file in `docs/images/`: text that Git can compare, and that you or an
agent can edit. All of them share a few conventions, written at the top of each file:

- **Colours have meanings.** Crimson is English, and the models that read it. Teal is code, and
  the rules it keeps. Charcoal is people. Coral marks where something breaks, always with a
  word or an icon beside it.
- **It follows the reader's theme:** light by default, dark when their system is.
- **It rests.** It moves only when its address ends in `#play`. The four that show a demo at
  rest never do.
- **It carries its own letters,** and only the ones it uses. After you change its words, embed
  them again:

  ```text
  py -3.12 -m pip install fonttools brotli
  py -3.12 docs/images/embed_fonts.py judge
  ```

  It prints `judge.svg: embedded`, and names any letters it added.

A new drawing also needs a page that shows it, and a place in the gallery in
`docs/demos/index.html`.

Four drawings show a demo at rest: `governance-map.svg`, `skills-flow.svg`,
`evaluation-loop.svg` and `trace.svg`. When you change one of those demos, change its drawing to
match.

## Change a demo

[The demos' README](docs/demos/README.md#change-them) says which file holds what. The demos
are plain HTML, with no build step and no network. After a change, open the page and go through
its steps in both themes.

Two pages also have their picture in the documents, once for each theme. Take it again when the
page changes:

| Picture, in `docs/images/` | Shows |
|---|---|
| `hero-light.webp`, `hero-dark.webp`, at the top of the README | The top of `docs/demos/index.html`, 1440 by 700 pixels |
| `hello-world-light.webp`, `hello-world-dark.webp`, in the walkthrough | The page of `project-fe`, with its greeting |

## Commit

- Work on a branch, and keep each commit to one concern. A reviewer should be able to read it
  in one go.
- Start the subject with `feat:`, `fix:`, `docs:`, `refactor:`, `test:` or `chore:`, and keep it
  under 72 characters. Add a body only when the reason isn't obvious.
- Open a pull request to `main`. A person makes every merge.

If you use Graphify or GitNexus, refresh the code graphs after you change code. From the root:

```text
py -3.12 git/project-gov/tools/repos/scan.py .
```
