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
- **Hard limits** (deny rules) for what must never happen: push, reading keystores.
- **A commit guard** that checks every agent commit against the project's rules.
- **A classifier** (Claude Code auto mode) for everything else.
- **Independent verification and the human gate** for the content of the change (MANIFEST,
  "Three levels of verification").
- **The push** stays human: nothing leaves the machine without you.
- **Writes to shared tools** (ticketing, wiki, chat, observability) ask you first.

## What PACT installs

| Where | Command | Content |
|---|---|---|
| `~/.claude/settings.json` (every project, every worktree) | `pact install --claude` | `defaultMode: auto`; deny `git push`, the GitHub MCP tools that write to the remote, and reading `*.jks`, `*.keystore`, `*.p12`; ask before MCP tools that write (see *Shared tools*); read access to `~/pact`; two auto-mode hard rules (no push and no merge, by any vehicle) and one soft rule (shared tool writes); the commit guard hooks (`bin/pact-claude guard-pre`, `guard-post`) |
| `<main checkout>/.claude/settings.local.json` (local, shared by the repository's worktrees) | `pact permissions` | `.pact/` as a working directory (state files and reports written without prompts); deny reading the PROFILE's `secret_files` |

Both commands show a diff and ask before writing, and keep a backup next to the file. They merge
into your existing settings (other hooks, rules and keys are kept) and can be re-run safely.
`pact uninstall` removes the user-level entries, except `defaultMode`.

The auto mode configuration is read only from user (or managed) settings, never from a project's
files: a repository cannot widen its own permissions. An agent cannot do it either: the classifier
blocks an agent that edits its own permission settings. You run these commands yourself.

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
| `secret_files` | file globs agents never read (`pact permissions` turns them into deny rules); not environment variable names |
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
- **Ask rules** on MCP tool names containing a write verb: `mcp__*__*create*`, `*edit*`, `*update*`,
  `*delete*`, `*add*`, `*send*`, `*comment*`, `*transition*`… They ask in every mode. A tool whose
  name has no such verb, or a read tool whose name contains one, is missed or asked needlessly.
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

PACT does not write these entries: they widen trust and depend on the machine. Keep `"$defaults"` in
any list you edit, or you discard the built-in rules.

Review the draft before accepting it, then run `claude auto-mode critique`. Common problems:
- an entry that pins *Trusted repo* to one repository: it applies to every project, so other
  repositories (including `~/pact`) stop being trusted; keep the default wording;
- host names containing `prod` (e.g. an artifact repository) read as production targets: say they
  are read-only artifact repositories;
- an internal package registry makes public registries look like a bypass: say which public
  registries the build already declares (e.g. Google Maven, Maven Central);
- secret *names* (in CI files) listed as sensitive data: only the values are sensitive;
- adding personal accounts or "all of github.com" to Source control: keep them out;
- signing keys listed as files that must never be read: builds and signing tools (`./gradlew
  assemble*`, `keytool -list`) read them legitimately; forbid direct dumps (printing, encoding,
  copying the file or its passwords) instead;
- a CI job that prints secrets: block running it **and** reading its logs, where the values appear;
  a hard rule if only humans should run it;
- a deploy rule that mentions the push that triggers it: it contradicts the push hard rule; say
  pushes stay forbidden regardless;
- a soft rule without a name or a **must name:** slot: the classifier improvises what consent clears
  it; name the rule and say what the human must name (e.g. the workflow and the target track).

The critique always finds another case: its job is to look for gaps. Fix what blocks normal work or
leaves a real hole, then stop; adjust later from what is actually denied (`/permissions`, *Recently
denied*).

An agent cannot fix these entries for you: the classifier blocks an agent that edits its own
permission settings, even when you agreed in general terms. Apply corrections yourself.

## Orchestration tools

Workers launched by an orchestration tool may not start in auto mode. Interactive terminal sessions
start in auto mode; sessions started through the Agent SDK use the configured `defaultMode`, if the
tool loads user settings. Check a worker's transcript:

```bash
grep -o '"permissionMode":"[a-zA-Z]*"' ~/.claude/projects/<worker project>/*.jsonl | sort | uniq -c
```

The adapter of each tool records what was observed (`adapters/<tool>.md`).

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
  command that only prints the words (`echo 'git push'`) is refused too.
- The guard needs `python3`. It reads only simple commands, by design. It checks `git commit`
  only; other commands that create commits ask you, since it cannot check their content.
- Read deny rules apply to file tools and to commands that name the file (`cat`, `sed`, …), not to a
  `grep -r` over a folder.
- Codex: `pact install --codex` installs the same guard (hooks), exec rules against push and merge,
  a permission profile (workspace sandbox with network on, as with Claude Code; keystores never
  read), and approval for MCP write tools. Mechanisms and gaps: [What PACT promises](promises.md).

References: [Configure permissions](https://code.claude.com/docs/en/permissions),
[Permission modes](https://code.claude.com/docs/en/permission-modes),
[Configure auto mode](https://code.claude.com/docs/en/auto-mode-config),
[Hooks](https://code.claude.com/docs/en/hooks).
