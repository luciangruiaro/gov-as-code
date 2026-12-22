# project-fe: Hello World's web page

One page, React on Vite, that wears the project's UI kit. It shows the greeting that the API reads
from the database.

> SAMPLE. One of the three repositories of Hello World, the smallest product that travels the
> whole governance loop ([ADR-004](../project-gov/architecture/decisions/ADR-004-sample-hello-world-three-repositories.md)).
> A real project keeps each of them as a Git repository of its own.

## Run it

You need Node 20 or newer, and [`project-be`](../project-be/README.md) running.

```text
npm install
npm run dev
```

Open `http://localhost:47101`. The page has three states: it is loading, it shows the greeting, or
it says in plain words that it couldn't load it and offers to try again. To see the last one, stop
the database and reload.

To point the page at another API, copy `.env.example` to `.env` and set `VITE_API_URL`.

## Its look comes from the kit

`src/ui-kit/` holds the two files of
[`project-gov/resources/ui-kit/`](../project-gov/resources/ui-kit/README.md), copied as they are.
`src/app.css` sets the layout and nothing else. When the kit changes, copy the two files again,
and the page wears the new brand.

## Check it

```text
npm test
```

It prints `ok: the kit matches, no raw colours, dependencies within budget`, or names what breaks
[ADR-007](../project-gov/architecture/decisions/ADR-007-sample-hello-world-react-web.md).

The rules this repository keeps are in [`AGENTS.md`](AGENTS.md).
