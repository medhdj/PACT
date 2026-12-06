# PACT documentation

**PACT — Plan → Act → Check → Trace** is a framework for building software with AI coding
agents (Claude Code, Codex, Cursor, …). Its method defines who does what, how work is verified, where
knowledge is kept, and when a human decides. It is independent of the agent, of the tool used to run
several agents, and of the project.

PACT is made of plain Markdown files (the method) and a small helper (the tooling). Agents read the
files; nothing runs in the background. For Claude Code and Codex, the helper also installs
permission settings and a commit guard that checks agent commits.

## Read in this order

| # | Document | You will learn |
|---|---|---|
| 1 | [Concepts](concepts.md) | The problem PACT solves, its principles, the three layers, the roles |
| 2 | [Getting started](getting-started.md) | Installing PACT on a machine, including a new machine |
| 3 | [Setting up a project](project-setup.md) | Creating and filling a project profile and knowledge base |
| 4 | [Workflows](workflows.md) | Step-by-step: study, chantier, bug fix, review, lead, handoff |
| 5 | [Multi-agent orchestration](orchestration.md) | Running workers in parallel, with Orca or by hand |
|   | [Permissions and the commit guard](permissions.md) | Fewer prompts, hard limits on push and secrets, guarded agent commits |
|   | [What PACT promises](promises.md) | The same guarantees with Claude Code and Codex, how each keeps them, and the gaps |
|   | [Measuring cost](metrics.md) | Token use and cost per task and role, and how to compare with and without PACT |
| 6 | [Migration guide](migration.md) | Adopting PACT on existing projects, agent files and work in progress |
|   | [Worked example: adopting PACT](example-adoption.md) | An invented project adopting PACT end to end: findings, surprises, lessons |
|   | [Auditing PACT](audit-prompt.md) | A prompt any agent can run to review PACT independently |
| 7 | [Reference](reference.md) | Every file, template, role and CLI command |
| 8 | [FAQ & troubleshooting](faq.md) | Common questions and problems |

## PACT in one minute

- **Agents are disposable, knowledge is durable.** Agents start fresh and read what they need from
  files. Nothing important lives only in a chat history.
- **Prove, don't claim.** A task is done when the agent shows the output of the tests, build or lint
  that prove it.
- **Fresh eyes review.** Code is reviewed by an agent that did not write it, then by a human.
- **Humans decide where it matters.** Humans approve plans and changes; the depth of human
  review depends on the risk of the change.
- **One method, many projects.** A generic method layer is specialized by a short per-project
  profile (commands, modules, risky areas).

## Glossary

| Term | Meaning |
|---|---|
| **Agent** | An AI coding assistant running in a terminal or IDE (Claude Code, Codex, …). |
| **Session** | One conversation with an agent. Sessions are disposable. |
| **Role** | A playbook an agent follows for one kind of work: setup, study, orchestrator, dev, conformity, reviewer, feature, bugfix, lead, handoff. |
| **Project** | A codebase. Its PACT files live in a `.pact/` folder at its root: profile, knowledge, chantiers. |
| **Profile** | `PROFILE.md`: the one-page description of a project an agent needs to work on it. |
| **Knowledge** | Durable, human-approved facts about a project: decisions, pitfalls, review rules. |
| **Chantier** | A body of work larger than one task: an epic, a migration, a big feature. Has its own folder and state file. |
| **State file** | `STATE.md`: the current truth of a chantier. The orchestrator's memory. |
| **Task** | One unit of work done by one worker, in one worktree on its own branch, with verifiable acceptance criteria. |
| **Worker** | An agent session executing one task (dev) or verifying it (conformity, reviewer). |
| **Orchestrator** | The agent session that plans a chantier, launches workers, checks their results and reports to the human. |
| **Worktree** | A git feature: several checkouts of the same repository in different folders, one branch each. |
| **Hot file** | A file many tasks tend to touch (build config, manifest, navigation graph…). Never edited by two tasks at once. |
| **Risk zone** | Code where mistakes are costly (auth, payment, data, CI…). Requires closer human review. |
| **Gate** | A point where work stops until a human decides. |
| **Commit guard** | A hook installed by PACT for Claude Code and Codex that checks each agent commit against the profile's git rules. |
