# Archiving a task reconciles the project's other open tasks (Crush client)

**Created:** 2026-12-10 (William Emerison Six <billsix@gmail.com>). **Completed:**
2026-12-10. **Canonical:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/10/archive-reconciles-open-tasks.md` holds the rationale and the
incident; the rule itself is that repo's `tasks/reference/task-doc-conventions.md`
("Reconcile the other open tasks").

## What this did

Mirrored runClaudeInContainer's new archiving step into the Crush client: before
archiving, search the project's open tasks (`tasks/*.md`) for the finished task's slug,
files, symbols and subject, read the hits, and update the facts the work changed (a
prerequisite met, a stale claim, planned work that now exists). Never another task's
status, priority or decisions; those go in the report. A dependent task in another repo
is named, not edited.

- `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: the step in the "Task documents"
  archive list, in the authorized-batch done-record beat, and in "Ending a session".
- `client/entrypoint/dotfiles/.config/crush/commands/archive-task.md`: new step 08,
  matching runClaude's apart from the `$SLUG` placeholder and the rule's URL citation
  (no baked `task-doc-conventions.md` exists here); later steps became 09–12.

## Decision

William Emerison Six <billsix@gmail.com>, 2026-12-10: the Crush client takes runClaude's
answers unchanged (scope = the current repo; search, then read; facts only).

## Verification

`client/entrypoint/format.sh` (shfmt and mdformat) passed in the `crushcontainer` image.
No other open task here referred to the renumbered steps.
