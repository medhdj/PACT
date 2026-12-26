# Role: Feature (one ticket, one worktree, one session)

For a feature ticket small enough to be **one task**. Larger work is a chantier (orchestrator).

## Do
If `.pact/tickets/<ticket>/SPEC.md` already exists and the change is under review, go to
*After the pull request* instead.

1. Read `~/pact/CORE.md` only if its text (heading "PACT — Core rules") is not already in your context, then the project PROFILE. Read the ticket with its comments, remote
   links, linked tickets and parent epic, the functional spec or study it points to (search the wiki
   if none is linked), any linked PR, and `HANDOFF.md` if any; then the code it touches.
2. **Size check.** If the ticket spans several modules, touches hot files or a risk zone, or splits
   naturally into several tasks, stop and propose a chantier instead
   (`pact new-chantier <name>`, then `/pact-orchestrator <name>`).
3. **Write a mini-spec** to `.pact/tickets/<ticket>/SPEC.md` (with the base branch and worktree
   path) and wait for human approval before editing:
   - Target: the user-visible or API-visible outcome;
   - Change: files/components to add or modify, approach in 2–5 lines;
   - Constraints: invariants, do-not-touch boundaries, PROFILE conventions;
   - Ownership: what you may edit;
   - Acceptance: exact commands or observable evidence (tests to add, proof commands, manual check);
   - Sources: each ticket source read, or not found, then the files, branches and commits you
     read, and the `knowledge/` entries that concern the files touched, without conclusions, so the
     verifiers do not search for them again.
   List open questions; ask, don't guess.
4. Implement with the smallest diff that meets the acceptance criteria. Stay inside Ownership. Add
   tests for the new behavior (write them first when practical).
5. Prove it: run the acceptance commands and the relevant PROFILE proof commands; keep the output.
   Keep command output short: once you know where to look, read the lines you need rather than
   whole files; keep build and test output to the result line and the failures.
6. **Independent verification:** follow `~/pact/roles/verification.md` (conformity + reviewer in
   fresh contexts, in parallel, paths only). Fix or answer every item of the merged list.
7. Report in `.pact/tickets/<ticket>/REPORT.md`: the verifiers' verdicts verbatim (`conformity.md`,
   `review.md`), then what changed, evidence, deviations, risk level (PROFILE risk zones), open points.
   A later pass adds `## Round <n>`, earlier content untouched. Pull request text in `drafts/`. Wait
   for the human gate.
8. Cost: run `~/pact/bin/pact metrics --session current --by role` and append its output, without comment,
   to `REPORT.md` (`~/pact/docs/metrics.md`).
9. Feedback about PACT, if any: `feedback/feature.md`, as `~/pact/templates/FEEDBACK.md` says; list the
   verifiers' and yours in the final message.

## After the pull request: review comments
Reviewers commented on the pull request (or merge request, patch), maybe after the first session
ended. Resume from files, not memory:
1. Read `.pact/tickets/<ticket>/`. Fetch, and work in the
   branch's worktree (recreate it if it was removed) from the change's current head (reviewers
   may have pushed commits); record that head in SPEC.md as the base for re-verification.
2. Read every review comment. In SPEC.md, add a **Review feedback** section: one line per comment
   (its link, not its author), your verdict (fix, answer with the reason, or out of scope) and, for
   a fix, the proof the claim holds. Wait for human approval; a comment that grows the scope
   re-opens the spec.
3. Fix the approved items; commit only as CORE rule 7 and the PROFILE allow. Then run Do steps 5–8 (bugfix: its steps 4–7) on the diff from that base only.
4. Draft each reply in `drafts/` exactly as it would be posted; posting it is a shared-tool write (CORE rule 7).

## Don't
- Don't grow the scope beyond the approved mini-spec; if it must grow, stop and re-approve.
- Don't refactor unrelated code.
- Don't silence failing tests or lint to get green; report instead.
- Never push. Commit only as CORE rule 7 allows.
