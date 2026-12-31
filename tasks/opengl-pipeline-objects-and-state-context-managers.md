# Document two OpenGL patterns: pipeline objects, and state in context managers

**Status:** blocked

**Blocked on:** the two patterns being built and settled in
github.com/billsix/geometricalgebra
(`tasks/gl-one-pipeline-object-per-shader-program.md`,
`tasks/gl-global-state-in-context-managers.md`) and in
github.com/billsix/Programming3DComputerGraphics
(`tasks/gl-global-state-in-context-managers.md`).

**Recheck:** in each of those repositories, `ls tasks/archive/*/*/*/gl-*.md`; cleared
when the three tasks are archived.

**Priority:** 8

**Difficulty:** 3

**Started:** 2026-12-31

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "make a task in
RunClaude and RunCrush to document that as a pattern that we want to do for OpenGL or 3d
graphics programs", and, of the context managers, "as a last part of the task, make sure
that pattern is described in runClaude and in runCrush."

**Mirror:** github.com/billsix/runClaudeInContainer,
`tasks/opengl-pipeline-objects-and-state-context-managers.md`. The canonical copy of the
shared reference documents is in github.com/billsix/runClaudeInContainer; this task is
its mirror, and the document is written there and copied here byte for byte.

## BLUF

Two patterns for OpenGL programs are being settled in the maintainer's projects. This
task writes them into the shared reference documents, so that an agent writing or
reviewing an OpenGL or 3D graphics program in any project follows them without being
told. Done means a reference document states both rules with a short example of each,
the always-loaded conventions name the document with a trigger ("read before writing an
OpenGL program"), and both sandboxes carry the same text.

## Context

- **Pattern 1, a pipeline object per shader program.** A small frozen dataclass named
  for the program holds the program handle and the locations of that program's own
  uniforms (`u_` fields) and attributes (`attr_` fields), built by one function. It
  comes from github.com/billsix/Programming3DComputerGraphics (`demo21.py`:
  `TrianglePipeline`, `GroundPipeline`).
- **Pattern 2, global GL state in context managers.** A call that changes what is
  current (`glUseProgram`, the `glBind*` family) is made through a context manager that
  sets it for a block and puts it back to its default (0 for a handle) when the block
  ends, as `glPushMatrix` / `glPopMatrix` pair up. The model is
  github.com/billsix/Programming3DComputerGraphics's `mathutils.push_transformation`.
- **Why blocked:** each pattern has open design points in its project task (what belongs
  in a pipeline object; which calls are wrapped; default against previous value; the
  vertex array on macOS; how it is enforced). The document should record what was built
  and checked, not a guess made before it.
- **Related here:** `tasks/archive/2026/12/31/opengl-screenshots-with-readpixels.md`
  (the other OpenGL document asked for on the same day) and
  `tasks/reference/imgui-native-and-webassembly.md` (the existing Dear ImGui and OpenGL
  document).

## What the document must cover

1. Each rule in one sentence, then the example, in Python; then what changes in C and
   C++ (a struct per program; a scope guard class in C++; in C, a begin/end pair with
   the end in every exit path), since the maintainer's OpenGL code is in all three.
2. What a pipeline object holds and what it does not (the answer the gacalc task reaches
   about geometry).
3. The list of calls that go through a context manager, the default each returns to, and
   the exception for the vertex array.
4. That blocks of one kind do not nest, if that is the rule the project task settles on.
5. How a project checks the rule (the grep or the tool the project task built).
6. Where each pattern is shown working: links to the two repositories' files.

## Plan

1. When the recheck clears, read the three archived tasks and the reference sections
   they wrote.
2. Decide the document: a new `opengl-program-structure.md`, or sections added to the
   screenshots document if that one has become the general OpenGL document by then.
3. Write it; add its trigger line to the conventions' list of reference documents and a
   one-line rule inline.
4. Mirror it and run each repository's shared-document check.
