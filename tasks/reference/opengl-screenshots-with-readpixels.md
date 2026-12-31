# OpenGL screenshots from inside the program: `glReadPixels`, with or without Dear ImGui

**Reference document** — how an OpenGL program photographs itself, and how an agent uses
the picture to see what its program drew. Read on demand (NOT auto-loaded). Update in
place. States what is **true now**, agent-facing. (Written 2026-12-31 — William Emerison
Six <billsix@gmail.com> asked for it — from small programs that were run headless that
day; the numbers quoted are theirs.)

> **Shared across both sandboxes — two byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/opengl-screenshots-with-readpixels.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/opengl-screenshots-with-readpixels.md`. The copy in
> runCrushInContainer (github.com/billsix/runCrushInContainer):
> `tasks/reference/opengl-screenshots-with-readpixels.md`, mounted in a Crush session at
> `~/.config/crush/reference/opengl-screenshots-with-readpixels.md`. Edit the canonical,
> then re-copy it over the other. The examples in `opengl-screenshots/` beside it are
> mirrored the same way.

**When to read it:** before building, changing or debugging an OpenGL program, and
before saying that a graphics change works. A program that ran without an error may have
drawn nothing; a picture, or a count of its pixels, says whether it did.

How the program itself is structured (pipeline objects, state set in blocks) is
`opengl-program-structure.md`, beside this file.

## The examples

Whole small files in `opengl-screenshots/`, next to this document, to copy into a
project:

| File | What it is |
| -- | -- |
| `screenshot.py` | `read_framebuffer`, `save_png`, the environment request, `DrawCallCounts`. Needs PyOpenGL, numpy, Pillow; no window toolkit. |
| `example_window.py` | GLFW + PyOpenGL + `imgui_bundle`: both pictures, by key and by environment, and a picture larger than the window. |
| `example_window.cpp` | The same two reads with SDL2, OpenGL 3.3 core and Dear ImGui; writes a PPM. |
| `image_numbers.py` | A picture as numbers, for an agent that cannot look at it. |
| `draw_call_counts_example.py` | Finding the draw call that draws nothing, or the one that wipes the others. |
| `traps.py` | Each way a read goes wrong, reproduced; prints what was read. |

Where they were run (2026-12-31): the Python ones under a private Xvfb in
github.com/billsix/geometricalgebra's image (`imgui_bundle` 1.93.101, glfw 2.11.1,
PyOpenGL 4.0.0), because the sandbox has no `imgui_bundle`; the C++ one in the sandbox,
against the Dear ImGui 1.91.5 that github.com/billsix/towersofhanoi vendors. The
renderer was Mesa 26.3.2's llvmpipe, which offers OpenGL 4.6 core.

## The read

```python
GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
raw = GL.glReadPixels(0, 0, width, height, GL.GL_RGB, GL.GL_UNSIGNED_BYTE)
rows = np.flipud(np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3))
```

Each part is there for a reason, and `traps.py` shows what happens without it:

- **`width, height` are the framebuffer's size** (`glfw.get_framebuffer_size`,
  `SDL_GL_GetDrawableSize`), not the window's. They differ on a HiDPI display. Not
  observed here: Xvfb has no scaling.
- **Pack alignment 1.** The default is 4, which pads each row to a multiple of 4 bytes.
  At width 641 a row of RGB is 1923 bytes and OpenGL wrote 1924; a program that took the
  rows as tight got the wrong color in 205,120 of 307,680 pixels (each row starts one
  byte later, so the colors rotate and the picture shears). **PyOpenGL's own
  `glReadPixels` sets the alignment to 1 itself**, so Python does not show this; C, C++
  and Rust do.
- **Row 0 is the bottom row.** With the top half red and the bottom half blue, the first
  row read was blue. Flip before writing a picture file.
- **`GL_RGB`, not `GL_RGBA`,** unless the alpha is wanted. A framebuffer cleared with
  alpha 0 read back as `[255, 0, 0, 0]`: saved as RGBA, a viewer shows it transparent.
- **Read the back buffer before the swap.** After the swap its contents are undefined.
  Under llvmpipe the read after the swap returned the same picture, which proves nothing
  about another driver.
- **The read takes the rectangle it is given.** It ignores the viewport and the scissor
  test: with a scissor of 100x100 on, the read still returned 641x480. (A clear, for its
  part, ignores the viewport and obeys the scissor.) It reads the framebuffer bound for
  reading: bind 0 again after drawing into a framebuffer object.
- **A multisampled framebuffer object cannot be read directly:** `GL_INVALID_OPERATION`.
  Blit it to a single-sample one with `glBlitFramebuffer` and read that. PyOpenGL raises
  the error; a C program that does not call `glGetError` gets a buffer nothing was
  written to. A multisampled *window* framebuffer was not tried.
- **An sRGB framebuffer returns the encoded bytes.** A clear to 0.5 read back as 188
  with `GL_FRAMEBUFFER_SRGB` on and 128 with it off. Two pictures of one scene differ in
  every pixel if only one program enables it.

Writing the file: Pillow in Python (`screenshot.save_png`). In C and C++ a binary PPM
needs no library (`example_window.cpp`) and `magick a.ppm a.png` converts it;
`stb_image_write.h` writes a PNG directly (`stbi_flip_vertically_on_write(1)`), not
tried here because the package mirrors timed out that day. In Rust, the `image` or `png`
crate; not tried.

## With the Dear ImGui windows, and without

The two pictures are the same call at two places in the frame:

```
build the Dear ImGui frame          nothing is drawn yet
draw the scene
read here   -> the scene alone
imgui.render(); impl.render(imgui.get_draw_data())
read here   -> the scene and the Dear ImGui windows
swap buffers
```

In C++ the middle line is `ImGui::Render()` and
`ImGui_ImplOpenGL3_RenderDrawData(ImGui::GetDrawData())`. Building the frame
(`new_frame`, `begin`, widgets) draws nothing, so the frame can be built before the
scene as usual.

**How to know the read is in the right place:** take both pictures of one frame and
compare them. In both examples they differed in exactly 26,400 pixels, the 220x120
rectangle the Dear ImGui window was given, and in none of the scene's.

- **Turn `imgui.ini` off for a capture, or run in an empty directory.** Dear ImGui saves
  window positions in the working directory and reads them at the next start, so a
  picture depends on the run before it. `imgui.get_io().set_ini_filename("")` in
  `imgui_bundle`, `ImGui::GetIO().IniFilename = nullptr` in C++.
- **Photograph a settled frame.** The examples use frame 6. Frame 0 differed from frame
  6 in 91 pixels here (the window's resize grip); a window with no fixed size takes its
  size on its second frame and differs by much more.
- **A picture at another size, or of the scene alone in a program that cannot reorder
  its frame:** draw the scene once more into a framebuffer object and read that
  (`example_window.read_scene_offscreen`; `SCREENSHOT_SCALE=2` gave 1280x960 with four
  times the pixels). It costs a second draw and about 40 lines, so use it only for those
  two cases.
- **Not checked:** Dear ImGui's multi-viewport and docking branches, where it may own
  other OS windows. A read sees only the framebuffer of the current context.

## How a screenshot is asked for

**By the user:** F12 for the picture with the windows, Shift+F12 for the scene alone,
written as `screenshot-<time>.png` and `screenshot-<time>-scene.png` in the working
directory or `SCREENSHOT_DIR`.

**By an agent or a test, with no input device:** three environment variables, the same
names in every project.

| Variable | Meaning |
| -- | -- |
| `SCREENSHOT_PATH` | Where to write the picture. When set, the program writes one picture and exits 0. |
| `SCREENSHOT_FRAME` | Which frame, from 0. Default 6. |
| `SCREENSHOT_IMGUI` | `1` (default) with the Dear ImGui windows, `0` without. |

`screenshot.ScreenshotRequest.from_environment()` reads them. A program with state worth
photographing adds its own variables for that state (a selected row, a camera angle):
**state stands in for input.** That checks what the program draws for a selection, not
the hit test that makes the selection; no injected input (`xdotool`, Dear ImGui's
`io.add_mouse_button_event`) was tried here.

**A program that has no such option yet:** a separate script wraps its last step of the
frame and reads there. github.com/billsix/geometricalgebra
`tools/render_probe_common.py` and the probes beside it do this for its graphers, and
github.com/billsix/Programming3DComputerGraphics `tools/render_probe.py` does it for a
demo that is a module-level script, by wrapping `glfw.swap_buffers`. It is the fallback;
the option above is less code in the end.

## Headless, in the sandbox and nested

`nested-run-and-gates.md` ("GUI apps CAN be run and screenshotted headlessly", and the
process-hygiene section) has the recipe. What matters for a capture:

- **A private Xvfb**, started and stopped by its PID, and `DISPLAY` pointed at it.
- **Hide the Wayland socket:** unset `WAYLAND_DISPLAY` and point `XDG_RUNTIME_DIR` at an
  empty directory (for SDL also `SDL_VIDEODRIVER=x11`). Otherwise the window opens on
  the maintainer's real desktop.
- **Nested:** the project's container gets the display through `/tmp/.X11-unix`; no Xvfb
  goes into the project's image.
- **A capture from outside** (`import -display :99 -window root`) sees whatever is on
  the display, the window's position and other windows included. On 2026-12-31 it did
  show both examples' OpenGL windows; an earlier note recorded such captures as black
  for some programs. The read from inside does not depend on that, gives the program's
  own framebuffer at its own size, and can leave Dear ImGui out, so prefer it.

## Using the picture as a diagnostic

**An agent that can read images** opens the PNG. Look first for:

- one flat color: nothing drew, or a clear came last;
- the right shapes in black or one flat color: lighting, or a uniform that was not set;
- a picture cut off at a straight edge: the viewport or the scissor;
- the right picture in a corner: the window's size was used where the framebuffer's was
  needed.

**An agent that cannot** uses `image_numbers.py`:

```
$ python image_numbers.py with.png --rect window=20,40,240,160 --against scene.png
size 640x480
background (26, 51, 77)
not background 63264 pixels, box (20, 40, 608, 384)
...
rect window (20, 40, 240, 160): not background 26400
against: 26400 pixels differ, box (20, 40, 240, 160)
```

- **Check a change by where its pixels are.** The box of what differs between a picture
  with a change and one without says where the change drew; a count alone does not catch
  drawing in the wrong place. github.com/billsix/geometricalgebra's integral layer was
  checked this way: the differing columns and rows were the interval and the tallest
  rectangle, at the grapher's pixels per unit.
- **A program built as layers or passes gives its own reference picture:** turn the
  layer off and photograph again. No picture is committed.
- **Which draw call is at fault:** `screenshot.DrawCallCounts`, called after each draw
  call of one frame. In `draw_call_counts_example.py` the call with no program bound
  added 0 pixels and the stray clear removed 36,864. It is one full read per call, so
  use it on one frame while looking for a fault.
- **A committed reference picture** is worth it only for output that must not change,
  and never byte for byte across machines: llvmpipe and a hardware driver do not produce
  the same bytes. Compare with a tolerance (`compare -metric AE -fuzz 2%`), on the same
  renderer the reference came from. No such test was built here.

## Other targets, not tried here

- **WebGL through Emscripten:** `gl.readPixels` returns the picture only in the frame
  that drew it, unless the context was made with `preserveDrawingBuffer`.
  `imgui-native-and-webassembly.md` ("Checking it") has the capture from outside, with a
  headless browser.
- **Legacy fixed-function programs** (compatibility profile, GLUT): the same read; name
  the buffer with `glReadBuffer(GL_BACK)`.
- **A hardware driver, a HiDPI display, macOS.**

## See also

- `nested-run-and-gates.md`, `sandbox-capability-map.md`: Xvfb and the software
  renderer.
- `imgui-native-and-webassembly.md`: building Dear ImGui programs, widget IDs.
- `print-debugging.md`: the same method for text output; a picture is the probe for a
  program whose output is pixels.
- github.com/billsix/geometricalgebra `tasks/reference/gl-toolkit.md`: what its
  graphers' probes found.
