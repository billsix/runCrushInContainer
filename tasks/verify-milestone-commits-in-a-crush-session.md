# Verify the milestone-commit rule in a Crush session

**Status:** blocked — human-gated; it needs a served model and a launcher session.
Created 2026-12-31 at the archive of
`tasks/archive/2026/12/31/milestone-commits-as-the-way-tasks-are-done.md`.

**Priority:** 5

**Difficulty:** 2

**Blocked on:** the maintainer starting a Crush session against a local model, after
merging branch `milestone-commits-as-the-way-tasks-are-done`.

**Recheck:** in the session, `grep -c 'Milestone N of tasks/' ~/.config/crush/CLAUDE.md`
prints 1 (the session has the new conventions); then the steps below.

## BLUF

The rule that a task is done as milestones, each with its own commit, was written into
the Crush conventions without any local model having read it. Have a Crush session carry
out one small task with three milestones on a scratch repository, read the `git log` it
leaves, and adjust the wording where the model left the convention. Done when one such
run is recorded here with what the model did and any change made to the wording.

## Context

Read first: `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, "A task is done as
milestones: working states, each with its own commit";
`tasks/archive/2026/12/31/milestone-commits-as-the-way-tasks-are-done.md` (why the rule
is inline and worded as a loop); `tasks/reference/crush-context-assembly.md` (what a
session holds before the first prompt).

## Steps

1. `[CONTAINER]` In a scratch git repository, run `/new-task` for a small program with
   three visible states (for example: a command-line tool that prints a greeting; that
   takes a name; that reads names from a file). Check that the scaffold has
   `## Milestones` and that the model writes a check for each entry before any code.
2. Tell the model to do the task. Do not remind it of the rule.
3. Read `git log --format='%h %G? %s%n%b'`. Record here:
   - whether there is one commit per milestone, each unsigned (`N`);
   - whether each message has the line `Milestone N of tasks/<slug>.md.` and the "What
     works now", "How to see it" and "Next" parts;
   - whether each check was run before its commit;
   - whether the `Commit:` fields were filled in;
   - where the model left the convention, in its own words if it explained.
4. Repeat with a model that has a smaller context window, if one is served.
5. Adjust the section's wording for what went wrong, and note the change here.
