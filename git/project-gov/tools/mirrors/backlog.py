"""Mirror the project's backlog to the shared drive's Backlog/ folder. STUB: the contract below, no code yet.

Usage: py -3.12 tools/mirrors/backlog.py [--full | --since MINUTES] [--dry-run]

The backlog handler can be Jira, Azure DevOps, GitHub Issues, Linear or any other tool with an API. The mirror looks the
same for all of them: only the adapter, which fetches the tickets and names their group, is written per tool.

Settings: workspace.toml [backlog] system (which adapter), project_key, mirror_dir.
Credentials (.env): only the ones of that system, such as JIRA_* or ADO_* (see .env.example).

Contract
1. Fetch every ticket of the project (--full), or those updated since the last run plus 15 minutes (the default delta,
   from .sync-state.json; --since overrides it). What an adapter calls, for example:
   - jira: /rest/api/2/search with JQL `project = <KEY> ORDER BY Rank` (paged), the agile API for sprints, and the rest
     of any truncated comment thread.
   - ado: the team's iterations, one WIQL query per iteration plus the backlog by area path, then workitemsbatch in
     chunks of 200.
2. Group each ticket: current (in the sprint, iteration, cycle or milestone under way), done (finished or removed),
   upcoming (everything else). The drive's Backlog/README.md maps each tool's states to the groups.
3. Plan: new, refreshed (content changed), moved (group changed), removed (left the project). --dry-run prints the
   plan and stops.
4. Write, and only after every fetch has succeeded: <shared>/<mirror_dir>/<group>/<KEY-n>.md, in the format set out
   in Backlog/README.md (title line, Field/Value table, Description, Acceptance criteria, Comments, the "Mirrored from
   the backlog" footer). KEY is project_key and n the ticket's number, whichever tool it comes from. Write a file only
   when its content changed, so the drive's dates show what moved. Delete the files of moved and removed tickets.
5. Index: index.md (current and upcoming in rank order, done newest first), _STATUS.md (the last 10 runs: when, by
   whom (role), the counts) and .sync-state.json (last_run_utc).

Rules: text only, never attachments. The mirror is one-way: never write to the backlog. Standard library only
(urllib.request, json). Exit 0 on success; exit 1 on any fetch error, having written nothing.
"""
from __future__ import annotations

import argparse
import sys


def main() -> int:
    p = argparse.ArgumentParser(description="Mirror the backlog to the shared drive's Backlog/ folder (stub).")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="fetch every ticket, not only those updated since last run")
    mode.add_argument("--since", type=int, metavar="MINUTES", help="fetch tickets updated in the last MINUTES")
    p.add_argument("--dry-run", action="store_true", help="print the plan (new, refreshed, moved, removed) and stop")
    p.parse_args()
    print("mirrors/backlog.py: not implemented yet. Its contract is this file's docstring, summarised in tools/README.md. "
          "Implement it for this project, tests first, then replace these two lines.", file=sys.stderr)
    return 2  # a stub


if __name__ == "__main__":
    sys.exit(main())
