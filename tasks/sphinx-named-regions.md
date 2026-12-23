# Sphinx books include code by named regions

**Status:** in progress **Priority:** 2 **Difficulty:** 3

## BLUF

A Sphinx `literalinclude` that selects by line number shows the wrong lines as soon as
the file changes. Make named regions the rule in both sandboxes: `doc-region-begin NAME`
and `doc-region-end NAME` comments in the source, unique names, and the page naming the
region. Done means the rule is in the shared conventions and a shared tool checks it.

## Context

- Asked for by William Emerison Six <billsix@gmail.com>, 2026-12-23, after line numbers
  in the spimulator book had to be updated by hand once more. The pattern to follow is
  the maintainer's own, in github.com/billsix/Programming3DComputerGraphics
  (`tasks/reference/book-and-docs-pipeline.md`, section 2, and
  `tools/check_doc_regions.py`).
- Spans github.com/billsix/runClaudeInContainer (canonical) and
  github.com/billsix/runCrushInContainer (copies).

## Plan

1. A section in `tasks/reference/sphinx-book-conventions.md`, and a short rule in the
   shared `CLAUDE.md` of both sandboxes.
2. A shared checker, `tasks/reference/check_sphinx_regions.py`, for any comment syntax
   and any book directory. It is new, not a copy: the graphics repository's checker
   reads only Python markers and has its own paths.
3. Then a fan-out: survey every project, and a task in each that needs converting.
