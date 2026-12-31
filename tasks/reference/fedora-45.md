# Fedora 45

**What this is:** what is true of Fedora 45 as an image base, gathered on 2026-12-14
from the history of every project checkout of the maintainer's that builds on Fedora,
then checked against Fedora's repositories. The index, the repo-name convention († marks
a repo with no confirmed GitHub URL) and how these docs are kept are in
`tasks/reference/operating-systems.md`. A fact without "F45 only" also holds on Fedora
44 unless `tasks/reference/fedora-44.md` says otherwise.

## Versions

Checked 2026-12-14. Fedora keeps only the current build of a package, so these move
within the release.

| Area | Packages and versions |
| -- | -- |
| C and C++ | gcc 16.2.1, clang/llvm 23.1.6, cmake 4.3.0, meson 1.12.1, `ninja-build` 1.13.2, boost 1.90.0, pcre2 10.49, openssl 4.0.4 |
| Python | python3 3.15.2, `python3-pip` 26.1.2, numpy 2.5.5, sympy 1.14.0, mpmath 1.4.1, matplotlib 3.11.2, pillow 12.3.0, `python3-pyopengl` 3.1.10, `python3-glfw` 2.7.0, `python3-wxpython4` 4.2.5 |
| Python gate tools | ruff 0.17.6, ty 1.2.0, uv 0.13.13 |
| Other languages | rust 1.100.0, golang 1.27.5, `gcc-gnat` 16.2.1, gprbuild 26.0.0, `ghc-compiler` 9.10.3, `swift-lang` 6.3.2, `java-25-openjdk` 25.0.5, `java-latest-openjdk` 27.0.1, tcl 9.0.4 |
| Graphics | `mesa-dri-drivers` 26.2.8, glfw 3.4, SDL3 3.4.22, `sdl2-compat` 2.32.74, `glslc` 2026.4, freeglut 3.8.0, OpenEXR 3.4.13 (`openexr-devel`) |
| Containers | podman 6.2.1, buildah 1.46.1, containers-common 0.70.0 |
| Editors and TeX | emacs 31.1, texlive 20260301 |

Recheck (any Fedora machine or image with network; change the release to compare):
`dnf repoquery -q --releasever=45 --latest-limit=1 --qf '%{name}-%{version}\n' gcc clang python3 ruff ty emacs podman`.

## Moving from Fedora 44

The fleet moved on 2026-11-05 and -06 (one `upgrade-to-fedora-45.md` done-record per
repo under `tasks/archive/2026/11/0{5,6}/`); most images needed only the `FROM` line.
What did change:

- **Packages gone in 45** (absent from the F45 repositories, present in F44):
  - `shfmt`: its source package was retired. This sandbox fetches the pinned upstream
    binary (`entrypoint/01b-install-binary-tools.sh`); billsEmacsConfigs'† shell images
    do the same.
  - `procs`: retired; this sandbox dropped it. `htop`, `btop`, `procps-ng` and `psmisc`
    remain.
  - `pcre`/`pcre-devel` (PCRE1): only `pcre2-devel` remains. smc patched its vendored
    CEGUI to `std::regex` (smc `tasks/archive/2026/11/06/upgrade-to-fedora-45.md`).
  - `dotnet-sdk-8.0`: F45 has `dotnet-sdk-10.0` (and an 11.0 preview).
- **Renamed:** `libgit2-devel` is now `libgit2_1.9-devel`.
- **clang 23 adds `-Wunused-but-set-global`**, an error under `-Werror`. It broke gltron
  and spimulator on a written-but-unread static; both fixed it with `[[maybe_unused]]`
  (gltron and spimulator `tasks/archive/2026/11/05/upgrade-to-fedora-45.md`). GCC 16 and
  the rest of LLVM 23 compiled every other C and C++ tree clean.
- **clang-format 23 lays out code differently from 22**: 72 of smc's 162 files changed
  (smc `tasks/archive/2026/11/07/smc-reformat-for-clang-format-23.md`). It accepts
  `PackArguments`/`PackParameters: {BinPack: OnePerLine}` (spimulator
  `tasks/archive/2026/12/03/clang-format-one-argument-per-line.md`).
