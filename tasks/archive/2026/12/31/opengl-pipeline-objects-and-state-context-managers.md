# Document two OpenGL patterns: pipeline objects, and state in context managers

**Done:** 2026-12-31

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "make a task in
RunClaude and RunCrush to document that as a pattern that we want to do for OpenGL or 3d
graphics programs", and, of the context managers, "as a last part of the task, make sure
that pattern is described in runClaude and in runCrush."

**Mirror:** github.com/billsix/runClaudeInContainer,
`tasks/opengl-pipeline-objects-and-state-context-managers.md`, which holds the canonical
copy of the document; it was written there and copied here byte for byte.

## What was written

- **`tasks/reference/opengl-program-structure.md`:** the two rules (one pipeline object
  per shader program; a call that changes what is current is made for a block that puts
  it back), each with gacalc's Python, then the C++ form (a struct and scope guards) and
  the C form (a set and a reset with one exit label). It has the table of calls and what
  each goes back to, the vertex-array exception, "blocks of one kind do not nest", what
  the blocks cost, how a project checks the rule, and where each is shown working.
- **A trigger entry** in the delivered conventions' list of documents to read on demand,
  which states both rules in one sentence.
- **A pointer** from `tasks/reference/opengl-screenshots-with-readpixels.md`.
- Both sandboxes carry the document byte for byte.

## Sources

github.com/billsix/geometricalgebra
`tasks/archive/2026/12/31/gl-one-pipeline-object-per-shader-program.md` and
`tasks/archive/2026/12/31/gl-global-state-in-context-managers.md`, and the two sections
they wrote in that repository's `tasks/reference/gl-toolkit.md`.

## Judgment calls by the agent, for the maintainer to overrule

- **Written before the third task was archived.** This task was blocked on three project
  tasks. The two in github.com/billsix/geometricalgebra are archived. The third,
  github.com/billsix/Programming3DComputerGraphics
  `tasks/gl-global-state-in-context-managers.md`, only imports what gacalc built and
  waits on a gacalc release the maintainer makes, so it settles nothing the document
  states. The document says that half is still to come.
- **A new document,** not sections in the screenshots document: that one is about seeing
  what a program drew, this one about how the program is written.
- **The rule is in the trigger entry, not a section of its own** in the always-loaded
  conventions, to keep that file short.
- **The document says which part the maintainer has not reviewed:** a capability goes
  back to what it was, where he had asked for "the default" with the bindings in mind.

## Checks

- The Python shown is gacalc's, which passed its gates (2,805 tests; nine pictures
  byte-identical through the refactor).
- The C++ and C examples passed `g++ -std=c++20 -Wall -Wextra -Wpedantic -fsyntax-only`
  and `gcc -std=c23` with the same warnings. They were not linked or run, and no project
  uses them yet.
- `mdformat` clean; the two copies compared with `cmp`.
- Not checked: a fresh Crush session reading the document.
