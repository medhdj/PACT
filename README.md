<div align="center">

# PACT

**AI coding agents that prove their work.**

Agents plan and prove. Fresh agents check. You decide. Every step leaves a trace.

[![Release](https://img.shields.io/github/v/release/medhdj/PACT?label=release)](https://github.com/medhdj/PACT/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Works with any agent](https://img.shields.io/badge/works%20with-any%20coding%20agent-6b34db)](#works-with-any-agent)
[![Guardrails: Claude Code · Codex](https://img.shields.io/badge/guardrails-Claude%20Code%20·%20Codex-444)](docs/promises.md)

[Why PACT](#why-pact) · [Quick start](#quick-start) · [How it works](#how-it-works) ·
[What it looks like](#what-it-looks-like) · [Guarantees](#works-with-any-agent) · [Results](#measured-not-assumed) ·
[FAQ](#faq) · [Docs](docs/README.md)

</div>

https://github.com/user-attachments/assets/f023cc4e-93f8-41ff-9f49-0dec340cadf4

---

## Why PACT

Coding agents write code fast. What breaks is everything around the code: agents that say "done"
without running the tests, reviews by the same context that wrote the change, knowledge lost when a
long conversation is compacted, and a human who has to watch every step.

**PACT is not a prompt pack.** It is a framework for working with coding agents on real codebases:
a method in plain Markdown (rules, roles, templates) that any agent can follow, and the tooling that
enforces it on your machine.

- **Proof, not claims.** A task is done when the build, the full test suite and the lint ran and
  their output is shown. A fresh agent runs them again; it never trusts the author's output.
- **Fresh eyes on every change.** An independent verifier, in a clean context, given paths rather
  than summaries: *conformity* (did it do what was asked?) and *review* (is it correct?). A change to
  a risk zone gets a second reviewer.
- **Guardrails that hold.** Agents never push or merge, never read secret files, and every agent
  commit is checked against your project's rules.
- **Memory in files, not in the chat.** A state file per effort, written as work goes. Any fresh
  agent can pick up where the last one stopped; compaction and crashes stop hurting.
- **You decide where it matters.** You approve plans and changes; the depth of your review follows
  the risk of the change, not its size.
- **Cost you can measure.** Tokens and cost per task and per role, read from the agents' own logs,
  never estimated by the agent.

## Quick start

Requirements: macOS or Linux, `bash`, `git`, and `python3` (for the guardrails and metrics).

```bash
git clone https://github.com/medhdj/PACT.git ~/pact
echo 'export PATH="$HOME/pact/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
pact install          # connects the agents it finds; shows every change and asks first

cd ~/code/my-app
pact init             # creates .pact/; then run /pact-setup in the repository to fill .pact/PROFILE.md
pact permissions      # Claude Code: the profile's secret files unreadable, .pact/ writable without prompts
pact doctor           # checks what is installed and enforced
```

Then ask your agent:

```text
/pact-bugfix "Login crashes when the session token expires"
```

The agent finds the root cause, writes a test that fails because of the bug, fixes it, has a fresh
agent verify it, and stops for your decision. Nothing is committed or pushed behind your back.

With Codex, the same roles are `$pact-<role>`. With any other agent: *"Read ~/pact/roles/bugfix.md and
follow it."*

## How it works

```mermaid
flowchart LR
    P["<b>Plan</b><br/>spec with acceptance criteria"] -->|you approve| A["<b>Act</b><br/>one task, one branch,<br/>smallest diff, with tests"]
    A --> C["<b>Check</b><br/>fresh verifiers by risk,<br/>every proof re-run"]
    C -->|findings| A
    C -->|you decide| T["<b>Trace</b><br/>state, decisions,<br/>knowledge, cost"]
    T --> P
```

PACT has three layers:

| Layer | Where | What it holds |
|---|---|---|
| **Method** | `~/pact` | Generic rules and role playbooks, shared by all your projects |
| **Project** | `.pact/` in each repository | A one-screen profile (proof commands, hot files, risk zones, git rules) and curated knowledge |
| **Work** | branches, worktrees, sessions | Disposable: agents start fresh and read what they need from files |

The method says *what* must happen ("prove it with the tests"); the project profile says *how* on
this codebase (`./gradlew :login:test`, `pnpm test`, `cargo test`, …).

### Roles

| You want to… | Role |
|---|---|
| Fill a project's profile after `pact init` | `/pact-setup` |
| Fix a bug | `/pact-bugfix <ticket or description>` |
| Deliver a small feature | `/pact-feature <ticket or description>` |
| Review a diff, a pull request or a patch | `/pact-reviewer <what to review>` |
| Study a question before building | `/pact-study <topic>` |
| Run a larger effort with several agents in parallel | `/pact-orchestrator <name>` |
| Get a project-wide view, tidy the knowledge base | `/pact-lead <question>` |
| Hand a long session over to a fresh one | `/pact-handoff <name>` |

A larger effort (an epic, a migration) is called a *chantier*: it has its own folder and state file,
and an orchestrator plans it, dispatches workers, and checks their results. It works with an
orchestration tool such as [Orca](https://www.onorca.dev/docs), or by hand.

## What it looks like

An illustrative, shortened bugfix session:

```text
you         › /pact-bugfix "Login crashes when the session token expires"
bugfix      › Root cause: TokenStore.refresh() returns null after expiry; LoginViewModel dereferences it.
bugfix      › Reproduction: LoginViewModelTest.expiredToken_showsLogin — fails on the base branch ✗
bugfix      › Fix: 1 file, +6 −2. Reproduction passes ✓  unit suite green ✓  lint ✓
reviewer    › conform: 3/3 criteria met. Re-ran build, full unit suite and lint;
              the reproduction test fails without the fix.
              1 finding: refresh() still swallows network errors.
              Failure scenario: device offline at expiry → user stuck on a spinner.
bugfix      › Verdicts above, verbatim. Waiting for your decision; nothing committed or pushed.
```

Every step writes to files you can read: the spec, the verifiers' reports, the evidence, the cost.

## Works with any agent

PACT's method is plain Markdown: any agent that can read files can follow it. Claude Code and Codex
get first-class support today: `pact install` connects them, and their own permission settings and
hooks then *enforce* the rules instead of just stating them.

| Promise | Claude Code | Codex | Any other agent |
|---|---|---|---|
| Core rules in every session | ✓ | ✓ | ✓ with `pact link` (writes an `AGENTS.md`) |
| Every role one command away | `/pact-<role>` | `$pact-<role>` | "Read `roles/<role>.md`" |
| Agents never push or merge | enforced | enforced | instruction |
| Secret files never read | enforced | enforced | instruction |
| Agent commits follow your rules | enforced | enforced | instruction |
| Writes to shared tools wait for you | asks (MCP tools) | asks (MCP tools) | instruction |
| Verification in fresh, lean contexts | ✓ | ✓ | by hand |
| Cost per task | tokens and cost | tokens | — |

Enforcement has limits, and PACT lists them instead of hiding them:
[What PACT promises](docs/promises.md) says how each promise is kept and where it is weaker.
Enforcing the rules for another agent is tooling work; the method itself does not change.

## The default guard, in numbers

With Claude Code and Codex, the guard refuses **29** push, merge and release commands of git and four
forge CLIs, checks **8** commit commands against your PROFILE or hands them to you, and refuses reads of
**17** secret file patterns. With Claude Code, it also refuses **5** GitHub MCP tools (file pushes,
merge, branch update) and asks before MCP tools that write to a shared tool (**237** name rules).
Counted from the code, with what is not covered: [What the default guard covers](docs/promises.md#what-the-default-guard-covers).

## Measured, not assumed

PACT reads cost from the agents' logs (`pact metrics`), so changes to the method are measured
rather than argued about. One example: in a controlled comparison on three real tickets of a
large Android application, launching the verifiers as lean, restricted agents instead of ordinary
sub-agents:

- cut their start-up context from about **48k to 6–8k tokens**,
- cut the **cost of verification by 65%** and the **total cost of a ticket by 27%**,
- kept the same quality on two tickets out of three; on the third, a blind review preferred the
  heavier setup.

Three tickets show a direction, not a statistically significant result. The protocol is in
[docs/metrics.md](docs/metrics.md#running-a-controlled-comparison), so you can run it on your own
tickets.

## FAQ

<details>
<summary><strong>Does PACT only work with Claude Code and Codex?</strong></summary>

No. The method is Markdown files that any agent can read and follow (Cursor, Gemini CLI, Copilot, …):
run `pact link` in a repository, or tell the agent to read `~/pact/CORE.md`. Claude Code and Codex are
the agents whose settings PACT installs today, so for them the guardrails are enforced, not only
instructed.
</details>

<details>
<summary><strong>What does PACT change on my machine and in my repository?</strong></summary>

`pact install` adds the core rules, the role commands, permission settings and hooks to your agents'
user configuration; it shows a diff, asks first and keeps a backup. For Claude Code it also sets
auto mode as the default permission mode; `pact uninstall` removes the rest and puts back the mode you
had ([details](docs/getting-started.md#what-pact-install-changes)). In a repository, PACT only
creates a `.pact/` folder. It never changes the project's git configuration;
whether `.pact/` is committed is your choice.
</details>

<details>
<summary><strong>Isn't it heavy for small changes?</strong></summary>

One feature or bug fix is one session: a short spec you approve, the change, one lean verifier (two for a risk zone), and
your decision. The verifiers are built to be cheap (restricted tools, short context), and
`pact metrics` shows what each step costs, so you can judge on numbers.
</details>

<details>
<summary><strong>Can several agents work in parallel?</strong></summary>

Yes. An orchestrator splits a larger effort into tasks, runs each in its own branch and worktree,
keeps tasks that touch the same files in sequence, and checks every result with fresh verifiers.
Orchestration tools plug in through a small adapter contract; without one, you launch the workers
by hand.
</details>

<details>
<summary><strong>Can a team use it?</strong></summary>

Start alone, with `.pact/` kept local. Then commit `.pact/` on one project so the team reviews the
profile and knowledge, and extend from there. See the
[adoption path](MANIFEST.md#8-adoption-path).
</details>

<details>
<summary><strong>Windows?</strong></summary>

Not supported yet: the tooling needs `bash` and `python3` on macOS or Linux. The method itself is
plain Markdown and works anywhere.
</details>

## Documentation

| | |
|---|---|
| [Concepts](docs/concepts.md) | The problem PACT solves, its principles, the three layers, the roles |
| [Getting started](docs/getting-started.md) | Installing PACT, including for agents it does not configure |
| [Setting up a project](docs/project-setup.md) | Writing the profile and the knowledge base |
| [Workflows](docs/workflows.md) | Step by step: study, chantier, feature, bug fix, review, handoff |
| [Migration guide](docs/migration.md) | Adopting PACT on a project with work in progress |
| [Reference](docs/reference.md) | Every file, template, role and command |
| [MANIFEST.md](MANIFEST.md) | The whole method on one page |

## License

[MIT](LICENSE)
