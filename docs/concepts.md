# Concepts

## The problem

AI agents write code quickly. When they do most of the writing, the hard parts of software
delivery move elsewhere:

1. **Knowledge decays inside long conversations.** As a session grows, the agent uses its context
   less reliably, and automatic summarization ("compaction") silently drops or distorts details.
   An agent that "remembers everything" ends up deciding on approximate memories.
2. **Agents claim success.** Without proof, "it's done" is a guess.
3. **An agent reviewing its own work confirms its own reasoning.**
4. **Parallel agents conflict.** Several agents writing on the same thing make contradictory
   decisions and collide on the same files.
5. **Human attention becomes the bottleneck.** Humans cannot read everything; they must read what
   matters.

PACT addresses each of these with a small set of rules, roles and files.

## The name

**Plan → Act → Check → Trace** are the four beats of every piece of work:

| Beat | Meaning |
|---|---|
| **Plan** | Write down what will be done and how it will be proven; a human approves non-trivial plans. |
| **Act** | One agent implements one task in an isolated branch/worktree. |
| **Check** | The agent proves its work; a fresh agent reviews it; a human decides. |
| **Trace** | Decisions, progress and failures are written to files that survive the session. |

## Principles

| # | Principle | In practice |
|---|---|---|
| 1 | Memory lives in files, not in the conversation | Chantiers have a `STATE.md`; projects have a `.pact/knowledge/` folder. |
| 2 | A short map, not an encyclopedia | `PROFILE.md` fits on one screen and links to details. |
| 3 | Restate the goal as you go | The orchestrator rewrites `STATE.md` after every task. |
| 4 | Keep failures visible | `STATE.md` records what was tried, why it failed, what replaced it. |
| 5 | Plan before code | Non-trivial work starts with a plan a human approves. |
| 6 | Prove, don't claim | Done = proof commands run, output shown. |
| 7 | Review with fresh context, filtered, capped | A reviewer that did not write the code; no style nits; max 3 rounds. |
| 7b | The maker never checks its own work | Two independent verifiers on every change: conformity (did it do what was asked, are the proofs real) and review (is the code correct), then the human. |
| 8 | Parallelize only independent work | One writer per task; tasks sharing hot files run one after another. |
| 9 | One task = one isolated environment | One branch/worktree and one session per task. |
| 10 | Disposable agents | One orchestrator per chantier, retired at the end. |
| 11 | Distill and garden knowledge | End-of-chantier retro feeds `knowledge/`; stale entries get removed. |
| 12 | Human approval scales with risk | Light check for low risk, line-by-line for risk zones. |
| 13 | Measure | Review rounds, escalations, later bugs, human time. |

These principles converge with what agent builders publish about their own practice: memory in
files and structured notes (Anthropic, Manus), repository docs as the agent's map and written
execution plans (OpenAI), one writer per task (Cognition), one task per isolated environment
(Codex, Copilot coding agent, Jules), and fresh-context, risk-based code review (Anthropic).

## The three layers

```
┌───────────────────────────────────────────────────────────────┐
│ METHOD  ~/pact                    generic, shareable          │
│   CORE.md       always-on rules every agent loads             │
│   MANIFEST.md   the full method                               │
│   roles/        one playbook per role                         │
│   templates/    PROFILE, STATE, HANDOFF, TASKS, RETRO, …      │
└───────────────────────────────┬───────────────────────────────┘
                                │ specialized by
┌───────────────────────────────▼───────────────────────────────┐
│ PROJECT  <repo>/.pact/                 one per codebase       │
│   PROFILE.md    commands, modules, hot files, risk zones, …   │
│   knowledge/    durable, human-approved facts                 │
│   chantiers/    one folder per chantier (STATE, TASKS, …)     │
└───────────────────────────────┬───────────────────────────────┘
                                │ executed as
┌───────────────────────────────▼───────────────────────────────┐
│ WORK     branches, worktrees, agent sessions     disposable   │
└───────────────────────────────────────────────────────────────┘
```

**Precedence**, from strongest to weakest:

1. An explicit instruction from the human
2. The project `PROFILE.md`
3. PACT `CORE.md` / `MANIFEST.md` / roles
4. The agent's own defaults

The method says *what* must happen ("prove the change with tests"). The profile says *how* on this
project ("`./gradlew :feature-login:testDebugUnitTest`").

**Project files live with the project**, in `.pact/` at the root of the repository's main
checkout. Whether that folder is committed is the project's decision; PACT never changes a
project's git configuration (see [Setting up a project](project-setup.md)).

## How an agent finds its project

Every agent with PACT installed loads `CORE.md` at startup. Its first rule tells the agent to:

1. find the repository's main checkout through git (the parent of `git rev-parse --git-common-dir`);
2. read `<main checkout>/.pact/PROFILE.md` before doing anything else;
3. if there is none, say so and work with the generic rules.

Because the lookup goes through the main checkout, every worktree of the repository uses the same
`.pact/`, even when it is not committed.

## Roles

| Role | Purpose | Writes code? |
|---|---|---|
| **study** | Investigate a question, compare options, recommend, hand off | No |
| **orchestrator** | Run a chantier: plan, launch workers, merge verifier reports, report | No |
| **dev** | Implement one task with proof | Yes |
| **conformity** | Check a change against its spec (criteria, scope) and re-run its proofs, fresh context | No |
| **reviewer** | Review a diff with fresh context, read-only; also PRs and patches from others | No |
| **feature** | Deliver one small feature ticket: approved mini-spec, code with tests, review | Yes |
| **bugfix** | Fix one bug: failing test first, smallest fix, review | Yes |
| **lead** | Short-lived project-wide view; knowledge gardening | No |
| **handoff** | Extract a long session's knowledge into files before replacing it | No |

Each role is a file in `~/pact/roles/`. In Claude Code they are also available as commands
(`/pact-orchestrator`, `/pact-bugfix`, …). Any agent can follow a role by being told to read its file.

## Human gates and risk

| Risk | Typical changes | What the human does |
|---|---|---|
| Low | Docs, copy, tests only, additive code behind a flag | Checks the evidence, approves |
| Normal | Ordinary product code | Reads the diff and the review findings |
| Sensitive | Auth, payment, personal data, security, CI, release, persisted-data migrations | Reads line by line; in team mode, a second human reviews |

An agent's approval never replaces a human's. The human who launched a piece of work owns its
outcome. The project profile lists the risk zones.

## Knowledge lifecycle

1. **Capture** while working: `STATE.md` holds the current truth, failures included; a lasting project
   rule the human states goes to the PROFILE or `knowledge/` right away (proposed, human approves).
2. **Distill** at the end of a chantier: `RETRO.md` lists *candidate* knowledge; the human approves
   what enters `knowledge/`. It is a selection, not a copy of the state file.
3. **Garden** from time to time: a lead session checks `knowledge/` against the code, removes stale
   entries, merges duplicates and keeps the profile short.

**Quality test:** a fresh agent can resume any chantier in two minutes from the files alone. If it
cannot, improve the files.

## Adoption path

| Stage | What it looks like |
|---|---|
| **Solo, local** | `.pact/` kept out of the project's git; nothing committed in team repositories (`mode: solo-local`). |
| **Pilot** | One project commits its `.pact/` (profile, knowledge, review rules), reviewed by the team. |
| **Team** | PR template (Testing / Risk / How to revert), required CI, AI review on pull requests, code owners for risk zones, approval tiers. |
