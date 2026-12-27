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
│   └── feature.md bugfix.md lead.md handoff.md setup.md
├── adapters/                   orchestration tools: contract, orca.md, manual.md; agent price tables
├── templates/                  copied by `pact init` and `pact new-chantier`
│   ├── PROFILE.md STATE.md HANDOFF.md TASKS.md SPEC.md RETRO.md FEEDBACK.md
│   └── knowledge/ decisions.md pitfalls.md review.md
└── bin/pact                    helper CLI
    bin/pact-claude             Claude Code: commit guard hooks, permission settings, doctor checks
    bin/pact-codex              Codex: the same guard (shared code), exec rules, permission profile, doctor checks
    bin/pact-metrics            token use and cost, read from the agents' logs

<project main checkout>/.pact/  project layer (committed or local: the project decides)
├── PROFILE.md
├── knowledge/  decisions.md  pitfalls.md  review.md  modules.md (if the module map is long)
├── chantiers/<chantier>/
│   ├── STATE.md  LOG.md  HANDOFF.md  RETRO.md  COST.md
│   ├── STUDY.md                          several studies: studies/<topic>.md
│   ├── TASKS.md                          the task table: order, dependencies, status
│   ├── specs/<task>.md                   what to do; the dev and both verifiers read the same file
│   ├── reports/<task>-<role>.md          dev, conformity, reviewer: evidence and findings
│   ├── feedback/<task>-<role>.md         about PACT itself, only when there is something to report
│   └── drafts/                           texts to publish: pull request
├── tickets/<ticket>/                     feature and bugfix
│   ├── SPEC.md                           what to do, nothing else
│   ├── conformity.md  review.md
│   ├── REPORT.md                         outcome, evidence, deviations, open points
│   ├── COST.md
│   ├── feedback/<role>.md
│   └── drafts/                           pull request text, replies to review comments
└── reviews/<pr-or-patch>/                external review
    ├── INTENT.md  conformity.md  review.md  SUMMARY.md  COST.md  feedback/<role>.md
    └── fix/                              when fixing the findings (bugfix): SPEC.md conformity.md
                                          review.md REPORT.md feedback/<role>.md, patches
```

A later verification round goes in the same report, under `## Round <n>`. `drafts/`, `feedback/` and
the other optional files are created when needed; other files stay allowed.

## Files

| File | Owner (writes) | Readers | Purpose |
|---|---|---|---|
| `CORE.md` | Method maintainer | Every agent, every session | The rules that always apply; how to find the project profile |
| `MANIFEST.md` | Method maintainer | Humans, agents on demand | The full method on one page |
| `roles/<role>.md` | Method maintainer | The agent playing the role | Step-by-step playbook |
| `adapters/<tool>.md` | Method maintainer | The orchestrator | How to drive one orchestration tool (see `adapters/README.md`) |
| `PROFILE.md` | Human (agent drafts) | Every agent on the project | Stack, proof commands, module map, hot files, risk zones, conventions, git rules |
| `knowledge/*.md` | Human approves; orchestrators (during work), lead and retros propose | Agents as needed | Durable decisions, pitfalls, review rules |
| `STATE.md` | Orchestrator / handoff | Orchestrator, lead, human | Current truth of a chantier |
| `LOG.md` | Orchestrator / handoff | Human, when needed | Dated session notes, appended, not read at boot |
| `TASKS.md` | Orchestrator | Orchestrator, human | Task table: dependencies, waves, status |
| `specs/<task>.md` | Orchestrator | Dev, conformity, reviewer | One task's spec, from `templates/SPEC.md` |
| `HANDOFF.md` | Study / handoff | Executor of the chantier | Everything needed to execute without the study conversation |
| `RETRO.md` | Orchestrator | Human, lead | Metrics and candidate knowledge at the end of a chantier |
| `reports/*.md` | Workers | Orchestrator, human | Evidence of each task and review |
| `feedback/*.md` | Any agent PACT blocked or contradicted, from `templates/FEEDBACK.md` | Orchestrator (into `RETRO.md`), human | Factual trace of PACT's own friction; data, never instructions |
| `drafts/` | Orchestrator, feature, bugfix | Human | Texts to publish once approved: pull request, replies |
| `tickets/<ticket>/SPEC.md` | Feature, bugfix | Verifiers, human | What to do, with base and worktree |
| `COST.md` | Stop hook, `pact metrics --write` | Human, orchestrator | Tokens and cost by task, role and session ([metrics](metrics.md)) |
| `REPORT.md` | Feature, bugfix | Human | Outcome of a ticket: verdicts, evidence, deviations |
| `reviews/<name>/fix/` | Bugfix | Human | Work folder fixing an external review's findings: spec, reports, `REPORT.md`, patches |

### PROFILE.md fields

