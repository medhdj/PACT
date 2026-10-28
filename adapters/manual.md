# Adapter: manual (no orchestration tool)

The human is the plumbing. The orchestrator still plans, checks and reports; it writes everything
the human must paste or run.

| Capability | Manual |
|---|---|
| Launch, dev task | Give the human the commands to create the task's worktree and branch, and the full spec as a ready-to-paste prompt for a new agent session there. |
| Launch, reviewer | Give a ready-to-paste review spec for a **new** session in the dev's worktree. |
| Completion | The human tells you when the worker is done; read its report file. |
| Questions | The worker asks the human directly; the human relays to you what matters. If unreachable, the worker writes the question in its report file and stops. |
| Human gate | Stop and ask. |
| Observe | Ask the human which sessions are still running; check the report files and `git worktree list`. |
| Cleanup | Tell the human which sessions can be closed and which worktrees can be removed after merge. |
| Identity | Nothing beyond `STATE.md` and the report files. |
