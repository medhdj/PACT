# Multi-agent orchestration

PACT describes *what* agents must do. An orchestration tool provides the *plumbing* to run several
agents: terminals, worktrees, launching, messages, completion tracking. PACT works with or without
such a tool.

## Responsibilities

| | PACT | Orchestration tool (e.g. Orca) |
|---|---|---|
| Owns | Roles, task specs, evidence, review rules, git rules, human gates | Terminals, worktrees, agent launch, messages, task and attempt lifecycle |
| Truth | **Durable**: `STATE.md`, `TASKS.md`, reports, `knowledge/` | **Live**: which worker runs, which attempt is current, pending messages |
| Decides | The content of what agents say and do | How and when messages are delivered |

When both have a rule about the same thing, the tool's rules win for the **lifecycle** (how a
worker reports completion, how it asks a question, when it may be relaunched) and PACT wins for the
**content** (what the spec contains, what evidence is required, what may be committed).

## The loop

```
Human ─▶ orchestrator session (role: orchestrator)
           │ reads CORE + PROFILE + STATE
           │
           ├─▶ launches DEV worker with a PACT task spec ─────────────┐
           │                                                          │ implements, proves,
           │◀── question ("ask, don't guess") ◀───────────────────────┤ writes report file
           │◀── completion + report file ◀────────────────────────────┘
           │
           ├─ conformity check: diff vs plan and acceptance criteria
           │     not conform → precise fixes to the SAME dev worker (max 3 rounds)
           │
           ├─▶ launches REVIEWER worker (fresh session, same worktree, read-only)
           │◀── findings report
           │
           ├─ triage findings → fixes routed to the dev → one re-review of the new diff
           │
           ├─ human gate (approve commit)
           └─ STATE.md updated
```

## The PACT task spec

Every worker receives a self-contained spec. It always starts with the PACT header, because a
worker may be any agent, configured or not:

```
PACT: read ~/pact/CORE.md, the project PROFILE, then ~/pact/roles/dev.md and follow them.
Report file: .pact/chantiers/login-migration/reports/T3-dev.md

Task T3 — Move token storage to the new auth module
- Target: feature-login/src/main/.../TokenStore.kt, core-auth/…
- Change: TokenStore delegates to core-auth's SecureStore; old prefs keys migrated once.
- Constraints: no change to the public LoginRepository API; do not touch gradle/libs.versions.toml.
- Ownership: feature-login/**, core-auth/src/**/token/**
- Acceptance: ./gradlew :feature-login:testDebugUnitTest :core-auth:testDebugUnitTest green;
  new test TokenMigrationTest proves old keys are migrated and removed.
```

Workers write their full report (files changed, commands run with output, deviations, open points)
to the report file. The completion message sent through the tool stays short and points to it.

## With Orca

[Orca](https://www.onorca.dev/docs) is a desktop environment for running coding agents in parallel
worktrees. Its orchestration feature (experimental; enable it in Settings → Experimental) provides
Runs, Tasks, Dispatches, an inbox, `worker_done` messages, blocking questions and decision gates.

PACT does **not** copy Orca's commands. The orchestrator role tells the agent to load the guide that
ships with the installed Orca version:

```bash
orca skills get orchestration
```

and to follow it strictly. When Orca changes its commands, the guide changes with it and PACT keeps
working.

How PACT concepts map to Orca:

| PACT | Orca |
|---|---|
| Orchestrator session | The coordinator: an agent in an Orca terminal driving `orca orchestration …` |
| Chantier | A Run (its ID is recorded in `STATE.md`) |
| Task in `TASKS.md` | A Task, with dependencies |
| Launching a worker | `worker-start` (new child worktree for parallel tasks; the task's worktree for the reviewer) |
| "Ask, don't guess" | `orchestration ask` / `reply` |
| Worker report | `worker_done` with `--report-path <report file>` |
| Human gate | A decision gate, or the orchestrator stopping to ask |
| Freshness check at boot | `worker-list` / `task-list` for the Run, reconciled with `STATE.md` |

Practical notes:

- The orchestrator session must run inside an Orca terminal.
- Git does not allow the same branch checked out in two worktrees. The reviewer does not need its
  own worktree: it runs in a new terminal in the dev's worktree. Separation comes from the fresh
  session, not from a separate folder.
- Parallel worktrees each run their own builds; plan the machine's capacity (`Max parallel workers`
  in the profile).
- If a worker's state is uncertain, the orchestrator follows Orca's recovery rules and never
  relaunches blindly.

## Without an orchestration tool

The orchestrator still plans, checks and reports. For each task it writes the worker spec as a
ready-to-paste prompt. You:

1. create the worktree/branch for the task;
2. open a new agent session there and paste the spec;
3. when the worker finishes, tell the orchestrator where the report file is;
4. open a new session in the same worktree for the reviewer, and paste the review spec;
5. relay the review report.

Slower, but the method and the files are identical, so you can switch to a tool later without
changing anything else.

## Mixing agents

Any agent can be a worker: the spec header makes it read PACT. Mixing agents is useful to race
different agents on a hard problem (where they disagree is where the difficulty is) or to use a
cheaper model for mechanical tasks. Keep orchestration and review on the agent you trust most.
