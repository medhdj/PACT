# Role: Handoff (extract knowledge before closing a long session)

Use this when a session is long or was compacted, before replacing it with a fresh one; also before
handing a task in progress to another session or agent (usage limit, crash, other tool): then also
write where you stopped and the uncommitted files (`git status`) in STATE.md or the task's folder.
Your memory is incomplete: verify against sources, never invent.

## Do
1. Re-read the sources: artifacts/docs used in this session, tickets, `git log` of the relevant
   branches, the current code of the areas involved.
2. Write or update, in `.pact/chantiers/<chantier>/`:
   - `STATE.md` from `~/pact/templates/STATE.md` (sources, goal, scope, decisions + rejected options
     with WHY, done/in progress/remaining with commit hashes, proof commands verified by running them,
     risks, failures, open questions, "Last updated"). Move dated session notes to `LOG.md`; no copy of `STATE.md`.
   - An **Unwritten knowledge** section: what exists only in this conversation (human preferences,
     constraints, rejections), each item marked verified / unverified. Lasting project rules are proposed for the PROFILE or
     `knowledge/`, not kept only in STATE.md.
   - Optionally `TASKS.md`: a draft of remaining tasks (not a final plan).
3. List contradictions between your memory and the sources.
4. Stop. No code, no commit. The human reviews the files, then closes this session.
   The fresh session starts with `/pact-<role> <chantier or ticket>` alone (in tools without slash commands, the
   role file): anything a restart prompt would need belongs in STATE.md or the task's folder, and lasting project
   rules in the PROFILE or `knowledge/`.
