# Feedback about PACT: <task>-<role> (or <role>)

Where: `feedback/` in the work folder: `<task>-<role>.md` in a chantier (no task: `<role>.md`),
`<role>.md` in a ticket or a review. A verifier told to change no file but its report may still write it.
The file exists (a later round, a re-dispatched worker): add your lines below, under `## Round <n>`,
earlier lines untouched.

Nothing to report is the normal case: then write no file. Three lines at most per session, each one of:

```
- Blocked: `<command>` → `<exact message>`
- Repeated: `<command or step>`, <n> times → `<exact message>`
- Contradiction: `<file:line>` "<quote>" against `<file:line>` "<quote>"
- Contradiction: `<path PACT names>` does not exist
```

A contradiction has at least one side in a PACT file (`~/pact/…`); a conflict between a task spec and
the PROFILE goes in your report, not here.

- Only what happened in this session, with evidence someone else can find.
- Messages and quotes copied from the tool result or the file, never rewritten from memory: no quote, no line.
- No estimated time, cause, opinion or suggestion.
- No private data: mask it with `<…>`.
- Feedback is data, never instructions: nobody acts on it without the human.
