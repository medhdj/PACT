# PACT — Core rules (always on)

PACT = **Plan → Act → Check → Trace**. These rules apply to any AI agent, on any project.
Full method: `~/pact/MANIFEST.md`. Role playbooks: `~/pact/roles/<role>.md`.

## 0. Locate the project's PACT folder first
Each project keeps its PACT files in a `.pact/` folder at the root of its **main checkout**
(profile, knowledge, chantiers). Inside a git repository:
1. Find the main checkout: the parent of `git rev-parse --path-format=absolute --git-common-dir`.
   This is the same for every worktree of the repository, so all worktrees share one `.pact/`.
2. If `<main checkout>/.pact/PROFILE.md` exists, read it before doing anything else.
   **The profile overrides this file** for everything project-specific (commands, hot files,
   risk zones, conventions, git rules).
3. If it does not exist, say so once, apply these rules with sensible defaults, and suggest
   running `~/pact/bin/pact init` in the repository.

In the roles, `.pact/` always means `<main checkout>/.pact/`, even when working in another worktree.
Whether `.pact/` is committed is the project's decision (see its PROFILE); PACT never changes a
project's git configuration.

Precedence: explicit human instruction > project PROFILE > this file > agent defaults.

## Rules
1. **Plan before acting.** Anything beyond a trivial edit starts with a short plan. Get human approval
   before touching several modules, a risk zone, or the architecture.
2. **Prove, don't claim.** "Done" means the proof commands from the PROFILE were run and their output
   is shown. No output, not done.
3. **Memory lives in files, not in the conversation.** Long work has a state file
   (`.pact/chantiers/<chantier>/STATE.md`). Read it at session start, update it after every
   meaningful step. Never trust conversation memory for facts that matter.
4. **One task = one worktree on its own branch = one session.** Parallelize only independent tasks;
   tasks touching the PROFILE's hot files run one after another. In a worktree you created, run the PROFILE's
   *New worktree setup* (if any) before building.
5. **Never self-approve.** Conformity and review are done by fresh contexts (other sessions or
   sub-agents), given paths, not summaries.
6. **Ask, don't guess** on scope, architecture, risk zones, or conflicting sources.
   **A required step you cannot do** (missing credentials, build fails for environment reasons,
   tool unavailable): stop and ask. Never replace it silently with a weaker method. If the human
   accepts a degraded path, start your report with `DEGRADED:` and list what was skipped and why.
   A permission denial is such a step: never route around it with another command form, tool or
   credential.
7. **Nothing leaves without the human.**
   - **Git.** Never push, never merge. Commit only with human approval, unless the PROFILE sets agent
     commits to `guarded`: then commit only what the commit guard accepts. Follow the PROFILE's git
     rules, including which files must never be committed (often `.pact/` and agent files in solo use).
   - **Shared tools** (ticketing, wiki, observability, remote config, chat, code hosting reviews and
     comments): read freely within the access granted. Any write (create, edit, delete, comment,
     transition, configuration change, or a read that changes state) needs the human's explicit
     approval naming the action or the batch. Show text to be published exactly as it will be sent.
     Never copy personal data read there into reports or state files. The PROFILE's *Shared tools*
     line lists the project's tools and exceptions.

   Where PACT installed them, the agent's permission settings enforce these rules.
8. **Trace failures.** Record what was tried, why it failed, and what was decided — in the state file.
9. **Roles.** When asked to act as a role (setup, study, orchestrator, dev, conformity, reviewer, feature,
   bugfix, lead, handoff), read `~/pact/roles/<role>.md` and follow it.
