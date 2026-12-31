# Mirror the Emacs Lisp coding standard and its check

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>: "if there's a
reference doc for emacs lisp in runClaudeInContainer and runCrushInContainer or dotfiles
personal .ai file, update it, if it doesn't exist, create it, and make sure to specify
that each emacs file should have whatever it is that we are doing here").

**Done:** 2026-12-04, on branch `emacs-lexical-binding-cookies`.

This repository had no Emacs Lisp reference doc. The standard was written once, in
github.com/billsix/runClaudeInContainer
(`tasks/reference/coding-standards/emacs-lisp-coding-standard.md` and
`tools/check_lexical_binding_cookie.sh`; its task is
`tasks/archive/2026/12/04/emacs-lisp-reference-doc.md` there). Its Rule 1: line 1 of
every first-party `.el` file is `;; -*- lexical-binding: t; -*-`, because Emacs 31 warns
at load without it. This task mirrored that work here:

- `tasks/reference/coding-standards/emacs-lisp-coding-standard.md`, and the baked
  `client/entrypoint/dotfiles/.config/crush/reference/emacs-lisp-coding-standard.md`
  (delivered at
  `~/.config/crush/reference/coding-standards/emacs-lisp-coding-standard.md`).
- `tools/check_lexical_binding_cookie.sh` (mode 755), next to the other mirrored Emacs
  checks.
- `tasks/reference/emacs-container-contract.md`, re-copied because the canonical gained
  the Rule 1 paragraph, the check command and a modelviewprojection drift line.
- Listings: an Emacs Lisp bullet in the crush `CLAUDE.md` next to the other coding
  standards, a row in both copies of `container-file-layout.md`, and the tool in this
  repository's `CLAUDE.md`.

`cmp` against runClaudeInContainer shows all four mirrored files byte-identical, and the
two `container-file-layout.md` copies identical to each other. This repository has no
vendored `.emacs.d`, so the fleet cookie sweep had nothing to convert here.
