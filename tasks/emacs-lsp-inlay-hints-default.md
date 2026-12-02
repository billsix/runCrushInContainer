# Emacs: LSP inlay hints (parameter names) on by default in every vendored config

**Status:** ready — no open questions
**Priority:** 3
**Difficulty:** 2
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)
**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer (`tasks/`, same file name); the work is done in
runClaudeInContainer and the result mirrored.

## BLUF

Make `lsp-inlay-hint-enable` part of the cross-project Emacs container contract, so every project's
vendored `.emacs.d` shows parameter names at call sites. Done means
`tasks/reference/emacs-container-contract.md` (byte-identical in both repos) requires it, with the
exact elisp, and a follow-up task exists here to create one task per project under `/mnt/sda1` that
vendors an Emacs config (some projects have several, in nested folders), which are then carried out.

## Context

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02), raised from spimulator: "For Emacs,
  enable the lsp-inlay-hints, so that we can see the parameter names. Also, make a task in
  runClaudeInContainer, or dotfiles personal .AI file, to do this emacs configuration as a default for
  emacs configurations, and then look at all the projects I have existing in the local directories and
  make a task for each of them to enable this."
- Decided 2026-12-02: the default lives in the Emacs container contract, mirrored to
  runCrushInContainer, not in the personal overlay. "When you finish that, make a follow up task to
  make a task in all my projects in /mnt/sda1 that use emacs configs to add that, be aware some of
  these projects have nested folders with multiple emacs configurations" (e.g. github.com/billsix/towersofhanoi
  has `python/`, `rust/` and `cpp/` configs). The per-project tasks are carried out once committed.
- The contract's lsp-mode rules are in its section on the language client (root pinned to the mount,
  `lsp-deferred` on `prog-mode-hook`, per-server settings such as clangd's
  `--compile-commands-dir`).
- lsp-mode's switch is `lsp-inlay-hint-enable` (global, lsp-mode 9+). Per server: clangd sends
  parameter hints by default; rust-analyzer's are controlled by
  `lsp-rust-analyzer-display-parameter-hints`; basedpyright/pyright's call-argument-name hints by
  `lsp-pyright-basedpyright-inlay-hints-call-argument-names` (check the vendored lsp-pyright's name);
  haskell-language-server has no parameter-name hints.

## Plan

1. Check the vendored lsp-mode version in one project's `elpa/` supports `lsp-inlay-hint-enable`.
2. Add the rule and the elisp to the contract (both repos, byte-identical); apply it to this repo's
   own `.emacs.d` if it has one.
3. Write the follow-up fan-out task (`tasks/emacs-lsp-inlay-hints-per-project.md`), listing every
   `.emacs.d/init.el` under the user's repos in `/mnt/sda1` (skipping upstream-only clones), then create
   the per-project tasks and carry them out.
