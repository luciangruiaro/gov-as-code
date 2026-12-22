# Walkthrough: one product, round the whole loop

Hello World is the smallest product that travels the whole loop. A requirement becomes
decisions, the decisions bind three repositories, and when the requirement changes, the
change finds its way back to them. First you follow it, then you make the change yourself.

Everything here is fictional and marked `SAMPLE`. A new project starts without it.

**You need** Git, Python 3.12 or newer, and pandoc 3 or newer. To run the page in steps 4 to 6,
you also need Node 20 or newer and a container runtime, such as Docker. Without them, skip to
step 7.

```text
git clone https://github.com/luciangruiaro/gov-as-code.git
cd gov-as-code
```

On macOS and Linux, use `python3` where this page says `py -3.12`.

## 1. Read the requirement

The client writes the product requirements document (PRD) in Word, on the
[shared drive](../shared/PRD/README.md). A tool mirrors it into
[Markdown](../git/project-gov/prd/README.md), so that Git can show what changed. Two of
its requirements describe Hello World:

- **FR-006.** The home page shows a greeting that is stored in the database and served by the API.
  *Done when* changing the greeting in the database changes the page on the next load, with no
  deploy.
- **FR-007.** When the greeting cannot be loaded, the page says so in plain words and offers to
  try again. *Done when* the page shows the error state with the database stopped, never a blank
  screen.

Check that the mirror still matches the Word file:

```text
cd git/project-gov
py -3.12 prd/sync/sync.py --check
```

The last line it prints is `the mirror is current`.

## 2. Read the decisions

Four decision records (ADRs) say how to build it:

| Decision | What it settles |
|---|---|
| [ADR-004](../git/project-gov/architecture/decisions/ADR-004-sample-hello-world-three-repositories.md) | Three repositories, one job each, and a small budget of dependencies |
| [ADR-005](../git/project-gov/architecture/decisions/ADR-005-sample-hello-world-postgres.md) | Postgres holds the greeting, and the schema is plain SQL |
| [ADR-006](../git/project-gov/architecture/decisions/ADR-006-sample-hello-world-python-api.md) | The API is one endpoint on Python's standard library |
| [ADR-007](../git/project-gov/architecture/decisions/ADR-007-sample-hello-world-react-web.md) | The page is React on Vite, styled only by the UI kit |

Each record weighs its options, sets a few laws, and says how to tell that they hold. Its header
names the requirements it rests on, and step 7 depends on that. All four are drafts, so they
advise. A decision binds the code once a person has ratified it.

## 3. See how they reach the code

Open [`git/project-be/AGENTS.md`](../git/project-be/AGENTS.md) and read its last section,
`## Governance`. It lists the decisions that this repository keeps. A coding agent reads the
file before it writes a line, so the decisions reach it before the task does.

## 4. Run it

Start the three parts in order, each in a terminal of its own, from the root of the clone. The
database:

```text
cd git/project-db
cp .env.example .env
docker compose up -d
```

The API:

```text
cd git/project-be
cp .env.example .env
py -3.12 -m pip install -r requirements.txt
py -3.12 -m hello
```

The page:

```text
cd git/project-fe
npm install
npm run dev
```

Open <http://localhost:47101>. The greeting comes from the database, through the API:

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/hello-world-dark.webp">
  <img src="images/hello-world-light.webp" width="720" alt="The Hello World page: a card that reads Release 0, Hello World, then the greeting, Hello, World!, and under it the path it took: database, API, this page">
</picture>
</p>

The passwords in the example files are fine for a try on your own machine. For anything longer,
choose your own.

## 5. Hold it to the requirement

FR-006 says that a new greeting needs no deploy. From `git/project-db`, change the one in the
database, then reload the page:

```text
docker compose exec db psql -U hello_owner -d hello -c "UPDATE greeting SET message = 'Hello, governance' WHERE id = 1"
```

FR-007 says that the page is never blank. Stop the database and reload:

```text
docker compose stop
```

The page now says "We couldn't load the greeting", with a button to try again. Bring the
database back with `docker compose start`, and press the button.

## 6. Hold it to the decisions

ADR-007 says that every colour comes from the UI kit. On its own, that sentence is a request.
In `git/project-fe` it is also a check:

```text
npm test
```

It prints `ok: the kit matches, no raw colours, dependencies within budget`. Now add this line
at the end of `src/app.css`, and run the check again:

```text
h1 { color: #ff0000; }
```

It fails, and names the place:

```text
FAIL src/app.css:35: raw colour value; use a token
```

Take the line out again. This is
[English for judgement, code for guarantees](../PHILOSOPHY.md#english-for-judgement-code-for-guarantees)
at its smallest.

## 7. Change the requirement

The client now wants the greeting in the visitor's language. In a real project, they would edit
the Word document. The sample's document is built from Markdown, so you edit that instead.

1. In `git/project-gov/prd/templates/sample-master-prd.md`, find the `FR-006` row. Replace
   "a greeting that is stored in the database" with "a greeting in the visitor's language,
   stored in the database".

2. From `git/project-gov`, build version 0.3 of the Word document, as the client would send it:

   ```text
   pandoc prd/templates/sample-master-prd.md -o "../../shared/PRD/Product Requirements Document (Master) - Project Name v0.3.docx"
   ```

3. Mirror it, and read the difference:

   ```text
   py -3.12 prd/sync/sync.py
   git add -A -- prd/
   git diff --staged -M --word-diff -- prd/
   ```

   Git shows the change inside the sentence:

   ```text
   the home page shows a greeting [-that is-]{+in the visitor’s language,+} stored in the database
   ```

4. Ask which decisions it touches:

   ```text
   py -3.12 prd/sync/impact.py --write
   ```

   It counts what changed, and lists every page that cites it (shortened here):

   ```text
   1 id: 0 added, 0 removed, 1 changed.

   | Id | Change | Cited by |
   |---|---|---|
   | FR-006 | changed | ADR-005, ADR-006, ADR-007, … |
   ```

One reworded sentence leads to the database, the API and the page. Nobody had to remember the
link, and no language model was involved: the script followed the ids.

## 8. Answer it

The same command started a worksheet in `git/project-gov/resources/audits/`. It holds the old
wording, the new wording and one question: do the decisions that cite this requirement still
hold as written?

An agent may draft the options and a recommendation. Only a person writes the answer. The answer
then moves the decisions, and the decisions move the code. This
[answered worksheet](../git/project-gov/resources/audits/2026-01-20_prd-adr-alignment.md) shows
what that looks like.

## Clean up

In `git/project-db`, `docker compose down -v` removes the database and its data. After that you
can delete the clone.

## Where to go next

- **The next round** is already sketched. This
  [brainstorm](../git/project-gov/resources/work/brainstorms/2026-11/photo-sharing-app/photo-sharing-app.md)
  starts from one sentence, "I want basically my hello world to become an Instagram". It ends
  with six releases, the decisions to write first, and seven questions for a person.
- **The governance map** follows another change, from a user's comment to the release. The
  [demos page](demos/README.md) says how to open it.
- **The reasons** behind each step are in [the philosophy](../PHILOSOPHY.md).
- **Your own project** starts from the [README](../README.md).
