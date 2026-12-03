# clangd and compile_commands.json in the container template (runCrush half)

**Status:** proposed — waits on the spimulator investigation

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/clangd-compile-commands-in-containers.md` (the plan, the decisions and the open
questions live there).

## BLUF

Mirror the convention change made in runClaudeInContainer into this repo's baked copies
of the shared docs (`client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and
`client/entrypoint/dotfiles/.config/crush/reference/`) and anything in `client/` that
the change touches. Done = the baked copies match runClaudeInContainer's after that task
is done, and the client image builds.
