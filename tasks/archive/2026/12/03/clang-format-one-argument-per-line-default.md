# One argument per line: the default clang-format style for every C/C++ project

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/03/clang-format-one-argument-per-line-default.md` (the same task;
the conventions it changed are mirrored here, in `tasks/reference/` and the baked
`client/entrypoint/dotfiles/.config/crush/`).

**Followed:** github.com/billsix/spimulator
`tasks/archive/2026/12/03/clang-format-one-argument-per-line.md`, where the style was
first adopted.

## What was done

The spimulator `.clang-format` (Google, `SortIncludes: Never`, and the keys that put
each argument, parameter or brace-list item of a call, declaration or initializer that
does not fit on one line on its own line, aligned under the first) became the fleet
default and was applied to every C/C++ project of the maintainer's. Decisions (William
Emerison Six <billsix@gmail.com>, 2026-12-03): the maintainer accepted the spimulator
style; **third-party code is never formatted, in any project, even code vendored in
version control**; and which projects are the maintainer's:

| Project | Before | Decision |
| -- | -- | -- |
| Craft, OpenGLSuperBibleV4Code, apue, epix-mirror, gltron, hearnBakerCarithers4thEdition | Google | formatted: treated as the maintainer's own, though their code started elsewhere |
| texExpToPng, billsEmacsConfigs (`c/`, `cpp/` examples) | Google | formatted |
| smc | Google (`smc/.clang-format`) | formatted: upstream (github.com/FluXy/SMC) is abandoned |
| smalltalk | GNU | switched to the fleet style: upstream is abandoned |
| duckgamevst, hanoi (`cpp/`) | none (LLVM default) | file added, formatted |
| McNopperOpenGL | LLVM | skipped: not the maintainer's project |
| openglredbook4.5, sb7code | none | skipped: upstream projects, though they have `billsix` remotes |
| spimulator | the new style | already done; `pgu/upstreamSource/` given a `DisableFormat` file |

**Conventions** (written before any project was touched): the shared rule "Never format
third-party code" in `entrypoint/dotfiles/.claude/CLAUDE.md` and runCrushInContainer's
baked `CLAUDE.md`; its mechanics in `tasks/reference/code-style-conventions.md`
("Third-party code is never formatted": a `DisableFormat: true` `.clang-format` per
vendored directory, `.clang-format-ignore` for a vendored file among first-party ones,
mounting the repo's `.clang-format` over one baked into an image); the fleet file and
the numeric-table fence in `tasks/reference/coding-standards/cpp-coding-standard.md` and
`c-coding-standard.md` (mirrored in runCrushInContainer, both copies); and in
github.com/billsix/dotfiles, the overlay's list of which repos are the maintainer's and
the template's `format.sh` and `.clang-format` entries.

**Per project**, on a `morning-2026-12-03` branch with unsigned commits: (1) the fleet
keys added to `.clang-format` (other keys kept) and `DisableFormat` files for vendored
code; (2) numeric tables fenced, where there were any; (3) the reformat alone, by the
project's own `format.sh` in its image; (4) the reformat's SHA in
`.git-blame-ignore-revs`. Then a build and the tests in the project's container.

| Project | Vendored code excluded | Tables fenced | Verified |
| -- | -- | -- | -- |
| Craft | `deps/` | `cube.c`, `util.c`, `item.c` | `make build` |
| OpenGLSuperBibleV4Code | `contrib/imgui/`, `examples/src/shared/openexr-*/`; GLee and `wglext.h` in `examples/src/shared/.clang-format-ignore` | model exports (`body.cpp`, `glass.cpp`, 14 files), bitmaps, matrices, cube data, the chapter 19 pixel format descriptors | CMake build of all 197 targets |
| apue | `musl/` | none | `make build`, 8/8 tests |
| epix-mirror | none inside the format scope | none | `make test`: 62 regressions, every port, the type stub, `ty`, the one-process check (after an image rebuild, below) |
| gltron | `third_party/HandmadeMath/` | none | `make build` and its tests |
| hearnBakerCarithers4thEdition | `contrib/freeglut/` | Chapter 4 data | sandbox CMake build (see below) |
| texExpToPng | none | none | `meson test`, 2/2 |
| billsEmacsConfigs | none | none | sandbox compile of both examples |
| smc | `third_party/cegui-0.7.9/` | none | `make build` (after an image rebuild, below) |
| smalltalk | `lib-src/`, `lightning/` | gperf hash values, the regex case table, size-class tables | meson build and test of the mounted tree in the image, 43/43 |
| duckgamevst | `genny_src/` | none | `make build` (LV2, VST3, standalone) |
| hanoi | `cpp/imgui/`, `cpp/doctest/` | none | `make -C cpp build test` |

Two Makefiles mounted no `.clang-format`, so `make format` read a copy baked into the
image and a style change needed a rebuild: apue and texExpToPng now mount the repo's
file over it.

## Things learned

- `BinPackArguments: false` applies to braced initializers too: every list that does not
  fit on one line goes one element per line. In OpenGLSuperBibleV4Code the first
  reformat grew by 26,000 lines, almost all exported vertex data. The fix, now in the C
  and C++ standards: fence a flat numeric table that already spans lines, with the
  reason in its own comment; lists of rows and struct initializers are left to the
  formatter (one row or field per line reads fine).
- `tasks/adhoc/clang-format-one-argument-per-line-default/fence_tables.py` finds those
  tables. Its bugs, each found on a real tree and fixed: `str.splitlines()` also splits
  at a form feed (GNU page breaks in smalltalk); `read_text` turns CRLF into LF
  (hearnBakerCarithers4thEdition is CRLF); a `'}'` or `','` character literal is not a
  brace or a separator; a fence goes above the line with `=`, not the line with `{`.
  Every finished repo was rechecked with the final version.
- clang-format drops form feeds, so smalltalk's GNU page breaks are gone.
- `make -o image format` still rebuilds the image when the recipe calls
  `$(MAKE) format-markdown`; pass `MAKE="make -o image"`. Craft's image was rebuilt that
  way (it gained mdformat).
- Several targets (`format` in apue, texExpToPng, smalltalk; `build` in apue) use
  `podman run -it`, which fails without a terminal; their `podman run` lines were run by
  hand without `-it`. The fleet rule says batch runs take no `-it`; not changed here.
- Images built before the mdformat rollout (OpenGLSuperBibleV4Code) have no mdformat;
  the repo's `format-markdown.sh` ran with the sandbox's mdformat, same pins (0.7.22).
- clang-format 23.1.5 (the images) and 23.1.6 (the sandbox) differ on one line in
  smalltalk (`libgst/sysdep/posix/files.c`, an empty `for` body); the image's output was
  kept. smc's and duckgamevst's images have clang-format 22.1.8; their results match 23.

## Pre-existing problems found

- hearnBakerCarithers4thEdition does not configure with CMake 4
  (`cmake_minimum_required` is below 3.5); it built with
  `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`. It has no Makefile, image or `format.sh`, so its
  reformat used the sandbox's clang-format.
- billsEmacsConfigs' `c/` and `cpp/` images were not built; the examples were compiled
  with the sandbox's compilers.
- The epix-mirror image predated the switch from uv to pip (no `ty`) and the smc image
  predated the CMake build (no `cmake`); both were rebuilt nested before their gates
  ran.
- Running several image builds at once corrupted rpms in the shared
  `--mount=type=cache,target=/var/cache/libdnf5` mount ("Signature verification failed",
  "does not verify: no signature"), which failed the first epix rebuild and the first
  hanoi `make ci-local`. Deleting the `.rpm` files under the nested store's
  `/var/lib/containers/tmp/buildah-cache-0` and building one image at a time fixed it.
  Build images one at a time when they share a dnf cache mount.

## Merge readiness

`make ci-local` in hanoi: all 14 jobs PASS. In spimulator: both jobs (format, test)
PASS. The other repos have no `ci-local` target and no CI files; their gates are the
builds and tests in the table. The ad-hoc scripts `apply_style.sh` and `fence_tables.py`
were one-shot and were removed when this task was archived; they are in
runClaudeInContainer's work commit for this task.
