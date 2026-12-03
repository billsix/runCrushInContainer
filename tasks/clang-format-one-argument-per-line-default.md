# One argument per line: the default clang-format style for every C/C++ project (runCrush half)

**Status:** blocked

**Priority:** 7 (blocked)

**Difficulty:** 2

**Blocked on:** the runClaudeInContainer task named below is unblocked (the maintainer
is happy with the spimulator style).

**Recheck:** read that task's Status; cleared = it is no longer `blocked`.

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/clang-format-one-argument-per-line-default.md` (the plan, the decisions and the
open questions live there).

## BLUF

Mirror the convention change made in runClaudeInContainer into this repo's baked copies
of the shared docs (`client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and
`client/entrypoint/dotfiles/.config/crush/reference/`) and anything in `client/` that
the change touches. Done = the baked copies match runClaudeInContainer's after that task
is done, and the client image builds.
