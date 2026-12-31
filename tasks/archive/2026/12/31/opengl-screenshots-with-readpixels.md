# OpenGL screenshots from inside the program: `glReadPixels`, with or without ImGui

**Done:** 2026-12-31, on branch `opengl-screenshots-with-readpixels`, which is made from
`coding-standards-in-their-own-folder` (both edit the shared conventions file): merge
that one first. Asked for by William Emerison Six <billsix@gmail.com>, 2026-12-31, as a
feature of his graphics programs and as a diagnostic for a coding agent.

**Repos:** this one is the mirror; github.com/billsix/runClaudeInContainer is canonical,
and its task of the same name is the same record.

## What exists now

- `tasks/reference/opengl-screenshots-with-readpixels.md`: the method, with what each
  example showed and a list of what was not tried.
- `tasks/reference/opengl-screenshots/`: `screenshot.py` (the read, the PNG, the
  `SCREENSHOT_PATH` / `SCREENSHOT_FRAME` / `SCREENSHOT_IMGUI` request, draw-call
  counts), `example_window.py`, `example_window.cpp`, `image_numbers.py`,
  `draw_call_counts_example.py`, `traps.py`.
- A trigger in the conventions each sandbox loads every session: read the document
  before building, changing or debugging an OpenGL program, and before saying a graphics
  change works.
- `nested-run-and-gates.md` now says the black captures it recorded were captures from
  outside the program; `sandbox-capability-map.md`, `imgui-native-and-webassembly.md`
  and `print-debugging.md` point at the document.

## Milestones, one commit each in the canonical repository

1. A window that photographs itself both ways, and a picture larger than the window
   (milestones 1, 2 and 5 of the plan).
2. The traps reproduced, the C++ example, draw-call counts (3, 4 and 6).
3. The document, the trigger and the corrections (7 and 8).
4. The mirror (9), one commit in runCrushInContainer.

## Checks (2026-12-31)

Python examples under a private Xvfb in github.com/billsix/geometricalgebra's image
(`imgui_bundle` 1.93.101, glfw 2.11.1, PyOpenGL 4.0.0; llvmpipe, Mesa 26.3.2), since the
sandbox has no `imgui_bundle`; the C++ one built and run in the sandbox against the Dear
ImGui 1.91.5 that github.com/billsix/towersofhanoi vendors.

- The picture without Dear ImGui: 36,864 non-background pixels, all in the triangle's
  box. The picture with it differs in exactly 26,400 pixels, the 220x120 window's
  rectangle, and in none of the triangle's. The C++ pair gave the same 26,400.
- The offscreen picture at twice the size: 1280x960, 147,456 pixels (four times).
- Every run exited 0 and left no `imgui.ini`.
- `traps.py`'s output is quoted in the document, case by case.
- Draw-call counts: the call with no program added 0, the stray clear removed 36,864.
- Doctests of `screenshot.py` and `image_numbers.py` pass; ruff is clean; the C++ file
  builds with `-Wall -Wextra -Wconversion -Wsign-conversion` and no warning.
- Each sandbox's format script exits 0; the document, the examples,
  `imgui-native-and-webassembly.md` and `print-debugging.md` are byte-identical between
  the two.

## What the checks found that the plan did not expect

- **PyOpenGL's `glReadPixels` sets the pack alignment to 1 itself.** The sheared-picture
  trap needs the raw C call to reproduce.
- **A capture from outside was not black.** `import` on the Xvfb display showed both
  examples' windows. The older note was true of some programs; the corrected sentence
  says which kind of capture it meant.
- **Frame 0 and frame 6 differed in only 91 pixels** when the window has a fixed size.

## Not done, and why

- **`stb_image_write.h`:** `dnf install` timed out against the package mirrors all
  night, so the C++ example writes a PPM. Described in the document, not run.
- **Multi-viewport and docking, WebGL, fixed-function programs, a HiDPI display, a
  hardware driver, injected input, a committed reference picture with a tolerance:**
  named in the document as not tried.
- **In runCrushInContainer:** the examples were not run in a Crush client image, and
  which registered models accept an image was not looked up; the document treats the
  numbers script as a first choice either way. Its image is Fedora 45 by default
  (`client/Dockerfile`), with Xvfb, Mesa, ImageMagick and `python3-glfw` in the base
  list; `imgui_bundle` is not in it.
- **No shared, vendored tool.** `screenshot.py` is copied by a project that wants it; it
  carries no `SHARED, VENDORED TOOL` banner until a second project uses it.
- **`imgui_bundle` in the sandboxes' base lists:** not added. The examples need it; the
  maintainer decides whether the sandboxes carry it.

## Follow-on, proposed

github.com/billsix/geometricalgebra `tasks/screenshot-option-in-the-graphers.md`: the
`SCREENSHOT_PATH` option in its graphers, replacing the patching its probes do.
