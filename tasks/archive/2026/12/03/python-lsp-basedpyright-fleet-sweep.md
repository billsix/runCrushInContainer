# Sweep: every Python project's Emacs uses basedpyright from pip

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/03/python-lsp-basedpyright-fleet-sweep.md` (the full record: each
repo's change and the verification in its own image).

**Depended on:** `tasks/archive/2026/12/03/python-lsp-basedpyright-via-pip.md`.
**Next:** `tasks/evaluate-ty-1-as-python-language-server.md` (blocked).

## What was done in this repo

Nothing to sweep: `client/Dockerfile` mentions pyright only in a comment about RHEL 9,
and this repo has no Python project with a vendored Emacs. One convention came out of
the sweep: basedpyright reports a notebook cell's same-type re-annotation as
`reportRedeclaration`, which goes off in the notebook execution environment like
`reportUnusedExpression`. That was mirrored into
`tasks/reference/coding-standards/python-coding-standard.md` and its baked copy under
`client/entrypoint/dotfiles/.config/crush/reference/`.
