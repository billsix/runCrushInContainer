# Python language server: basedpyright from pip, no npm (runCrush half)

**Status:** proposed — needs go-ahead (open questions below)

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/python-lsp-basedpyright-via-pip.md` (the plan, the decisions and the open
questions live there).

## BLUF

Mirror the convention change made in runClaudeInContainer into this repo's baked copies
of the shared docs (`client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and
`client/entrypoint/dotfiles/.config/crush/reference/`) and anything in `client/` that
the change touches. Done = the baked copies match runClaudeInContainer's after that task
is done, and the client image builds.
