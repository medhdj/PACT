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
| Stop hook | End of each turn | Updates `COST.md` for the session and its sub-agents |
| Orchestrator | Closing a chantier | Runs `pact metrics --write .pact/chantiers/<c>` once and points to `COST.md` in `RETRO.md` |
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
pact metrics --project . --chantier checkout-redesign         # a chantier, by worktree and role
pact metrics --project . --by chantier                        # every chantier of a repository
pact metrics --session current --by role                      # this session and its sub-agents
pact metrics --worktree ../my-app-pr-123 --by role            # a review done over several sessions
pact metrics --project . --since 2026-11-01 --by day,role --json
pact metrics --project . --by agent,role                      # Claude Code against Codex
pact metrics --write .pact/chantiers/checkout-redesign        # write its COST.md
```

| Option | Meaning |
|---|---|
| `--project DIR` | Sessions in the repository's main checkout and its worktrees, current or deleted (see Limits) |
| `--chantier NAME` | Sessions that read `chantiers/NAME/` early on (prompts or first tool calls), or whose `/pact-orchestrator` argument is NAME; sub-agents follow their parent |
| `--worktree DIR` | Sessions run in DIR |
| `--session ID\|current` | One session and its sub-agents; `current` is the Claude Code session running the command (`$CLAUDE_CODE_SESSION_ID`), else the newest session of the current directory, else of its main checkout |
| `--since`, `--until` | Dates, inclusive |
| `--by KEYS` | Grouping among `worktree`, `branch`, `role`, `chantier`, `model`, `day`, `session`, `agent` (`claude-code` or `codex`) (default `worktree,role`) |
| `--json` | One JSON object per group |
| `--logs DIR` | Claude Code config folder to read, repeatable (default `$CLAUDE_CONFIG_DIR`, else `~/.claude`); Codex rollouts are read from `$CODEX_HOME` (default `~/.codex`) either way |
| `--prices FILE` | Price table (default `adapters/claude-code-prices.json`) |
| `--write FOLDER` | Write `FOLDER/COST.md` (below); takes only `--logs` and `--prices` |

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

### `COST.md`: the cost of a work folder

`pact metrics --write .pact/<chantiers|tickets|reviews>/<name>` writes `COST.md` in that folder: a summary
by role (for a chantier, one row per task and one column per role, with totals), then one row per session
and model: session, agent, task, role, first and last call (UTC), tokens by kind, and the cost or
`not priced` (up to 6 decimals, so that totals, rounded once, match `pact metrics` to the cent). Tokens
are kept so a cost can be computed again once a price is known. First and last call are bounds, not time
worked. A sub-agent is its own session.

A session belongs to the first of these that names a work folder:
1. a file it writes under `.pact/(chantiers|tickets|reviews)/<name>/` with a file tool (Claude Code
   `Write`, `Edit`, `MultiEdit`, `NotebookEdit`; Codex `apply_patch`, also called from `exec`, where a
   patch header a shell command prints does not count);
2. the `Report file:` line of its opening prompt;
3. the chantier named to a `/pact-*` command, when `<main checkout>/.pact/chantiers/<name>/` exists.

A path a shell command only mentions does not count: reading a folder is not working in it.
`reports/<task>-<role>.md` (written, or the report file) gives the task and role; otherwise the role is
the one found in the opening prompts and the task is `—`. A sub-agent with none of these takes the folder
and task of its nearest ancestor that has one, at any depth. A session that writes to several folders
goes, whole, to the first one it wrote to (the choice does not change as the session goes on); its row
names the others, where it is not counted.

At turn end the same `Stop` hook as the session reminder rereads the session and its sub-agents
in full and updates their rows, even in different folders. In Git it writes only where Git ignores
`COST.md`, so a committed `.pact/` gets no automatic changes unless that file is ignored.
Outside Git it writes as usual. Errors are silent. The cost update has five seconds in all,
including time waiting for the folder lock.

The log may still lack the last messages. An interruption or API error can skip the hook altogether.
The next completed turn or `--write` catches up, including after a lock timeout. Only `--write`
reconciles calls copied into a fork or removes stale rows after a session changes folders (run it
on the old folder too).

`--write` replaces the rows of the sessions found in the logs and keeps the others, so rows survive their
deleted logs; so does the row of a sub-agent whose ancestor's log is gone before one with a folder is
found. It locks the folder before scanning and replaces the file atomically. It refuses any other folder,
a symlink anywhere from `.pact` down (one above the project is fine) and a symlinked `COST.md`.
Neither writer replaces a non-empty file without the session table. `COST.md` holds names, times and
numbers, never log text.

### Readers

Both readers feed one table; `--by agent` separates them. Other agents (OpenTelemetry exports, …)
need their own reader; nothing else changes.

**Claude Code** reads `~/.claude/projects/*/*.jsonl` (sub-agents in `<session>/subagents/`).
Responses are written several times while streaming, and a resumed or forked session copies earlier
responses into its own file; each response is counted once, in the oldest file that holds it.

**Codex** reads `$CODEX_HOME/sessions/YYYY/MM/DD/rollout-*.jsonl` (default `~/.codex`), and nothing
else under `~/.codex`. Per rollout:

| Rollout record | Used for |
|---|---|
| first `session_meta` | session `id`, `cwd`, `git.branch`, `parent_thread_id` (sub-agent of), `forked_from_id`, `agent_role`, `subagent_history_start_ordinal` |
| `turn_context` | `model` of the calls that follow |
| `response_item` `message` (role `user`) | opening prompts (role, chantier); injected `AGENTS.md` and environment blocks are skipped |
| `response_item` `function_call` / `custom_tool_call` | first tool calls (chantier, project of a deleted worktree) |
| `event_msg` `token_count` | one model call, from `info.last_token_usage` |

Token fields (`info.last_token_usage`) map to the cost model like this:

| Codex field | `pact metrics` | Note |
|---|---|---|
| `input_tokens − cached_input_tokens − cache_write_input_tokens` | new input | Codex `input_tokens` includes the cached part |
| `cache_write_input_tokens` | cache write (5 min price) | 0 in the rollouts seen so far |
| `cached_input_tokens` | cache read | |
| `output_tokens` | output | includes `reasoning_output_tokens` (`total_tokens = input_tokens + output_tokens`) |
| `info.total_token_usage` | not summed | only to drop an event repeated with the same total |

Each call is counted once. A spawned sub-agent's rollout starts with a replay of its parent's history
(records before `subagent_history_start_ordinal`): skipped. A forked session that copies token events
of the session it was forked from does not count them again. Sub-agents (`parent_thread_id`) are
grouped under their parent's session and follow its project and chantier as Claude Code sub-agents
do. A Codex sub-agent gets its task as an encrypted message, so when its own prompts and first tool
calls name no chantier it takes its parent's, in `--by chantier` rows as well. Their role comes from `agent_role` when it names a PACT agent (`pact-conformity`,
`pact-reviewer`), as `agentType` does for Claude Code.

### Prices

`adapters/claude-code-prices.json` holds the published per-token prices with their source and the
date they were read. A call is priced by its model's own row (a date suffix such as `-20251001` is
ignored); else by the newest version of its family in the table (`claude-opus-5-7` → `claude-opus-5-6`,
versions compared as numbers), shown with `~` and named in a footer, as prices can change between
versions; else it is `not priced`: tokens counted, never a cost of 0, and a total that leaves such calls
out says `partial`. `--json` gives `estimated_calls` and `unpriced_calls` when not 0, and `"cost": null`
for a group with no price. `pact doctor` names the models of recent Claude Code calls (the end of each transcript written in the
last 7 days) without an exact price. The table has no Codex model yet: Codex calls are not priced. Fast mode cache prices are scaled
from the fast input price (an approximation).

To update the table: copy every row from the source page (the model id is the page's name in lower case
with dashes: Claude Opus 5.6 → `claude-opus-5-6`), set `read_on`, and open a pull request. Prices are
not scraped: the page is not a documented machine-readable source. `--prices FILE` uses another table.

### Session reminder

A long session pays for its whole history on every call; nothing made one visible. `pact install`
adds a turn-end hook (`Stop`, Claude Code and Codex) that prints one line once the current session is
past either limit:

```
PACT: session 8d 8h / $258.96 — run /pact-handoff and start a fresh session
```

- Limits: 48 hours or $100 by default. A PROFILE may change them with two optional keys of its
  ```` ```pact ```` block, `reminder_hours: <n>` and `reminder_usd: <n>`.
- Silent below the limits and on any error; it never blocks the turn. `pact doctor` shows whether it is installed.
- The session is the one `--session current` resolves (the hook passes its session id), with its
  sub-agents. Age runs from its first to its last record; cost uses the same reader and prices as
  `pact metrics`: `~$` when estimated; calls without a price add nothing, and the line says `partial`, or
  `not priced` when no call has a price. A resumed session's copied history counts in it (it is in its context).
- The reminder reads only what was written since its last run: running totals per transcript are cached in
  `$XDG_CACHE_HOME/pact/sessions/` (default `~/.cache/pact/sessions/`; folder 0700, files 0600), keyed by
  the file, the offset read, the price table and the pricing rule, and saved every 8 MB, so a run cut off by the hook
  timeout still progresses. The cache holds totals, never log text: transcript path, offset, first and
  last times, cost, whether it is estimated and how many calls have a price, Claude Code message ids (a streamed response is written several times; the last
  counts) and the Codex reader's state (session id, model, previous token totals). Once a day, entries
  whose transcript is gone or untouched for 30 days are dropped, with temporary files older than a day. Deleting the folder is safe. The logs
  are only read.
- Codex: the same hook, with the rollout Codex passes; age only (Codex calls are not priced), and
  the session's own rollout, not its sub-agents. Like the guard, it runs once trusted (`/hooks`).

### Keep the logs

Claude Code deletes session logs after `cleanupPeriodDays` (30 days by default). Set it in
`~/.claude/settings.json` (for example `"cleanupPeriodDays": 365`) before you need a baseline, and
copy older logs to a local folder if needed. Logs can hold sensitive data: keep them on the machine.

### Limits

- A session started without a role (an interactive chat) shows role `?`. Small helper sessions (for
  example a chat title generated by the orchestration tool) appear as their own rows.
- Task names (`T1`) are not in the logs: `COST.md` takes them from report file names; elsewhere, group by
  worktree or branch.
- `COST.md`: a session that never writes in a work folder and has no report file or chantier command has no
  row; a session's parent and sub-agents can land in different folders when each writes to its own. `--write`
  reads every log (a few seconds).
- `COST.md` rows keep 6 decimals: the rounding of each row adds up, so a total can differ from
  `pact metrics` by one cent when it is near a rounding boundary.
- A session whose worktree was deleted since the work is attached to its project by the first
  `<main checkout>/.pact/` path in its opening prompts and tool calls (every worktree reads the shared
  `.pact/` early), or else by its old path under the project folder. With `--project`, sessions in
  deleted directories that match neither are counted in a footer line, not listed.
- That first `.pact/` path wins: a session that ran in one repository but read another repository's
  `.pact/` first moves to that repository once its worktree is removed, so totals before and after a
  worktree cleanup can differ.
- `--session current` measures up to the last message written, so the final reply is not counted.
  It finds Claude Code sessions only: the one named by `$CLAUDE_CODE_SESSION_ID` (set by Claude Code in
  every command it runs, so it works from any directory), else the newest transcript of the current
  directory, else (none there) of its main checkout. For Codex, pass the session id (the `session_meta` id, also in
  the rollout file name).
- Codex: no dollar cost (no Codex prices), and a session's role comes from its opening prompts or
  `agent_role`; a `$pact-<role>` skill call is recognised only through the role file the skill text
  names. The rollout format is not documented by OpenAI and may change; the reader skips records it
  does not know. A record with an unexpected shape is skipped, never fatal; a missing token field
  counts as 0.
- Codex forks: a session forked by the user (`forked_from_id` without a sub-agent replay marker) is
  deduplicated against the session it was forked from, but no such rollout has been seen yet, so this
  is tested on synthetic files only.
- Codex nested sub-agents: a sub-agent of a sub-agent looks up only its direct parent (project,
  chantier), not the root session. `COST.md` looks up the nearest ancestor with a folder.
- The chantier match uses names in the opening prompts and first tool calls; a session that never
  reads its chantier folder early is missed.
