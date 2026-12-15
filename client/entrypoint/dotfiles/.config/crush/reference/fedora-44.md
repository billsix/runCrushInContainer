# Fedora 44

**What this is:** how Fedora 44 differs from Fedora 45, for the images still built on it
(listed in `tasks/reference/operating-systems.md`, with the repo-name convention).
Everything in `tasks/reference/fedora-45.md` holds here too unless it is marked "F45
only" there or contradicted below. Gathered and checked 2026-12-14.

## Versions that differ from Fedora 45

| Area | Fedora 44 |
| -- | -- |
| C and C++ | clang/llvm 22.1.8, meson 1.11.2, openssl 3.5.9 (gcc 16.2.1, cmake 4.3.0, boost 1.90.0 as on 45) |
| Python | python3 3.14.10, `python3-pip` 26.0.1, numpy 2.4.6, matplotlib 3.10.8 (sympy, mpmath, pillow, `python3-pyopengl` 3.1.10 and `python3-glfw` as on 45), `python3-wxpython4` 4.2.4 |
| Python gate tools | ruff 0.17.6, ty 0.0.107, uv 0.13.10 |
| Other languages | golang 1.26.11, tcl 9.0.2 (rust 1.100.0, `gcc-gnat`, `ghc-compiler`, `swift-lang` 6.3.2 and Java as on 45) |
| Graphics | SDL3 3.4.20, `glslc` 2026.1, OpenEXR 3.2.4 (Mesa 26.2.8, glfw 3.4 as on 45) |
| Containers | podman 5.8.11, buildah 1.43.6, containers-common 0.67.2 |
| Editors | emacs 30.2 |

Recheck:
`dnf repoquery -q --releasever=44 --latest-limit=1 --qf '%{name}-%{version}\n' clang python3 ty emacs podman`.

## Still on Fedora 44, gone in 45

`shfmt` (3.7.0), `procs`, `pcre`/`pcre-devel`, `dotnet-sdk-8.0`, and `libgit2-devel`
under its unversioned name. An image that bumps to 45 replaces each as
`tasks/reference/fedora-45.md` "Moving from Fedora 44" describes.

## Behaviour that differs

- **Python 3.14**, so the F45 cp315 wheel gaps do not apply. A dataclass with
  `frozen=True, slots=True` raises `TypeError: super(type, obj)` when a property writes
  through `super()` (geometricalgebra `tasks/reference/design-decisions.md`).
- **clang 22** has no `-Wunused-but-set-global`, and clang-format 22 lays code out
  differently from 23, so a repo formatted on 44 reformats on 45.
- **Emacs 30** gives no warning for a missing `lexical-binding` cookie.
- **podman 5.8 and buildah 1.43** build nested without `BUILDAH_ISOLATION=chroot`.
- **dnf's ty was 0.0.99 at 2026-11-18 and 0.0.107 by December**; the rename of
  `unresolved-import` to `import-not-found` broke impo's image build (impo
  `tasks/archive/impo/2026/11/18/upgrade-openstax-tooling-image-to-fedora-45.md`).