- **OpenSSL 4.0:** the unversioned `libcrypto.so`/`libssl.so` symlinks are only in
  `openssl-devel`, so a program that `dlopen`s the unversioned name (racket's `raco`)
  reports "SSL not available" until `openssl-devel` is installed (billsEmacsConfigs†
  `tasks/archive/2026/11/05/upgrade-to-fedora-45.md`).
- **Emacs 31.1** warns at load about any `.el` file without a `lexical-binding` cookie
  on line 1; the fleet added the cookies
  (`tasks/reference/coding-standards/emacs-lisp-coding-standard.md`;
  `tools/check_lexical_binding_cookie.sh`). Fedora's own `site-start.d` files from
  cmake, erlang, mercurial, rpmdevtools and systemtap lack the cookie and are left
  alone.
- **Python 3.15** arrived before some PyPI wheels did (see Python below).
- **Nested builds and buildah:** in a rootless-host sandbox, F45's buildah takes the
  pasta network path and fails ("pasta failed … Couldn't open network namespace"); this
  sandbox sets `BUILDAH_ISOLATION=chroot` (`tasks/reference/nested-run-and-gates.md`).

## Python

- **Fedora's `python3` has no pip**: install `python3-pip`. The system interpreter is
  externally managed (PEP 668), so a system-wide `pip install` needs
  `--break-system-packages`; the images use a venv instead.
- **The image layout is `python3 -m venv --system-site-packages /venv`**, so the dnf
  `python3-*` packages are visible in the venv. With uv's `--system` install the
  packages split between `/usr/lib` and `/usr/local/lib` and ty reported false
  `unresolved-import` errors (geometricalgebra `tasks/reference/design-decisions.md`).
- **pip and uv treat system packages differently:** pip counts a
  `--system-site-packages` package as installed; uv resolves without them and installs
  PyPI copies over Fedora's (multivariate-math
  `tasks/archive/2026/07/08/debian-to-fedora44-gacalc-model.md`). The fleet moved from
  uv to pip on 2026-12-01.
- **A distro console script cannot import the venv:** pip writes no `/venv/bin` script
  for a package Fedora already provides, and Fedora's `/usr/bin/pytest`, `sphinx-build`,
  `jupyter` run as `#!/usr/bin/python3`. A project that needs the script from the venv
  installs that package with `pip install --force-reinstall`; `--ignore-installed`
  leaves two dist-info directories behind
  (`tasks/reference/coding-standards/python-coding-standard.md`, "Pin direct
  dependencies"). A Sphinx build that executes notebooks needs the venv's Sphinx, since
  myst-nb starts the kernel from Sphinx's own interpreter (geometricalgebra
  `Dockerfile`, docs layer).
- **A venv copy can break a distro package that depends on it:** a venv `mpmath` broke
  Fedora's `sympy` (2026-11-12; `tasks/decide-system-packages-per-project.md`). Take a
  package and its dependants from the same place.
- **Python 3.12 and later venvs carry no setuptools**: `pip install setuptools wheel`
  before a `--no-build-isolation` install (towersofhanoi
  `tasks/archive/2026/12/01/replace-uv-with-pip.md`).
- **F45 only, cp315 wheel gaps** (Python 3.15 arrived before the wheels; a missing wheel
  means a source build that needs `gcc` and `python3-devel`, or fails):
  - `PyOpenGL-accelerate` 4.0.0 has no cp315 wheel. The lean CI image of
    Programming3DComputerGraphics had no compiler and failed on every push from
    2026-11-24 (`tasks/archive/2026/11/25/fix-ci-lean-image-missing-gcc.md`).
  - imgui-bundle's first cp315 wheel is 1.93.0; 1.92.801's source build fails. Pillow
    has cp315 wheels only from 12.3.0, and a pin there made the resolver fall back to
    moviepy 1.0.3, which caps `pillow<12` (Programming3DComputerGraphics
    `tasks/archive/2026/11/05/upgrade-to-fedora-45.md`).
  - The dnf `python3-*` packages are built for 3.15 and have no such gap.
