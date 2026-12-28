# Procedure: independent verification (every change)

Fresh contexts check every change; how many follows its risk. The author never verifies its own work.
**Review started by the human** (`/pact-reviewer`, external change), every round: no level; that session
is the reviewer (`review.md`, runs nothing) and launches one `pact-conformity` (`conformity.md`), which
runs the proofs, or only reads the CI when the source is untrusted; of steps 2, 3 and 5, only the snapshots.

1. **Write the spec to a file** before launching anything: `SPEC.md` (feature, bugfix), `INTENT.md`
   (external review) in the work folder (`.pact/tickets/<ticket>/` or `.pact/reviews/<name>/`), or
   the chantier's `specs/<task>.md`. It holds the approved spec or intent, the base, the worktree path
   and, in a spec, one line estimated from Ownership: `Verification: normal` or `Verification: sensitive (<zones>)`.
2. **Decide the level** on the real diff before launching, and update the line: compare
   `git diff --no-renames --name-only <base>` plus `git ls-files --others --exclude-standard` (both
   sides of a rename, new files) with the PROFILE's risk zones; for a zone that names part of a file,
   look at the changed parts; in doubt, sensitive. **Sensitive**: a risk zone is touched, or the human
   says so. **Normal**: everything else; hot files do not change it. An agent never lowers a level;
   the human can raise it.
3. **Snapshot** what is verified, new files included, without touching the index or the worktree:
   `cp "$(git rev-parse --git-path index)" <temporary file>`, then `git add -A` and `git write-tree`, both
   with `GIT_INDEX_FILE=<temporary file>` (remove the file); note the tree id in the spec. **Launch**
   fresh sub-agents (or new sessions) with **paths only**: the spec file, the worktree, the base, the
   snapshot, the report file it writes with its file-writing tool, and its part. Never summarize.
   - **Main verifier, always:** the agent `pact-reviewer`, following `~/pact/roles/reviewer.md` and
     `~/pact/roles/conformity.md` steps 2 to 6; it runs the proofs and writes `review.md`.
   - **Sensitive, a second reviewer** in parallel: `pact-reviewer` read-only, runs nothing, on another
     model when one is available (the PROFILE may name it), report `review-2.md`. If the one named is
     unavailable, wait or ask the human; never drop it. A verifier that finds a risk zone the line
     missed says so, and the second reviewer is launched.
   - Only the tools each role needs. Claude Code and Codex: the agents installed by `pact install`
     (missing: a default sub-agent and a note to re-run the install); Codex spawns them with
     `fork_turns: "none"`, or they get your whole conversation. No sub-agents: new sessions, in turn.
4. **Merge** the reports into **one** list of fixes. A finding that conflicts with the spec (it asks
   for X, the reviewer says X is wrong): do not choose, ask the human.
5. **After fixes:** a new snapshot; the fixes are `git diff --no-renames <last snapshot> <new one>`.
   One fresh main verifier on them only, given both (the original base still serves for the
   reproduction test); the second reviewer again only when the fixes touch a risk zone (step 2 on that
   diff). Same report files, under `## Round <n>`. Max 3 rounds, then the human.
6. **Present the reports verbatim** to the human (paths plus their verdict lines), then your own
   summary. Never paraphrase a verifier's verdict.
