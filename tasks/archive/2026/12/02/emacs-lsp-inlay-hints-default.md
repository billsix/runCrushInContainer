# Emacs: LSP inlay hints (parameter names) on by default in every vendored config

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-02.

**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer; the work was done in runClaudeInContainer and
mirrored.

## Outcome

From a spimulator request (William Emerison Six <billsix@gmail.com>, 2026-12-02: "enable
the lsp-inlay-hints, so that we can see the parameter names ... as a default for emacs
configurations"), the rule went into the Emacs container contract, not the personal
overlay (decided 2026-12-02).

- `tasks/reference/emacs-container-contract.md` (both repos, byte-identical), the
  language block: every lsp-mode config sets `lsp-inlay-hint-enable` and
  `lsp-rust-analyzer-display-parameter-hints`, with the exact elisp, what each server
  shows, and that eglot configs need nothing.
- Findings behind it: the vendored `lsp-mode-20260606` has the switch (lsp-mode 9.0+),
  and setting it is enough for lsp-mode to turn on `lsp-inlay-hints-mode` per buffer;
  lsp-mode sends rust-analyzer `parameterHints false` unless the Rust variable is set;
  clangd sends parameter names by default; **npm `pyright` 1.1.414 has no inlay-hint
  handler** (checked in its package: only the protocol library mentions it), so Python
  buffers show none unless a project moves to basedpyright, which the same `lsp-pyright`
  package drives; eglot enables `eglot-inlay-hints-mode` itself.
- This repo's own `entrypoint/dotfiles/.emacs.d/init.el` carries the lines.
- `tools/check_lsp_inlay_hints.{sh,el}` (new): loads a config in batch Emacs inside a
  project's container, opens a source file and passes when the server's hint overlays
  appear. First run: spimulator's config on `src/run.c`, 32 hints from clangd.
- The per-project fan-out is `tasks/emacs-lsp-inlay-hints-per-project.md`.
