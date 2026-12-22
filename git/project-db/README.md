# project-db: Hello World's database

Postgres from the official image, with its schema in plain SQL. It holds one table with one row:
the greeting that the web page shows.

> SAMPLE. One of the three repositories of Hello World, the smallest product that travels the
> whole governance loop ([ADR-004](../project-gov/architecture/decisions/ADR-004-sample-hello-world-three-repositories.md)).
> A real project keeps each of them as a Git repository of its own.

## Run it

You need a container runtime, such as Docker.

1. Copy `.env.example` to `.env`, and choose your own local passwords.
2. Start Postgres:

   ```text
   docker compose up -d
   ```

It listens on `localhost:47103`. On its first start it applies the scripts in `migrations/`, in
order. Next, start the API: [`project-be`](../project-be/README.md).

## Change the greeting

The page shows what the row says, so a change needs no deploy (FR-006):

```text
docker compose exec db psql -U hello_owner -d hello -c "UPDATE greeting SET message = 'Hello, governance!' WHERE id = 1"
```

Reload the page, and it shows the new text. The API can't do this: its role may only read the
table.

## Change the schema

Add a numbered file to `migrations/`: `NNN_slug.sql`, or `.sh` when it needs a secret. Never edit
one that has been merged. The scripts run only against an empty database, so to apply a new one,
start again. This deletes the local data:

```text
docker compose down -v
docker compose up -d
```

The rules this repository keeps are in [`AGENTS.md`](AGENTS.md).
