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
| Launch, verifiers | One `worker-start` per verifier `roles/verification.md` calls for, in the dev's worktree, with an explicit selector (e.g. `--worktree path:<dev worktree>`); `current` means the orchestrator's own worktree |
| Completion | `worker_done` with `--outcome succeeded\|failed`, `--report-path <report file>` (dev also `--files-modified`); read with `check --wait`, then ack |
| Questions | Worker: `orchestration ask`. Orchestrator: `reply`. Escalate scope, architecture and risk-zone questions to the human before replying. |
| Human gate | The orchestrator stops and asks the human. Use `gate-create` only to block dependent Tasks while that decision is pending. |
| Observe | `worker-list` / `task-list` for the Run, reconciled with `STATE.md` |
| Cleanup | After an accepted result: reuse the worker, `worker-retain`, or `worker-release` (as the guide requires) |
| Identity | Record the Run ID in `STATE.md` |

## Worktrees

Create every worktree with Orca, never with `git worktree add`: Orca only shows the worktrees it
created (in `.orca/worktrees/`). Outside a Run (review of a pull request, fix on top of one):

```bash
git fetch origin +pull/<n>/head:refs/remotes/origin/pr/<n>
orca worktree create --repo path:<main checkout> --name pr-<n> --base-branch origin/pr/<n> \
  --branch pr-<n> --pr <n> --setup skip --no-parent --json
```

`--branch` avoids the user's branch prefix; `--pr` links the pull request in Orca; `--setup run`
instead of `skip` only for a trusted source whose review needs the repository's setup hook. For a
fix branch, use the fix branch name in `--branch` and `--name`.

Cleanup: `orca worktree rm --worktree path:<worktree> --json`. Orca keeps a branch it cannot prove
merged (`preservedBranch` in the result): then `git branch -D pr-<n>`, and
`git update-ref -d refs/remotes/origin/pr/<n>`.

## Permissions

How chat sessions started, by version: [Agent notes](../docs/agent-notes.md#orca). To check a
worker: `docs/permissions.md`, section "Orchestration tools".

Optional: `worker-start --model <id> --effort <level>` to use a cheaper model for mechanical tasks,
or a different model for a verifier (fewer shared blind spots with the author).
