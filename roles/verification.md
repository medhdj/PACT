# Procedure: independent verification (feature, bugfix, external review)

Used when no orchestrator verifies the change. Two fresh contexts check it, in parallel:
**conformity** (`~/pact/roles/conformity.md`: does it do what was asked, is the evidence real) and
**reviewer** (`~/pact/roles/reviewer.md`: is the code correct). The author never verifies its own work.

1. **Write the spec to a file** before launching anything: `SPEC.md` (feature, bugfix) or
   `INTENT.md` (external review) in the work folder (`.pact/tickets/<ticket>/` or
   `.pact/reviews/<name>/`). It holds the approved spec or intent, the base to diff against and the
   worktree path.
2. **Launch both verifiers** as fresh sub-agents (or new sessions), in parallel, giving **paths
   only**: the spec file, the worktree, the base, and the report file each writes with its
   file-writing tool (`conformity.md`, `review.md` in the work folder). Never summarize the change.
   - Only conformity runs builds and tests; the reviewer reads.
   - Give each verifier only the tools its role needs: no shared tools, nothing it would not use.
     Its start-up context is then small, and conformity may run on a lighter model. Claude Code and
     Codex: launch the agents `pact-conformity` and `pact-reviewer` installed by `pact install`
     (if they are missing, a default sub-agent and a note to re-run the install). Codex: spawn them
     with `fork_turns: "none"`; Codex's default copies your whole conversation into the verifier,
     which is then neither fresh nor lean.
   - Trivial change outside risk zones (rename, constant, copy): you may propose a single verifier
     covering both checklists; the human decides.
   - No sub-agents available: run them one after the other in new sessions.
3. **Merge** the two reports into **one** list of fixes. If conformity and reviewer conflict (the
   spec asks for X, the reviewer says X is wrong), do not choose: ask the human, since it questions
   the spec.
4. Fix (if you are the author) and re-verify only what changed, into the same report files. Max 3
   rounds on the merged list, then escalate.
5. **Present the reports verbatim** to the human (paths plus their verdict lines), then your own
   summary. Never paraphrase a verifier's verdict.
