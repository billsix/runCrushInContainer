# Archiving a task reconciles the project's other open tasks (Crush client)

**Status:** in progress — open question answered (William Emerison Six
<billsix@gmail.com>, 2026-12-10)

**Priority:** 4

**Difficulty:** 2

**Created:** 2026-12-10 (William Emerison Six <billsix@gmail.com>). **Canonical:**
github.com/billsix/runClaudeInContainer `tasks/archive-reconciles-open-tasks.md` holds
the rule, its rationale and the incident; this task mirrors the wording that lands there
into the Crush client.

## BLUF

Mirror runClaudeInContainer's new archiving step into the Crush client's conventions:
before archiving a finished task, read the project's other open tasks (`tasks/*.md`, not
the archive) and update any that the finished work changes (a prerequisite now met, a
claim no longer true, planned work that now exists, nothing left to do). The
reference-doc half is already here (harvest, then reconcile the other reference docs).
Done = the step is in both Crush files below, matching the runClaude wording, adapted to
the `$SLUG` placeholder and the `~/.config/crush/` paths.

## Context

- **Where archiving is described in the Crush client:**
  1. `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: the "Task documents"
     paragraph ("When complete, **move** to `tasks/archive/…` … harvest durable
     knowledge to reference docs, rewrite the task doc into a lean done-record, fix
     inbound pointers, `git mv` …") and the "Reference documents" paragraph ("When
     archiving a non-trivial task, first harvest …").
  2. `client/entrypoint/dotfiles/.config/crush/commands/archive-task.md`: step 07
     (harvest and reconcile reference docs); the new step goes after it. The file
     differs from runClaude's `archive-task.md` only in its front matter and the `$SLUG`
     placeholder, so copy the runClaude step and keep that difference.
- No baked `task-doc-conventions.md` exists under
  `client/entrypoint/dotfiles/.config/crush/reference/` (the mapping table is
  `tasks/reference/container-file-layout.md`), so the long rule lives only in runClaude;
  the Crush `CLAUDE.md` sentence cites it by its github.com URL.
- **Order:** do this after the runClaude task merges, so the wording is settled.

## Plan

1. Read the merged runClaude wording (its `CLAUDE.md` sentence and `archive-task.md`
   step).
2. Add the sentence to the Crush `CLAUDE.md` "Task documents" paragraph and the step to
   the Crush `archive-task.md`.
3. `make -C client format` (the repo's format gate); stage; commit if authorized.

## Open questions

1. Take whatever runClaude's three open questions settle (scope, how candidates are
   found, what may be edited without asking), with no Crush-specific changes? (Recommend
   yes: the Crush client follows the same conventions, and nothing about Crush changes
   the answer.)

**Decision (William Emerison Six <billsix@gmail.com>, 2026-12-10):** yes, on the
recommendation: the Crush client takes runClaude's answers unchanged.
