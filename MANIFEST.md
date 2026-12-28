# PACT — Manifest

**Plan → Act → Check → Trace.** A framework for building software with AI agents, independent of
the agent (Claude Code, Codex, Cursor, …), the orchestration tool (Orca or none) and the project.
It has two parts: the **method** (this page, `CORE.md` and the roles: what must happen) and the
**tooling** that enforces it where an agent allows (`bin/`: install, permissions, commit guard,
cost measurement).

## 1. Why

Agents write code fast. The bottlenecks move to: the quality of what agents are told, the quality of
what humans review, and knowledge that silently degrades in long conversations. PACT answers with
three ideas:

- **Agents are disposable, knowledge is durable.** Knowledge lives in files any fresh agent can read.
- **Verification beats inspection.** Agents prove their work; humans read evidence and decide.
- **Humans spend attention where risk is.** Plans, risky code, and final ownership.

## 2. Principles (and where they come from)

| # | Principle | Inspired by |
|---|---|---|
| 1 | Memory lives in files, not in the conversation | Anthropic (context engineering, long-running harnesses), Manus, OpenAI |
| 2 | A short map, not an encyclopedia: the entry file points to deeper docs | OpenAI (`AGENTS.md` as a table of contents) |
| 3 | The agent restates its goal: the state file is rewritten as work progresses | Manus (`todo.md` recitation) |
| 4 | Failures stay visible: tried / failed / why | Manus |
| 5 | A plan is approved before code is written | OpenAI (execution plans), spec-driven development |
| 6 | Prove, don't claim | Anthropic (verification), Claude Code team |
| 7 | Review with a fresh context, filtered for signal, capped in rounds | Anthropic (code review at Anthropic) |
| 7b | The maker never checks its own work; specialized verifiers (conformity, review) | Maker-checker principle; Anthropic (multi-agent review) |
| 8 | Parallelize only independent work; one writer per task | Anthropic (multi-agent research), Cognition |
| 9 | One task = one isolated environment = one change set | Codex, Copilot coding agent, Jules |
| 10 | Disposable agents: one orchestrator per chantier, closed at the end | Industry consensus |
| 11 | Distill knowledge at the end of work, garden it periodically | OpenAI (doc gardening) |
| 12 | Human approval scales with risk; a human owns every change | Anthropic |
| 13 | Measure: review rounds, reverts, human time | Anthropic |

## 3. The three layers

```
METHOD   (~/pact)                       generic, shareable, agent-agnostic
  CORE.md, MANIFEST.md, roles/, templates/, bin/pact
        ↓ specialized by
PROJECT  (<repo main checkout>/.pact/)  one per codebase, lives with the project
  PROFILE.md       stack, proof commands, module map, hot files, risk zones, conventions, git rules
  knowledge/       durable, curated: decisions, pitfalls, architecture notes
  chantiers/<c>/   STATE.md, HANDOFF.md, TASKS.md, specs/, reports/, RETRO.md  — one folder per chantier
        ↓ executed as
WORK     worktrees / branches / sessions   disposable
```

**Precedence:** explicit human instruction > project PROFILE > CORE/MANIFEST > agent defaults.
The method says *what* must happen ("prove with tests"); the profile says *how* on this project
(`./gradlew :feature-login:testDebugUnitTest`).

Project data lives with the project, in `.pact/` at the root of the repository's main checkout.
Agents always resolve `.pact/` through the main checkout, so every worktree shares the same folder.
Whether `.pact/` is committed is the project's decision, recorded in its PROFILE; PACT never changes
a project's git configuration.

### Work artifacts
What an agent creates for a task is removed by its owner when its moment comes, without asking:

| Artifact | Removed when | By |
|---|---|---|
| Dev worktree and branch | the change is merged (review fixes may come until then) | the orchestrator; in feature and bugfix, the human who created it |
| External review worktree and its local refs | the review summary is written | the reviewer (a re-review starts again from the current head) |
| Worker and verifier sessions | the task is committed | the orchestrator, through the adapter |
| Temporary files, and a worktree a study needed | before the agent reports | the agent that created them |

Before removing: it is yours (your STATE, spec or report names it); nothing is lost (no modified or untracked file,
and every commit exists elsewhere: for a merged change, the forge shows it merged and the local head equals the
merged head, since a squash merge breaks ancestry checks); nothing is forced past a failed check. Record the removal
in STATE. A failed check or an unclear owner: leave it and say so in the report. A PROFILE that says `Cleanup: ask`
gets one question listing the batch instead. Remote branches and what an orchestration tool owns are not the
agent's to remove. With git: `git worktree remove <path>` (refuses a dirty tree), then `git branch -D <branch>` once
the head check passed, `git update-ref -d refs/remotes/origin/pr/<n>`, `git branch -dr origin/<branch>`.

## 4. Work types and flows