- **PyOpenGL:** Fedora's `python3-pyopengl` (3.1.10) carries a patch that selects EGL
  when `XDG_SESSION_TYPE=wayland`. PyPI's PyOpenGL defaults to GLX and fails under
  Wayland ("Attempt to retrieve context when no valid context") unless
  `PYOPENGL_PLATFORM=egl` is set. PyPI's PyOpenGL 4.0 next to Fedora's
  `OpenGL_accelerate` 3.1.10 turns accelerate off by itself
  (`OpenGL.acceleratesupport.ACCELERATE_AVAILABLE` is `False`); Fedora's pair keeps it
  on (multivariate-math `tasks/archive/2026/12/14/fedora-first-python-deps.md`).
  Fedora's 3.1.10 types the GL bit constants as `Constant` with no `|`, which ty reports
  at `glClear(A | B)`.
- **GLFW from Python:** Fedora's `glfw` (3.4) is one build for both X11 and Wayland.
  PyPI's `glfw` wheel bundles separate X11-only and Wayland-only libraries and picks one
  by `XDG_SESSION_TYPE`, which is unset in a container, so it picks X11.
  `PYGLFW_LIBRARY=/usr/lib64/libglfw.so.3` (plus `XDG_SESSION_TYPE=wayland` under
  Wayland) points it at Fedora's, and lets a C extension and pyglfw share one GLFW.
  Import glfw before imgui_bundle, which bundles an X11-only libglfw (geometricalgebra
  `tasks/reference/gl-toolkit.md`).
- **The glfw rpm does not require the libraries it `dlopen`s:** install
  `libwayland-client`, `libwayland-cursor`, `libwayland-egl` and `libxkbcommon` for
  Wayland, and the `libX*` set for X11, or GLFW fails only at window creation.
- **Not packaged:** imgui-bundle, galgebra, pyright as a usable offline package.
  Packaged only by Fedora: `python3-wxpython4` (wxPython has no usable PyPI wheel).

## Graphics and headless runs

- **Headless GL:** `xorg-x11-server-Xvfb` plus `mesa-dri-drivers` (llvmpipe, reported as
  "4.6 (Compatibility Profile) Mesa"). A GL window's pixels may not reach Xvfb (a root
  capture comes back one color), so read the back buffer with `glReadPixels` before the
  swap (OpenGL `tasks/reference/python-port/headless-verification.md`).
- **Headless Vulkan:** `mesa-vulkan-drivers` (lavapipe) under Xvfb;
  `vulkan-validation-layers` with `VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation`
  (Craft `tasks/vulkan-renderer.md`). SPIR-V from `glslc`, its own package (from
  shaderc; `libshaderc-devel` is the library).
- **No window manager by default, and no `twm` package**: `--skip-unavailable` drops it
  silently. Without one, freeglut's `glutSetWindowTitle` dies under Xvfb with `BadAtom`
  and `xdotool windowquit` does not close a GLFW window; `openbox` is packaged and fixes
  both (OpenGLSuperBibleV4Code†
  `tasks/archive/2026/11/23/cmake-crossplatform-build.md`).
- **No accumulation buffer** in any GLX config (Xvfb or a desktop Mesa), so `GLUT_ACCUM`
  fails; llvmpipe does not advertise `GL_ARB_imaging` or
  `GL_ARB_fragment_shader_interlock` (OpenGLSuperBibleV4Code†
  `tasks/archive/2026/11/23/headless-demo-gaps.md`; OpenGL
  `tasks/reference/python-port/mesa-and-pyopengl-traps.md`).
- **freeglut 3.8 links only X11**: on a Wayland desktop it runs through XWayland.
- **GLFW 3.4 prefers Wayland** whenever the socket exists; PyOpenGL must pick the
  matching platform (EGL for Wayland, GLX for X11), or GL 4.2+ calls raise
  `NullFunctionError`. For an Xvfb run, unset `WAYLAND_DISPLAY`.
- **Mesa is strict where vendor drivers are lenient:** undersized PBO clears, an assumed
  uniform location 0, `layout(binding)` under `#version 410`, non-`flat` integer
  varyings (OpenGL `tasks/reference/python-port/mesa-and-pyopengl-traps.md`).
- **CMake's `OpenGL::GL` is GLVND's `libOpenGL`**, which lacks the ARB entry points old
  code calls; `OpenGL_GL_PREFERENCE LEGACY` selects `libGL`.
- **Modern X servers ship no scalable core fonts**: `XLoadQueryFont` returns NULL for a
  large Courier even with the 75/100 dpi font packages.
