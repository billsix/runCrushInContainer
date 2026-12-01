# Mirror: a `make cicd-tests` target in every project, run before merge

**Status:** proposed — needs go-ahead
**Priority:** 3
**Difficulty:** 2
**Mirror of:** github.com/billsix/runClaudeInContainer `tasks/run-ci-jobs-locally-before-merge.md`
(the design and its decisions live there; read it first)

## BLUF

Carry the runClaudeInContainer change into this repo's client. Done means:
- the conventions the client bakes in say "before asking to merge, run `make cicd-tests` and
  report its summary";
- the shared drift-check tool `check_cicd_tests.py` is mirrored byte-identically.

## Context

- The runClaude task adds two things:
  - a local-only `make cicd-tests` target in each project, which runs every CI job's `make`
    target in a fresh image and prints a pass/fail summary;
  - a shared tool, `check_cicd_tests.py`, which `cicd-tests` runs first. It fails when a
    workflow names a target that `cicd-tests` does not run.
- This repo's copies:
  - Conventions: `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`. It has no
    `git-workflow-conventions.md` copy, so the rule goes in that `CLAUDE.md`, in the "Run the
    repo's format gate before every commit" section.
  - Shared tools are mirrored byte-identically twice: into `tasks/reference/` and into the baked
    `client/entrypoint/dotfiles/.config/crush/reference/`, the same as `review_status.py` and
    `source_coverage.py`. Their rows are in `tasks/reference/container-file-layout.md`, the
    baked-vs-repo mapping table.
- This repo has no `.github/workflows/`, so it needs no `cicd-tests` target of its own.

## Plan

1. Wait for runClaudeInContainer to finish its plan steps 1 and 3 (the tool and the rule
   wording).
2. Copy `check_cicd_tests.py` into `tasks/reference/` and
   `client/entrypoint/dotfiles/.config/crush/reference/`, and `cmp` both against the canonical
   copy. Add its row to the mapping table in `tasks/reference/container-file-layout.md`, and add
   it to this repo's `CLAUDE.md` list of mirrored tools.
3. Replace the "CI's exact format command" sentence in the client `CLAUDE.md` with the merge
   rule, worded as in runClaude.

## Open questions

None of its own. It follows the runClaude task's answers.
