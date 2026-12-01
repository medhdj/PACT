# Auditing PACT with an agent

PACT asks agents to prove their work and to be checked by fresh eyes. The same applies to PACT
itself: this page is a prompt that any coding agent can run to give an independent review of the
method, its documentation and its tooling.

Running it with several models, and comparing their reports, works well: findings that several
independent reviews agree on are the ones to fix first. Before acting on a finding, check it
against the code; reviews make mistakes too.

## How to run it

1. Start a **fresh session** in your PACT checkout, ideally without PACT loaded, so the review is
   not shaped by the method it reviews. For Claude Code, a separate config folder does this
   (`CLAUDE_CONFIG_DIR=~/.claude-plain claude`, see
   [Measuring cost](metrics.md#running-a-controlled-comparison)).
2. Paste the prompt below. Replace `<output folder>` with a folder outside version control, for
   example `.pact/audit/` in your checkout.
3. Read the report, then check each finding you want to act on. To propose a change, open an issue
   (see [CONTRIBUTING.md](../CONTRIBUTING.md)).

## The prompt

````markdown
Review the PACT method, documentation and code, in the current repository.

## Question
1. Is the method truly generic? Can it be applied to any software project built with AI agents?
2. Is it truly extensible?
3. Is there anything that should not be part of the method and should be deleted or replaced?
4. What improvements do you propose?

## Scope and rules
- Read the whole repository: CORE.md, MANIFEST.md, README.md, roles/, templates/, adapters/,
  docs/, bin/. Ignore the `.pact/` folder.
- Read-only: do not modify any file, do not commit anything, do not push anything.
- Back every finding with a specific file (and a line or function when useful). Check the code
  before making a claim.
- Your opinion must be independent: do not look for existing reviews and do not draw on them.

## Deliverable
Write the result to `<output folder>/<model>-<effort>-<datetime:yyyyMMddHHmm>-REVIEW.md`, where
`<model>` is the exact identifier of the running model and `<effort>` the session's effort level.
Write in English.

### Document structure
- **Before the table**:
  - a header: date, author (model and effort), scope (repository and commit), read-only;
  - a verdict in 2 or 3 sentences;
  - the legend: the ID prefixes, then the columns and their values (see below).
- **The table**: see below.
- **After the table**: a "Suggested first wave" section listing the IDs to do first.

### Table
A single Markdown table, one row per finding.

| ID | Category | Finding | Where | Impact | Proposal | Prio | Effort | Weight |
|---|---|---|---|---|---|---|---|---|

ID prefixes (include this list in the document's legend):
- `K`: Keep, a strength of the method to keep
- `G`: Genericity, a hidden assumption that stops the method applying to any project
- `E`: Extensibility, something that cannot be extended without editing PACT itself
- `D`: Delete, something that should be removed from the method with nothing in its place
- `R`: Replace, something that should stay in purpose but be replaced by a better form
- `I`: Improvement, a new idea with no related finding

Columns:
- **ID**: the category prefix followed by a number (`K1`, `G1`, `E1`, `D1`, `R1`, `I1`).
- **Category**: one value among `Keep`, `Genericity`, `Extensibility`, `Delete`, `Replace`,
  `Improvement`.
- **Finding**: the problem or the strength, in one sentence.
- **Where**: the file or files concerned, with the line number or function when useful.
- **Impact**: who or what breaks, or what is gained.
- **Proposal**: the action to take (`Keep` for a strength; for `R`, what replaces it).
- **Prio**: `P1` (do first), `P2` or `P3`; `—` for a strength.
- **Effort**: `S`, `M` or `L`; `—` for a strength.
- **Weight**: the proposal's effect on the size of the method: `Lighter`, `Neutral` or `Heavier`;
  `—` for a strength.

Table rules:
- Row order: by priority (P1, P2, P3), then by category; strengths (`K`) last.
- An improvement that fixes a finding goes in that finding's row (no duplicates). Only ideas with no
  related finding get their own `I` row.

At the end, give the path of the file written and your verdict in 3 lines.
````