- **SDL:** only SDL3 is real. `SDL2-devel` is a virtual provide of `sdl2-compat-devel`,
  a shim that loads SDL3 at run time; `sdl2-config` and `sdl2.pc` still work. There is
  no `mesa-libGLES-devel`; use `libglvnd-devel`.
- **WebKitGTK under Xvfb** needs `WEBKIT_DISABLE_DMABUF_RENDERER=1`; Tauri v2 needs
  `webkit2gtk4.1-devel` and `libsoup3-devel` (`tasks/reference/tauri-desktop-apps.md`).
- **Fedora's freeimage has no EXR support**; OpenEXR is 3.x, so code written for 1.x
  headers builds only through CMake's config (OpenGLSuperBibleV4Code†
  `tasks/reference/source-audit.md`).

## Toolchains

- **GCC 16 makes several old warnings errors**: implicit function declarations,
  `-Wincompatible-pointer-types` (since GCC 14; `-std=gnu17` does not demote it) and
  int-to-pointer conversion. The C default is C23, where `()` means `(void)`; K&R-era
  code needs `-std=gnu17` and `-Wno-error=` flags (smalltalk†
  `tasks/archive/2026/07/10/podman-legacy-build.md`). The fleet's C builds set
  `-std=c23`/`gnu23` explicitly.
- **CMake 4 rejects `cmake_minimum_required` below 3.5**: pass
  `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` (sb7code `Dockerfile`) or patch the project.
- **GCC 16's libstdc++ includes `std::filesystem`**; no `-lstdc++fs`.
- **Libraries install to `lib64`**: a path hardcoded to `lib` misses them, and some
  CMake projects install to `$PREFIX/lib64` whenever it exists, so `/usr/local/lib64`
  must be known to `ld.so` (smc `tasks/reference/building-2010-era-smc-today.md`).
- **Sanitizers:** `libasan` is a separate package; `compiler-rt`'s runtimes are built
  against glibc and do not work under musl-clang. `musl-gcc`, `musl-devel` and
  `musl-libc-static` are packaged (apue
  `tasks/reference/build-toolchain-musl-clang.md`).
- **gdb uses debuginfod by default**; the images write `set debuginfod enabled off` to
  `/root/.gdbinit`.
- **i686 multilib is still there**: `glibc-devel.i686`, `libgcc.i686`, `libatomic.i686`
  (programmingFromTheGroundUp† `Dockerfile`).
- **autoreconf with gettext:** plain `autoreconf -vi` aborts in autopoint; use
  `autoreconf -vfi` with `gettext-devel`.
- **Java:** no `java-17-openjdk` or `java-21-openjdk`, only 25 and `java-latest` (27).
  imps' Android build uses Adoptium Temurin 17 (imps `android/fossify/Dockerfile`).
- **OCaml:** `ocaml-cmdliner` ships bytecode only (no `.cmxa`), so a build using it is
  bytecode (billsEmacsConfigs† `ocaml/CLAUDE.md`).
- **Haskell:** `ghc-compiler` bundles base, containers, text, mtl, parsec, process and
  the other boot packages, so code using only those builds offline.
- **Cross tools:** `binutils-mips64-linux-gnu` assembles MIPS32
  (`mips64-linux-gnu-as -mabi=32 -mips32r2 -EB`) where `llvm-mc` cannot; `mingw64-gcc`
  cross-compiles for Windows.
- **HDL:** `iverilog`, `verilator`, `yosys`, `ghdl`, `python3-myhdl` are packaged; the
  Yosys GHDL plugin, Amaranth, Clash, Bluespec, Chisel and SpinalHDL are not (spimulator
  `tasks/reference/hardware-description-language-options.md`).

## Containers, podman and SELinux

- **containers-common's vendor drop-in wins over `storage.conf`:**
  `/usr/share/containers/storage.rootful.conf.d/00-vendor-rootful.conf` resets
  `additionalimagestores` and turns on `metacopy`; a later-sorting drop-in is the fix
  (`tasks/reference/nested-podman-design.md`).
- **`/usr/share/containers/mounts.conf` lists RHEL subscription secrets**, so every
  nested `podman run` on Fedora prints "Failed to mount subscriptions" until the file is
  emptied (runCrushInContainer `client/Dockerfile`).
