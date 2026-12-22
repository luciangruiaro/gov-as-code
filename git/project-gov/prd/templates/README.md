# PRD templates

The PRD is the client's document. It lives in Word, where they read, comment on and agree it, and
Git holds only a mirror. Start it from the template here.

| File | Use it to |
|---|---|
| [`master-prd-template.md`](master-prd-template.md) | Start a master PRD. Its Word version is `PRD/Templates/PRD template.docx` on the shared drive |
| [`sample-master-prd.md`](sample-master-prd.md) | SAMPLE: see the format, and try the sync ([`../sync/SYNC.md`](../sync/SYNC.md)). A new project drops it |

After you change the template, rebuild its Word version from this folder:

```text
pandoc master-prd-template.md -o "PRD template.docx"
```

Then move the file to `PRD/Templates/` on the shared drive.

Give every requirement a **stable id on a table row of its own**. That is what lets
`prd/sync/impact.py` turn a change in the PRD into the list of decisions it touches.
