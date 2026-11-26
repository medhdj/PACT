<!--
Title: <type>(<optional scope>)<optional !>: <what changes>
Types: feat, fix, docs, refactor, perf, test, build, ci, chore, revert. See CONTRIBUTING.md.
The title becomes the commit message on main and the changelog entry.
-->

## Problem

<!-- What goes wrong, or what is missing, and for whom. Link the issue: "Fixes #123". -->

## Change

<!-- What you changed and why this way. What is intentionally left out. -->

## Impact

- Method (`CORE.md`, `MANIFEST.md`, `roles/`, `templates/`): <!-- none, or what changes for agents -->
- Guardrails (what is allowed, asked or denied): <!-- none, or what changes; docs/promises.md updated? -->
- Breaking change and migration: <!-- none, or the steps for existing projects -->

## Evidence

<!-- Only commands you actually ran, with their result. Say what you could not test. -->

- `command` — result

## Checklist

- [ ] I read the whole diff and can explain it, including any AI-assisted part.
- [ ] Roles and docs stay generic: no project, company or machine names.
- [ ] Nothing restates an existing rule; anything removed is covered elsewhere.
- [ ] `docs/promises.md` is up to date if enforcement changed.
- [ ] The checks in CONTRIBUTING.md pass.
