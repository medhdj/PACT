# Workflows

Each workflow names the role to use. In Claude Code, roles are commands (`/pact-<role>`). With any
other agent, start the session with: *"Read ~/pact/roles/<role>.md and follow it."*

Which workflow?

| Situation | Workflow |
|---|---|
| "Should we…?", "How would we…?" | [Study](#study) |
| An epic, a migration, a feature spanning several tasks | [Chantier](#chantier) |
| A feature ticket that fits in one task | [Feature](#feature) |
| A bug | [Bug fix](#bug-fix) |
| A diff that needs an independent look | [Review](#review) |
| A question across several chantiers, or knowledge cleanup | [Lead](#lead) |
| A session that got long or was compacted | [Handoff](#handoff) |

---

## Study

**Goal:** answer a question or prepare a change, then hand off to whoever executes it.

1. Start a session in the repository: `/pact-study <topic>`.
2. The agent reads the profile and relevant knowledge, asks clarifying questions, explores, compares
   options and recommends one.
3. It writes the study where you ask (a document, or `.pact/chantiers/<chantier>/STUDY.md`).
4. When you accept the study, it writes `.pact/chantiers/<chantier>/HANDOFF.md`: objective, scope,
   decisions with rejected options, code to touch, traps, verifiable acceptance criteria, open
   questions.
5. Close the session. The executor starts fresh from `HANDOFF.md`, not from the study conversation.

**Why a fresh executor?** A study session is full of explored and abandoned options. A clean context
with a distilled handoff produces better code. Keep the study session around if you want it to
check the executor's plan against the study's conclusions.

---

## Chantier

**Goal:** deliver a multi-task body of work with one orchestrator and several workers.

### Setup
```bash
pact new-chantier checkout-redesign     # in the repository, if the folder does not exist yet
```
Put the study's `HANDOFF.md` in the chantier folder if there is one.

### Run
Open a session in the chantier's main worktree:

```
/pact-orchestrator checkout-redesign
```

The orchestrator then proceeds in stages, stopping at each gate:

| Stage | The orchestrator… | You… |
|---|---|---|
| **Boot** | Reads CORE, profile, `STATE.md`, `HANDOFF.md`, `TASKS.md`; checks recent commits, ticket status and running workers; writes a 10-line summary | Check the summary; correct `STATE.md` if needed; answer open questions |
| **Plan** | Writes `TASKS.md`: each task with target, change, constraints, ownership, acceptance commands; dependencies; waves | Approve or amend the plan |
| **Execute** (per task) | Launches a dev worker → launches a conformity verifier and a reviewer in parallel (fresh sessions) → merges their reports into one fix list for the dev → updates `STATE.md` | Answer escalated questions, including conformity ↔ reviewer conflicts |
| **Gate** (per task) | Presents evidence and both verdicts, verbatim | Read according to risk; approve the commit |
| **Close** | Writes `RETRO.md` with metrics (including `pact metrics` output) and candidate knowledge | Interpret the cost; approve which knowledge enters `knowledge/` |

Rules the orchestrator follows:

- It **never edits code**; fixes always go back to a dev worker.
- First wave: 1–2 workers. Then up to the PROFILE's limit.
- Tasks touching hot files run one after another.
- After 3 unsuccessful dev ↔ check rounds on a task, it escalates to you.
- It updates `STATE.md` after every settled task, so it can be replaced at any time.

How workers are launched (by Orca, another tool, or by you) is described in
[Multi-agent orchestration](orchestration.md).

### Resuming after a restart
Open a new session and run `/pact-orchestrator checkout-redesign` again. The boot stage
rebuilds everything from `STATE.md` and from the orchestration tool's live state.

---

## Feature

**Goal:** deliver one feature ticket that fits in a single task, without the overhead of a chantier.

**Feature or chantier?** If you cannot write the acceptance criteria in a few lines, or the ticket
spans several modules, touches hot files or a risk zone, or splits into several tasks, use a
[chantier](#chantier). The feature role checks this itself and proposes a chantier when needed.

1. Create a worktree with a branch for the ticket, from the right base branch (the development
   branch, or an epic branch if your team uses them). With Orca, create the worktree from that base;
   by hand:
   ```bash
   git fetch
   git worktree add -b <ticket-branch> <folder> origin/<base-branch>
   ```
2. Start a session in it: `/pact-feature <ticket or description>`.
3. The agent reads the profile, the ticket and the code, then writes a **mini-spec** (target,
   change, constraints, ownership, acceptance, sources read) and lists open questions. **You approve or amend
   it**; nothing is edited before that.
4. It implements the smallest diff that meets the acceptance criteria, with tests for the new
   behavior, and shows the output of the acceptance and proof commands.
5. It launches two fresh verifiers in parallel, giving them only paths
   (`.pact/tickets/<ticket>/SPEC.md`, the worktree, the base): **conformity** (criteria, scope,
   proofs re-run) and **reviewer** (bugs, regressions, security). It fixes the merged list.
6. It reports changes, evidence, deviations, review outcome and risk level, then waits for you.
7. You read according to risk, commit, push and open the pull request. Delete the worktree after
   the merge.
8. Review comments later: a fresh `/pact-feature <ticket>` session resumes from SPEC.md (see the
   role).

If the ticket needs an investigation first, run a [study](#study) and pass its `HANDOFF.md` to
`/pact-feature`.

---

## Bug fix

**Goal:** fix one bug, with proof that it is fixed and stays fixed.

1. Create a worktree on its own branch for the bug from the right base (the development branch, or the release
   branch for a production hotfix).
2. Start a session in it: `/pact-bugfix <ticket or description>`.
3. The agent finds the root cause, then **writes a test that fails because of the bug and shows it
   failing**.
4. It applies the smallest fix and shows the test passing and the relevant suite green.
5. It launches two fresh verifiers in parallel, conformity and reviewer, as for a
   [feature](#feature).
6. It reports root cause, fix, evidence, review outcome and risk level, then waits for you.
7. You read according to risk and commit.

If the cause is in a risk zone or the fix is not small, the agent stops and asks. Delete the
worktree after the fix is merged.

---

## Review

**Goal:** an independent, signal-only review of a diff.

Start a **new** session (never the one that wrote the code), in the same worktree:

```
/pact-reviewer review the uncommitted changes against <base branch>; intent: <one line>
```

The reviewer reads the profile and `.pact/knowledge/review.md`, hunts for bugs, regressions, behavior
changes, security issues and missing tests, verifies each candidate finding, and reports. It runs
no builds or tests itself: with an intent, it launches a fresh **conformity** verifier in parallel
that checks the criteria and re-runs the proofs (answer "review only" to skip it). Results go to
`.pact/reviews/<name>/`:

```
3 findings (1 Important, 1 Pre-existing, 1 Nit)
1. [Important] app/src/.../LoginRepository.kt:84 — token refresh races with logout: …
```

Every finding is either fixed or answered with a reason. A second review covers only the new diff.
After 3 rounds on the same change, the reviewer recommends reconsidering the approach.

### Reviewing a pull request or a patch from someone else

The same command accepts a pull request URL or number, a patch file, or a branch:

```
/pact-reviewer https://github.com/<org>/<repo>/pull/123
/pact-reviewer ~/Downloads/fix-login.patch (intent: <ticket or one line>)
```

The reviewer then follows `roles/reviewer-external.md`: it fetches the diff, the description, the
linked ticket and the existing comments; writes the intent to `.pact/reviews/<name>/INTENT.md`;
checks the change out in a **temporary worktree** (never yours); reviews it and launches a fresh
**conformity** verifier against the intent, which runs the proofs there, or only reads the CI
status when the source is not trusted (building someone's code runs their scripts on your machine).
The summary in `.pact/reviews/<name>/SUMMARY.md` holds both verdicts, draft comments written for a
human colleague, and a recommendation.
It posts nothing. If you ask, it publishes the approved comments as a pending review that you
submit yourself.

### Proposing a fix for the findings

If you want to hand the author a fix rather than comments, don't trust the findings blindly:
the reviewer may be wrong. In a **new session**:

```
/pact-bugfix fix the findings in .pact/reviews/pr-123/SUMMARY.md (only #1 and #3)
```

It works on top of the PR head in a new worktree, **reproduces each finding first** (a test that
fails, or a concrete failure scenario), reports the ones it cannot reproduce as `not confirmed`
instead of fixing them, then goes through conformity and a *fresh* reviewer, who judges the fix
without the first reviewer's bias. The result stays local (a commit or a patch file). You choose
how to offer it: a patch or suggestions in your review, or a branch the author can
merge; the agent never pushes.
Not an orchestrator: a few fixes on one PR are one task.

---

## Lead

**Goal:** a project-wide view, on demand. The lead keeps no memory between sessions; it rebuilds
the view from files each time.

```
/pact-lead which chantiers conflict, and in what order should we merge them?
/pact-lead garden the knowledge: remove stale entries, merge duplicates, shorten the profile
```

The lead reads the profile, `knowledge/` and every open `STATE.md`, recommends, and applies only
the knowledge changes you approve. Close it afterwards.

---

## Handoff

**Goal:** replace a long or compacted session without losing what it knows.

1. In the old session: `/pact-handoff <chantier>`.
2. It re-reads the sources (documents, tickets, git history, code), writes or updates `STATE.md`
   (including an "Unwritten knowledge" section for things that exist only in the conversation,
   marked verified/unverified), optionally drafts `TASKS.md`, and lists contradictions between its
   memory and the sources.
3. **Read and correct `STATE.md` yourself.** Everything after this relies on it.
4. Close the old session (keep it in history if your agent allows; you may want to look something up).
5. Start a fresh session with the role you need (often `/pact-orchestrator`).
