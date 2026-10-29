# Adapter: Orca

[Orca](https://www.onorca.dev/docs) runs coding agents in parallel worktrees. Its orchestration
feature provides Runs, Tasks, Dispatches, an inbox, `worker_done`, `ask`/`reply` and decision gates.

**First, load the guide that matches the installed version and follow it strictly:**

```bash
orca skills get orchestration
```

This file only maps PACT to Orca; command details come from that guide. If this file and the guide
disagree on a command, the guide wins.

## Prerequisite

The orchestrator session must be an Orca session (terminal or chat): `orca status --json` shows
orchestration available and a `caller.orcaSessionId`. If not, stop and ask the human to start the
orchestrator from Orca.

## Mapping

| Capability | Orca |
|---|---|
| Chantier | One Run (`run-create`, or `run-use --id <run_id>` after a restart) |
| Launch, dev task | `worker-start`; parallel tasks: `--worktree new-child --setup run`; a single task may use `--worktree current`. Put the PROFILE's *New worktree setup* in the spec if Orca's repo setup hook does not cover it |
| Launch, verifiers | Conformity and reviewer: two `worker-start` in the dev's worktree with an explicit selector (e.g. `--worktree path:<dev worktree>`); `current` means the orchestrator's own worktree |
| Completion | `worker_done` with `--outcome succeeded\|failed`, `--report-path <report file>` (dev also `--files-modified`); read with `check --wait`, then ack |
| Questions | Worker: `orchestration ask`. Orchestrator: `reply`. Escalate scope, architecture and risk-zone questions to the human before replying. |
| Human gate | The orchestrator stops and asks the human. Use `gate-create` only to block dependent Tasks while that decision is pending. |
| Observe | `worker-list` / `task-list` for the Run, reconciled with `STATE.md` |
| Cleanup | After an accepted result: reuse the worker, `worker-retain`, or `worker-release` (as the guide requires) |
| Identity | Record the Run ID in `STATE.md` |

Optional: `worker-start --model <id> --effort <level>` to use a cheaper model for mechanical tasks,
or a different model for a verifier (fewer shared blind spots with the author).
