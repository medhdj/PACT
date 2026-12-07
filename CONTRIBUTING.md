# Contributing to PACT

Thanks for your interest. PACT welcomes bug fixes, documentation improvements, adapters for new
agents and orchestration tools, and proposals that make the method simpler or more general.

## Before you start

- **Small fixes** (a typo, a broken link, a clear bug in `bin/`): open a pull request directly.
- **Changes to the method** (`CORE.md`, `MANIFEST.md`, `roles/`, `templates/`), a **new agent or
  tool**, or a change to **what the guardrails allow or deny**: open an issue first, with the
  problem you hit and the outcome you want. Agreeing on the problem first saves you a rewrite.
- **Security issues** (a way around the guardrails, a secret read, a push or merge that is not
  caught): do not open a public issue. See [SECURITY.md](SECURITY.md).

## What a good change looks like

PACT holds itself to a few rules. A pull request that breaks one of them will be asked to change.

- **Generic.** Roles and docs never name a specific project, company or machine. What is specific to
  one agent or tool goes in its adapter or in `docs/promises.md`; what is specific to one project
  goes in that project's `PROFILE.md`.
- **Lighter, not heavier.** Agents read these files at every session, so every line has a cost. A
  change that restates an existing rule is declined; a change that removes a rule must show what
  covers it. Prefer deleting to adding.
- **Promises stay honest.** Any change to what is enforced updates
  [docs/promises.md](docs/promises.md) for every supported agent, including where a promise is
  weaker.
- **Claims come with evidence.** "Faster", "cheaper" or "safer" needs a measurement or a reproducible
  case (see [docs/metrics.md](docs/metrics.md) for cost).

## Workflow

PACT uses [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow): short-lived
branches off `main`, merged through a pull request.

1. Fork the repository (maintainers: branch in place) and create a branch named
   `<type>/<short-topic>`, for example `fix/guard-quoted-secret` or `docs/faq-windows`.
2. Keep one topic per pull request.
3. Run the checks below and fill in the pull request template.
4. Pull requests are **squash-merged**: the pull request title becomes the commit message on `main`
   and the changelog entry.

An automated reviewer comments on pull requests; its findings are advice, and the maintainer decides.

### Pull request titles

Titles follow [Conventional Commits](https://www.conventionalcommits.org/) and are checked by CI:

```text
<type>(<optional scope>)<optional !>: <what changes, in the imperative>
```

| Type | Use for | Release effect |
|---|---|---|
| `feat` | A new capability: a role, a command, an adapter, an enforced promise | minor |
| `fix` | A bug fix, including a guardrail that let something through | patch |
| `docs` | Documentation only | none |
| `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert` | Everything else | none |

Add `!` after the type (or scope) for a breaking change, for example a PROFILE field renamed or a
role removed, and explain the migration in the pull request.
Useful scopes: `core`, `roles`, `templates`, `guard`, `install`, `metrics`, `adapters`, `docs`.

Examples: `fix(guard): ignore secret names inside quoted messages`,
`feat(adapters): add a manual fallback for questions`, `docs: explain the adoption path`.

### Checks

Run them from the repository root before opening a pull request; CI runs the same:

```bash
bash -n bin/pact
python3 -m py_compile bin/pact-claude bin/pact-codex bin/pact-metrics
python3 .github/scripts/check_links.py
python3 -m unittest discover -s tests -v
```

If you change `bin/`, also run `pact install` and `pact doctor` on your machine and describe what you
tested.

### Evidence in the pull request

List only commands you actually ran, with their result. For a change to the guardrails, list the
commands you tried and whether they were allowed, asked or denied, before and after. Say what you
could not test.

## AI-assisted contributions

Welcome, and using PACT to work on PACT is encouraged: attach the verifiers' verdicts if you did.
Every pull request has a human owner who has read the whole diff, can explain it, and answers for
it, whatever wrote it.

## Releases

Releases are automated with [release-please](https://github.com/googleapis/release-please): it keeps
a release pull request up to date from the commits on `main`. Merging that pull request (maintainers
only) tags the version, updates [CHANGELOG.md](CHANGELOG.md) and publishes the GitHub release.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
