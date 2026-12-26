# Reviewer: external input (pull request, patch, someone else's branch)

Read this only when the input is a pull request (URL or number), a patch file, or a branch written
by someone else without a PACT spec. Then return to `reviewer.md` step 3; all its rules still apply.

## 0. Preflight (before anything else)
Check that every step below is possible: `gh auth status` (PR) or the patch is readable; the PR head
can be fetched (`git ls-remote origin pull/<n>/head`); if the source looks trusted (author, fork or
patch origin; confirmed in §2), a new worktree can build (PROFILE *New worktree setup* and proof
commands' prerequisites). If anything fails, **stop** and give the human the options: (a) fix the
environment (say exactly what is missing); (b) a degraded review (say exactly what will be skipped;
the report then starts with `DEGRADED:`); (c) stop. Never choose for them.

## 1. Get the change
- **Pull request:** `gh pr view <url|number> --json title,body,author,baseRefName,headRefName,files,url`,
  `gh pr diff <url|number>`, and the existing review comments (`gh pr view --comments`, or the API)
  so you don't repeat them.
- **Patch file:** read it; check it applies to the named base with `git apply --check`.
- **Branch:** `git diff <base>...<branch>`.

## 2. Find the intent
There is no PACT spec. Build the intent from the PR description, the linked ticket(s) with their
comments, remote links and parent epic, the functional spec (search the wiki if the ticket links
none), the commit messages and the existing discussion. Write it to
`.pact/reviews/<pr-number-or-patch-name>/INTENT.md`, with the base, the worktree path, whether the
source is **trusted** (a teammate) or **untrusted** (fork, unknown contributor, patch of unknown
origin), and a **Sources** line: each source read, or not found. If the intent
cannot be determined, say so and ask before going further.

## 3. Isolate
Never check out the change in a worktree where someone is working. Create a temporary worktree
on a local branch named `pr-<n>` (or `patch-<name>`):
- **PR:** fetch its head into a remote-tracking ref, `git fetch origin +pull/<n>/head:refs/remotes/origin/pr/<n>`;
  the worktree starts from `origin/pr/<n>`. **Patch:** the worktree starts from the base branch,
  then `git apply`.
- If the project uses an orchestration tool, create the worktree with it, so it shows in its UI
  (`~/pact/adapters/<tool>.md`, *Worktrees*). Otherwise:
  `git worktree add -b pr-<n> <main checkout>-pr-<n> origin/pr/<n>`.

Trusted source (as recorded in `INTENT.md`): then run the PROFILE's *New worktree setup*.
Untrusted source: create the worktree without setup (with an orchestration tool: its setup
skipped), build and run nothing, and ask the human before any local execution, setup included.

## 4. Verify, then report locally
Follow `~/pact/roles/verification.md`: you write `review.md` yourself (you are the reviewer, so you
run nothing), and a fresh conformity verifier checks the change against `INTENT.md` and runs the
proofs, or only reads the CI status if the source is untrusted.
Then write `.pact/reviews/<name>/SUMMARY.md`:
- the intent, as you understood it;
- the conformity verdict and your findings, as written in their reports;
- a **draft** of the comments to post: `file:line`, text, and blocking / suggestion. Written for a
  human colleague: factual, constructive, with the failure scenario and a suggested direction;
- a recommendation: approve / comment / request changes;
- the cost: output of `~/pact/bin/pact metrics --session current --by role`, without comment (if the review
  spanned several sessions: `~/pact/bin/pact metrics --worktree <review worktree> --by role`).

Then remove the worktree, the `pr-<n>` (or `patch-<name>`) branch and the `origin/pr/<n>` ref (MANIFEST §3 *Work artifacts*: the local
head still equals the fetched head; a patch: after `git add -A`, `git diff --cached` equals the applied patch,
then `git worktree remove --force`), through the orchestration tool if it created the worktree (adapter,
*Worktrees*), and add a *Cleanup* line to SUMMARY.md. Keep `.pact/reviews/<name>/`: a re-review reads it to
look only at new changes and not repeat findings.

## 5. Human gate
Stop and show the report, listing the `feedback/` files about PACT, if any. Post nothing. Only if
the human explicitly asks: publish the approved comments as a **pending** (draft) review on the PR;
the human submits it. Never approve, request changes, merge or close on GitHub yourself.
