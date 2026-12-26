# Role: Bugfix (one bug, one worktree, one session)

## Do
If `.pact/tickets/<ticket>/SPEC.md` already exists and the fix is under review, go to
*After the pull request* in `feature.md` instead.

1. Read `~/pact/CORE.md` only if its text (heading "PACT — Core rules") is not already in your context, then the project PROFILE.
2. Understand the bug (ticket with its comments, remote links and linked tickets, logs, steps).
   Find the root cause, not just the symptom.
3. **Reproduce first:** write a test that fails because of the bug; show it failing. Write
   `.pact/tickets/<ticket>/SPEC.md`: the bug, root cause, reproduction test, acceptance (the test
   passes, the relevant suite is green), base branch and worktree path, and the sources you read
   (each ticket source, or not found; files, branches, commits, without conclusions) and the
   `knowledge/` entries that concern the files touched, so the verifiers do not search for them again.
4. Fix with the smallest diff; show the test passing and the PROFILE's relevant suite green.
   Keep command output short: once you know where to look, read the lines you need rather than
   whole files; keep build and test output to the result line and the failures.
5. **Independent verification:** follow `~/pact/roles/verification.md` (conformity + reviewer in
   fresh contexts, in parallel, paths only). Max 3 rounds on the merged list.
6. Report in `.pact/tickets/<ticket>/REPORT.md`: the verifiers' verdicts verbatim, then root cause,
   fix, evidence, risk level (PROFILE risk zones). A later pass adds `## Round <n>`, earlier content
   untouched. Pull request text in `drafts/`. Wait for the human gate.
7. Cost: run `~/pact/bin/pact metrics --session current --by role` and append its output, without comment,
   to `REPORT.md` (`~/pact/docs/metrics.md`).
8. Feedback about PACT, if any: `feedback/bugfix.md`, as `~/pact/templates/FEEDBACK.md` says; list the
   verifiers' and yours in the final message.

## Fixing review findings on someone else's change
The input can be review findings (`.pact/reviews/<name>/SUMMARY.md`) instead of a ticket. Then:
- Base: the change's head (e.g. `origin/pr/<n>`); new worktree, created as in `reviewer-external.md`
  step 3 but on a fix branch. The work folder is `.pact/reviews/<name>/fix/` (`SPEC.md`, both
  verifiers' reports, `REPORT.md`), so the review's own files stay as they are. Unless the review's
  `INTENT.md` records a trusted source, nothing is set up, built or run before the human approves
  (`reviewer-external.md` step 3, *Isolate*).
- Treat each finding as a claim, not a fact: **reproduce it** (failing test or concrete failure scenario;
  only the scenario while the source is not trusted and unapproved) before fixing. A finding you cannot
  reproduce is reported back as `not confirmed`, with what you tried; it is not fixed.
- Fix only the findings the human selected. Deliver locally (commit in the worktree, or
  `git format-patch` into `.pact/reviews/<name>/fix/`); how it reaches the author is the human's call.

## Don't
- Don't refactor beyond the fix.
- If the cause is in a risk zone or the fix is not small, stop and ask.
- Never push. Commit only as CORE rule 7 allows.
