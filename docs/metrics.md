# Measuring the cost of agent work

Does PACT cost more tokens than working without it, and what does the extra buy? This page
explains what to measure, who measures it, and how `pact metrics` reads it.

## What to measure

A session is the wrong unit: PACT splits one change over several sessions (orchestrator, dev,
conformity, reviewer). Measure **per delivered change** (a task, a ticket, a reviewed PR):

| Measure | Tells you | Source |
|---|---|---|
| Tokens and cost per task, all roles and sub-agents included | What a change costs | `pact metrics` |
| Share by role (dev / verification / orchestration) | The overhead PACT adds | `pact metrics --by role` |
| Review rounds, issues found by verification | What the overhead buys | Verifier reports |
| Issues found later (PR review, CI, reopened tickets) | What verification missed | PR, CI, ticketing |
| Human time (messages, wall time) | Often the largest cost | Your estimate, `RETRO.md` |

Tokens and cost are not the same: cache reads are much cheaper than new input or output. On a
subscription, the binding constraint is the usage limit, so look at tokens as well as dollars.

## Who measures

No agent estimates its own consumption: an agent cannot see its token counters, and a number it
writes would be a guess. The numbers come from the agents' logs, through a command.

| Who | When | What |
|---|---|---|
| Orchestrator | Closing a chantier | Runs `pact metrics --project . --chantier <c> --by worktree,role` and pastes the output into `RETRO.md`, without comment |
| Feature, bugfix, external review | Final report | Runs `pact metrics --session current --by role` and pastes the output into the ticket or review folder |
| Lead | Project-wide passes | Compares chantiers and tickets; flags outliers |
| Human | Reading the retro | Interprets: is the verification worth what it found? |

The agent that is measured never interprets the numbers (CORE rule 5).

## Comparing with and without PACT

From weakest to strongest evidence:
1. **History**: sessions from before PACT against PACT tasks. Free, but the tasks differ.
2. **Breakdown**: on PACT tasks, the share spent on verification against the issues it found.
3. **Controlled comparison**: 2–4 small comparable tickets, each done twice in separate worktrees,
   once with a plain session and once with PACT; compare cost, then quality with a blind review.
   The only real A/B; it doubles the cost of those tickets.

### Running a controlled comparison

- **Pick tickets** with written acceptance criteria. A ticket already delivered by someone else is the
  best case: start from its parent commit and use its diff as the reference.
- **Write an answer sheet per ticket before starting**: every open question settled (expected
  behaviour, ambiguities, base commit). Both runs get the ticket and the sheet; a question the sheet
  covers gets the sheet's answer, word for word; a new question gets the same answer in both runs.
- **Same conditions**: same base commit, model, effort and permission mode; one worktree per run.
- **Isolate the plain run from PACT**: PACT is loaded by the agent's user-level instructions and
  skills. For Claude Code, start the plain run with a separate config folder
  (`CLAUDE_CONFIG_DIR=~/.claude-plain claude`, one login the first time) and measure it with
  `pact metrics --logs ~/.claude-plain --worktree <dir>`.
  Put the plain run's worktree outside the home folder: Claude Code also reads `CLAUDE.md` and
  `.claude/` in parent folders, so under `~` it would load `~/.claude/CLAUDE.md` again.
- **Alternate the order** (plain first, then PACT first) so that what the human learns in the first run
  does not always help the same side.
- **Record** per run: cost, human messages, wall time, build/tests/lint, acceptance criteria met.
- **Judge quality blind**: a fresh session that does not use PACT's reviewer format gets both diffs,
  labelled X and Y at random, with a fixed grid (criteria met, defects, tests, readability).
- Three tickets show a direction, not a significant difference.

## `pact metrics`

