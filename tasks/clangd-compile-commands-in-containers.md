# clangd and compile_commands.json in the container template

**Status:** proposed — waits on the spimulator investigation

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/clangd-compile-commands-in-containers.md` (the same task; keep the two in step).

**Depends on:** github.com/billsix/spimulator
`tasks/clangd-compile-commands-path-mismatch.md` (diagnosis and the fix chosen there).

## BLUF

Whatever fix makes clangd's go-to-definition work in spimulator's container, write it
into the conventions as the default for every C/C++ project that builds out-of-tree
(meson always does): the personal template (github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`), runClaudeInContainer's
`tasks/reference/emacs-container-contract.md` and the baked copies in this repo; then
apply it to each C/C++ project. Done = rule written, each C/C++ project of the
maintainer's applies it and clangd resolves a cross-file definition in its `make shell`.

## In this repo

The convention edits land here in `tasks/reference/` and in the baked copies under
`client/entrypoint/dotfiles/.config/crush/` (`CLAUDE.md`, `reference/`), kept in step
with runClaudeInContainer's.

## Context

- The maintainer saw go-to-definition fail in spimulator's Emacs and suspected the
  relative paths in meson's `compile_commands.json`. The spimulator task's first look
  (2026-12-03) points elsewhere: meson writes an **absolute** `directory` per entry, and
  the relative `file`/`-I` paths resolve against it, so the db breaks when it was
  generated under a different mount path (`/mnt/sda1/spimulator` in the sandbox vs
  `/spimulator` in the project container), and `make shell` bind-mounts the repo over
  the image's own `/spimulator/builddir` and root symlink. Read that task for the
  options and the outcome.
- A suggestion the maintainer found (Google, 2026-12-03): a `.dir-locals.el` setting
  `eglot-server-programs` to run `clangd --compile-commands-dir=/path/to/build`. The
  house `init.el` uses **lsp-mode, not eglot** (eglot hooks are removed), so the
  lsp-mode form would be `lsp-clients-clangd-args`; and a committed `.clangd`
  (`CompilationDatabase: builddir`) is the editor-neutral way to name the build dir. The
  spimulator task decides which, if any.

## Plan

1. After the spimulator task archives, write the chosen rule into the three convention
   locations with the reason.
2. Discover the C/C++ projects (each repo whose remote is the Pi box or
   github.com/billsix and that has a `compile_commands.json` producer: meson, CMake
   `CMAKE_EXPORT_COMPILE_COMMANDS`, bear), list them here, apply per repo, verify
   go-to-definition across files in `make shell-exec`, stage.
