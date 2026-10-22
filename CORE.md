# PACT — Core rules (always on)

PACT = **Plan → Act → Check → Trace**. These rules apply to any AI agent, on any project.
Full method: `~/pact/MANIFEST.md`. Role playbooks: `~/pact/roles/<role>.md`.

## 0. Locate the project layer first
When working inside a git repository:
1. Run `git remote get-url origin` (fallback: the repository folder name).
2. Find the matching profile: `grep -l "<that url or name>" ~/pact/projects/*/PROFILE.md`.
3. If found, read that `PROFILE.md` before doing anything else. **The profile overrides this file**
   for everything project-specific (commands, hot files, risk zones, conventions, git rules).
4. If not found, say so once, apply these rules with sensible defaults, and suggest
   `~/pact/bin/pact new-project <name> --repo <url>`.

Precedence: explicit human instruction > project PROFILE > this file > agent defaults.

## Rules
1. **Plan before acting.** Anything beyond a trivial edit starts with a short plan. Get human approval
   before touching several modules, a risk zone, or the architecture.
2. **Prove, don't claim.** "Done" means the proof commands from the PROFILE were run and their output
   is shown. No output, not done.
3. **Memory lives in files, not in the conversation.** Long work has a state file
   (`~/pact/projects/<project>/chantiers/<chantier>/STATE.md`). Read it at session start, update it
   after every meaningful step. Never trust conversation memory for facts that matter.
4. **One task = one branch/worktree = one session.** Parallelize only independent tasks; tasks touching
   the PROFILE's hot files run one after another.
5. **Never self-approve.** Review is done by a fresh context (another session or sub-agent).
6. **Ask, don't guess** on scope, architecture, risk zones, or conflicting sources.
7. **Git safety.** Never push. Never commit without human approval. Never commit PACT or agent files
   (`AGENTS.md`/`CLAUDE.md` you created, `CLAUDE.local.md`, `.claude/`, `docs-local/`, `.orca/`)
   unless the PROFILE says the project has adopted them.
8. **Trace failures.** Record what was tried, why it failed, and what was decided — in the state file.
9. **Roles.** When asked to act as a role (study, orchestrator, dev, reviewer, bugfix, lead, handoff),
   read `~/pact/roles/<role>.md` and follow it.
