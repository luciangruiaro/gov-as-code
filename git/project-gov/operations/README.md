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
| Daily digest (collect, compose, approve, send) | `tools/reporting/digest.py` and `chat.py`, run by a scheduled agent session; any time by a person | Weekdays 08:30, before stand-up | implemented |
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

A person approves each digest before it is sent, unless `DIGEST_AUTO_SEND=true`. Every draft and
every send is logged in `resources/local/digest/messages.md`, and the next digest starts where
the last one that was *sent* stopped.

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
