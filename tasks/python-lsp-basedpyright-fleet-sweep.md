# Sweep: every Python project's Emacs uses basedpyright from pip

**Status:** proposed — waits on the rule change

**Priority:** 4

**Difficulty:** 5

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/python-lsp-basedpyright-fleet-sweep.md` (the same task; keep the two in step).

**Depends on:** `tasks/archive/2026/12/03/python-lsp-basedpyright-via-pip.md` (the rule
and the tested snippet).

**Next:** `tasks/evaluate-ty-1-as-python-language-server.md`.

## BLUF

Once the rule says "basedpyright from pip, no npm", bring every Python project of the
maintainer's to it: drop `nodejs npm` / `npm install -g pyright` from the Emacs install
script, pip-install basedpyright into `/venv` (pinned), and point `init.el` at it. Done
= each repo below builds nested, Emacs in `make shell` gets basedpyright offline, and
each repo's change is staged (or committed, if the batch is authorized).

## In this repo

The sweep itself is done once, from runClaudeInContainer; this mirror tracks it here.
Only `client/Dockerfile`'s RHEL 9 comment mentions pyright in this repo; check it during
the sweep.

## Context

- Discovery (2026-12-03, `git grep -l -w -E "pyright|basedpyright"` in each repo whose
  remote is the Pi box or github.com/billsix, excluding `elpa/`, `tasks/`, `*.md`):
  - github.com/billsix/towersofhanoi: `python/Dockerfile`, `python/Makefile`,
    `python/entrypoint/04-install-emacs.sh`,
    `python/entrypoint/dotfiles/.emacs.d/init.el`
  - github.com/billsix/geometricalgebra: `Dockerfile`, `Makefile`,
    `entrypoint/01-install-base.sh`, `init.el`, plus pyright used as a gate
    (`.github/workflows/checks.yml`, `entrypoint/install-epix*.sh`,
    `tests/test_operator_typing.py`) — these switch to basedpyright too (rule task,
    Decisions 1), and their diagnostics are re-checked.
  - github.com/billsix/Programming3DComputerGraphics: `Dockerfile`,
    `entrypoint/04-install-emacs.sh`, `init.el`, `entrypoint/epix/install-epix.sh`
  - github.com/billsix/multivariate-math: `entrypoint/02-install-emacs.sh`, `init.el`
  - github.com/billsix/impo: `study/notebooks/entrypoint/install-epix.sh` (check whether
    that is the editor or a gate)
  - `billsEmacsConfigs` `python/` (no `github` remote; ask for its URL before citing it
    in a committed doc)
  - github.com/billsix/runCrushInContainer `client/Dockerfile` mentions pyright only in
    a comment about RHEL 9 availability; check, likely no change.
  - Not mounted on 2026-12-03, so re-check when present: modelviewprojection,
    whitelistnetwork, buildGZDoom.
- Re-run the discovery at the start; the list above is a snapshot.
- Each repo's `init.el` follows `tasks/reference/emacs-container-contract.md`; keep the
  vendored packages as they are (`lsp-pyright` drives basedpyright, no new package).

## Plan

Per repo: edit the install script and `constraints.txt` (via `make update-pins`), edit
`init.el`, rebuild the image nested, open a Python file in Emacs under `make shell-exec`
with `--network=none` and check the server starts (`lsp-describe-session`), run the
repo's format gate, stage.
