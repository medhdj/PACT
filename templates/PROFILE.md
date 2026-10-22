# Project profile: <project>

repo: <git remote url, e.g. git@github.com:org/app-android.git>
aliases: <other remote urls or folder names that identify this project>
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

## Environment & parallelism
- Max parallel workers on this machine: 2
- Shared resources to plan (ports, local DB, emulator, daemons):

## Git rules for agents
- Base branch: <develop | main>
- Branch naming: <feature/…, fix/…, poc/…>
- Never push. Commit only with human approval.
- Not committed (local only): CLAUDE.local.md, AGENTS.md (local), .claude/, docs-local/, .orca/

## Tooling
- Orchestration: <Orca | none>
- Ticketing: <Jira project key / URL>
- Review rules: <link to a REVIEW.md, or "see knowledge/review.md">

## Knowledge index
- [Decisions](knowledge/decisions.md)
- [Pitfalls](knowledge/pitfalls.md)
- [Review rules](knowledge/review.md)
