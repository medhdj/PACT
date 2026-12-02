# Setting up a project

A project's PACT files live **inside the project**, in a `.pact/` folder at the root of its main
checkout:

```
my-app/                       the project's repository (main checkout)
└── .pact/
    ├── PROFILE.md            one-page description agents need to work on the project
    ├── knowledge/            durable, human-approved facts
    │   ├── decisions.md
    │   ├── pitfalls.md
    │   └── review.md
    └── chantiers/            one folder per chantier
        └── <chantier>/
            ├── STATE.md  TASKS.md  HANDOFF.md  RETRO.md
            └── reports/
```

**Worktrees.** Agents always use the `.pact/` of the repository's *main checkout*, found through
git (`git rev-parse --git-common-dir`). Every worktree of the repository therefore shares the same
`.pact/`, whether it is committed or not, and a chantier's state is never split between worktrees.

**Git.** PACT does not decide whether `.pact/` is committed:

| Choice | When | How |
|---|---|---|
| Committed with the project | The team uses PACT, or you want the knowledge versioned with the code | Commit `.pact/` like any folder |
| Local only | You use PACT alone on a shared repository | Ignore it, e.g. add `.pact/` to `.git/info/exclude` (local, not shared) |

Record the choice in the profile's *Git rules* so agents respect it.

## 1. Create the folder

From inside the project (main checkout or any worktree):

```bash
cd ~/code/my-app
pact init
pact doctor        # "Project PACT folder: ~/code/my-app/.pact"
```

`pact init` copies the templates. It does not touch git.

## 2. Fill the profile with an agent

Open a new agent session in the repository and paste:

```
Fill .pact/PROFILE.md (in the main checkout) for this repository.
- Stack: language, framework, build system, min/target versions, key libraries.
- Proof commands: setup, build, unit tests (all and one module), lint, instrumented/e2e.
  Run each command and keep only the ones that work; note their duration.
- Module map: each module, its responsibility, its main dependencies.
  If it does not fit in ~15 lines, put it in .pact/knowledge/modules.md and link it.
- Hot files: files many changes tend to touch (build config, dependency catalog, manifest,
  navigation, dependency injection setup, …). Use git history to find them:
  the most frequently changed files across unrelated commits.
- Risk zones: auth, payment, personal data, security, CI/release, data migrations, and anything
  this codebase treats as critical.
- Conventions: architecture pattern, naming, testing style, anything a newcomer gets wrong; the languages used (conversation, PACT files, tickets, code).
- Git rules: base branch, branch naming, whether .pact/ is committed or local. In the ```pact
  block, replace every <fill>: the commit message format as a regex (from the project's conventions
  and git history), forbidden trailers, files agents never commit, risk-zone and hot-file paths as
  globs, secret files agents must never read (files, not environment variables); `none` when empty.
  Keep "never push" and "agent_commits: human"; the human decides on "guarded".
- Shared tools: the shared tools agents may use on this project (ticketing, wiki, observability,
  remote config, chat), read-only by default; list exceptions only when the human gives them.
- Keep the whole file to one screen. Mark anything you are unsure about with (?).
Do not modify anything else in the repository. Show me the result.
```

Then **read the profile yourself** and fix it. Every agent will trust it, so mistakes here spread
everywhere. Run `pact doctor`: it reports the guard config as `valid` or lists each error with its
line, then prints the rules in force. Until the block is valid, every `git commit` by an agent is refused.

### What a good profile looks like

- Fits on one screen. Details go to `knowledge/` and are linked.
- Proof commands are exact and verified, including a **fast per-module command** (agents run it often).
- Hot files and risk zones are explicit lists of paths or patterns, not descriptions.
- `Max parallel workers` reflects what the machine can actually run (builds are heavy).
- **A fresh worktree builds.** Test it: `git worktree add` a clean one and run the build command.
  Anything it needs that git does not provide goes to user-level config (Gradle: `~/.gradle/init.d/`
  for repository tweaks, `~/.gradle/gradle.properties` for properties; env vars in your shell
  profile), or into an idempotent script named under *New worktree setup*.

Example of filled sections (Android project):

```markdown
## Proof commands
| Purpose | Command |
|---|---|
| Build | ./gradlew assembleDebug |
| Unit tests (one module) | ./gradlew :feature-login:testDebugUnitTest |
| Lint | ./gradlew lintDebug detekt |
| Instrumented (one at a time) | ./gradlew :app:connectedDebugAndroidTest |

## Hot files (never edited by two tasks in parallel)
- gradle/libs.versions.toml, settings.gradle.kts, build.gradle.kts (root)
- app/src/main/AndroidManifest.xml
- app/src/main/res/navigation/*.xml
- **/di/*Module.kt
```

## 3. Seed the knowledge folder

| File | Content |
|---|---|
| `decisions.md` | Architecture and product decisions, with why and rejected options |
| `pitfalls.md` | Traps: symptom, cause, what to do instead |
| `review.md` | What failure looks like in this codebase; what reviewers must check and skip |
| *(your own)* | e.g. `modules.md`, `architecture.md`, `testing.md` — link them from the profile |

Start small: fill `review.md` now (reviewers use it from day one) and let the other files grow from
chantier retros. A starter prompt:

```
Read .pact/PROFILE.md and this repository.
Draft .pact/knowledge/review.md: what failure looks like in this codebase, what a reviewer must
always check, what to skip (generated code, formatting). Max 30 lines.
```

## 4. Create a chantier when needed

```bash
pact new-chantier login-migration
```

Creates `.pact/chantiers/login-migration/STATE.md` (and `reports/`) in the main checkout, even when
run from a worktree. See [Workflows](workflows.md#chantier).

A chantier lives in the repository whose code it changes. When a study concludes that the code
belongs in another repository, create that project (`pact init`, then its profile), copy the chantier
folder into its `.pact/chantiers/`, and replace the old folder with a `STATE.md` that points to the new
location. Paths into the first project become absolute and are read-only sources.

## 5. Keep it alive

- Update the profile when commands, modules or risk zones change.
- If `.pact/` is committed, review its changes like code.
- Run a [lead gardening session](workflows.md#lead) every few weeks.

## Re-cloning the repository

A fresh clone has none of the local-only files. If `.pact/` is local, a re-clone loses the
project's PACT files unless you copy them, and their ignore rules first:

1. Keep the old clone (rename it) until the new one is checked.
2. Clone at the same path, so tools, worktree paths and agent transcripts still match.
3. Copy `.git/info/exclude` **first**, then `.pact/` and the other local files (agent files, local
   settings, keystores: copy them, don't open them). In that order, `git status` stays empty.
4. Run `pact permissions` again: it writes `.claude/settings.local.json` for the new clone.
5. Recreate the worktrees you still need. Old worktrees belong to the old clone.

**When the remote history was rewritten** (for example to purge a secret), commit hashes change
and the old clone may still hold the purged content:
- Never push or fetch between the old and the new clone. Move local work as patches
  (`git format-patch`, then `git am` on the new base).
- Find the new base by subject and author date, not by hash. Check the ported branch has the same
  files as before (`git ls-tree -r` on both).
- Branches already on the remote need nothing: they were rewritten with it.
- Update the hashes cited in `STATE.md` files, then delete the old clone.
