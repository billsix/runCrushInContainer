# Sphinx books include code by named regions

**Done 2026-12-23**, in github.com/billsix/runClaudeInContainer (canonical) and
github.com/billsix/runCrushInContainer (copies). Asked for by William Emerison Six
<billsix@gmail.com>, after line numbers in the spimulator book had to be updated by hand
once more; the pattern is the maintainer's own, from
github.com/billsix/Programming3DComputerGraphics.

- **The rule** is in `tasks/reference/sphinx-book-conventions.md` ("Include code by a
  named region, never by line number"), with a short form in the shared `CLAUDE.md` of
  both sandboxes.
- **The checker** is `tasks/reference/check_sphinx_regions.py`, a shared, vendored tool.
  It is new: the graphics repository's own checker reads only Python markers and has its
  own paths, and geometricalgebra has another. The name differs from theirs
  (`check_doc_regions.py`) so that a search for vendored copies does not find them.
- **It is stricter than the graphics repository's checker** in one way: a marker inside
  a shown region is an error, because Sphinx prints it. Six listings in that book have
  one (`ch06.rst` two, `ch07.rst`, `ch09.rst`, `ch14.rst`, `mathhomework1.rst`). They
  were left alone, since that book has its own rules.

The survey of the other projects is
`tasks/archive/2026/12/23/sphinx-named-regions-fan-out.md` in runClaudeInContainer.
