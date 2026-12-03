# One argument per line: the default clang-format style for every C/C++ project

**Status:** in progress

**Priority:** 3

**Difficulty:** 6

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/clang-format-one-argument-per-line-default.md` (the same task; keep the two in
step).

**Depends on:** github.com/billsix/spimulator
`tasks/archive/2026/12/03/clang-format-one-argument-per-line.md` (done).

## BLUF

Make the `.clang-format` adopted in spimulator (Google style plus: a call or declaration
that does not fit on one line puts every argument on its own line, aligned under the
first, Lisp-style) the default for new projects and sweep it through every C/C++ project
of the maintainer's, never touching third-party code. Done = the rule and the canonical
file are in the conventions (github.com/billsix/dotfiles personal template,
runClaudeInContainer's `tasks/reference/cpp-coding-standard.md` and
`c-coding-standard.md`, and the baked copies in this repo), and each project is
reformatted in its own commit, listed in `.git-blame-ignore-revs`, and still builds.

## In this repo

The convention edits land here in `tasks/reference/` and in the baked copies under
`client/entrypoint/dotfiles/.config/crush/` (`CLAUDE.md`, `reference/`), kept in step
with runClaudeInContainer's.

## Context

- Reformat mechanics: `tasks/reference/cpp-build-modernization.md` (tree-wide reformat
  commit + `.git-blame-ignore-revs`).
- Never format third-party code: not upstream-only checkouts, and not third-party code
  vendored inside a project. Give a vendored directory a `.clang-format` holding
  `DisableFormat: true` (or exclude it in the project's `format.sh`), with the reason in
  a comment. Each repo's `CLAUDE.md` says what is vendored.
- Which projects get the style is decided below ("Decisions").

## Plan

1. Write the rule and the canonical file into the conventions.
2. Discover C/C++ projects (remote = Pi box or github.com/billsix; has `*.c`/`*.cpp`
   sources), list them here with their current `.clang-format`.
3. Per project: new `.clang-format`, run its format gate, build and test in its
   container, one reformat commit, add the SHA to `.git-blame-ignore-revs`.

## Decisions

Recorded from the maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-03):

- The spimulator style is accepted; roll it out. This cleared the task's blocker.
- **Never format third-party code, in any project, even code vendored in version
  control.** Write this rule into the shared conventions (runClaudeInContainer and
  runCrushInContainer) and the personal overlay in github.com/billsix/dotfiles before
  any project is reformatted.
- Which projects get the style:

| Project | Before | Decision |
| -- | -- | -- |
| Craft, OpenGLSuperBibleV4Code, apue, epix-mirror, gltron, hearnBakerCarithers4thEdition | Google | format: treated as the maintainer's own, though their code started elsewhere |
| texExpToPng, billsEmacsConfigs (`c/`, `cpp/` examples) | Google | format |
| smc | Google (`smc/.clang-format`) | format: upstream (github.com/FluXy/SMC) is abandoned |
| smalltalk | GNU | switch to the maintainer's style: upstream is abandoned |
| duckgamevst, hanoi | none tracked | add the file and format |
| McNopperOpenGL | LLVM | skip: not the maintainer's project |
| openglredbook4.5, sb7code | none | skip: upstream projects, though they have `billsix` remotes |
| spimulator | the new style | already done |

The batch runs on a `morning-2026-12-03` branch in every repo it touches, with unsigned
commits; the maintainer merges.

## Progress

- [ ] Conventions: the third-party rule and the new fleet `.clang-format`.
