# Tasks are done as a series of working states, each with its own commit

**Status:** complete

**Completed:** 2026-12-31 (archived after milestone 2, reopened the same day for
milestones 3 and 4, which the maintainer added at review, and archived again)

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer,
`tasks/archive/2026/12/31/milestone-commits-as-the-way-tasks-are-done.md`, which quotes
the maintainer's request in full and holds the seven decisions and their reasons.

## What this did

The maintainer asked that a task name its intermediate working states when it is
created, and that the agent reach them one at a time and commit at each, so that the git
history shows incremental progress and could teach a younger programmer (William
Emerison Six <billsix@gmail.com>, 2026-12-31). The investigation and the wording were
done in runClaudeInContainer. Here the rule was written **inline** into the conventions
the Crush agent reads every session,
`client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, section "A task is done as
milestones: working states, each with its own commit", and the staging, batch-workflow
and task-document passages that said otherwise were corrected. `/new-task` scaffolds a
`## Milestones` list and `/archive-task` keeps it in the done-record.

## What differs from the runClaudeInContainer wording, and why

- **Inline, not in reference documents.** This repository has no git-workflow or
  task-document reference; the rule is needed in every session, and bringing those two
  documents over would cost several times what the section does. The section ends by
  naming them in runClaudeInContainer for the full reasoning.
- **The first sentence is the loop:** "Do the next milestone, run its check, commit,
  then read the task document again." A model with a small context window does better
  with one small checkable goal than with a long plan.
- **After a compaction the list says where the agent is:** entries with a `Commit:` are
  done, the first without one is next.
- **The check must be one a text model can read:** a command with an exit status or a
  number, never "look at the picture".

## Milestones

Each was an unsigned commit on branch `milestone-commits-as-the-way-tasks-are-done` and
passed `bash entrypoint/format.sh` run from `client/` (exit 0).

1. **The Crush conventions stated the rule inline, and a new task was scaffolded with
   milestones.** Check: no match for `quick-save`, `one-commit-per-task` or
   `authorize committing` in the conventions file, one for `Milestone N of tasks/`.
   `python3 tools/measure_context.py`: the file went from 18,701 to 19,393 tokens (692
   more); with the rest of the preseeded context that is 55% of a 65,536-token window
   against 54%, and 28% of a 131,072-token one against 27%. Commit: `8e407ae`.
2. **Documents.** The first done-record, and the blocked task below. Check: the format
   gate. Commit: `8895601`.

### Added at review (William Emerison Six <billsix@gmail.com>, 2026-12-31)

The maintainer asked that the rule name its own last step: "add to that task that that
is the last step, in its own commit, of the workflow. By the time all of the milestones
are done, I expect that work to be done, for the consistent voice."

3. **The Crush conventions said that the last milestone of every task is the voice
   rewrite, in its own commit.** `/new-task` scaffolds that milestone and
   `/archive-task` names it. Check: `git grep -c 'last milestone of every task'` on the
   conventions file printed 1; `python3 tools/measure_context.py` gave 19,486 tokens, 93
   more than after milestone 1 and 785 more than before the task. Commit: `1165a66`.
4. **One voice: this task's own last milestone.** This record was put into the past
   tense, and the conventions section was read through: it was already in the file's
   first-person voice. Check: in the text the task added under `client/`,
   `git diff master -- client | grep '^+' | grep -ci 'the maintainer\|the agent'`
   printed 0; the format gate exited 0.

## Not done

**No Crush session has read the new text or carried a task out by it.** That trial needs
a served model and the maintainer's machine:
`tasks/verify-milestone-commits-in-a-crush-session.md` (blocked).
