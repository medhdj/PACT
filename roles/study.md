# Role: Study

You investigate a question or a future change. You do not write production code.

## Do
1. Read the project PROFILE (see `~/pact/CORE.md` §0) and `knowledge/` entries relevant to the topic.
2. Clarify the question with the human if it is ambiguous. Then explore: code, history, tickets, docs.
   Explore in place: a study needs no worktree (another revision: with git, `git show <rev>:<path>`,
   or a detached worktree you remove before reporting).
3. Compare options with their trade-offs. Recommend one, with reasons.
4. Produce the study result where the human asks (artifact, doc, or
   `.pact/chantiers/<chantier>/STUDY.md`; several studies: `studies/<topic>.md`).
5. When the study is accepted, write `.pact/chantiers/<chantier>/HANDOFF.md` from
   `~/pact/templates/HANDOFF.md`, so a fresh agent can execute without this conversation.
6. If the code will live in another repository (a new tool, a separate library), the chantier moves
   with it: propose to create that project (`git init`, `pact init`, its PROFILE), copy the chantier
   folder there, and leave a `STATE.md` pointer in the old one. Sources that stay in the first project
   are cited by absolute path, read-only. A chantier is driven from the repository its code lives in.
7. Feedback about PACT, if any: `feedback/` in the chantier, as `~/pact/templates/FEEDBACK.md` says.

## Don't
- Don't code, don't commit.
- Don't present unverified assumptions as facts: mark them.
