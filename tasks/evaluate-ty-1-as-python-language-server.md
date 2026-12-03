# Evaluate ty 1.0 as the Python language server instead of basedpyright

**Status:** blocked

**Priority:** 8 (blocked)

**Difficulty:** 4

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/evaluate-ty-1-as-python-language-server.md` (the same task; keep the two in
step).

**Depends on:** `tasks/archive/2026/12/03/python-lsp-basedpyright-fleet-sweep.md`.

**Blocked on:** the maintainer has used basedpyright in Emacs for a while and says he is
ready to compare (not before; his words: "after I've used basedpyright for a while, so
not today").

**Recheck:** ask the maintainer whether he is ready to compare; cleared = yes, and the
basedpyright sweep task is archived.

## BLUF

Astral's `ty` reached 1.0.0 (PyPI, checked 2026-12-03) and ships a fast language server
(`ty server`). The house image already pip-installs `ty` for `ty check`, so using it as
the editor's server too would drop basedpyright and its bundled Node. Done = a written
side-by-side of ty and basedpyright under lsp-mode on one or two real projects, a
recommendation, and (if he agrees) a follow-on task to switch the rule and the fleet.

## In this repo

A data point from this repo: Crush already uses `ty server` as its Python language
server (`client/entrypoint/crushrc`; capability notes in
`tasks/reference/crush-lsp-integration.md`). Include how it behaves there.

## Context

- History that matters: in 2026-11 lsp-mode fell back to **ty-ls** when npm pyright was
  missing offline, and completion and parameter hints were noticeably worse
  (github.com/billsix/geometricalgebra `tasks/reference/emacs-lsp-setup.md`). That was a
  pre-1.0 ty; re-test, don't inherit the verdict.
- lsp-mode ships a ty client; check which lsp-mode version in the vendored `elpa/`
  supports it and how its priority compares with `lsp-pyright`.

## Plan

Compare on the same files: completion quality, parameter/signature help, inlay hints,
go-to-definition into the venv and into the project, hover docs, rename, diagnostics
noise, start-up and response time, memory. Record findings here, then recommend.