- **Short image names fail without a TTY** ("short-name resolution enforced but cannot
  prompt"): use `localhost/<tag>`.
- **`:Z` relabels a host tree** with one container's private category and locks other
  containers out; use `:z` (`tasks/reference/nested-podman-design.md`).
- Fedora's `/` is mode 555 and `/root` 550, so removing another user's layer `diff/`
  directories from the host fails without `podman unshare`.

## dnf

- **dnf5:** the cache is `/var/cache/libdnf5` (the images also mount `/var/lib/dnf`); a
  cache mount works only with `keepcache=True` in `/etc/dnf/dnf.conf`, and
  `dnf clean all` defeats it. Concurrent builds sharing the cache mount leave truncated
  rpms whose errors name a package ("Signature verification failed"), not the
  concurrency (`tasks/reference/nested-run-and-gates.md`).
- **The Fedora container image sets `tsflags=nodocs`**; the images comment it out to get
  man pages.
- **No version pins:** the repositories keep only the current build, so `pkg-1.2.3` in a
  `dnf install` breaks at the next update. A tool that must not move (a gate's ruff or
  ty) comes from PyPI with a pin instead. dnf's ty went from 0.0.99 to 0.0.107 to 1.2.0
  during F44 and F45, renaming rules each time and reddening gates (geometricalgebra
  `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`).
- **`--skip-unavailable` hides a missing package**, and a list ending in `;` instead of
  `&&` hides a failed install.
- **`dnf install` also accepts a command name** and installs the package that provides
  it: `ninja` installs `ninja-build`, `gcc-g++` installs `gcc-c++` (checked on F44 and
  F45, 2026-12-15). `rpm -q` and `dnf repoquery` need the real package name.
- **Finding things:** `dnf repoquery --userinstalled` for what was asked for;
  `dnf provides '*/bin/cmd'` or `dnf repoquery --whatprovides '*/foo.pc'` for which
  package ships a file (`tasks/reference/command-line-cookbook.md`).

## Editors and TeX

- **lualatex** comes from `texlive-luahbtex`, not `texlive-luatex`; pdfLaTeX aborts on
  Unicode math, so Sphinx PDFs use LuaLaTeX
  (`tasks/reference/sandbox-capability-map.md`;
  `tasks/reference/sphinx-book-conventions.md`).
- **Emacs:** `emacs-pgtk` (Wayland) and `emacs-gtk+x11`. Emacs 31's byte compiler
  rejects the vendored `compat` package's `compat-26.el` to `compat-30.el`.
- **vim plugins packaged:** `vim-fugitive`, `vim-commentary`, `vim-nerdtree`, `vim-ale`,
  `vim-gitgutter`; not airline or surround.

## Package names that cannot be guessed

`dnf install` resolves a command name to its package (`ninja`, `gnat`), but `rpm -q`,
`dnf repoquery` and a `Requires:` need these names:

`ninja-build`, `gcc-c++` (also provides `g++`), `clang-tools-extra` (clang-format,
clang-tidy, clangd), `pkgconf-pkg-config`, `gcc-gnat`, `ghc-compiler`, `swift-lang`,
`golang`, `fd-find`, `the_silver_searcher`, `ShellCheck`, `ffmpeg-free`, `pandoc-cli`,
`glslc`, `mesa-vulkan-drivers`, `xorg-x11-server-Xvfb`, `glx-utils` (the only package
with `glxinfo`), `libglvnd-gles`, `sdl2-compat-devel` (`SDL2-devel`), `openexr-devel`,
`libgit2_1.9-devel`, `texlive-luahbtex`, `texlive-dvipng`, `texlive-standalone`,
`ImageMagick`, `librsvg2-tools` (rsvg-convert), `python3-wxpython4`, `python3-pyopengl`,
`python3-lsp-server`, `nodejs-bash-language-server`, `glsl-analyzer`,
`python3-huggingface-hub` (`hf`).

**Not packaged at all:** `emscripten` (use emsdk), CEGUI (retired after Fedora 37), JDK
17 and 21, `shfmt` and `procs` (F45), imgui-bundle; language servers for
JavaScript/TypeScript, Lua, LaTeX, Haskell, Java, OCaml, Ruby, TOML, Markdown, YAML and
Dockerfile (runCrushInContainer `tasks/reference/crush-lsp-integration.md`, an F44
survey).
