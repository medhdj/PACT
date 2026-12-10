# Agent notes

Machine- and version-specific notes: what was observed with given tool versions, and how to tune a
machine's configuration. The method docs link here; they do not depend on these details.

## Claude Code: tuning auto mode

Context: [Trusted environment](permissions.md#trusted-environment-per-machine). Keep `"$defaults"`
in any list you edit, or you discard the built-in rules.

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

## Agent memory features

Agents such as Claude Code keep per-user memory that the agent fills from the user's corrections.
This memory is private to one user and one agent, so PACT records lasting project rules in the
PROFILE or `knowledge/` with the human's approval ([orchestrator role](../roles/orchestrator.md#rules)).

## Orca

Context: [Adapter: Orca](../adapters/orca.md).

- Orca 1.4.245, worktree of a pull request: the worktree starts at the pull request's head and is
  linked to it; removal works as the adapter says.
- Orca 1.4.245 and Claude Code 2.1.316: sessions opened as chats run through the Agent SDK. Without
  a `defaultMode` in user settings they started in `default` or `acceptEdits` mode, so every
  sub-agent action prompted; `worker-start` has no permission option. After `pact install --claude`
  (user-level `defaultMode: auto`), a chat session in a worktree started in auto mode, the commit
  guard hooks ran, and it read `~/pact` and the main checkout's `.pact/`, ran a sub-agent and wrote
  to `.pact/` without a prompt.
