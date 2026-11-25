# PACT

**Plan → Act → Check → Trace** — a framework for building software with AI coding agents: a method
(rules, roles, templates) and the tooling that enforces it, independent of the agent, the
orchestration tool and the project.

**Documentation: [docs/README.md](docs/README.md)** — start there.

```
CORE.md        always-on rules, loaded by every agent (short)
MANIFEST.md    the full method on one page
roles/         playbooks: study, orchestrator, dev, conformity, reviewer, feature, bugfix, lead, handoff
               (and two procedures: verification, reviewer-external)
adapters/      orchestration tools: orca, manual (contract in adapters/README.md)
templates/     PROFILE, STATE, HANDOFF, TASKS, RETRO, knowledge/*
docs/          documentation
bin/           pact (CLI), pact-claude and pact-codex (agent settings, commit guard), pact-metrics (cost)
```

Project-specific files (profile, knowledge, chantiers) live in each project, in a `.pact/` folder.
A *chantier* is a body of work larger than one task (an epic, a migration); see the
[glossary](docs/README.md#glossary). PACT never changes a project's git configuration.

With Claude Code and Codex, the tooling enforces what the rules say: agents never push or merge,
never read secret files, commit only within the profile's rules, and wait for your approval before
writing to a shared tool. [What PACT promises](docs/promises.md) lists how each agent keeps these
promises and where a promise is weaker.

## Quick start

Requirements: macOS or Linux, `bash`, `git`, `python3`, and Claude Code and/or Codex.

```bash
git clone <your PACT repository URL> ~/pact
echo 'export PATH="$HOME/pact/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
pact install                 # connect detected agents (or: --claude, --codex)

cd ~/code/my-app
pact init                    # create .pact/ for this project, then fill .pact/PROFILE.md
pact permissions             # Claude Code: .pact/ writable without prompts, secret files unreadable
pact doctor
```

## Daily use

| Situation | Claude Code (Codex: `$pact-<role>`) |
|---|---|
| Study a topic | `/pact-study <topic>` |
| Run a chantier | `/pact-orchestrator <chantier>` |
| Deliver a small feature ticket (one task) | `/pact-feature <ticket or description>` |
| Fix a bug | `/pact-bugfix <ticket or description>` |
| Review a diff, a PR or a patch | `/pact-reviewer <what to review, PR URL or patch file>` |
| Project-wide view or knowledge gardening | `/pact-lead <question>` |
| Session too long / compacted | `/pact-handoff <chantier>` then start a fresh session |

With another agent: *"Read ~/pact/roles/<role>.md and follow it."*

Already using agents on a project, with work in progress? See the
[migration guide](docs/migration.md).
