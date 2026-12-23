# PRD

The master PRD in Word: the one source of the product's requirements. The client reads,
comments on and agrees it here. The governance repository keeps a Markdown mirror of it in
`prd/`, so every version is kept and every change is a diff that people can review.

| Path | What |
|---|---|
| `Product Requirements Document (Master) - <Product> vN.N.docx` | The master PRD. The sync takes the highest version in the name, then the latest saved |
| `Templates/PRD template.docx` | The document to start from |
| `Archive/` | Earlier versions, if you want them as files. Git has them anyway |

The client's product owner and the delivery team write it. `prd/sync/sync.py` reads it when a
person asks for a sync, by the steps in `prd/sync/SYNC.md`. Everything in Git that cites a
requirement follows from there.

## Rules

1. **Edit here, never the mirror in Git.** The next sync would overwrite it.
2. **Keep `(Master)` and the version, `vN.N`, in the file name.** A new version renames the
   mirror, and its change log carries over.
3. **Give every requirement a stable id on its own table row**, such as `FR-001`. A change is
   then one line in the diff, and every decision that cites the id can be found.
4. **Keep it in Word.** A Google Doc has no content on disk: download it as Word before a sync.

<!-- SAMPLE:BEGIN -->
> The two `… - Project Name` files are SAMPLES: v0.1, a fictional request-approval portal, and
> v0.2, which adds its first release, Hello World. Both were built with pandoc, and
> `prd/templates/sample-master-prd.md` holds the text of v0.2. A new project drops them.
<!-- SAMPLE:END -->
