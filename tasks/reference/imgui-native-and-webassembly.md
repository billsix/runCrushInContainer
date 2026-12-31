# Dear ImGui programs for the desktop and the browser, from one source

**Reference document** — how to build a Dear ImGui program, in C++ or in C, that runs
natively in the Fedora container and, compiled by Emscripten, in a browser. Read on
demand (NOT auto-loaded). Update in place. States what is **true now**, agent-facing.
(Written 2026-12-24 — William Emerison Six <billsix@gmail.com> — from three programs
that work: github.com/billsix/towersofhanoi `cpp/` (C++, both targets),
github.com/billsix/spimulator `gui/` (C over a small C++ wrapper, both targets, with
files) and github.com/billsix/Craft `src/gui.h` (C calling Dear ImGui, native only).)

> **Shared across both sandboxes — two byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/imgui-native-and-webassembly.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/imgui-native-and-webassembly.md`. The copy in runCrushInContainer
> (github.com/billsix/runCrushInContainer):
> `tasks/reference/imgui-native-and-webassembly.md`, mounted in a Crush session at
> `~/.config/crush/reference/imgui-native-and-webassembly.md`. Edit the canonical, then
> re-copy it over the other.

## The choices

- **SDL2 and OpenGL 3**, Dear ImGui's `imgui_impl_sdl2` and `imgui_impl_opengl3`
  backends. Emscripten has an SDL2 of its own (`-sUSE_SDL=2`), so one source serves
  both.
- **Dear ImGui is vendored source**, updated by `make update-imgui IMGUI_REF=<tag>`
  (`vendoring-third-party-source-deps.md`). Fedora packages neither it nor `cimgui`.
  Vendor only what is compiled: `imgui.cpp`, `imgui_draw.cpp`, `imgui_tables.cpp`,
  `imgui_widgets.cpp`, the two backends, the headers and `LICENSE.txt`. Never format it.
- **Emscripten is the emsdk at a pinned version** (3.1.74 in both projects), cloned to
  `/opt/emsdk` in the image, about 1.5 GB. Fedora has no `emscripten` package. Put it
  behind a flag (`USE_WASM`) or in an image of its own, so the other gates do not pay
  for it.
- **Target names:** hanoi has `webassembly`, `serve`, `update-imgui` and
  `check-no-network`; spimulator prefixes them (`gui-webassembly`, `gui-serve`,
  `gui-web-check`), because the window is one part of a larger project.

## What differs between the two targets

|  | native | browser |
| -- | -- | -- |
| compile | nothing special | `-DIMGUI_IMPL_OPENGL_ES3 -sUSE_SDL=2` |
| link | `-lGL`, SDL2 from `pkg-config sdl2` | `-sUSE_SDL=2 -sMIN_WEBGL_VERSION=2 -sMAX_WEBGL_VERSION=2 -sALLOW_MEMORY_GROWTH=1` |
| GL context | 3.0 | ES profile, 3.0 |
| GLSL string | `#version 130` | `#version 300 es` |
| main loop | `while (!done)` | `emscripten_set_main_loop_arg(frame, …, 0, true)` |

- **`IMGUI_IMPL_OPENGL_ES3` is required.** The backend does not choose OpenGL ES for
  Emscripten by itself; without the define, its desktop shaders fail and nothing is
  drawn. WebGL 2 is OpenGL ES 3, hence the two version flags.
- **The browser owns the loop.** Write the loop's body as a function `frame()`, called
  by `while` natively and by the browser otherwise. A blocking loop freezes the tab.
- **Set `io.IniFilename = nullptr`** unless window positions should be kept.
- **Files.** A program without any can leave Emscripten's file system out:
  `-sNO_FILESYSTEM=1` and `-DIMGUI_DISABLE_FILE_FUNCTIONS` (hanoi). A program with files
  must leave both flags out (next section).
- **`longjmp`** needs `-sSUPPORT_LONGJMP=emscripten` when compiling and linking.
- **The C library is musl-like**: it has no `<stdbit.h>`, for one.
- **Assertions:** `-sASSERTIONS=1` while debugging, `0` in what is published.

`SDL2-devel` on Fedora is `sdl2-compat`, SDL2's interface over SDL3; the browser build
has the original SDL2. Suspect that when input or windows behave differently.

## Files in the page

- `--preload-file DIRECTORY@/` packs a directory into the page, where `fopen` finds it.
  Fonts can come this way, or as a C array.
- **Files the user makes** can outlive the page: mount IDBFS (`-lidbfs.js`) on a
  directory, `FS.syncfs(true, …)` before the program starts (hold it back with
  `addRunDependency`), and `FS.syncfs(false, …)` after each write. The browser may still
  clear its storage, so also offer a download.
- **A `--pre-js` script must add to `Module.preRun`, not assign it.** What unpacks the
  preloaded files is already in that list, and losing it only shows as missing files.
- The shell page has to declare `var Module`, not `const Module`; the generated script
  declares it again.

Worked example: spimulator `gui/web/page.js`, `gui/web/page.mk` and `gui/programs.c`.

## Calling it from C

Write a small C header of the calls the program uses, implemented in one `.cpp` file,
and add a call when it is first needed (spimulator `gui/imgui-wrapper.h`, Craft
`src/gui.h`). Everything else stays C, and only that file sees Dear ImGui's C++ API.
`cimgui`, the generated wrapper of the whole API, is one more dependency to vendor and
regenerate on each bump.

## Widget IDs: when to push one

