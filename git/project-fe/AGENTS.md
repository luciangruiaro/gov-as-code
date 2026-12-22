# AGENTS.md: rules for project-fe

Hello World's web page. [`README.md`](README.md) says how to run and check it.

## Rules

- Two runtime dependencies, `react` and `react-dom`. Any other starts with a change to ADR-007.
- `src/ui-kit/` is a verbatim copy of `../project-gov/resources/ui-kit/lgro-ui.css` and
  `fonts.css`. Never edit it here.
- Styles take every value from the kit's tokens, such as `var(--lg-accent)`. No raw colours.
- One page, three states: loading, the greeting, and an error with "Try again".
- Run `npm test` before you hand over.

## Governance

Governed by `project-gov`, cloned beside this repository in `../project-gov`. In this skeleton
both live in one repository, so they always match. A real project names the commit it follows
here. ADRs this repository keeps:

- ADR-004: one job per repository, two contracts, a dependency budget, port 47101. The page never
  talks to the database.
- ADR-007: React on Vite, `react` and `react-dom` only, the UI kit as the only source of style,
  one page with three states, WCAG 2.2 AA.
