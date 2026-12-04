# Getting started

## Requirements

- macOS or Linux, `bash`, `git`, `python3`
- At least one supported agent: Claude Code and/or Codex. Other agents can use PACT too (see
  [Other agents](#other-agents)).
- Optional: an orchestration tool such as Orca (see [Multi-agent orchestration](orchestration.md)).

## What gets installed where

| Part | Location | Managed by |
|---|---|---|
| **The method** (rules, roles, templates, docs, CLI) | `~/pact` — its own git repository | You, as the method's maintainer |
| **Agent connections** (so agents load the method) | `~/.claude/…`, `~/.codex/…` | `pact install` / `pact uninstall` |
| **Project files** (profile, knowledge, chantiers) | `.pact/` inside each project | The project — see [Setting up a project](project-setup.md) |

PACT must be at **`~/pact`**: the rules and roles reference this path directly, so agents can find
them from any project.

PACT never changes a project's git configuration. Whether a project commits its `.pact/` folder or
keeps it local is decided per project.

## Install on a machine

```bash
# 1. Get the method
git clone <your PACT repository URL> ~/pact

# 2. Make the helper available
echo 'export PATH="$HOME/pact/bin:$PATH"' >> ~/.zshrc   # or ~/.bashrc
source ~/.zshrc

# 3. Connect PACT to your agents
pact install            # every detected agent (Claude Code, Codex)
pact install --claude   # or only the agents you name: --claude, --codex

# 4. Check
pact doctor
```

Projects are cloned as usual, wherever you keep them. If a project already has a `.pact/` folder
(committed), agents use it immediately. Otherwise, set it up: [Setting up a project](project-setup.md).

### What `pact install` changes

| Agent | Change | Effect |
|---|---|---|
| Claude Code | Adds an import of `~/pact/CORE.md` to `~/.claude/CLAUDE.md` (inside a marked `PACT` block) | Every new Claude Code session loads the core rules |
| Claude Code | Creates the commands `/pact-setup`, `/pact-study`, `/pact-orchestrator`, `/pact-reviewer`, `/pact-feature`, `/pact-bugfix`, `/pact-lead`, `/pact-handoff` in `~/.claude/skills/` | Roles one command away |
| Claude Code | Creates the agents `pact-conformity` (lighter model) and `pact-reviewer` in `~/.claude/agents/`, each limited to `Read, Grep, Glob, Bash, Write` | Verifiers start with a small context, about a seventh of a default sub-agent's |
| Claude Code | Shows a diff of `~/.claude/settings.json` and applies it after you confirm (backup kept): auto mode by default (the previous mode is recorded in `~/.claude/pact-install.json`), deny `git push` and reading [secret files](permissions.md#secret-files), read access to `~/pact`, the commit guard hooks | Few permission prompts, hard limits that hold in every mode. See [Permissions](permissions.md) |
| Codex | Copies `~/pact/CORE.md` into `~/.codex/AGENTS.md` (inside a marked block; Codex has no import) | Every new Codex session has the core rules |
| Codex | Creates the skills `$pact-setup`, `$pact-study`, `$pact-orchestrator`, … in `~/.agents/skills/` and the agents `pact-conformity` (lighter model) and `pact-reviewer` in `~/.codex/agents/` | Roles one command away, lean verifiers |
| Codex | Shows the changes, then applies them after you confirm (backups kept): the commit guard hooks in `~/.codex/hooks.json`, exec rules against push and merge in `~/.codex/rules/pact.rules`, the `pact` permission profile ([secret files](permissions.md#secret-files) never read) and approval for MCP write tools in `~/.codex/config.toml` | Same limits as with Claude Code. Open Codex once and trust the two PACT hooks with `/hooks`. See [What PACT promises](promises.md) |

Without options, `pact install` connects every agent it detects. With `--claude` and/or `--codex`, it
connects only those, even if not detected. Running it again is safe: it replaces its own block
instead of duplicating it. Already-open sessions are not affected; start a new session.

`pact uninstall` removes these changes and leaves `~/pact` untouched. It puts back the default
permission mode you had before PACT (unless you changed it since) and keeps your own rules, even those
identical to PACT's. An install made before PACT recorded these leaves `permissions.defaultMode` as is,
and says so; if you uninstalled such a version, you kept auto mode, and a new install records it as
your choice. Without a terminal, add `--yes`.

### Other agents

For an agent PACT does not configure globally (Cursor, Gemini CLI, …), either tell it at the start
of a session: *"Read ~/pact/CORE.md and follow it."*, or run in the repository:

```bash
pact link
```

It writes an `AGENTS.md` pointing to `CORE.md` at the root of the current worktree (it refuses to
touch an `AGENTS.md` the repository already tracks). Commit it or keep it local according to the
project's rules.

## Updating the method

```bash
cd ~/pact && git pull     # get updates
pact install              # only needed if roles were added or renamed
```

Publish your own improvements to the method like any repository (`git commit`, `git push`).
