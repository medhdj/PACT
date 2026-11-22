# Project profile: <project>

mode: solo-local   # solo-local | pilot | team  (see MANIFEST §8)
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
- Session reminder after (hours): 48   (optional; past it, a turn-end hook suggests /pact-handoff)
- Session reminder after (USD): 100    (optional; same, on the session's cost)

## Git rules for agents
- Base branch: <develop | main>
- Branch naming: <feature/…, fix/…, poc/…>
- Never push.
- Agent commits: <human approval | guarded> (guarded: the commit guard checks every agent commit; ~/pact/docs/permissions.md)
- Commit message (regex, first line): <in backticks, e.g. `^(PROJ-[0-9]+|NO-TICKET) \| .+`>
- Commit trailers forbidden: <e.g. Co-Authored-By, or none>
- `.pact/` is: <committed with the project | local only (ignored)>
- Never committed by agents: <globs in backticks, e.g. `.pact/` when local, `CLAUDE.local.md`, `.claude/`, `.orca/`>
- Commit needs a human (globs): <risk-zone and hot-file paths in backticks, e.g. `.github/workflows/**`, `**/auth/**`>
- Secret files (never read): <globs in backticks, e.g. `*.jks`, `.env*`; then run `pact permissions`>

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
