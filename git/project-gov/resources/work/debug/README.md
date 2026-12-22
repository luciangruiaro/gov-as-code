# Investigations

Something behaves wrongly, and nobody knows why yet. `dev-debug` runs the investigation: the
symptom, at least three hypotheses, the evidence for and against each, the cause it supports, a
plan for the fix, and the risks around it. `dev-dig` runs one bounded probe that measures one
hypothesis.

Each lives in `<slug>/<slug>.md`, with the probes' output and the logs beside it. Name the slug
after the symptom, not the cause you suspect.

## Rules

- Evidence comes from the code and the running system, not from tickets.
- Remove customer data from logs before you save them here.
- A fix that departs from a ratified ADR is proposed as a deviation, never made silently.
