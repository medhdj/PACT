# PACT

**Plan → Act → Check → Trace** — a method for building software with AI coding agents, independent
of the agent, the orchestration tool and the project.

**Documentation: [docs/README.md](docs/README.md)** — start there.

```
CORE.md        always-on rules, loaded by every agent (short)
MANIFEST.md    the full method on one page
roles/         playbooks: study, orchestrator, dev, conformity, reviewer, feature, bugfix, lead, handoff
adapters/      orchestration tools: orca, manual (contract in adapters/README.md)
templates/     PROFILE, STATE, HANDOFF, TASKS, RETRO, knowledge/*
docs/          documentation
bin/           helper CLI (pact) and Claude Code commit guard (pact-claude)
```

Project-specific files (profile, knowledge, chantiers) live in each project, in a `.pact/` folder.
PACT never changes a project's git configuration.

## Quick start

```bash
git clone <your PACT repository URL> ~/pact
echo 'export PATH="$HOME/pact/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
pact install                 # connect detected agents (or: --claude, --codex)

cd ~/code/my-app
pact init                    # create .pact/ for this project, then fill .pact/PROFILE.md
pact permissions             # Claude Code: .pact/ writable without prompts, secret files unreadable
pact doctor
```

## Daily use (Claude Code)

| Situation | Command |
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
