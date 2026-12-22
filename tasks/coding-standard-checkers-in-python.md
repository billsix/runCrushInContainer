# Mirror the coding-standard checkers, and use them to spare the local models

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Mirrors:** github.com/billsix/runClaudeInContainer
`tasks/coding-standard-checkers-in-python.md`, which holds the inventory, the plan and
the open question. The tools are written there and copied here byte-identical.

## BLUF

Bring each new checker and each shortened standard into this repo. Done means the tools
in `tasks/reference/` match the canonical ones, the client image can run them, and the
baked standards name them.

## Context

- Several checkers are mirrored already, `c_designated_init_check.py` among them
  (`CLAUDE.md`, the paragraph on mirrored shared tools).
- It matters more here: a local model has a small context window, so a rule it can check
  by running a command costs less than one it must read and apply.
- A baked doc must cite a tool by a path that exists in the container. Which reference
  docs are baked is the mapping table in `tasks/reference/container-file-layout.md`.

## Plan

- [ ] After each canonical checker is committed, copy it and `cmp` the two.
- [ ] Decide which checkers to bake into the image, and where
  (`tasks/tools-layout-commands-and-shared-sources.md`).
- [ ] Copy the shortened standards to `tasks/reference/` and to the baked copies.

## Open questions

None here.
