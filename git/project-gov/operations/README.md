# Operations

The jobs that keep the workspace current, the chat spaces they post to, and the ports this
project's servers use.

## Schedules

Times are the team's local time. A stub does nothing until the project implements its tool
([`tools/README.md`](../tools/README.md)).

| Job | Command | When | Status |
|---|---|---|---|
| Code sync | `py -3.12 tools/repos/sync.py` | Weekdays 07:30 | stub |
| Code graphs (Graphify, GitNexus) | `py -3.12 tools/repos/scan.py` | Weekdays 07:40, after the code sync | implemented |
| Backlog mirror | `py -3.12 tools/mirrors/backlog.py` | Weekdays 07:00, 12:00, 16:00 | stub |
| Feedback mirror | `py -3.12 tools/mirrors/feedback.py` | Hourly, 08:00 to 18:00 | stub |
| Daily digest | A scheduled agent session, or a person at any time: `py -3.12 tools/reporting/digest.py --since-last`, then a draft, an approval and `chat.py` | Weekdays 08:30, before stand-up | The collector and the sender are implemented; the agent writes the draft |
| Workspace index | `py -3.12 tools/workspace/index.py` | Daily 07:45 | implemented |
| PRD sync | The steps in `prd/sync/SYNC.md` | On each new PRD version: a person runs it | implemented |

Run them all on one machine, so that only one ever writes a mirror. On Windows, use the Task
Scheduler:

```text
schtasks /Create /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 07:30 /TN "<slug> code sync" /TR "py -3.12 <path>\tools\repos\sync.py"
```

On Linux, use `cron`:

```text
30 7 * * 1-5 cd <path> && python3 tools/repos/sync.py
```

On macOS, use a launchd agent in `~/Library/LaunchAgents/`.

## Notifications

| Space | What it gets | Webhook (`.env`) |
|---|---|---|
| Notifications | The daily digest and the on-demand workspace updates (`workspace.toml` `[digest] space`); mirror failures | `CHAT_WEBHOOK_NOTIFICATIONS` |
| Discussion | Questions to the team; decisions to note | `CHAT_WEBHOOK_DISCUSSION` |
| Test | Anything being tried out | `CHAT_WEBHOOK_TEST` |

Everything posts through `tools/reporting/chat.py`, signed with a persona: `CHAT_PERSONA_BOT` for
automated posts, `CHAT_PERSONA_ARCHITECT` for posts made for the design authority.

To get a webhook in Google Chat, open the space, then **Apps & integrations** > **Webhooks** >
**Add webhook**, and paste the whole URL into `.env`. A webhook URL is a secret, so it lives
nowhere else.

The agent that writes the digest waits for a person to approve each draft, unless `.env` says
`DIGEST_AUTO_SEND=true`. The switch is an instruction to the agent: no tool enforces it.

It logs every draft and every send in `resources/local/digest/messages.md`, on your machine, under a
heading like this one:

```text
## 2026-11-18 (24h window, collected 2026-11-18 08:30) - status: SENT TO NOTIFICATIONS 2026-11-18
```

With `--since-last`, the next digest starts at the `collected` time of the newest heading whose
status is `SENT`, so nothing falls between two digests. A draft that waits is `PENDING APPROVAL`.

## Ports

A block reserved for this project's local servers, so that they don't collide with another
project's on the same machine.

| Port | Serves |
|---|---|
| 47100 | Local preview of this repository's HTML (`py -3.12 -m http.server 47100`) |
| 47101 | SAMPLE: Hello World's web page, `project-fe` ([ADR-004](../architecture/decisions/ADR-004-sample-hello-world-three-repositories.md)) |
| 47102 | SAMPLE: Hello World's API, `project-be` |
| 47103 | SAMPLE: Hello World's Postgres, `project-db` |
| The rest, up to 47199 | Free: assign here, one row each |
