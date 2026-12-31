# OpenGL screenshots from inside the program: `glReadPixels`, with or without ImGui

**Status:** open — not started; follows the runClaudeInContainer task of the same name

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/opengl-screenshots-with-readpixels.md`, which holds the full list of what the
document must cover and the order of work. Read it first.

## BLUF

The maintainer wants a written, tested method for an OpenGL program to take a screenshot
of itself with `glReadPixels`, in two modes (Dear ImGui windows included, or left out),
both as a feature and as a diagnostic for a coding agent (William Emerison Six
<billsix@gmail.com>, 2026-12-31). The canonical work is done in runClaudeInContainer.
Done here means this repository carries the same reference document and examples, the
agent in this sandbox is told when to read them, and the parts that differ for this
sandbox are tested here.

## Context

- This repository's `tasks/reference/` mirrors runClaudeInContainer's shared documents
  one for one (`CLAUDE.md`, "What's ported / in use").
  `tasks/reference/imgui-native-and-webassembly.md` is byte-identical in the two today;
  `nested-run-and-gates.md` and `sandbox-capability-map.md` exist in both and differ.
- The conventions the agent reads every session are
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`; the read-on-demand list is
  there.
- The client image is built on an EL9 base (`client/Dockerfile`), not Fedora 45. Its
  package list is `client/entrypoint/01-install-base.sh`.

## What differs here

1. **The agent often cannot look at an image.** The models this sandbox serves locally
   are text models unless a vision model is registered. The "numbers instead" part of
   the method (non-background pixel counts for the whole image and for named rectangles,
   the bounding box of what was drawn, dominant colors, ImageMagick `compare` against a
   reference) is the main diagnostic here, not the fallback. Check which registered
   models accept images (`tasks/reference/crush-capabilities.md`) and say in the
   document what to do in each case.
2. **Packages on EL9.** Confirm the client image has Xvfb, Mesa's software renderer,
   ImageMagick, GLFW and, for the Python example, an installable `imgui_bundle` and
   Pillow, by looking in `client/entrypoint/01-install-base.sh` and then by running the
   examples in a built client. Record what is missing or named differently, and add it
   to the base list if the maintainer agrees.
3. **The GL version** Mesa's llvmpipe offers on EL9 may be lower than on Fedora 45; the
   examples ask for a core profile 3.3 context and must say what happens when it is not
   available.
4. **Paths.** The conventions folder is `~/.config/crush/`, not `~/.claude/`.

### What the geometricalgebra grapher work showed (2026-12-31)

A working example of most of this exists in github.com/billsix/geometricalgebra, built
while adding an integral-approximation layer to its 2D grapher (branch
`double-integral-grapher`, commits `f434bbed` to `f77c1205`; its
`tasks/reference/gl-toolkit.md` records the findings). Read
`tools/integral_approximation_render_probe.py` there before writing the examples; the
reference document should generalize it, not start over.

- **With and without Dear ImGui is one line's position.** The probe replaces the
  program's end-of-frame function: reading before `imgui.render()` and the backend's
  draw gives the scene alone; reading after them and before `glfw.swap_buffers` gives
  the scene with every window and the menu bar. The two pictures of one frame differed
  only where ImGui drew, which is itself a check that the read is in the right place.
- **Check a change by where its pixels are, not by looking.** The probe's `diff`
  subcommand prints the count of differing pixels and the box that holds them. A picture
  with the new layer against one without it differed in columns 959..1095 and rows
  417..540 of 1920x1080, which at 67.5 pixels per unit is exactly the interval `[0, 2]`
  and the tallest rectangle. An agent with no vision can make that check, and it catches
  drawing in the wrong place, which a pixel count does not.
- **`imgui.ini` makes a picture depend on the run before it.** Dear ImGui saves window
  positions in the working directory and reads them at the next start, overriding a
  first-use position; the first with-ImGui picture showed the window where an earlier
  run had left it. A capture runs in an empty working directory, or turns the file off
  (`io.set_ini_filename("")` in imgui_bundle). The document needs this in "With the
  ImGui windows".
- **Wait for a settled frame.** The probe reads frame 6: ImGui windows take their first
  size on their second frame.
- **A program built as layers or passes is easier to photograph.** With the layer turned
  off the same program gives the reference picture, so no reference image is committed.
- **State stands in for input.** No check clicked the window; the probe set the state a
  click sets (`select=2`) and photographed the result. Say in the document what that
  does not cover (the hit test itself), and whether injected input (`xdotool` under
  Xvfb, or ImGui's `io.add_mouse_button_event`) is worth an example.
- **Headless runs must not reach the desktop.** With a Wayland socket mounted the window
  opens on the user's screen; the runs unset `WAYLAND_DISPLAY`, pointed
  `XDG_RUNTIME_DIR` at an empty directory and used a private Xvfb display.
- **A ready helper to lift:** the probe's `read_framebuffer(window)` (pack alignment 1,
  `GL_RGB`, rows flipped to top-first) is 20 lines and has no dependency on that
  project.

## Plan

1. Wait for the runClaudeInContainer task's steps 1 to 8 (the document and examples).
2. Copy `tasks/reference/opengl-screenshots-with-readpixels.md` and the examples folder
   here unchanged. If a shared, vendored tool came out of that task, copy it
   byte-identically and add it to the list in `CLAUDE.md`.
3. Add the read-on-demand trigger to
   `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, and the same corrections to
   this repository's `nested-run-and-gates.md` and `sandbox-capability-map.md`.
4. Run the examples in a client container under Xvfb; record the results for items 2 and
   3 above in the document's section for this sandbox (the one part allowed to differ,
   and listed as an intended difference for runClaudeInContainer's
   `tasks/check-documents-shared-with-runcrush.md`).
5. Run the numbers script on each example's output and put its real output in the
   document.
