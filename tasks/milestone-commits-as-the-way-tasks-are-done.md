# Tasks are done as a series of working states, each with its own commit

**Status:** in progress — the runClaudeInContainer write-up is done (its branch
`milestone-commits-as-the-way-tasks-are-done`), and the maintainer gave the go-ahead for
both on 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Priority:** 2

**Difficulty:** 3

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/milestone-commits-as-the-way-tasks-are-done.md`. Read it first: it quotes the
maintainer's request in full, lists where today's conventions disagree with it, and
holds the four decisions and their reasons.

## BLUF

The maintainer wants a task to name intermediate working states when it is created, and
the agent to reach them one at a time and commit at each, so that the git history shows
incremental progress toward the goal and could be used to teach a younger programmer
(William Emerison Six <billsix@gmail.com>, 2026-12-31; his aims are traceability,
explainability, and the model's ability to make incremental progress, and he is not
concerned about the number of commits). The investigation and the wording are done in
runClaudeInContainer. Done here means the Crush agent's conventions, its `new-task`
command and any reference document this repository shares say the same thing.

## Context

- The conventions the Crush agent reads every session are
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`. The git rules (committing is the
  maintainer's, quick-save commits and the squash, the authorized-batch workflow) are
  written **inline** there: this repository has no
  `tasks/reference/git-workflow-conventions.md` and no `task-doc-conventions.md` (both
  exist only in runClaudeInContainer). So either the new rules go inline here too, or
  those two documents are brought over; decide which, with `tools/measure_context.py`'s
  numbers for the cost of each.
- The commands are in `client/entrypoint/dotfiles/.config/crush/commands/`
  (`new-task.md`, `archive-task.md` among them).
- The models served here have smaller context windows than the hosted one
  (`tasks/reference/crush-context-assembly.md`), and a session is more likely to end, or
  to be compacted, in the middle of a task.

## What differs here

1. **Milestones matter more.** A small model does better with one small checkable goal
   in front of it than with a long plan. Say so in the conventions, and make the wording
   direct: "do the next milestone, run its check, commit, then read the task document
   again". After a compaction the task document's milestone list, with the commits
   already recorded in it, is how the agent finds out where it is.
2. **Brevity.** Every line of the inline conventions is paid for in every session by a
   model with little room. Write the rule in the fewest lines that still state: what a
   milestone is, that its check is written before the work, that it ends in one unsigned
   commit on the task's branch, the form of the message, and what to do when the check
   does not pass.
3. **The check must be one a text model can read.** A command with an exit status or a
   number, not "look at the screenshot" (see this repository's
   `tasks/archive/2026/12/31/opengl-screenshots-with-readpixels.md`).
4. **Signing and pushing** are already refused by the client container; nothing changes
   there.

## A worked example to study (2026-12-31)

github.com/billsix/geometricalgebra, branch `double-integral-grapher`, commits
`d1b4cf34` to `f77c1205`: the integral-approximation grapher, done this way before the
rule was written down. Its task (`tasks/integral-approximation-grapher.md`) lists seven
milestones, each a state that runs, each with its check; the first commit adds that
list, and each later commit's message says what works now, how to see it, and what comes
next. Use it to test the wording of the rule: what a milestone list looks like, what a
commit message carries, and what each one cost (a container run of lint, types and the
nearby tests per milestone, the full suite twice). Two things it shows that the rule
should say: a milestone that only adds an extension point is still a milestone if the
old program provably runs unchanged, and the check for a picture is a number (which
pixels changed), so that it can go in the commit message.

## The proposal (2026-12-31)

The investigation is done, from 14 milestone commits in
github.com/billsix/geometricalgebra (branch `double-integral-grapher`). Its proposal,
and the three questions it left for the maintainer, all answered 2026-12-31 (how a
commit message names its task; when `make ci-local` runs; whether the write-up waits for
him to read the proposal), are in github.com/billsix/runClaudeInContainer,
`tasks/milestone-commits-as-the-way-tasks-are-done.md`, sections "Proposal" and "Open
questions (from the proposal)". Section 5 there says what goes inline in this
repository's conventions: the one-sentence definition, the six-line message form, "run
the check, then commit", and "never start milestone N+1 on a tree where N's check
fails".

## Plan

1. Wait for the decisions in the runClaudeInContainer task.
2. Decide inline against brought-over reference documents (Context, first item), with
   the measured context cost.
3. Write the rule into `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, correcting
   the quick-save, squash and authorized-batch passages it contradicts.
4. Update `commands/new-task.md` so a new task is scaffolded with a milestone list, each
   entry with its check.
5. Try it: have a Crush session carry out one small task with three milestones on a
   scratch repository, and read the resulting `git log`. Record what the model did well
   and where it left the convention, and adjust the wording.
6. Run this repository's format gate and `tools/measure_context.py`; record the context
   cost before and after.

## Milestones

Each ends in an unsigned commit on branch `milestone-commits-as-the-way-tasks-are-done`
and passes `bash entrypoint/format.sh` run from `client/` (exit 0).

1. **The Crush conventions state the rule inline, and a new task is scaffolded with
   milestones.** Inline, not as brought-over reference documents: the rule is needed in
   every session, and the two runClaudeInContainer documents together are several times
   its size. Check:
   `git grep -c 'quick-save\|one-commit-per-task\|authorize committing' -- client/entrypoint/dotfiles/.config/crush/CLAUDE.md`
   prints nothing, `git grep -c 'Milestone N of tasks/'` on the same file prints 1, and
   `python3 tools/measure_context.py` gives the cost against 18,701 tokens before.
   Commit:
2. **Documents.** This task's done-record, and a blocked task for the trial in a Crush
   session (the Plan's step 5), which needs a model and the maintainer's machine. Check:
   the format gate.
