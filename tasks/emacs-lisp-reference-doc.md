# Mirror the Emacs Lisp coding standard and its check

**Status:** in progress

**Priority:** 3

**Difficulty:** 1

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>: "if there's a
reference doc for emacs lisp in runClaudeInContainer and runCrushInContainer or dotfiles
personal .ai file, update it, if it doesn't exist, create it, and make sure to specify
that each emacs file should have whatever it is that we are doing here").

## BLUF

github.com/billsix/runClaudeInContainer now has
`tasks/reference/emacs-lisp-coding-standard.md` (line 1 of every first-party `.el` file
turns on lexical binding, because Emacs 31 warns without it) and
`tools/check_lexical_binding_cookie.sh` (task: its
`tasks/archive/2026/12/04/emacs-lisp-reference-doc.md`). Its banner names this
repository's two copies. Mirror the doc to `tasks/reference/` and to the baked crush
set, the tool to `tools/`, and the updated `emacs-container-contract.md` to
`tasks/reference/`. Then list the doc in the crush `CLAUDE.md` and
`container-file-layout.md`, and the tool in this repository's `CLAUDE.md`. Done means
every copy is byte-identical to the canonical (`cmp`).
