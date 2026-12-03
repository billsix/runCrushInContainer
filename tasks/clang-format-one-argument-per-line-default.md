# One argument per line: the default clang-format style for every C/C++ project

**Status:** blocked

**Priority:** 7 (blocked)

**Difficulty:** 6

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/clang-format-one-argument-per-line-default.md` (the same task; keep the two in
step).

**Depends on:** github.com/billsix/spimulator
`tasks/clang-format-one-argument-per-line.md`.

**Blocked on:** the maintainer has lived with the new spimulator `.clang-format` and
says he is happy with it.

**Recheck:** the spimulator task is archived and the maintainer has said yes to rolling
it out; cleared = both.

## BLUF

Make the `.clang-format` adopted in spimulator (Google style plus: a call or declaration
that does not fit on one line puts every argument on its own line, aligned under the
first, Lisp-style) the default for new projects and sweep it through every C/C++ project
of the maintainer's under `/mnt/sda1`. Done = the rule and the canonical file are in the
conventions (github.com/billsix/dotfiles personal template, runClaudeInContainer's
`tasks/reference/cpp-coding-standard.md` and `c-coding-standard.md`, and the baked
copies in this repo), and each project is reformatted in its own commit, listed in
`.git-blame-ignore-revs`, and still builds.

## In this repo

The convention edits land here in `tasks/reference/` and in the baked copies under
`client/entrypoint/dotfiles/.config/crush/` (`CLAUDE.md`, `reference/`), kept in step
with runClaudeInContainer's.

## Context

- Reformat mechanics: `tasks/reference/cpp-build-modernization.md` (tree-wide reformat
  commit + `.git-blame-ignore-revs`).
- Do not touch upstream-only checkouts or vendored third-party code inside a project
  (each repo's `CLAUDE.md` and `.clang-format` placement say what is vendored, e.g.
  spimulator's `pgu/` has its own `.clang-format`).
- A project with a different deliberate style (its `CLAUDE.md` says so) is asked about,
  not swept.

## Plan

1. Write the rule and the canonical file into the conventions.
2. Discover C/C++ projects (remote = Pi box or github.com/billsix; has `*.c`/`*.cpp`
   sources), list them here with their current `.clang-format`.
3. Per project: new `.clang-format`, run its format gate, build and test in its
   container, one reformat commit, add the SHA to `.git-blame-ignore-revs`.
