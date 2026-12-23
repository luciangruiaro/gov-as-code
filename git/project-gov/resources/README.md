# Resources

What the project builds with: its brand, its skills, and the working material behind each
decision.

| Path | Holds | Written by | File names |
|---|---|---|---|
| [`ui-kit/`](ui-kit/README.md) | The brand every page wears, in two files you can swap for your own | People | — |
| [`skills/`](skills/README.md) | Where the skills come from, and how your agent installs them | People, through a pull request | — |
| [`work/brainstorms/`](work/brainstorms/README.md) | A rough idea seen from several sides, with one direction recommended | `dev-brainstorm` | `<YYYY-MM>/<slug>/<slug>.md` |
| [`work/plans/`](work/plans/README.md) | Plans with their phases and status, and the maps of longer programs | `dev-plan`, `dev-map` | `<YYYY-MM>/<slug>/<slug>.md`, `<program>/MAP.md` |
| [`work/debug/`](work/debug/README.md) | Investigations: the symptom, the hypotheses, the evidence, the cause | `dev-debug`, `dev-dig` | `<slug>/<slug>.md` |
| `work/recaps/`, `work/reports/`, `work/retros/`, `work/talks/`, `work/demos/` | What the team tells others, and what it learned. `reports/` holds the drafts of status reports. Each folder appears with its first file | `dev-recap`, the delivery lead, `dev-retro`, `dev-slides`, `dev-demo-video` | `<YYYY-MM>/<slug>` |
| [`audits/`](audits/README.md) | Reviews and audits, and the worksheets that follow a PRD change | `prd/sync/impact.py`, the review skills | `YYYY-MM-DD_prd-adr-alignment.md`, `<YYYY-MM>/<slug>.md` |
| `local/` | Your own scratch files and digest drafts. Gitignored | You | As you like |

## Rules

- Working material is versioned like everything else, because a plan's history is part of the
  project's history.
- Nothing here is deleted. A document that has been superseded gets a banner at the top
  (`> Superseded by …`) and stays.
- A brainstorm or a plan cites the requirements it serves (`FR-002`), so that a PRD change finds
  it.
- The month in a path is the month the work started. A plan that runs late doesn't move.