Dear ImGui keeps no widget objects. It knows a widget from one frame to the next by a
number, its **ID**: a hash of its label, seeded with the scope it is drawn in. **The
same label twice in one scope is the same widget to Dear ImGui.** Two "Delete" buttons
in a list, or two links with the text `$sp`, clash unless the program tells them apart.
(The library's own account is the FAQ, "About the ID Stack system",
https://www.dearimgui.com/faq. What follows was checked with 1.92.5 by a program that
clicks.)

**What a clash does.** The first of the two works. **A click on the second does nothing
at all**: the first sees the mouse released somewhere else and gives the click up. (The
FAQ says that either triggers the first; that is not what a mouse click does.) Two text
fields with one ID are both active, and what is typed goes into both. By default a red
box says "2 visible items with conflicting ID!", but only while the pointer rests on one
of them, so a clash can go unseen for a long time.

**What is in an ID:**

| Written | Shown | ID made from |
| -- | -- | -- |
| `Button("Play")` | Play | the scope, `Play` |
| `Button("Play##2")` | Play | the scope, `Play##2` |
| `Button("Pause###play")` | Pause | the scope, `###play`: the same ID whatever is shown |
| `Button("##play")` | nothing | the scope, `##play` |
| `Button("")` | nothing | the scope's own ID: an error |
| `Text("Play")` | Play | none: plain text has no ID and cannot clash |

**What opens a scope:** a window, a child window, a table, a tree node, a tab, a menu, a
popup, and `PushID` until its `PopID`. **What does not, although it looks like it:** a
group, a collapsing header, and a table's rows and cells. The same button in two cells
of one table clashes.

**How to decide.** For each widget ask: *could another one with this label be drawn in
this scope, now or after someone adds a line elsewhere?*

1. **The label is written once, in one place** ("Restart" in the toolbar): do nothing.
2. **It is in a loop, or its label is data** (a file's name, a register, a number): push
   an ID in each turn of the loop. A label that is unique today, such as a name the user
   chose, is still data.
3. **A function that draws widgets opens a scope of its own, and its caller names it:**
   `draw_line(const char* id, ...)` begins with `PushID(id)`, as Dear ImGui's own
   `BeginChild(str_id)` and `BeginTable(str_id)` do. The function cannot know what else
   its caller draws, and the caller cannot know which IDs the function uses. The clash
   in spimulator was this: a function numbered its links 0, 1, 2, its caller then
   numbered its own rows 0, 1, 2, and both drew `$sp`.
4. **Two loops in one scope** each need a named scope around them, or both start at 0.
5. **Push what the thing is, not where it stands,** when the list can change: a
   register's number, an address, a key. With the position as the ID, an open tree node
   or the field being typed in jumps to another thing when a row is inserted above it.
   The position is right when it *is* the identity: the third operand.
6. **A label that changes** ("Pause"/"Resume", a title with a counter) needs `###`, or
   the widget becomes a new one with each change and forgets that it was active or open.

`"label##more"` and `PushID` do the same work. Use `##` for one widget whose twin is
written a few lines away, and `PushID` for a loop or for several widgets of one thing.
**Do not silence a clash** with `ConfigDebugHighlightIdConflicts = false` or
`ImGuiItemFlags_AllowDuplicateId`; the lost click stays.

**Finding them all.** Since the warning sees only what is under the pointer, collect
`GetItemID()` after every widget of a frame in a checking mode, and fail when one comes
twice. With a wrapper that is one place (spimulator `gui/imgui-wrapper.cpp`); in Python,
replace the module's widget functions before the program starts (spimulator
`port/gui/check_ids.py`). To see one clash's path, use `ShowIDStackToolWindow()`; to
outline all, compile Dear ImGui with `IMGUI_DEBUG_HIGHLIGHT_ALL_ID_CONFLICTS`.

## The image and the server

- **Fill Emscripten's cache while the image builds** (hanoi `cpp/Dockerfile`): a
  throwaway build with the real flags downloads and compiles the SDL2 port and the
  system libraries. Otherwise every `--rm` container does it again, over the network.
- `emsdk_env.sh` reads unset variables and changes only the current shell: source it in
  each script, outside `set -u`.
- **Serve over HTTP, never `file://`:** `python3 -m http.server -d <directory>`. Publish
  the port on this machine only, `-p 127.0.0.1:8000:8000`; `-p 8000:8000` offers the
  page to the whole network.
- A single-threaded page is static files and needs no special headers.

## Checking it

- **The native window:** have it photograph itself, with the Dear ImGui windows or
  without (`opengl-screenshots-with-readpixels.md`).
- **No requests to other machines:** a `check-no-network` script greps the page's own
  sources for URLs and `fetch`.
- **In a headless browser** (Fedora's `chromium-headless`, flags
  `--use-angle=swiftshader --enable-unsafe-swiftshader`), driven over its DevTools port.
  Fail on a console error, on a request elsewhere, and when a click changes nothing.
  Hold a mouse button down for a frame or more, or Dear ImGui misses the click; and wait
  for the page's own canvas, because `about:blank` also counts as loaded. Worked
  example: spimulator `gui/web/check-page.mjs`.
- **The parts below the window under Node:** link them with `-sENVIRONMENT=node`, mount
  the real files with NODEFS, and compare the answers with the native build's
  (spimulator `gui/web/session-node.js`).
- **The native window** under Xvfb, with the Wayland socket hidden (an empty
  `XDG_RUNTIME_DIR`), or it opens on the user's desktop.