```bash
pact metrics --project . --chantier login-compose            # a chantier, by worktree and role
pact metrics --project . --by chantier                        # every chantier of a repository
pact metrics --session current --by role                      # this session and its sub-agents
pact metrics --worktree ../my-app-pr-123 --by role            # a review done over several sessions
pact metrics --project . --since 2026-11-01 --by day,role --json
```

| Option | Meaning |
|---|---|
| `--project DIR` | Sessions in the repository's main checkout and its worktrees, current or deleted (see Limits) |
| `--chantier NAME` | Sessions that read `chantiers/NAME/` early on (prompts or first tool calls), or whose `/pact-orchestrator` argument is NAME; sub-agents follow their parent |
| `--worktree DIR` | Sessions run in DIR |
| `--session ID\|current` | One session and its sub-agents; `current` is the latest session of the current directory |
| `--since`, `--until` | Dates, inclusive |
| `--by KEYS` | Grouping among `worktree`, `branch`, `role`, `chantier`, `model`, `day`, `session` (default `worktree,role`) |
| `--json` | One JSON object per group |
| `--logs DIR` | Claude Code config folder to read, repeatable (default `$CLAUDE_CONFIG_DIR`, else `~/.claude`) |
| `--prices FILE` | Price table (default `adapters/claude-code-prices.json`) |

Example (a real chantier, three tasks):

```
| Role | Sessions | Output | New input | Cache read | Cost (USD) | Cost % |
|---|---|---|---|---|---|---|
| conformity | 3 | 86k | 827k | 14.3M | 11.20 | 16% |
| dev | 3 | 378k | 1.5M | 42.6M | 28.42 | 40% |
| orchestrator | 1 | 131k | 779k | 26.9M | 14.23 | 20% |
| reviewer | 3 | 144k | 1.3M | 14.2M | 16.34 | 23% |
```

### How it works

1. **Read**: a reader turns one agent's logs into one record per model call (time, model, input,
   cache writes, cache reads, output, directory, branch, session). Only this step depends on the
   agent.
2. **Attach** each session to a project (its directory), a worktree, a chantier and a role (the
   role file or `/pact-<role>` command in its opening prompts).
3. **Sum and price** with the price table.

Readers: **Claude Code** (`~/.claude/projects/*/*.jsonl`, sub-agents in `<session>/subagents/`).
Responses are written several times while streaming, and a resumed or forked session copies earlier
responses into its own file; each response is counted once, in the oldest file that holds it. Other agents (Codex,
OpenTelemetry exports) need their own reader; nothing else changes.

### Prices

`adapters/claude-code-prices.json` holds the published per-token prices with their source and the
date they were read. Prices change: update the file from the source page, or pass `--prices`.
Models missing from the table are listed as "not priced". Fast mode cache prices are scaled from
the fast input price (an approximation).

### Keep the logs

Claude Code deletes session logs after `cleanupPeriodDays` (30 days by default). Set it in
`~/.claude/settings.json` (for example `"cleanupPeriodDays": 365`) before you need a baseline, and
copy older logs to a local folder if needed. Logs can hold sensitive data: keep them on the machine.

### Limits

- A session started without a role (an interactive chat) shows role `?`. Small helper sessions (for
  example a chat title generated by the orchestration tool) appear as their own rows.
- Task names (`T1`) are not in the logs: group by worktree or branch, and map them to tasks in
  `RETRO.md`.
- A session whose worktree was deleted since the work is attached to its project by the first
  `<main checkout>/.pact/` path in its opening prompts and tool calls (every worktree reads the shared
  `.pact/` early), or else by its old path under the project folder. With `--project`, sessions in
  deleted directories that match neither are counted in a footer line, not listed.
- That first `.pact/` path wins: a session that ran in one repository but read another repository's
  `.pact/` first moves to that repository once its worktree is removed, so totals before and after a
  worktree cleanup can differ.
- `--session current` measures up to the last message written, so the final reply is not counted.
- The chantier match uses names in the opening prompts and first tool calls; a session that never
  reads its chantier folder early is missed.
