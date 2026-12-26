# Adapter: manual (no orchestration tool)

The human is the plumbing. The orchestrator still plans, checks and reports; it writes everything
the human must paste or run.

| Capability | Manual |
|---|---|
| Launch, dev task | Give the human the commands to create the task's worktree and branch, and a ready-to-paste prompt for a new agent session there: the launch prompt of `roles/orchestrator.md` §C (role file, the spec's absolute path, report file). |
| Launch, verifiers | Give two ready-to-paste prompts (conformity, reviewer), each the launch prompt of `roles/orchestrator.md` §C plus base and worktree, for **new** sessions in the dev's worktree; run them one after the other if builds would collide. |
| Completion | The human tells you when the worker is done; read its report file. |
| Questions | The worker asks the human directly; the human relays to you what matters. If unreachable, the worker writes the question in its report file and stops. |
| Human gate | Stop and ask. |
| Observe | Ask the human which sessions are still running; check the report files and `git worktree list`. |
| Cleanup | Tell the human which sessions can be closed. Worktrees and branches: MANIFEST §3 *Work artifacts*. |
| Identity | Nothing beyond `STATE.md` and the report files. |
