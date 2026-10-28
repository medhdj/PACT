# Reference

## Directory layout

```
~/pact/                         method repository
├── CORE.md                     always-on rules (loaded by every agent)
├── MANIFEST.md                 the full method, compact
├── README.md                   entry point
├── docs/                       this documentation
├── roles/                      role playbooks
│   ├── study.md  orchestrator.md  dev.md  conformity.md  reviewer.md  reviewer-external.md
│   ├── verification.md         procedure: conformity ∥ reviewer when there is no orchestrator
│   └── feature.md bugfix.md lead.md handoff.md
├── adapters/                   orchestration tools: contract, orca.md, manual.md
├── templates/                  copied by `pact init` and `pact new-chantier`
│   ├── PROFILE.md STATE.md HANDOFF.md TASKS.md RETRO.md
│   └── knowledge/ decisions.md pitfalls.md review.md
└── bin/pact                    helper CLI

<project main checkout>/.pact/  project layer (committed or local: the project decides)
├── PROFILE.md
├── knowledge/
├── chantiers/<chantier>/
│   ├── STATE.md  TASKS.md  HANDOFF.md  STUDY.md  RETRO.md
│   └── reports/<task>-<role>.md          dev, conformity, reviewer
├── tickets/<ticket>/                     feature and bugfix
│   └── SPEC.md  conformity.md  review.md
└── reviews/<pr-or-patch>/                external review
    └── INTENT.md  conformity.md  review.md  SUMMARY.md
```

## Files

| File | Owner (writes) | Readers | Purpose |
|---|---|---|---|
| `CORE.md` | Method maintainer | Every agent, every session | The rules that always apply; how to find the project profile |
| `MANIFEST.md` | Method maintainer | Humans, agents on demand | The full method on one page |
| `roles/<role>.md` | Method maintainer | The agent playing the role | Step-by-step playbook |
| `adapters/<tool>.md` | Method maintainer | The orchestrator | How to drive one orchestration tool (see `adapters/README.md`) |
| `PROFILE.md` | Human (agent drafts) | Every agent on the project | Stack, proof commands, module map, hot files, risk zones, conventions, git rules |
| `knowledge/*.md` | Human approves; lead and retros propose | Agents as needed | Durable decisions, pitfalls, review rules |
| `STATE.md` | Orchestrator / handoff | Orchestrator, lead, human | Current truth of a chantier |
| `TASKS.md` | Orchestrator | Orchestrator, human | Task specs, dependencies, waves, status |
| `HANDOFF.md` | Study / handoff | Executor of the chantier | Everything needed to execute without the study conversation |
| `RETRO.md` | Orchestrator | Human, lead | Metrics and candidate knowledge at the end of a chantier |
| `reports/*.md` | Workers | Orchestrator, human | Evidence of each task and review |

### PROFILE.md fields

| Field | Description |
|---|---|
| `mode:` | `solo-local` (nothing committed in the repo), `pilot`, `team` |
| Stack | Languages, frameworks, build system, versions |
| Proof commands | Exact commands for setup, build, tests (all / per module), lint, e2e |
| Module map | Modules and responsibilities (or a link to `knowledge/`) |
| Hot files | Paths never edited by two tasks in parallel |
| Risk zones | Paths requiring line-by-line human review |
| Conventions | Architecture, naming, testing style |
| Environment & parallelism | Max parallel workers; shared resources (ports, DB, emulator) |
| Git rules for agents | Base branch, branch naming, commit/push rules, whether `.pact/` is committed, files agents never commit |
| Tooling | Orchestration tool, ticketing, review rules location |
| Knowledge index | Links to `knowledge/` files |

### STATE.md sections

Sources · Goal · Scope (in/out) · Decisions (with why and rejected options) · Progress (done with
evidence and commits / in progress / remaining) · Failures & dead ends · Risks · Open questions ·
Unwritten knowledge (verified/unverified) · Last updated · Status.

### Task spec fields

| Field | Description |
|---|---|
| Target | Files, modules or components in scope |
| Change | The concrete result |
| Constraints | Invariants and do-not-touch boundaries |
| Ownership | What this worker may edit |
| Acceptance | Exact commands or observable evidence proving completion |

## Roles

| Role | Command (Claude Code) | Input | Output | Edits code |
|---|---|---|---|---|
| study | `/pact-study <topic>` | A question | Study + `HANDOFF.md` | No |
| orchestrator | `/pact-orchestrator <chantier>` | Chantier folder | `TASKS.md`, `STATE.md`, `RETRO.md`, reports | No |
| dev | `/pact-dev <spec>` | A task spec | Code + report | Yes |
| conformity | `/pact-conformity <spec path>` | Spec file + worktree + base | Verdict per criterion, scope, re-run proofs | No |
| reviewer | `/pact-reviewer <what>` | A diff + intent, or a PR URL / patch file (see `reviewer-external.md`) | Findings report (external: `.pact/reviews/<name>/`, draft comments) | No |
| feature | `/pact-feature <ticket>` | A small feature ticket | Mini-spec, code + tests, report | Yes |
| bugfix | `/pact-bugfix <bug>` | A bug | Failing test, fix, report | Yes |
| lead | `/pact-lead <question>` | Profile, knowledge, open states | Recommendations, gardening | No |
| handoff | `/pact-handoff <chantier>` | A long session | `STATE.md` (+ draft `TASKS.md`) | No |

## CLI: `pact`

| Command | Description |
|---|---|
| `pact install [--claude] [--codex]` | Connect PACT to every detected agent, or only to the ones given |
| `pact uninstall` | Remove the agent connections (keeps `~/pact`) |
| `pact init` | In a repository: create `.pact/` in its main checkout from the templates (no git changes) |
| `pact new-chantier <chantier>` | In a repository: create `.pact/chantiers/<chantier>/` with `STATE.md` and `reports/` |
| `pact link` | Write an `AGENTS.md` pointing to CORE in the current worktree (for other agents) |
| `pact doctor` | Show which agents are connected and the current repository's PACT folder |

Environment variable: `PACT_HOME` (default `~/pact`) changes where the CLI looks. Note that `CORE.md`
and the roles reference `~/pact` directly, so keep PACT there for normal use.

## Default limits

| Limit | Default | Where to change |
|---|---|---|
| Parallel workers | First wave 1–2, then 3 | Profile: `Max parallel workers` |
| Rounds on the merged fix list before escalation | 3 | `roles/orchestrator.md`, `roles/verification.md` |
| Review rounds before "reconsider the approach" | 3 | `roles/reviewer.md` |
| Nits per review | 3 | `roles/reviewer.md`, `knowledge/review.md` |
| Profile length | One screen | — |
