# PACT

**Plan → Act → Check → Trace** — a method for building software with AI agents, independent of the
agent, the orchestration tool and the project. Read [MANIFEST.md](MANIFEST.md).

```
CORE.md        always-on rules, loaded by every agent (short)
MANIFEST.md    the full method
roles/         playbooks: study, orchestrator, dev, reviewer, bugfix, lead, handoff
templates/     PROFILE, STATE, HANDOFF, TASKS, RETRO, knowledge/*
bin/pact       helper CLI
projects/      one folder per project (PROFILE + knowledge + chantiers) — git-ignored here,
               each project folder is its own private git repo
```

## Setup (once per machine)
```bash
~/pact/bin/pact install          # Claude Code: pact-* skills + CORE imported in ~/.claude/CLAUDE.md
~/pact/bin/pact install --codex  # also Codex (~/.codex/AGENTS.md)
```
Other agents (Cursor, Gemini CLI, …): run `~/pact/bin/pact link` in a worktree to drop a
git-excluded `AGENTS.md` that points to CORE.

## New project
```bash
cd <repo> && ~/pact/bin/pact new-project <name>   # takes the origin URL automatically
```
Then ask an agent: *"Fill ~/pact/projects/<name>/PROFILE.md from this repository: stack, proof
commands (run them), module map, hot files, risk zones. Keep it to one screen."* Review it yourself.

## Daily use (Claude Code)
| Situation | Command |
|---|---|
| Study a topic | `/pact-study <topic>` |
| Run a chantier | `/pact-orchestrator <project> / <chantier>` |
| Fix a bug | `/pact-bugfix <ticket or description>` |
| Review a diff | `/pact-reviewer <what to review>` |
| Project-wide view or knowledge gardening | `/pact-lead <question>` |
| Session too long / compacted | `/pact-handoff <chantier>` then start a fresh session |

New chantier folder: `~/pact/bin/pact new-chantier <project> <chantier>`.
Check the setup from any repo: `~/pact/bin/pact doctor`.
