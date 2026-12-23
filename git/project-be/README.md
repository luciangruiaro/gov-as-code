# project-be: Hello World's API

One endpoint, `GET /api/hello`, on Python's standard library. It reads the greeting from the
database and hands it to the web page.

> SAMPLE. One of the three repositories of Hello World, the smallest product that travels the
> whole governance loop ([ADR-004](../project-gov/architecture/decisions/ADR-004-sample-hello-world-three-repositories.md)).
> A real project keeps each of them as a Git repository of its own.

## Run it

You need Python 3.12 or newer, and [`project-db`](../project-db/README.md) running.

1. Install the one dependency, `psycopg`:

   ```text
   py -3.12 -m pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`. The password in `DATABASE_URL` is the one you chose for
   `API_DB_PASSWORD` in `project-db`.
3. Start it:

   ```text
   py -3.12 -m hello
   ```

It answers on `http://127.0.0.1:47102/api/hello`. Next, start the page:
[`project-fe`](../project-fe/README.md).

On macOS and Linux, type `python3` for `py -3.12`, and on Windows with only a newer Python, `py -3`.

## The contract

[ADR-006](../project-gov/architecture/decisions/ADR-006-sample-hello-world-python-api.md) sets it.

| Request | Answer |
|---|---|
| `GET /api/hello` | `200 {"message": "<the greeting>"}` |
| `GET /api/hello`, with the database down | `503 {"error": "database unavailable"}` |
| Any other path | `404 {"error": "not found"}` |

Only one origin, `ALLOWED_ORIGIN`, may call it from a browser: the web app's.

## Test it

The tests need no database:

```text
py -3.12 -m unittest discover -s tests
```

The rules this repository keeps are in [`AGENTS.md`](AGENTS.md).
