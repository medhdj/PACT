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
| **Act** | One agent implements one task in an isolated worktree on its own branch. |
| **Check** | The agent proves its work; a fresh agent reviews it; a human decides. |
| **Trace** | Decisions, progress and failures are written to files that survive the session. |

## Principles

The principles, each with its source in what agent builders publish about their own
practice: [Manifest, section 2](../MANIFEST.md#2-principles-and-where-they-come-from).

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
| **setup** | Fill the project profile after `pact init`; the human reads it | No |
| **study** | Investigate a question, compare options, recommend, hand off | No |
| **orchestrator** | Run a chantier: plan, launch workers, merge verifier reports, report | No |
| **dev** | Implement one task with proof | Yes |
| **conformity** | Check a change against its spec (criteria, scope) and re-run its proofs, fresh context | No |
| **reviewer** | Review a diff with fresh context; as the main verifier, also checks conformity and re-runs the proofs; also PRs and patches from others | No |
| **feature** | Deliver one small feature ticket: approved mini-spec, code with tests, review | Yes |
| **bugfix** | Fix one bug: failing test first, smallest fix, review | Yes |
| **lead** | Short-lived project-wide view; knowledge gardening | No |
| **handoff** | Extract a long session's knowledge into files before replacing it | No |

Each role is a file in `~/pact/roles/`. In Claude Code they are also available as commands
(`/pact-orchestrator`, `/pact-bugfix`, …). Any agent can follow a role by being told to read its file.

## Human gates and risk

The human reads according to risk (low, normal, sensitive; the PROFILE lists the risk zones), and
owns the outcome: [Manifest, section 5](../MANIFEST.md#5-rules-of-the-game), *Human gates by risk*.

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
