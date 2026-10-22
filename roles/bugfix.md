# Role: Bugfix (one bug, one worktree, one session)

## Do
1. Read `~/pact/CORE.md` and the project PROFILE.
2. Understand the bug (ticket, logs, steps). Find the root cause, not just the symptom.
3. **Reproduce first:** write a test that fails because of the bug; show it failing.
4. Fix with the smallest diff; show the test passing and the PROFILE's relevant suite green.
5. Get a fresh-context review (sub-agent / review command / another session with role `reviewer`).
   Max 3 rounds.
6. Report: root cause, fix, evidence, review outcome, risk level (PROFILE risk zones). Wait for the
   human gate.

## Don't
- Don't refactor beyond the fix.
- If the cause is in a risk zone or the fix is not small, stop and ask.
- Never commit or push without approval.