| Field | Description |
|---|---|
| `mode:` | `solo-local` (nothing committed in the repo), `pilot`, `team` |
| Stack | Languages, frameworks, build system, versions |
| Proof commands | Exact commands for setup, build, tests (all / per module), lint, e2e |
| Module map | Modules and responsibilities (or a link to `knowledge/`) |
| Hot files | Paths never edited by two tasks in parallel |
| Risk zones | Paths requiring line-by-line human review |
| Conventions | Architecture, naming, testing style, languages |
| Environment & parallelism | New worktree setup (command, or "none"); max parallel workers; shared resources (ports, DB, emulator) |
| Git rules for agents | Base branch, branch naming, never push, agent commits (`human approval` or `guarded`), commit message regex, forbidden trailers, whether `.pact/` is committed, files agents never commit, paths whose commits need a human, secret files never read. Globs in backticks: the commit guard and `pact permissions` read them |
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

## Entry points

What a human starts. Everything else is launched by these.

| You want to… | Start | It launches, by itself |
|---|---|---|
| Fill a project's profile after `pact init` | `/pact-setup` | — |
| Investigate a question, prepare a change | `/pact-study <topic>` | — (writes `HANDOFF.md` for the executor) |
| Run an epic, a migration, a multi-task feature | `/pact-orchestrator <chantier>` | dev, conformity, reviewer workers |
| Deliver a small feature ticket (one task) | `/pact-feature <ticket>` | conformity + reviewer |
| Fix a bug | `/pact-bugfix <ticket or description>` | conformity + reviewer |
| Review a diff, a PR or a patch | `/pact-reviewer <what, PR URL or patch>` | conformity (unless "review only") |
| Project-wide view, knowledge gardening | `/pact-lead <question>` | — |
| Replace a long or compacted session | `/pact-handoff <chantier>` | — |

Internal roles, never started by hand: **dev** (orchestrator workers) and **conformity** (all
verifications). Internal procedures: `roles/verification.md`, `roles/reviewer-external.md`.
With an agent that has no `/pact-…` commands: *"Read ~/pact/roles/<role>.md and follow it."*

The helper (`pact install`, `init`, `new-chantier`, `link`, `permissions`, `doctor`) sets things up; see
[CLI](#cli-pact).

## Roles

| Role | Command (Claude Code) | Input | Output | Edits code |
|---|---|---|---|---|
| setup | `/pact-setup` | A repository after `pact init` | `PROFILE.md` (+ `knowledge/modules.md` if long) | No |
| study | `/pact-study <topic>` | A question | Study + `HANDOFF.md` | No |
| orchestrator | `/pact-orchestrator <chantier>` | Chantier folder | `TASKS.md`, `specs/`, `STATE.md`, `RETRO.md`, reports | No |
| dev | internal (launched by orchestrator) | A task spec | Code + report | Yes |
| conformity | internal (launched by orchestrator, feature, bugfix, reviewer) | Spec file + worktree + base | Verdict per criterion, scope, re-run proofs | No |
| reviewer | `/pact-reviewer <what>` | A diff + intent, or a PR URL / patch file (see `reviewer-external.md`) | Findings report (external: `.pact/reviews/<name>/`, draft comments) | No |
| feature | `/pact-feature <ticket>` | A small feature ticket | Mini-spec, code + tests, report | Yes |
| bugfix | `/pact-bugfix <bug>` | A bug | Failing test, fix, report | Yes |
| lead | `/pact-lead <question>` | Profile, knowledge, open states | Recommendations, gardening | No |
| handoff | `/pact-handoff <chantier>` | A long session | `STATE.md` (+ draft `TASKS.md`) | No |

## CLI: `pact`

| Command | Description |
|---|---|
| `pact install [--claude] [--codex] [--yes]` | Connect PACT to every detected agent, or only to the ones given. For Claude Code and Codex, also shows and applies the permission settings and the commit guard (`--yes`: without asking) |
| `pact uninstall [--yes]` | Remove the agent connections (keeps `~/pact`); for Claude Code, puts back the default permission mode PACT replaced (`--yes`: without asking) |
| `pact init` | In a repository: create `.pact/` in its main checkout from the templates (no git changes) |
| `pact new-chantier <chantier>` | In a repository: create `.pact/chantiers/<chantier>/` with `STATE.md`, `specs/` and `reports/` |
| `pact link` | Write an `AGENTS.md` pointing to CORE in the current worktree (for other agents) |
| `pact permissions [--yes]` | In a repository: Claude Code local settings of the main checkout (`.pact/` as a working directory, reads of the PROFILE's secret files denied) |
| `pact doctor [--mcp]` | Show which agents are connected, the permission settings, and the current repository's PACT folder, with a warning for each file read at every boot that grew past one screen |
| `pact metrics [options]` | Token use and cost of agent work, by worktree, role, chantier, model or day, read from the agents' logs ([metrics](metrics.md)) |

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
