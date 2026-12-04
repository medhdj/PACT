# Migration guide: adopting PACT on existing work

This guide is for projects that already use AI agents: an existing repository, agent instruction
files, custom prompts or commands, notes, and possibly work in progress. The goal is to move to PACT
without losing knowledge and without interrupting ongoing work.

Plan about one hour per project, plus a short session per chantier in progress.

## Overview

| Step | What | Once per |
|---|---|---|
| 1 | Install PACT and connect your agents | Machine |
| 2 | Create the project's `.pact/` and its profile | Project |
| 3 | Reconcile existing agent instruction files | Project |
| 4 | Bring existing knowledge into `.pact/knowledge/` | Project |
| 5 | Migrate chantiers in progress | Chantier |
| 6 | Replace custom prompts and commands with roles | Machine / project |
| 7 | Verify with a fresh agent | Project |

## 1. Install PACT

Follow [Getting started](getting-started.md). Then **close every open agent session**: configuration
is loaded when a session starts, so sessions opened before the installation do not know PACT.

## 2. Create the project's `.pact/` and profile

In the project's repository:

```bash
pact init
pact doctor
```

Fill `.pact/PROFILE.md` with `/pact-setup` as described in
[Setting up a project](project-setup.md#2-fill-the-profile-with-an-agent), and review it yourself.
Decide whether `.pact/` is committed or kept local, and write the decision in the profile's
*Git rules*.

## 3. Reconcile existing agent instruction files

Many repositories already contain instructions for agents. PACT does not replace them; it must not
contradict them either.

| Existing file | Typical content | What to do |
|---|---|---|
| `CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, `GEMINI.md` (committed) | Project conventions shared with the team | **Keep as is.** They belong to the project. In the profile, link them under *Conventions* instead of copying their content. |
| `CLAUDE.local.md`, local notes, personal instruction files | Your own commands, preferences, project facts | Move project facts to `PROFILE.md` or `knowledge/`; move method-like rules (how to work) out, since PACT now covers them. Then delete or empty the old file. |
| `REVIEW.md` or review guidelines | What reviewers should check | Keep it if committed and link it from the profile (*Tooling → Review rules*); otherwise move its content to `.pact/knowledge/review.md`. |

**Resolving conflicts.** If an existing file and PACT disagree (for example, the repository's
instructions allow agents to commit, PACT says "only with approval"), decide which rule applies to
*this* project and write it in the profile: the profile has precedence over the generic PACT rules.
Do not leave two contradictory rules for agents to choose from.

Look in **every worktree**, not only the main checkout: features often keep notes in their own
worktree, or in unexpected places. A helpful prompt:

```
Read ~/pact/CORE.md only if its text (heading "PACT — Core rules") is not already in your context, then .pact/PROFILE.md.
Then run `git worktree list` and, in the main checkout and EVERY worktree listed, read the agent
instruction and note files: CLAUDE.md, CLAUDE.local.md, AGENTS.md, REVIEW.md, docs-local/*,
.claude/ (commands, skills, settings), .cursor/rules. Also check your agent's personal commands or
skills that mention this project.
For each finding, classify it:
(1) project-wide fact missing from the profile or .pact/knowledge/ → propose where it goes;
(2) rule that contradicts PACT or the profile → propose which one wins;
(3) duplicated content → propose the single place it should live;
(4) chantier-specific content (state, decisions, tasks of one feature) → do NOT move it;
    list it as "chantier to migrate": worktree, branch, files, one-line summary.
Also list untracked files that are not ignored, without opening them if they may hold secrets.
Note which files are tracked by git (team files: never modify) vs local.
Propose changes; don't apply any.
```

Category (4) gives you the list of chantiers for [step 5](#5-migrate-chantiers-in-progress).
Finished features need no chantier: keep their useful lessons in `knowledge/`, then clean up.

**Secrets.** Treat this pass as a secrets audit too. Untracked files that are not ignored (keys,
keystores, tokens, credentials) are one `git add -A` away from a commit: ignore them immediately,
never let an agent print them, and move them out of the repository.

## 4. Bring existing knowledge into `.pact/knowledge/`

Sources of knowledge that usually exist: architecture documents, decision records (ADRs), wiki
pages, onboarding docs, past incident notes, local notes from previous agent work.

- **Link, don't copy**, when the source is maintained elsewhere (committed docs, ADRs, wiki):
  reference it from the profile's *Knowledge index*.
- **Distill** what only exists in personal notes or old sessions into `decisions.md`, `pitfalls.md`
  and `review.md`: short entries, each with its source.
- Keep only what is still true. When in doubt, check it against the code or leave it out.

## 5. Migrate chantiers in progress

A chantier in progress may have its knowledge in several places: notes or state files written
earlier, a long agent session (possibly compacted), a study document, tickets, and live workers in
an orchestration tool. Migrate each chantier once, then work only from `.pact/chantiers/<chantier>/`.

### 5.1 Create the chantier folder

```bash
pact new-chantier <chantier>
```

### 5.2 Consolidate the state with a handoff session

Open a session in the chantier's worktree. If a long session holds the chantier's history, resume
*that* session; otherwise start a new one. Then:

```
/pact-handoff <chantier>
Sources to consolidate: <paths of old notes / state / task files>, <study document links>,
<ticket keys>, and the git history of branch <branch>.
Write .pact/chantiers/<chantier>/STATE.md (and TASKS.md if remaining work is known).
Verify everything against the code, git and the tickets; mark unverified items.
```

With an agent that has no `/pact-…` commands, start with: *"Read ~/pact/roles/handoff.md and follow
it."*

### 5.3 Review the state yourself

Read `STATE.md` carefully: goal, scope, decisions with their reasons, what is done (with commits),
what remains, open questions, and the *Unwritten knowledge* section. Correct it in the file. The
next orchestrator will rely on it entirely.

### 5.4 Work in flight in an orchestration tool

If workers are currently running (for example an Orca Run):

- **Do not stop or relaunch them** because of the migration. Let them finish under the current
  coordinator, or hand them over.
- Record the Run identifier and the running tasks in `STATE.md` (*Sources* and *Progress*).
- The new orchestrator's boot step reconciles `STATE.md` with the tool's live state and picks up
  the running workers' results.

### 5.5 Make every worktree self-sufficient

The handoff often reveals that something works in one worktree only: a local build setting, a
proxy or certificate workaround, a generated file copied by hand. Workers created in new worktrees
will fail on it. Move machine-specific settings to user-level configuration (for Gradle,
`~/.gradle/gradle.properties`, and init scripts in `~/.gradle/init.d/` for repository changes; for
npm, `~/.npmrc`; …) and project setup to an idempotent script named in the profile's *New worktree
setup*. Then record the fix in `knowledge/pitfalls.md`, and prove it: a clean `git worktree add`
from the base branch must build with no manual step. Never keep credentials in these notes: say
where they live, not what they are.

### 5.6 Switch to the new orchestrator

1. Close the old session (keep it in history if your agent allows; you may want to look something up).
2. Start a new session in the chantier's worktree: `/pact-orchestrator <chantier>`.
3. If you use an orchestration tool, have the orchestrator confirm it can drive it from this session
   before planning (for Orca: `orca status --json` shows orchestration available and a
   `caller.orcaSessionId`). If not, start the orchestrator from the tool's own terminal.
4. Check its boot summary against your understanding. If it is wrong, fix `STATE.md`, not just the
   chat.
5. Once the first tasks run well, delete the old notes or state files that `STATE.md` replaced, so
   no agent reads two versions of the truth.

## 6. Replace custom prompts and commands

Custom commands or skills written before PACT (an "orchestrate this migration" command, a review
prompt, a bug-fix prompt) overlap with PACT roles.

| Custom prompt about… | Replace with |
|---|---|
| Orchestrating a chantier | `/pact-orchestrator <chantier>`; chantier-specific details go to `STATE.md` |
| Reviewing code | `/pact-reviewer`; project-specific review rules go to `.pact/knowledge/review.md` |
| Fixing bugs | `/pact-bugfix` |
| Transferring a long session | `/pact-handoff` |
| Project facts embedded in a prompt (paths, commands, ticket keys) | `PROFILE.md`, `knowledge/` or `STATE.md` |

Keep a custom command only if it covers something PACT does not. If you find a gap that applies to
every project, improve the PACT role instead and share the change.

Delete replaced commands once the PACT equivalent has worked at least once, so agents and humans
do not use both.

## 7. Verify with a fresh agent

The migration is complete when a fresh agent, with no prior conversation, can work from the files
alone:

```
Without asking me anything, tell me:
1. which project profile you loaded and its proof commands;
2. the state of chantier <chantier>: goal, done, next, open questions;
3. which files you must never edit in parallel and which areas need my line-by-line review.
```

If an answer is wrong or missing, fix the corresponding file, then ask again in a new session.

## Checklist

- [ ] `pact install` done; old sessions closed
- [ ] `.pact/` created; `PROFILE.md` filled and reviewed; git decision recorded
- [ ] Existing agent instruction files reconciled across all worktrees; no contradictory rules left
- [ ] Untracked secrets ignored and moved out of the repository
- [ ] Existing knowledge linked or distilled into `.pact/knowledge/`
- [ ] Each chantier in progress: `STATE.md` consolidated and reviewed; running workers recorded
- [ ] Every worktree builds on its own (no hand-copied local settings)
- [ ] Old notes, state files and custom commands removed once replaced
- [ ] Fresh-agent check passed

## Rolling back

PACT is additive. To stop using it on a project, delete its `.pact/` folder (or keep it as
documentation). To stop using it on a machine, run `pact uninstall`. Nothing else in your
repositories or agent configuration depends on it.