| Work | Shape | Roles |
|---|---|---|
| **Project setup** | 1 session after `pact init` → `PROFILE.md` | setup |
| **Study** | 1 session → study artifact + `HANDOFF.md` | study |
| **Chantier** (epic, migration, big feature) | 1 orchestrator + waves of workers | orchestrator, dev, reviewer |
| **Small feature** (one task) | 1 worktree, 1 session | feature (+ verifiers in fresh contexts) |
| **Bug** | 1 worktree, 1 session | bugfix (+ verifiers in fresh contexts) |
| **External change** (PR, patch) | 1 session, temporary worktree | reviewer (+ conformity in a fresh context) |
| **Cross-chantier decision** | 1 short-lived session | lead |
| **Session too long / compacted** | extract knowledge, then restart fresh | handoff |

### Chantier flow
```
Study ─▶ HANDOFF.md ─▶ Orchestrator boot (reads STATE/HANDOFF, checks freshness) ─▶ human check
  ─▶ Plan (tasks + deps + waves) ─▶ HUMAN GATE
  ─▶ per task: Dev (evidence) ─▶ Verifier(s) by risk (fresh) ─▶ one merged fix list ─▶ HUMAN GATE
  ─▶ end: RETRO.md ─▶ distilled into knowledge/ (human-reviewed) ─▶ orchestrator closed
```

### Bug flow
```
Reproduce with a failing test (show it fail) ─▶ smallest fix (show it pass + suite green)
  ─▶ Verifier(s) by risk (fresh contexts) ─▶ HUMAN GATE
```

### Three levels of verification, everywhere
1. **Conformity** (fresh context): does the change do what was asked; is the evidence real (proofs
   re-run, never trusted from the author).
2. **Review** (fresh context): is the code correct. One fresh verifier does both; a sensitive change
   adds an independent reviewer (`roles/verification.md`).
3. **Human gate**, by risk.

The author never verifies its own work, and receives one merged list of fixes. Verifiers get paths,
not summaries, and their verdicts reach the human verbatim.

## 5. Rules of the game

**Plans.** Every task in a plan states: Target, Change, Constraints (do-not-touch), Ownership,
Observable acceptance (exact commands). Real dependencies only.

**Parallelism.** Start with waves of 1–2 workers, within the PROFILE's limit. The PROFILE's hot files are
respected. Shared resources (ports, local DB, emulator, build daemons) are planned.

**Convergence.** Max 3 rounds on the merged fix list before escalating to the human. After the first review,
re-review only the new diff. Fix the *class* of a problem, not one instance. Never repeat a finding.

**Review signal.** Findings need file:line evidence and a concrete failure scenario. No style nits
(linters do that). Tags: Important / Nit / Pre-existing. Every finding is fixed or answered with a reason.

**Lean contexts.** Every agent pays for its context on every call. Workers and verifiers get only
the tools their role needs; a check that follows a checklist (conformity) may run on a lighter model.
Agents pass paths, never summaries, and keep command output to what proves something. An
orchestrator hands off to a fresh session past the PROFILE's session reminder.

**Human gates by risk** (the PROFILE lists risk zones):

| Risk | Examples | Agent verification | Human |
|---|---|---|---|
| Low | docs, copy, tests only, flagged additive code | one verifier | checks evidence, approves |
| Normal | ordinary product code | one verifier | reads the diff and findings |
| Sensitive | auth, payment, data, security, CI, release, migrations of persisted data | one verifier + an independent reviewer | reads line by line; a second human once in team mode |

An agent's approval never replaces a human's. The human who launched the work owns the outcome.

**Git.** Agents never push. Commits only with human approval, on the task branch. PACT/agent files
are never committed unless the PROFILE says the project adopted them.

**Shared tools.** Ticketing, wiki, observability, remote config, chat: agents read them; every write
waits for the human's approval of that action or batch, and published text is shown before it is
sent. The PROFILE lists each project's tools and exceptions. Grant agents the narrowest access
(read-only first).

## 6. Knowledge lifecycle

1. **Capture** during work: STATE.md (current truth), failures included; a lasting project rule the human
   states goes to the PROFILE or `knowledge/` right away (proposed, human approves).
2. **Distill** at the end of a chantier: RETRO.md lists candidate knowledge; the human approves what
   enters `knowledge/` (decisions, pitfalls, conventions, module notes). Not a copy of STATE.md.
3. **Garden** periodically: a lead session checks `knowledge/` against the code, removes stale
   entries, merges duplicates, keeps PROFILE.md short.

Quality test: **a fresh agent can resume any chantier in two minutes from the files alone.**
If it cannot, fix the files, not the prompt.

## 7. Metrics (keep it light)

Per chantier, in RETRO.md: tasks done, average review rounds, escalations, reverts/bugs found later,
and estimated human time. COST.md gives tokens and cost by task and role (`pact metrics`, read from
the agents' logs, never estimated by an agent). The goal is less human time per change without more
reverts, at a cost the verification earns. See `docs/metrics.md`.

## 8. Adoption path

1. **Solo, local**: `.pact/` kept out of the project's git; nothing committed in team repos.
2. **Pilot**: one project commits its `.pact/` (profile, knowledge), reviewed by the team.
3. **Team**: PR template (Testing / Risk / How to revert), CI-required checks, AI review on PRs,
   CODEOWNERS for risk zones, approval tiers.
