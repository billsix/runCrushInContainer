# Sphinx book conventions (autodoc rendering, LaTeX/PDF, fonts)

**Reference doc** — how to make a project's Sphinx book (`book/docs/`, HTML + lualatex
PDF over an autodoc'd Python package) render *cleanly*. The config/rendering companion
to the **docstring STYLE** rule, which lives in `python-coding-standard.md` ("Docstrings
— Google / napoleon style"). Read before touching a book's `conf.py`/`api.rst`,
including code in a page, or chasing a docs-build warning. Distilled from the
geometricalgebra book work, 2026-09-26 (William Emerison Six <billsix@gmail.com>); the
per-project build mechanics stay in that project's own `book-and-docs-pipeline.md`.

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/sphinx-book-conventions.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/sphinx-book-conventions.md`. Copies in runCrushInContainer
> (github.com/billsix/runCrushInContainer): its
> `tasks/reference/sphinx-book-conventions.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/sphinx-book-conventions.md` —
> delivered to a Crush session at
> `~/.config/crush/reference/sphinx-book-conventions.md`, which is how a project
> developed *with Crush* gets these conventions. Edit the canonical, then re-copy it
> over the other two.

## Build first, then read the REAL warnings — don't guess

The single most important habit: **run `make docs` (or the project's build) and read the
actual warnings before "fixing" anything.** Predicted problems are often already fine
(e.g. `|A|` inside a ` ` \`\` code-span or a `::` literal block is NOT parsed as RST, so
it does not warn), and the real ones are elsewhere. Fix exactly what the build reports,
then rebuild to confirm zero.

## Include code by a named region, never by line number

A page that shows part of a source file names a region of it. The region is marked in
the source, in that language's comment syntax:

```python
# doc-region-begin draw paddle 1
...
# doc-region-end draw paddle 1
```

```rst
.. literalinclude:: ../../src/demos/demo07.py
   :language: python
   :start-after: doc-region-begin draw paddle 1
   :end-before: doc-region-end draw paddle 1
   :linenos:
   :lineno-match:
   :caption: src/demos/demo07.py
```

- **Never `:lines:`, `:start-at:` or `:end-at:`, nor `:start-after:` on ordinary code.**
  Line numbers go stale with any edit above them, and a line of code used as an anchor
  goes stale when the code is edited. Both fail silently, by showing the wrong lines:
  the spimulator book had listings that ended in the middle of a statement, and one that
  showed a `.data` section under the caption "exit's reverse-walk loop". An include with
  no selection, of a whole file, is fine.
- **Each name is unique in its file, and none begins another** (`allocate` and
  `allocate_init` clash). Sphinx takes the first line that *contains* the text.
- **Name the region for what it shows** (`read loop`, `my_main`), not where it is.
- **Put the edges at whole statements**, the comment that heads a statement included.
- **A region holds no other region's marker:** Sphinx would print it. To show a function
  in pieces, put the pieces side by side; a begin and an end with different names can
  span several.
- **`:lineno-match:`** prints the file's own line numbers, so nothing needs updating.
- **Prose names a label or function, not a line number**, for the same reason.
- **When other text quotes a source line number** (a program's output that prints one),
  put the marker in place of a blank line, so nothing below it moves.

**The check** is `check_sphinx_regions.py BOOK_DIR` (next to this doc; a shared,
vendored tool: copy it into the project's `tools/` and run it where the book's sources
are checked). It fails on every mistake above that a program can see, and on a marker or
file that does not exist, which Sphinx turns into an empty listing with at most a
warning. A book that quotes a checkout made at build time adds `--skip-missing`.

The pattern is from github.com/billsix/Programming3DComputerGraphics
(`tasks/reference/book-and-docs-pipeline.md`, "The doc-region `literalinclude`
mechanism"), which keeps its own checker, as does github.com/billsix/geometricalgebra
(William Emerison Six <billsix@gmail.com>, 2026-12-23).

## The recurring fixes

- **`autodoc_typehints = "none"`** in `conf.py`. Otherwise autodoc turns every type
  annotation into a cross-reference, and any name with no documented target (a
  `TypeVar`, a re-exported class, a helper in an un-documented module) becomes an
  "undefined Hyper reference" in the PDF — easily 100+. With it off, the types live in
  the Google `Args:`/`Returns:` prose instead (so write them accurately — see the
  docstring-style rule).
- **`api.rst` must `.. automodule::` EVERY package module** that anything
  cross-references, not just the "main" ones. An explicit `:func:`other.module.thing\`\`
  in a docstring has no target unless `other.module` is documented somewhere in the doc
  set.
- **Make a docstring name another API symbol a *clickable link* with a cross-reference
  role** — `` :func:`~pkg.mod.name` `` for a function, `:class:`/`:meth:`/`:attr:` for
  the rest; the leading `~` shows just the last component as the link text. Prefer this
  over restating a formula or a type in prose when the point is to send the reader to
  the canonical definition (e.g. a docstring that links a `reversion_sign(r)` helper
  instead of spelling out `(−1)^(r(r−1)/2)`). It renders as a hyperlink in the HTML and
  resolves only if the target is autodoc'd (the `automodule` bullet).
- **A *re-exported* name is ambiguous — qualify it.** If a class/function is defined in
  one module and re-exported by another and BOTH are `automodule`d, a bare
  `` :class:`Name` `` warns "more than one target found for cross-reference
  [ref.python]". Write the **canonical** module in the role —
  `` :class:`~pkg.core.Name` ``, not the re-export.
- **Enable `sphinx.ext.napoleon`** (Google-style docstrings) and, for Unicode math in
  docstrings, `latex_engine = "lualatex"` (pdflatex errors on literal Unicode; lualatex
  renders it).
- **docutils syntax warnings** ("Inline substitution_reference / literal start-string
  without end-string", "Undefined substitution referenced") come from an unbalanced `|`
  or `` ` `` in a docstring parsed as prose. Fix by wrapping the token in the ` `
  ``  code-role, or make an ASCII math/equation block a proper `::` literal block (then its `|`s aren't parsed). A trailing suffix on a literal ( ``
  `Foo`s \`\`) also breaks it — reword.
- **Missing glyph** (lualatex logs
  `Missing character: There is no <c> in font [Main.otf]`, and it DROPS from the PDF):
  add a luaotfload **fallback** in `conf.py` `latex_elements['preamble']` to a font that
  has the glyph, keeping the main font. Reference the fallback font **by file**
  (`file:DejaVuSans.ttf:mode=harf;`) so it needs no luaotfload name database; name only
  fonts that are actually installed (naming an absent font crashes the build). Do NOT
  swap the whole main font if it has other glyphs you need (e.g. the script capitals).
  ```
  \directlua{luaotfload.add_fallback("fb", {"file:DejaVuSans.ttf:mode=harf;"})}
  \setmainfont{FreeSerif}[RawFeature={fallback=fb}]
  \setsansfont{FreeSans}[RawFeature={fallback=fb}]
  \setmonofont{FreeMono}[RawFeature={fallback=fb}]
  ```

## Measuring warnings from the build log — gotchas

- **Undefined hyperrefs:** `grep -c 'Hyper reference.*undefined'` **undercounts** —
  LaTeX wraps the warning across lines so "undefined" often lands on the next line.
  Count with `grep -oE "Hyper reference .api:[^' ]+"`, or isolate the *final* latexmk
  pass (the log accumulates every pass, and early-pass "undefined" is stale — latexmk
  reruns to resolve refs). A residual count whose labels are already in `*.aux` is just
  a convergence tail; a clean rebuild (`rm -rf book/docs/_build && make docs`) converges
  it.
- **Cheap per-docstring RST check without a full build:**
  `docutils.core.publish_doctree(doc, settings_overrides={"warning_stream": …, "report_level": 2})`.
  CAVEAT: `:func:`/`:meth:`/`:class:`/`:attr:` "unknown interpreted text role" errors
  there are **false positives** — Sphinx defines those roles, bare docutils doesn't.
  Only "start-string without end-string" / "undefined substitution" are real.
- A `Font shape ... undefined` warning (e.g. small-caps-italic a text font lacks) is
  cosmetic — LaTeX auto-substitutes a shape, nothing is lost; not worth a fragile
  `\DeclareFontShape` hack.

## Verify

`make docs` exits 0 with **0** substitution warnings and no `Missing character`; a clean
rebuild shows the undefined-hyperref count converge to ~0. Docstring `Example:` blocks
still pass `pytest --doctest-modules`. If the package's docstrings are copied elsewhere
(e.g. a code generator copying base docstrings into generated modules), the copy path's
gates stay green too.

## Cross-links

- `python-coding-standard.md` › "Docstrings — Google / napoleon style" — the docstring
  STYLE rule.
- A project's own `tasks/reference/book-and-docs-pipeline.md` — its build mechanics +
  package set.
