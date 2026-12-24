# Re-copy the reference docs that gain the epix-mirror batch's lessons

**Status:** proposed — waits on the canonical task (all five of its questions answered
2026-12-01)

**Priority:** 5 (follows the canonical task; no deadline)

**Difficulty:** 2 (copy up to nine files into one or two places each, then compare)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in both
runClaudeInContainer and runCrushInContainer")

**Depends on:** github.com/billsix/runClaudeInContainer
`tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md` (the canonical task:
it holds the 30 lessons and edits the canonical docs)

## BLUF

A 64-commit batch on github.com/billsix/epix-mirror (branch `review-follow-ups-2`,
2026-11-30) taught about 30 things the shared C++, C and Python reference docs do not
say. The canonical task writes them into github.com/billsix/runClaudeInContainer
`tasks/reference/`. This task copies each edited doc over this repository's copy. Done =
every copy listed under "The copies" is byte-identical to its canonical file, and the
Crush-only wording, if any, is kept.

## Context

**Read first:** the canonical task named in `**Depends on:**`. Its section "The lessons"
says what each doc gains and why, with the evidence; nothing here repeats that list.
Then this repository's `CLAUDE.md` for how the reference documents reach a client
session.

**Do not edit a doc here.** The header of each copied doc names runClaudeInContainer as
canonical. Edit there, copy here.

**The related task.** github.com/billsix/runClaudeInContainer
`tasks/check-documents-shared-with-runcrush.md` (proposed) audits every copy and adds a
check that fails on drift. This task is one re-copy by hand and does not wait for that
check; if the check exists by the time this runs, use it for the comparison below.

## The copies

State on 2026-12-01, by `ls` and `cmp` against the canonical files. "Baked" was a second
copy inside this repository, removed on 2026-12-24; `tasks/reference/` is the only one
now.

| Doc | `tasks/reference/` | Baked | Lessons it gains (canonical task's item numbers) |
| -- | -- | -- | -- |
| `cpp-coding-standard.md` | identical | identical | 1 to 8 |
| `c-coding-standard.md` | identical | identical | 9 |
| `cpp-ownership-migration.md` | identical | identical | 10 to 14 |
| `cpp-build-modernization.md` | identical | identical | 15, 16 |
| `cpp-python-bindings.md` | identical | identical | 26 to 29 |
| `python-coding-standard.md` | identical | identical | 23 to 25 |
| `shell-and-gate-scripts.md` | no copy | present, not compared | 17 to 21 |
| `codegen-conventions.md` | present, not compared | no copy | 22 |
| `repo-review-conventions.md` | present, not compared | present, not compared | 30, if it goes there |
| `shell-exec-and-container-template.md` | no copy | no copy | 21; nothing to copy here |

For the three rows marked "not compared": before copying, `diff` the copy against the
canonical file as it was before the canonical task's edits
(`git show <parent>:tasks/reference/<doc>` in runClaudeInContainer). A copy that already
differed may hold wording specific to Crush, such as a `~/.config/crush/reference/` path
where the canonical says `~/.claude/reference/`; keep that wording and carry over only
the new entries.

## Progress

- **2026-12-01: the canonical task wrote its item 21** (the `shell-exec` prerequisite
  rule and the loopback-only port rule) into github.com/billsix/runClaudeInContainer
  `tasks/reference/shell-exec-and-container-template.md`. This repository has no copy of
  that doc (checked again that day in `tasks/reference/` and in the baked set), so
  nothing was copied. Its own `client/Makefile` `shell-exec` already has no `image`
  prerequisite and has no image-exists check; adding the check belongs to that
  repository's `tasks/shell-exec-checks-image-exists-across-projects.md`. Two passages
  in `tasks/reference/nested-podman-vs-image-content.md` mention `shell-exec: image`;
  both describe the 2026 history of this client's Makefile and stay as written.

## Plan

- [ ] Confirm the canonical task's edits are staged or committed in
  runClaudeInContainer.
- [ ] For the six rows marked identical: copy the canonical file over the one here.
- [ ] For the three rows marked "not compared": diff first, as above, then copy or
  merge.
- [ ] Compare: `cmp` each copy against its canonical file, or against the merged result
  where Crush wording was kept; list any file that differs on purpose here, with the
  reason.
- [ ] The shared conventions file gains a sentence on negative controls (decided); make
  the same change in this repository's baked conventions for the Crush client, if it has
  that section; find it with `git grep -n "Verification gates in nested"`.
- [ ] Rebuild nothing: `make shell` mounts `tasks/reference/`.
- [ ] Stage the changed files by path.

## Decisions

The maintainer answered the canonical task's five questions (William Emerison Six
<billsix@gmail.com>, 2026-12-01); they are recorded in full in that task's "Decisions"
section. What they mean here:

- `c-coding-standard.md` does change (the four unsigned shapes), so it is copied.
- The shared conventions file gains one sentence on negative controls, so the plan step
  about this repository's `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` applies.
- The singleton rule (libraries only) and the doctest exception (a fork that merges from
  upstream) are both in `cpp-coding-standard.md`; nothing extra to do here.
- The `shell-exec` prerequisite (William Emerison Six <billsix@gmail.com>, 2026-12-01):
  the fleet rule changes to "test that the image exists, never build it". This
  repository holds no copy of `shell-exec-and-container-template.md`, so there is
  nothing to copy for it. Its own `client/Makefile` `shell-exec` target is changed by
  github.com/billsix/runClaudeInContainer
  `tasks/shell-exec-checks-image-exists-across-projects.md`, not by this task.
