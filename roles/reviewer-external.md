# Reviewer: external input (pull request, patch, someone else's branch)

Read this only when the input is a pull request (URL or number), a patch file, or a branch written
by someone else without a PACT spec. Then return to `reviewer.md` step 3; all its rules still apply.

## 1. Get the change
- **Pull request:** `gh pr view <url|number> --json title,body,author,baseRefName,headRefName,files,url`,
  `gh pr diff <url|number>`, and the existing review comments (`gh pr view --comments`, or the API)
  so you don't repeat them.
- **Patch file:** read it; check it applies to the named base with `git apply --check`.
- **Branch:** `git diff <base>...<branch>`.

## 2. Find the intent
There is no PACT spec. Build the intent from the PR description, the linked ticket(s), the commit
messages and the existing discussion. State it in two or three lines at the top of your report. If
it cannot be determined, say so and ask before reviewing.

## 3. Isolate
Never check out the change in a worktree where someone is working. If you need to build or run
tests, create a temporary worktree (for a PR: fetch its head, e.g.
`git fetch origin pull/<n>/head:pr-<n>`, then `git worktree add <tmp> pr-<n>`; for a patch: a
worktree on the base branch, then `git apply`). Run the PROFILE's relevant proof commands there.
Remove the worktree and the temporary branch when done.

## 4. Report locally first
Write the report to `.pact/reviews/<pr-number-or-patch-name>.md`:
- the intent, as you understood it;
- the findings (same format as `reviewer.md`);
- a **draft** of the comments to post: `file:line`, text, and blocking / suggestion. Written for a
  human colleague: factual, constructive, with the failure scenario and a suggested direction;
- a recommendation: approve / comment / request changes.

## 5. Human gate
Stop and show the report. Post nothing. Only if the human explicitly asks: publish the approved
comments as a **pending** (draft) review on the PR; the human submits it. Never approve, request
changes, merge or close on GitHub yourself.
