# Audits

Reviews and audits: what was checked, what was found, and what was decided about it.

| Kind | Path | Written by |
|---|---|---|
| What a PRD change means for the decisions, question by question | `YYYY-MM-DD_prd-adr-alignment.md` | `prd/sync/impact.py --write`, then people (the answers, and landing them) |
| A design, a diff or a repository against the ratified ADRs | `<YYYY-MM>/architecture-<slug>.md` | `dev-architecture` |
| The code against the PRD or a plan, claim by claim | `<YYYY-MM>/<slug>.md`, or `SPEC-CHECK.md` beside the plan | `dev-spec` |
| The documentation against the code | `<YYYY-MM>/<slug>.md` | `dev-documentation` |
| Any other review: code, security, regressions, tests | `<YYYY-MM>/<slug>.md` | `dev-code`, `dev-security`, `dev-regression`, `dev-test-scope` |

**Rules**
- An audit is never deleted. A superseded one gets a banner at the top: `> Superseded by <path>`.
- An alignment worksheet is the record of why a decision moved: keep it answered, and link it from the ADRs it changed.
- Findings name roles and cite evidence (file:line, a requirement id, an ADR section).
