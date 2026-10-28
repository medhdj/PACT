# Multi-agent orchestration

PACT describes *what* agents must do. An orchestration tool provides the *plumbing* to run several
agents: terminals, worktrees, launching, messages, completion tracking. PACT works with or without
such a tool.

## Responsibilities

| | PACT | Orchestration tool (Orca, …) |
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

## Adapters: connecting a tool

The orchestrator role does not hard-code any tool. The project profile names one
(`Orchestration: orca`, `none`, …) and the orchestrator reads the matching adapter in
`~/pact/adapters/`:

| Adapter | For |
|---|---|
| `adapters/README.md` | The contract every adapter fulfils, and how to add one |
| `adapters/orca.md` | [Orca](https://www.onorca.dev/docs) |
| `adapters/manual.md` | No tool: you launch sessions and relay results |

An adapter answers six questions: how to **launch** a worker (new worktree, or the dev's worktree
for the reviewer), how to know it **completed** and where its report is, how a blocked worker
**asks** a question, how to **observe** in-flight work at boot, how to **clean up**, and what
**identity** to record in `STATE.md` to find the work again. When a tool lacks one capability, the
manual fallback is used for that capability only.

Adapters map concepts; they do not copy a tool's commands. A tool that ships its own guide (Orca:
`orca skills get orchestration`) is loaded first, so tool updates rarely require a PACT change.

### Orca

[Orca](https://www.onorca.dev/docs) is a desktop environment for running coding agents in parallel
worktrees. Its orchestration feature provides Runs, Tasks, Dispatches, an inbox, `worker_done`
messages, blocking questions and decision gates. See `~/pact/adapters/orca.md` for the mapping.

Practical notes:

- The orchestrator must run in an Orca session, terminal or chat. Check with `orca status --json`:
  orchestration available and a `caller.orcaSessionId`.
- Git does not allow the same branch checked out in two worktrees. The reviewer does not need its
  own worktree: it runs in a new session in the dev's worktree. Separation comes from the fresh
  session, not from a separate folder.
- Parallel worktrees each run their own builds; plan the machine's capacity (`Max parallel workers`
  in the profile).
- If a worker's state is uncertain, the orchestrator follows Orca's recovery rules and never
  relaunches blindly.

### Another tool

Copy `adapters/manual.md` to `adapters/<tool>.md`, fill one row per capability from the tool's
documentation, set `Orchestration: <tool>` in the profile, and test with a single-task wave.

## Without an orchestration tool

The orchestrator still plans, checks and reports (`adapters/manual.md`). For each task it writes the
worker spec as a ready-to-paste prompt. You:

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
