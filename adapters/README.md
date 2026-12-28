# Orchestration adapters

PACT roles describe *what* agents do. An adapter tells the orchestrator *how* to drive one
orchestration tool. The project PROFILE names the tool (`Orchestration: <tool>`); the orchestrator
reads `~/pact/adapters/<tool>.md` (lowercase), or `manual.md` when the profile says `none` or no
adapter exists for the tool.

## The contract

An adapter answers six questions. For any capability the tool lacks, it falls back to `manual.md`
for that capability only.

| # | Capability | What PACT needs |
|---|---|---|
| 1 | **Launch** | Start a worker with a PACT spec: in a new worktree (dev task) or in an existing one (verifiers, as `roles/verification.md` says, in the dev's worktree; single task in the current one). |
| 2 | **Completion** | Know when a worker is done, whether it succeeded, and where its report file is. |
| 3 | **Questions** | Let a blocked worker ask the orchestrator and wait for the answer. |
| 4 | **Observe** | At boot, list what is running or finished for this chantier, to reconcile `STATE.md`. |
| 5 | **Cleanup** | Release or close a worker once its result is accepted. |
| 6 | **Identity** | What to record in `STATE.md` to find this chantier's work again after a restart (run ID, …). |

## Rules for every adapter

- **Authority split.** The tool owns the lifecycle (launch, IDs, completion messages, questions,
  release). PACT owns the content (specs, evidence, review rules, git rules, `STATE.md`). If the
  tool injects instructions into a worker, they win for the lifecycle.
- **Load the tool's own guide** when it ships one, instead of copying its commands here. Adapters
  should only map concepts and add PACT-specific choices, so they survive tool updates.
- **Reports go through files.** A worker writes its full report to the report file named in its
  spec; the tool's completion message stays short and points to it.
- **A finding is a success.** A reviewer with findings, or a `not conform` verdict, is a successful
  check; a verifier reports failure only when it could not check.
- **Never relaunch a worker whose state is uncertain.** Follow the tool's recovery rules.

## Adding an adapter

Copy `manual.md`, rename it after the tool, and fill one section per capability. Then set
`Orchestration: <tool>` in a project's profile and run a single-task wave to test it.
