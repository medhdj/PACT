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
           ├─▶ launches, in parallel, in the dev's worktree (fresh sessions, paths only):
           │     CONFORMITY worker: criteria, scope, re-runs the proofs (the only one that builds)
           │     REVIEWER worker:   bugs, regressions, security (read-only, runs nothing)
           │◀── two reports
           │
           ├─ reads diff --stat + reports (full diff if risk zone, hot file or not conform)
           ├─ triage → ONE merged fix list → the SAME dev worker → re-verify the new diff
           │     (max 3 rounds; a conformity ↔ reviewer conflict goes to the human)
           │
           ├─ human gate (approve commit)
           └─ STATE.md updated
```

## The PACT task spec

Each task has one self-contained spec, `specs/<task>.md` in the chantier folder (from
`templates/SPEC.md`): the dev and both verifiers read the same file. Each worker's launch prompt names
its role file, the spec's absolute path and its report file, because a worker may be any agent,
configured or not:

```
PACT: read ~/pact/CORE.md only if its text (heading "PACT — Core rules") is not already in your context, then the project PROFILE, then ~/pact/roles/dev.md and follow them.
Spec: /work/my-app/.pact/chantiers/checkout-redesign/specs/T3.md
Report file: /work/my-app/.pact/chantiers/checkout-redesign/reports/T3-dev.md
```

The spec (`specs/T3.md`):

```
PACT: read ~/pact/CORE.md only if its text (heading "PACT — Core rules") is not already in your context, then the project PROFILE, then the role file your launch prompt names, and follow them.

Task T3 — Move cart totals to the new pricing module
- Target: feature-checkout/src/main/.../CartTotals.kt, core-pricing/…
- Change: CartTotals delegates to core-pricing's PriceCalculator; rounding rules kept identical.
- Constraints: no change to the public CheckoutRepository API; do not touch gradle/libs.versions.toml.
- Ownership: feature-checkout/**, core-pricing/src/**/totals/**
- Relevant knowledge: none
- Acceptance: ./gradlew :feature-checkout:testDebugUnitTest :core-pricing:testDebugUnitTest green;
  new test CartTotalsParityTest proves old and new totals match on the same carts.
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
- Git does not allow the same branch checked out in two worktrees. The verifiers (conformity and
  reviewer) do not need their own worktree: they run in new sessions in the dev's worktree. Separation comes from the fresh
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
spec to `specs/<task>.md` and gives ready-to-paste prompts (role, spec path, base, worktree, report
file). You:

1. create a worktree on its own branch for the task;
2. open a new agent session there and paste the dev prompt;
3. when the worker finishes, tell the orchestrator where the report file is;
4. open new sessions in the same worktree for the conformity verifier and the reviewer, and paste
   their prompts (one after the other if their builds would collide);
5. relay both reports.

Slower, but the method and the files are identical, so you can switch to a tool later without
changing anything else.

## Mixing agents

Any agent can be a worker: the spec header makes it read PACT. Mixing agents is useful to race
different agents on a hard problem (where they disagree is where the difficulty is) or to use a
cheaper model for mechanical tasks. Keep orchestration and review on the agent you trust most.
