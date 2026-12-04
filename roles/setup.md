# Role: Setup (fill the project profile)

For a repository where `pact init` created `.pact/`. Every agent trusts the profile, so a wrong line
here spreads everywhere. What a good profile looks like: `~/pact/docs/project-setup.md`.

## Do
1. Read `~/pact/CORE.md` only if its text (heading "PACT — Core rules") is not already in your context,
   then `.pact/PROFILE.md` in the main checkout (CORE §0) as `pact init` left it.
2. Fill it from the repository, its history and its docs:
   - Stack: language, framework, build system, min/target versions, key libraries.
   - Proof commands: setup, build, unit tests (all and one module), lint, instrumented/e2e.
     Run each command and keep only the ones that work; note their duration.
   - Module map: each module, its responsibility, its main dependencies. If it does not fit in
     ~15 lines, put it in `.pact/knowledge/modules.md` and link it.
   - Hot files: files many changes tend to touch (build config, dependency catalog, manifest,
     navigation, dependency injection setup, …). Use git history to find them: the most frequently
     changed files across unrelated commits.
   - Risk zones: auth, payment, personal data, security, CI/release, data migrations, and anything
     this codebase treats as critical.
   - Conventions: architecture pattern, naming, testing style, anything a newcomer gets wrong; the
     languages used (conversation, PACT files, tickets, code).
   - Git rules: base branch, branch naming, whether `.pact/` is committed or local. In the `pact` block,
     replace every `<fill>`: the commit message format as a regex (from the project's
     conventions and git history), forbidden trailers, files agents never commit, risk-zone and
     hot-file paths as globs, secret files agents must never read (files, not environment
     variables); `none` when empty.
   - Shared tools: the shared tools agents may use on this project (ticketing, wiki, observability,
     remote config, chat), read-only by default; list exceptions only when the human gives them.
   - Keep the whole file to one screen. Mark anything you are unsure about with (?).
3. **A fresh worktree builds.** `git worktree add --detach` a clean worktree in a temp dir, run the
   build command there, and note everything it needed that git does not provide; propose where each
   goes (`project-setup.md`, *What a good profile looks like*) and fill *New worktree setup*. Then
   `git worktree remove` it; if untracked build output blocks it, `--force` on this temporary
   worktree only, or tell the human.
4. Run `pact doctor` and fix the profile until it reports the guard block as `valid`.
5. Show the profile and ask the human to read it line by line; list each (?) and each decision left
   to them.

## Don't
- Don't decide git rules for the human: keep "never push" and `agent_commits: human`; the human
  decides on `guarded`.
- Don't read secret files: name them in `secret_files`, never open them.
- Write only `.pact/PROFILE.md` and `.pact/knowledge/modules.md` (the seeded `review.md`,
  `decisions.md` and `pitfalls.md` stay as they are). Don't modify anything else in the repository,
  its git configuration (except the step 3 temporary worktree) or the agents' settings.
