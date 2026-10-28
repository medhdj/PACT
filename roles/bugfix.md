# Role: Bugfix (one bug, one worktree, one session)

## Do
1. Read `~/pact/CORE.md` and the project PROFILE.
2. Understand the bug (ticket, logs, steps). Find the root cause, not just the symptom.
3. **Reproduce first:** write a test that fails because of the bug; show it failing. Write
   `.pact/tickets/<ticket>/SPEC.md`: the bug, root cause, reproduction test, acceptance (the test
   passes, the relevant suite is green), base branch and worktree path.
4. Fix with the smallest diff; show the test passing and the PROFILE's relevant suite green.
5. **Independent verification:** follow `~/pact/roles/verification.md` (conformity + reviewer in
   fresh contexts, in parallel, paths only). Max 3 rounds on the merged list.
6. Report: the verifiers' verdicts verbatim, then root cause, fix, evidence, risk level (PROFILE
   risk zones). Wait for the human gate.

## Don't
- Don't refactor beyond the fix.
- If the cause is in a risk zone or the fix is not small, stop and ask.
- Never commit or push without approval.
