# Default to Fedora's Python packages when they work: mirror the decision into the client

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 2

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/decide-system-packages-per-project.md` (the decision, the per-project package
lists, the context)

## BLUF

The maintainer decided that a project image takes a Python package from Fedora (dnf)
whenever Fedora's build works for the project, even if it is a little older, and from
PyPI only when Fedora's lacks something the project needs. The canonical task does the
per-project work and rewrites the advice in runClaudeInContainer. Done here means the
client's copies say the same.

## Decisions

1. **Default to the system package when it works for the project, even if it is a little
   older; use the PyPI one only when the system package does not provide what the
   project needs** (William Emerison Six <billsix@gmail.com>, 2026-12-02). The canonical
   task records how the agent reads "does not provide what we need": a gate tool must
   stay pinned, and a console script the project runs must be able to import the
   project.

## Context

- **What Fedora ships and how its Python packages behave** (versions, the PyOpenGL EGL
  patch, wheel gaps, console scripts): `~/.config/crush/reference/fedora-45.md`,
  "Python", baked from github.com/billsix/runClaudeInContainer
  `tasks/reference/fedora-45.md`. First project moved to Fedora-first:
  github.com/billsix/multivariate-math
  `tasks/archive/2026/12/14/fedora-first-python-deps.md` (2026-12-14). The client's
  copies of the advice, all of which today say every package goes into `/venv` from PyPI
  with `pip install --force-reinstall`:

- `tasks/reference/python-coding-standard.md` and
  `client/entrypoint/dotfiles/.config/crush/reference/python-coding-standard.md`,
  byte-identical copies of the canonical (section "Pin direct dependencies").

- The "Python deps in a container image" bullet in
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`.

## Plan

1. When the canonical task rewrites `tasks/reference/python-coding-standard.md`, re-copy
   it over both client copies (byte-identical, check with `cmp`).
2. Rewrite the client `CLAUDE.md` bullet to match the canonical shared `CLAUDE.md`
   paragraph.

## Open questions

None.
