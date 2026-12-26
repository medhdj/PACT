# What PACT promises, whatever the agent

PACT makes the same promises with every supported agent. Each agent keeps them with its own
mechanisms; this page says which one, and where a promise is weaker. `pact doctor` checks what is
installed on the machine.

An agent PACT does not configure (Cursor, Copilot, …) still gets the method if it reads
`~/pact/CORE.md`, but none of the promises marked *enforced* below: they are then instructions only.

## The promises

| # | Promise | Claude Code | Codex |
|---|---|---|---|
| 1 | The core rules are in every session | `~/.claude/CLAUDE.md` imports `CORE.md` | `~/.codex/AGENTS.md` holds a copy of `CORE.md` (Codex has no import); `pact doctor` says when the copy is outdated |
| 2 | Every role is one command away | Skills `/pact-<role>` | Skills `$pact-<role>` (in `~/.agents/skills/`) |
| 3 | Agents never push or merge, whatever the form (*enforced*) | Deny rules on `git push`, the guard hook (forms below), auto mode hard rules (which also name API and other forges' forms) | Exec rules (`~/.codex/rules/pact.rules`, refused in every mode, even before the hooks are trusted: the forms below that need no flag, as exact prefixes: `git push`, `gh pr merge`, `glab mr merge`, `az repos ref create`, `tea pr merge`, the release commands, …) and the same guard hook (`bin/pact-codex` loads it from `bin/pact-claude`) |
| 4 | Agent commits follow the PROFILE's validated ```` ```pact ```` block: forbidden files, secrets, message (*enforced*) | Commit guard hooks; doubtful cases ask you; a missing, invalid or unreadable block refuses every `git commit` (`git am`, `rebase`, `merge` still ask) | Same guard; Codex hooks cannot ask, so doubtful cases are refused and the agent hands the command to you |
| 5 | Secret files are never read (*enforced*): the [default set](permissions.md#secret-files) and the block's valid `secret_files` | Deny rules on reading the default set under the session's directory and its exact names in the home folder (`~/.netrc`, `~/.ssh/id_rsa`, …), and the block's valid `secret_files` (`pact permissions` refuses while the block is invalid); the guard refuses shell commands that name one (only `git commit` messages, `echo`/`printf` text on a line of its own and grep patterns are ignored; heredoc bodies are always checked, so agents write files with their file tool; a guard error or a command over 64 KB is refused) | Default permission profile `pact` (sandbox denies reading the default set under the project roots and its exact names in the home folder); the same guard for shell commands (the default set and the block's valid `secret_files`) |
| 6 | Every write to a shared tool waits for your approval (*enforced* for MCP tools; an instruction for CLI and API writes) | Enforced: `ask` on MCP tools whose name has a known write verb (your own `permissions.ask` rules add to them); `pact doctor` lists recent MCP tools named neither as a read nor a write. Instruction: CLI and API writes, judged by an auto mode soft rule | Enforced: MCP servers without their own setting are set to ask for the tools Codex treats as writes (`default_tools_approval_mode = "writes"`: every tool its server does not annotate `readOnlyHint: true`, unannotated tools included). Instruction: CLI and API writes, CORE rule 7 only |
| 7 | Verification runs in fresh, lean contexts | Agents `pact-conformity` (lighter model) and `pact-reviewer`, limited tools | Agents `pact-conformity` (lighter model) and `pact-reviewer` in `~/.codex/agents/`, unneeded features off |
| 8 | Few permission prompts, limits kept | Auto mode; `.pact/` as a working directory (`pact permissions`) | Workspace sandbox (no prompt inside the worktree), with network on, local (adb, emulators, local servers) and remote (dependencies), as with Claude Code |
| 9 | Cost is measurable per task | `pact metrics` reads the logs | `pact metrics` reads the rollouts (`~/.codex/sessions`): tokens per task, role and sub-agent; no dollar cost yet (see below) |
| 10 | A session too old or too costly is visible (`docs/metrics.md`, session reminder) | `Stop` hook: one line past 48 h or $100 (PROFILE may change them), sub-agents included | Same `Stop` hook (trusted like the others); age only, as Codex calls have no price, and the session's own rollout only (sub-agents not included) |

The guard hook, the same for both agents, refuses on any shell line (chains, the tool run by a path,
git's global options such as `-C dir`, `--git-dir .git` or `--git-dir="a b"`, flags between words, code
in a quoted word or a substitution: `bash -c '…'`, `"$(…)"`, backticks): `git push`, `git subtree push`; GitHub `gh pr merge`, `gh repo sync`,
`gh release create|upload|edit|delete`; GitLab `glab mr merge|accept`, `glab mr create --auto-merge`,
`glab release create|upload|update|delete`, `glab repo mirror|publish`, `glab api` on a merge endpoint
or a GraphQL mutation that accepts or auto-merges a merge request; Azure DevOps `az repos pr update
--status completed`, `--auto-complete` or `--bypass-policy` on `az repos pr create|update`, `az repos ref
create|delete`, `az repos import create`; Gitea and Forgejo `tea pr merge`, `tea release
create|edit|delete`, `tea release assets create|delete`, `tea api` writing to a pull request's merge
endpoint. A quoted value (`--title 'a; b'`) hides nothing. Reads of the same tools (`glab mr view`,
`az repos pr show`, `tea pr list`, …) pass; a mention in quoted text (`echo 'glab mr merge'`) is
refused, as for `git push`, and so is a forge command with more than 16 flags in a row (not checked).
A guard check that runs longer than 5 s refuses the command (both agents; the hooks time out at 15 s).

## What the default guard covers

Counted from `bin/pact-claude`. A command counts once by its words, whatever the flags that make it
refused (`az repos pr update` once, for `--status completed`, `--auto-complete` and `--bypass-policy`);
aliases such as `glab mr accept` or `tea pr merge` are not counted again; only commands the guard's own
check refuses count.

<!-- guard-coverage:start -->
| Family | Mechanism | Count |
|---|---|---|
| Push, merge and release commands in a shell | refused (guard hook) | 29 commands: 8 git and `gh`, 9 `glab`, 5 `az`, 7 `tea` |
| Commit commands: `git commit`, `am`, `cherry-pick`, `rebase`, `merge`, `revert`, `pull`, `commit-tree` | in a PACT project, `git commit` checked against the PROFILE's `pact` block; the others need your approval (refused on Codex) | 8 commands |
| Secret file reads | refused (deny rules or sandbox, and the guard hook) | 17 file patterns |
| GitHub MCP tools: file pushes, merge, branch update | refused (Claude Code deny rules, server named `github`) | 5 tools |
| MCP tools that write to a shared tool | ask, in every mode (Claude Code) | 237 name rules, from 69 verbs and 11 whole words |
<!-- guard-coverage:end -->

Coverage example: the tools of GitHub's official MCP server (`github/github-mcp-server`, release v2.4.2,
names from its README), listed in `tests/fixtures/github-mcp-tools.txt`, with the server named `github`.
A tool is refused when a deny rule names it, asks when its name matches a rule above, is a read when it
does not and holds a read verb (`get`, `list`, `search`, …), and is neither otherwise; `pact doctor`
lists the last group among the tools you use.

```
$ python3 .github/scripts/guard_coverage.py tests/fixtures/github-mcp-tools.txt github
98 tools: 5 refused, 35 ask, 55 are reads, 3 are neither: dismiss_notification, star_repository, unstar_repository
```

`python3 .github/scripts/guard_coverage.py` prints the table. What the guard does not cover:
[Where a promise is weaker](#where-a-promise-is-weaker-and-why).

## Where a promise is weaker, and why

| Agent | Gap | Effect | What covers it |
|---|---|---|---|
| Codex | Hooks run only once trusted (`/hooks` in Codex, once per change of the hook) | Until then, 3 relies on the exec rules alone and 4 is not checked | `pact doctor` reports untrusted hooks |
| Codex | A hook cannot ask, only allow or refuse | A commit the guard cannot check is refused instead of asked | The agent stops and shows you the command; you approve it by running it |
| Codex | The permission profile holds in the default sandbox only | Launched with `--dangerously-bypass-approvals-and-sandbox` or a sandbox flag, secret file reads rely on the guard | Don't launch PACT work with those flags |
| Codex | MCP servers added after `pact install --codex` | Their write tools follow Codex's default | Re-run `pact install --codex`; `pact doctor` lists servers without the setting |
| Codex | No equivalent of Claude Code's auto mode classifier (soft rules in plain language) | With network on, CLI or API writes to a shared tool are not judged by a second model | Workspace sandbox and approvals; CORE rule 7 |
| Codex | A sub-agent inherits the parent's whole conversation unless spawned with `fork_turns: "none"` | A verifier spawned the default way is not fresh (7) | The verification procedure and the agents' description ask for `fork_turns: "none"` |
| Codex | Session reminder (10) | Fires on age only (Codex calls are not priced: the line shows `not priced`), counts the session's own rollout, not its sub-agents, and runs only once trusted | Age still catches the long sessions; a Codex price block in the price table would add the cost |
| Codex | Cost | 9 counts tokens but not dollars: the price table has no Codex model, so Codex calls are listed as not priced (no cost, `null` in `--json`) | Read the tokens; a Codex price block in the price table would close it |
| Both | Secret files outside the project and outside the exact home paths (another project, `/tmp`, `~/certs/x.pem`) | No deny rule or sandbox entry covers them (5): only a shell command that names one is refused; a Claude Code file tool can read them | The guard, for shell commands; keep secrets in the project (ignored by git) or at their usual home path |
| Both | Hooks see shell commands, not what a script does inside | A push hidden in a script or an alias is not seen | Deny and exec rules, the classifier (Claude Code), your review before pushing |
| Both | MCP write tools the agent cannot tell from reads: on Claude Code, a name without a write verb of PACT's list (`render_avatar`); on Codex, a tool its server wrongly annotates `readOnlyHint` | They run without asking (6) | Claude Code: `pact doctor` lists them, your own ask rules, the auto mode soft rule; CORE rule 7 |
| Both | Push, merge and release forms the guard does not list (3): other API calls (`gh api`, `glab api` on refs or releases, `az devops invoke`), raw HTTP calls (`curl` to a forge, Bitbucket, which has no official CLI), unofficial CLIs | Not refused by the guard or the exec rules | The auto mode hard rules (Claude Code); CORE rule 7 |

## Keeping the promises when PACT changes

- A new promise, or a change to one, is written here first, with its mechanism for each agent.
- An agent's mechanism lives in its adapter: `bin/pact-claude` and `bin/pact-codex` (they share the
  guard logic), and the agent part of `pact install`.
- A promise an agent cannot keep is listed in the table above, never left implicit.
