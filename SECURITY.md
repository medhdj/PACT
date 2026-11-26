# Security policy

PACT installs guardrails on developers' machines: permission rules, hooks and a commit guard that
stop coding agents from pushing, merging, reading secret files or committing outside a project's
rules. A way around them is a security issue.

## Reporting a vulnerability

**Do not open a public issue.** Report it privately through
[GitHub security advisories](https://github.com/medhdj/PACT/security/advisories/new).

Please include:

- the agent and its version (Claude Code, Codex, …), your OS, and the PACT version or commit;
- the exact command or tool call, and what happened (allowed, asked, denied);
- what you expected, according to [docs/promises.md](docs/promises.md).

PACT is maintained on a best-effort basis. You will get an answer as soon as possible; a fix is
released, and the advisory published with credit to you unless you prefer otherwise, once users can
update.

## In scope

- A command or tool call that pushes, merges, or writes to a remote while PACT's guardrails are
  installed.
- A secret file read or copied by an agent although it is covered by the defaults or the project's
  `PROFILE.md`.
- An agent commit that the commit guard should have refused or asked about.
- `pact install`, `pact permissions` or `pact uninstall` changing files outside what they show.
- A role or procedure that leads an agent to run untrusted code (for example from a pull request
  under review) without asking.

## Out of scope

Gaps already listed in [docs/promises.md](docs/promises.md) ("Where a promise is weaker") are
known limitations, not vulnerabilities, unless you found a way around them that the page does not
describe. Agents that PACT does not configure follow the rules as instructions only.

## Supported versions

Only the latest release receives security fixes.
