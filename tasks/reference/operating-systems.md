# Operating systems the images run on

**What this is:** the index of the per-release reference docs. Each base OS release a
project image (or this sandbox) is built `FROM` gets one doc holding what is true of
that release and nowhere else: the versions it ships, packages that are missing, renamed
or split, distro patches that change behavior, and what broke moving to it. Read the
release's doc **before** naming a package in a `dnf install` list, bumping an image's
`FROM` line, or blaming a project for something that differs between two images.
Project-specific workarounds stay in each project's own docs; the OS doc cites them.

Repos named in these docs are `github.com/billsix/<name>`, with four exceptions where
the GitHub name differs: gltron is `gltron-mirror`, hanoi is `towersofhanoi`,
texExpToPng is `tex-expression-to-png`, openglredbook9 is `openglredbook9examples`. A
name marked † has no confirmed GitHub URL yet.

## Releases

| Release | Doc | Images on it (as of 2026-12-14) |
| -- | -- | -- |
| Fedora 45 | `tasks/reference/fedora-45.md` | this sandbox and runCrushInContainer's client; apue, Craft, epix-mirror, geometricalgebra, gltron, hanoi, impo, imps, methodfinder, multivariate-math, OpenGLSuperBibleV4Code†, Programming3DComputerGraphics, smalltalk†, smc, spimulator, texExpToPng, whitakers-words†, billsEmacsConfigs'† language images |
| Fedora 44 | `tasks/reference/fedora-44.md` | graphicalcontainer†, OpenGL, openglredbook9, programmingFromTheGroundUp†, pyNuklear†, sb7code |
| Fedora 43 | no doc | lldbassemblyhelper† |

Recheck which image is on which release, from the directory holding the checkouts:
`bash -c 'grep -H "^FROM" */Dockerfile */*/Dockerfile 2>/dev/null'`.

## What a release doc covers

In this order, each fact with its evidence (a repo and path, or the command that shows
it) and the date it was checked:

1. **Versions:** the toolchains, runtimes and tools the images depend on, from
   `dnf repoquery`, so a reader can compare releases without an image.
2. **Moving to this release:** what was removed, renamed or broke on the bump, and the
   fix each project used.
3. **Python, graphics, toolchains, containers, dnf, editors and TeX:** behavior that
   comes from the distribution, not from a project.
4. **Package names** that cannot be guessed from the upstream name, and software Fedora
   does not package at all.

A fact that holds on several releases is written in full in the newest release's doc; an
older release's doc lists only how it differs. Versions drift within a release (Fedora
keeps only the current build), so a version is a snapshot: the doc gives the command
that reads the live one.

## Starting a doc for a new release

Copy the newest doc, rerun its version query with the new `--releasever`, check each
"Moving to" item and package-name claim against the new release, and move what no longer
holds into a "Moving to" section of the new doc. Keep the old doc while any image is
still on that release; when none is, delete it (git keeps it) and drop its row here.

## Related

- `tasks/reference/sandbox-capability-map.md`: what this sandbox's image provides, by
  capability.
- `tasks/decide-system-packages-per-project.md`: which Python packages a project takes
  from Fedora, which from PyPI.
- `tasks/reference/coding-standards/python-coding-standard.md`, "Pin direct
  dependencies": how a project pins what it takes from PyPI.
