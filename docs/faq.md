# FAQ & troubleshooting

## Method

**Why not one long-lived orchestrator for the whole project? It would accumulate knowledge.**
A conversation is a poor place to store knowledge: long contexts are used less reliably, and
automatic summarization silently loses details. A long-lived orchestrator degrades without anyone
noticing. PACT keeps the accumulation in `knowledge/` and makes orchestrators disposable. For a
global view, open a short [lead](workflows.md#lead) session that rebuilds it from files.

**Do I need an orchestrator for every piece of work?**
No. Bugs and small changes are one session ([bug fix](workflows.md#bug-fix)). Use an orchestrator
for chantiers with several tasks, especially when some can run in parallel.

**Do I need several different agents?**
No. One agent can play every role. What matters is that roles run in **separate sessions**, so the
reviewer has a fresh context. Different agents are an optional bonus (diversity of mistakes).

**Can the dev and the reviewer share a worktree?**
Yes, and they should: the reviewer only reads. Git forbids the same branch in two worktrees anyway.
Separation comes from the new session, not from a new folder.

**How many workers in parallel?**
Start with 1–2, then up to the profile's limit. The limit is usually human review capacity and
build resources, not the agents.

**What if two tasks need the same file?**
List it as a hot file in the profile. The orchestrator then runs those tasks one after another,
the second starting from the first one's result.

**Who commits?**
Agents never push. They commit only with human approval, unless the profile sets agent commits to
`guarded`: then a commit guard checks each commit (forbidden files, secrets, message format) and asks
you only for risk-zone files. See [Permissions](permissions.md). Whether `.pact/` itself is
committed is the project's decision, written in its profile's git rules.

**I have to approve permissions for every agent and sub-agent. Is that expected?**
No. Approving every action does not protect much: people end up approving almost everything
without reading. Run `pact install --claude` (auto mode, deny rules, commit guard) and
`pact permissions` in the project, then `pact doctor`. Details and limits: [Permissions](permissions.md).

**I work in a worktree; where are the project's PACT files?**
In the `.pact/` of the repository's main checkout. Agents find it through git, so all worktrees
share it, committed or not. `pact doctor` prints its path.

## Setup

**`pact: command not found`**
Add `~/pact/bin` to your `PATH` (see [Getting started](getting-started.md#install-on-a-machine)),
or call `~/pact/bin/pact`.

**The agent does not seem to know PACT.**
Start a **new** session: configuration is loaded at startup. Run `pact doctor`. For Claude Code,
`~/.claude/CLAUDE.md` must contain the `PACT` block; for Codex, `~/.codex/AGENTS.md` (a copy of CORE:
re-run `pact install --codex` after updating PACT). For other
agents, run `pact link` in the worktree or tell the agent to read `~/pact/CORE.md`.

**The agent says it found no profile.**
Run `pact doctor` in the repository. If it reports no PACT folder, run `pact init` and fill the
profile. If the folder exists, check that `PROFILE.md` is at `.pact/PROFILE.md` in the main
checkout.

**A `/pact-…` command is missing in Claude Code.**
Run `pact install` again, then start a new session.

**I pulled method updates; anything to do?**
Run `pact install` again if roles were added or renamed. Projects are not affected; compare their
profiles with `templates/PROFILE.md` if the template gained new sections.

## During work

**The orchestrator's summary at boot is wrong.**
Fix `STATE.md`, not just the chat. The file is the memory; the next session will read it.

**Why one verifier, and two for a risk zone?**
A fresh verifier answers both questions: *does it do what was asked* (conformity, proofs re-run)
and *is it correct* (review); the author checking its own conformity is too lenient. A change that
touches a PROFILE risk zone adds an independent reviewer in parallel, on another model when one is
available, so a blind spot of one is less likely to pass both. You can raise the level; an agent
never lowers it ([`roles/verification.md`](../roles/verification.md)). You never launch a verifier
yourself: the orchestrator, `/pact-feature`, `/pact-bugfix` and `/pact-reviewer` do it.

**An agent worked around a missing credential or a broken build instead of stopping.**
That breaks a core rule: a required step that cannot be done means stop and ask; a degraded path
needs your approval and a `DEGRADED:` banner on the report. Treat that report as provisional,
fix the environment (often user-level config, see *New worktree setup*), and redo the work in a
new session.

**A worker keeps failing the conformity check or the review.**
After 3 rounds the orchestrator escalates. Usually the spec was ambiguous or the approach is wrong:
amend the task's spec in `specs/` rather than pushing more fixes.

**The reviewer produces too much noise.**
Tighten `knowledge/review.md`: say what failure looks like in this codebase, what to skip, and keep
the "no style nits" rule. Move recurring style findings into lint rules.

**My session was compacted many times.**
Use the [handoff](workflows.md#handoff) workflow, then continue in a fresh session.

**An Orca worker seems stuck.**
Do not relaunch it by hand. Ask the orchestrator to inspect it per Orca's guide
(`orca skills get orchestration`); it only stops or retries on positive proof that the worker exited.
