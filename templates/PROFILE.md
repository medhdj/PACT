# Project profile: <project>

last-updated: <YYYY-MM-DD>

> Keep this file short (one screen). Details go in `knowledge/`; link them below.

## Stack
<language, framework, build system, min/target versions, key libraries>

## Proof commands
| Purpose | Command |
|---|---|
| Install / setup | |
| Build | |
| Unit tests (all) | |
| Unit tests (one module) | |
| Lint / static analysis | |
| Instrumented / e2e (run one at a time) | |

## Module map
<module → responsibility → owner/notes; or a link to knowledge/modules.md>

## Hot files (never edited by two tasks in parallel)
- 

## Risk zones (sensitive → human reads line by line)
- 

## Conventions
<architecture pattern, naming, DI, navigation, testing style; links to knowledge/>
- Languages: <conversation with the human>; <PACT files (.pact/)>; <tickets and wiki>; <code, comments, commits, PRs>

## Environment & parallelism
- New worktree setup: <"none: a fresh worktree builds as is" | exact command/script, idempotent>
  (machine-specific settings belong in user-level config, e.g. ~/.gradle/, not in the repo)
- Max parallel workers on this machine: 2
- Shared resources to plan (ports, local DB, emulator, daemons):

## Git rules for agents
- Base branch: <develop | main>
- Branch naming: <feature/…, fix/…, poc/…>
- Never push.
- `.pact/` is: <committed with the project | local only (ignored)>

```pact
# Guard config: read by the commit guard and `pact permissions`, checked by `pact doctor`
# (~/pact/docs/permissions.md). Agents' `git commit` is denied until every value is filled and valid.
# One key per line, raw values (no quotes, no backticks). Lists: comma-separated, none = empty.
# An indented line continues a list. Comments: whole lines starting with #.
version: 1
# human: every agent commit asks you | guarded: the guard checks each agent commit
agent_commits: human
# Regex for the first line, e.g. ^(PROJ-[0-9]+|NO-TICKET) \| .+   (none: no check, human mode only)
commit_message: <fill>
# e.g. Co-Authored-By
forbidden_trailers: <fill>
# e.g. .pact/ (when local), CLAUDE.local.md, .claude/, .orca/
never_commit: <fill>
# Risk-zone and hot-file globs, e.g. .github/workflows/**, **/auth/**
needs_human: <fill>
# Files agents never read, added to the defaults (.env, *.pem, id_rsa, …; see docs/permissions.md),
# e.g. *.key, config/prod.yml (not environment variable names); then run `pact permissions`
secret_files: <fill>
# Optional: past either limit, a turn-end hook suggests /pact-handoff. Defaults:
# reminder_hours: 48
# reminder_usd: 100
```

## Tooling
- Orchestration: <none | tool with an adapter in ~/pact/adapters/, e.g. orca>
- Ticketing: <Jira project key / URL>
- Shared tools (read freely; every write needs human approval unless an exception is given):
  <tool (exception), e.g. Jira, Confluence, Datadog, Remote config (dev config: edits after approval; prod: never)>
- Review rules: <link to a REVIEW.md, or "see knowledge/review.md">

## Knowledge index
- [Decisions](knowledge/decisions.md)
- [Pitfalls](knowledge/pitfalls.md)
- [Review rules](knowledge/review.md)
