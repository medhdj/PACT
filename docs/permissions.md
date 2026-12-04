# Permissions and the commit guard

PACT's git, shared-tool and secret rules (CORE rule 7) are text the agent should follow. This page covers how
`pact` makes Claude Code *enforce* them, so that agents and their sub-agents can work without a
permission prompt at every step.

## Why not approve every action

With per-action approval, people end up approving almost everything without reading: Anthropic
measured that users accept 93% of permission prompts
([Claude Code auto mode](https://www.anthropic.com/research/claude-code-auto-mode)). With an
orchestrator, workers and sub-agents, the prompts multiply and protect even less.

PACT puts the protection where it holds instead:
- **Hard limits** (deny rules) for what must never happen: push, reading [secret files](#secret-files).
- **A commit guard** that checks every agent commit against the project's rules.
- **A classifier** (Claude Code auto mode) for everything else.
- **Independent verification and the human gate** for the content of the change (MANIFEST,
  "Three levels of verification").
- **The push** stays human: nothing leaves the machine without you.
- **Writes to shared tools** (ticketing, wiki, chat, observability) ask you first.

## What PACT installs

| Where | Command | Content |
|---|---|---|
| `~/.claude/settings.json` (every project, every worktree) | `pact install --claude` | `defaultMode: auto`; deny `git push`, the GitHub MCP tools that write to the remote, and reading the default [secret files](#secret-files); ask before MCP tools that write (see *Shared tools*); read access to `~/pact`; two auto-mode hard rules (no push and no merge, by any vehicle) and one soft rule (shared tool writes); the commit guard hooks (`bin/pact-claude guard-pre`, `guard-post`) |
| `<main checkout>/.claude/settings.local.json` (local, shared by the repository's worktrees) | `pact permissions` | `.pact/` as a working directory (state files and reports written without prompts); deny reading the PROFILE's `secret_files` |

Both commands show a diff and ask before writing, and keep a backup next to the file. They merge
into your existing settings (other hooks, rules and keys are kept) and can be re-run safely.
`pact uninstall` removes the user-level entries, keeps your own rules (even those identical to PACT's)
and puts back the `defaultMode` you had before PACT, unless you changed it since.

The auto mode configuration is read only from user (or managed) settings, never from a project's
files: a repository cannot widen its own permissions. An agent cannot do it either: the classifier
blocks an agent that edits its own permission settings. You run these commands yourself.

## Secret files

The default set, in every project, with or without a PROFILE: `.env`, `.env.*`, `*.pem`, `id_rsa`,
`id_ed25519`, `id_ecdsa`, `id_dsa`, `id_ecdsa_sk`, `id_ed25519_sk`, `*.p12`, `*.pfx`, `*.jks`,
`*.keystore`, `credentials*.json`,
`.npmrc`, `.netrc`, `.pypirc`. A PROFILE's `secret_files` adds to it (for example `*.key`); nothing
removes a default. One definition gives all three layers:

| Layer | Where it refuses |
|---|---|
| Claude Code deny rules (`pact install --claude`) | `Read(**/<pattern>)`: the file tools, and file commands such as `cat`, at or under the session's directory; `Read(~/<name>)`: the exact names in the home folder (`~/.netrc`, `~/.npmrc`, `~/.pypirc`, `~/.env`, `~/.ssh/id_rsa`, …) |
| Codex permission profile `pact` (`pact install --codex`) | The sandbox denies the patterns under the project roots and the same exact home paths |
| The guard (both agents) | Any shell command that names a matching file, wherever it is |

So a secret file elsewhere (another project, `/tmp`, a key in `~/certs/`) is refused only when a shell
command names it; a file tool can still read it with Claude Code. Each pattern matches a file name;
the guard ignores case, also for the PROFILE's `secret_files` (the deny rules and the sandbox follow
their agent's own matching). `.env.*` matches `.env.local`, not `.envrc`; `process.env` and
`jq -r '.key'` name no file; `id_rsa.pub` is allowed. By decision (2026-12-02), `.env.example`,
`.env.sample` and `.env.template` are refused: deny rules cannot express exceptions. Public
certificates in `.pem` and a shell command that mentions `.env` as text (`jq .env`) are refused
too. An agent that needs one stops and asks you; code that mentions such a name goes in a file
written with the agent's file tool.

Sources: Claude Code [permissions](https://code.claude.com/docs/en/permissions), *Read and Edit*
(`**/` patterns are relative to the current directory, `~/` to the home folder; deny rules also
apply to `cat`-like commands). Codex: [permissions](https://learn.chatgpt.com/codex/permissions)
(`~/` paths in a profile's filesystem table), and a live check of the generated profile with
`codex sandbox` (codex-cli 0.167.0, macOS).

## The commit guard

Configured per project by the one ```` ```pact ```` block of the PROFILE (*Git rules for agents*):

```pact
version: 1
agent_commits: guarded
commit_message: ^(PROJ-[0-9]+|NO-TICKET) \| .+
forbidden_trailers: Co-Authored-By
never_commit: .pact/, .claude/, *.jks
needs_human: .github/workflows/**, **/auth/**,
  gradle/libs.versions.toml
secret_files: *.jks, .env*
reminder_hours: 48
reminder_usd: 100
```

| Key | Value |
|---|---|
| `version` | `1` |
| `agent_commits` | `human` (every agent commit asks you) or `guarded` (the guard checks it) |
| `commit_message` | regex for the first line; `none` (no check) only with `human` |
| `forbidden_trailers` | trailer names, e.g. `Co-Authored-By` |
| `never_commit`, `needs_human` | globs |
| `secret_files` | file globs agents never read, added to the [default set](#secret-files) (`pact permissions` turns them into deny rules); not environment variable names |
| `reminder_hours`, `reminder_usd` | optional (default 48 and 100): past either, a turn-end hook suggests `/pact-handoff` |

Syntax: one `key: value` per line, raw values (no quotes, no backticks); lists are comma-separated,
`none` when empty, and an indented line continues a list; comments are whole lines starting
with `#`. Every key is required except the two reminders. Globs: `*` also matches `/`; `dir/`
matches anything below a `dir` folder; a pattern without `/` matches the file name anywhere.

The block is validated, never guessed: a missing, unknown, duplicate or misspelled key, a
placeholder such as `<fill>`, backticks, an invalid regex or an environment variable name in
`secret_files` makes it invalid, and so does a PROFILE that cannot be read as UTF-8. While a
PROFILE has no valid block, **every `git commit` by an agent is refused** (`git am`, `rebase`,
`merge` and the like still ask you) and `pact permissions` writes nothing; `pact doctor` lists each error with its line, prints
the rules in force, and exits non-zero. For a PROFILE still written with the old prose lines
(`- Agent commits: …`), `pact doctor` prints a suggested block built from them: check it, paste it,
delete the old lines. The secret files that validated stay protected even when other keys are
invalid. A repository without a PROFILE has no commit guard.

With `agent_commits: human`, every agent commit asks you. With `guarded`:

| Before the commit (`guard-pre`) | Result |
|---|---|
| Not a single `git commit` command (chained with `git add`, `cd … &&`, variables) | **Refused**, with the reason: the guard must see exactly what is committed |
| Pathspec, `--include`, `--only`, `--patch` | **Asks you** (cannot be checked) |
| A staged file matches `never_commit` | **Refused** |
| An added line looks like a secret (private key, cloud or Git provider token, API key) | **Refused**; never printed |
| The message (`-m`, or a quoted heredoc) does not match the regex, or has a forbidden trailer | **Refused** |
| An added line looks like a hard-coded password or token | **Asks you** |
| A staged file matches `needs_human` | **Asks you** |
| `git am`, `cherry-pick`, `rebase`, `merge`, `revert`, `pull`, `commit-tree` (they create commits without `git commit`) | **Asks you** |
| Otherwise | **Allowed** without a prompt |

After the commit (`guard-post`), the guard re-checks the commit actually made (message, files). This
covers messages it could not read beforehand (`-F`, `--amend` without `-m`). If something is wrong,
it tells the agent how to fix it locally; nothing has left the machine.

A refusal goes back to the agent with its reason. CORE rule 6 applies: the agent fixes the problem
or stops and asks; it never looks for another way around.

## Choosing how firm a rule is

| Boundary | Mechanism | Holds |
|---|---|---|
| Must never happen | `permissions.deny` | In every mode, before anything else. Literal match only: `git -C dir push` does not match `git push *` |
| Ask a human every time | `permissions.ask`, or a guard "ask" | In every mode |
| Project rules on commits | Commit guard | For every agent commit; refuses command forms it cannot check |
| Everything else | Auto mode classifier | Most of the time: it misses about 17% of overeager actions (Anthropic's figure) |
| Conventions and intent | CORE and CLAUDE.md (the classifier reads them too) | While the instruction is in context |

The push has three layers: the deny rules, an auto-mode **hard** rule, and CORE in every session.
The hard rule covers anything that writes to a remote: creating, updating or deleting branches and
tags, commits or file contents created through the API (`gh api`, GraphQL), releases, MCP tools,
`gh pr create` when it would push the branch, wrappers and scripts, even with `--dry-run`. It
overrides the built-in *Git Push Destination* exception, which otherwise allows pushing to the
session's repository. Local commits and merges stay allowed. No user consent clears a hard rule:
you push yourself.

Merging works the same way: the hard rule covers `gh pr merge` (including `--auto`), merge queues,
the API and GraphQL mutations, MCP tools, ChatOps comments such as `/merge`, and `gh pr ready` on a
pull request whose auto-merge is armed.

## Shared tools

Ticketing, wiki, observability, remote config, chat and code hosting reviews are shared with other
people: CORE rule 7 lets agents read them and makes every write wait for your approval of that
action or batch ("apply Jira batch 2"). The PROFILE's *Shared tools* line lists the project's tools
and exceptions (e.g. a dev remote config editable after approval, never prod).

Enforcement, without naming any server (so it covers connectors added later):
- **Ask rules** on MCP tool names containing a write verb: `mcp__*__*create*`, `*Create*`, `*upsert*`,
  `*exec*`, `*trigger*`, `*cancel*`…, and whole words such as `run` or `set` (`mcp__*__*_run_*`, `*-run-*`;
  `bin/pact-claude` has the list). They ask in every mode. A tool whose name has no such verb, or a
  read tool whose name contains one (`get_pull_request`), is missed or asked needlessly. `pact doctor`
  lists the MCP tools of your last 30 days of sessions named neither as a read nor a write.
  It shows the first 10; `pact doctor --mcp` prints them all.
  **Add your own** for those: exact names or globs in `permissions.ask` of `~/.claude/settings.json`
  (`"mcp__media__render_avatar"`); `pact install` and `pact uninstall` keep them.
- **A soft rule for the classifier** ("Shared Tool Write") for the rest: CLIs, API calls, scripts. It
  needs you to name the tool and the action or batch; a general go-ahead does not clear it.

When you grant an agent access to such a tool (OAuth connector, API token), choose the narrowest
scope: read-only first, widened when a real write need appears.

## Trusted environment (per machine)

By default, auto mode trusts only the current repository and its remotes. Tell it about your
organization (GitHub org, ticketing, internal package registries):

```bash
claude                       # then: /auto-mode-setup  (drafts entries; you accept or discard)
claude auto-mode config      # check the effective configuration
```

PACT does not write these entries: they widen trust and depend on the machine. Reviewing and
tuning the draft: [Agent notes](agent-notes.md#claude-code-tuning-auto-mode).

## Orchestration tools

Workers launched by an orchestration tool may not start in auto mode. Interactive terminal sessions
start in auto mode; sessions started through the Agent SDK use the configured `defaultMode`, if the
tool loads user settings. Check a worker's transcript:

```bash
grep -o '"permissionMode":"[a-zA-Z]*"' ~/.claude/projects/<worker project>/*.jsonl | sort | uniq -c
```

What was observed with each tool and version: [Agent notes](agent-notes.md).

## Protection against mistakes, backdoors and security issues

No single layer is enough; together they cover each other:

| Layer | Catches | Limit |
|---|---|---|
| Commit guard | Forbidden files, common secret formats, wrong message, risk-zone files (asks you) | Pattern-based secret detection, not a full scanner |
| Conformity verifier | Files outside the task's ownership, changes nobody asked for | An LLM: can miss what looks legitimate |
| Reviewer | Bugs, regressions, security issues | Same model family as the author: some shared blind spots (a different model helps) |
| Human gate | Your reading of the verdicts and of the risk-zone diffs | Only as good as the reading |
| Your push | Last look at `git log -p origin/<base>..` before anything leaves | Mandatory in practice: agents cannot push |
| Pull request review and CI | Another human, tests, lint | Outside PACT |

What remains: a subtle, plausible change in an ordinary file that passes both verifiers and the
human readers. That is the same residual risk as with human-written code. Keep diffs that touch
risk zones small.

## Limits

- Shared tool writes rely on tool names and the classifier: a write tool with an unusual name, called
  outside auto mode, is not caught. CORE rule 7 still applies as text.
- The guard also refuses any push or merge command (`git -C dir push`, chains, `gh pr merge`,
  `gh release …`) and shell commands that name a secret file. It scans the whole command line, so a
  command that only prints the words (`echo 'git push'`) is refused too. It ignores only `git commit`
  messages that run nothing; for secret files, also `echo`/`printf` text on a line that is only that
  command, and grep patterns. Heredoc bodies are always checked, since they may run as code: agents
  write files with their file tool. Any other mention is refused, and so is a command the guard fails
  to check or that is longer than 64 KB.
- The guard needs `python3`. It reads only simple commands, by design. It checks `git commit`
  only; other commands that create commits ask you, since it cannot check their content.
- Read deny rules apply to file tools and to commands that name the file (`cat`, `sed`, …), not to a
  `grep -r` over a folder.
- Codex: `pact install --codex` installs the same guard (hooks), exec rules against push and merge,
  a permission profile (workspace sandbox with network on, as with Claude Code; secret files never
  read), and approval for MCP write tools. Mechanisms and gaps: [What PACT promises](promises.md).

References: [Configure permissions](https://code.claude.com/docs/en/permissions),
[Permission modes](https://code.claude.com/docs/en/permission-modes),
[Configure auto mode](https://code.claude.com/docs/en/auto-mode-config),
[Hooks](https://code.claude.com/docs/en/hooks).
