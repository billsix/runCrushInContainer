# Roll out the soft line-length limit (mdformat in `make format`) to every project

**Status:** in progress — decided 2026-12-02

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)

**Source:** `tasks/reference/soft-line-length.md` (the investigation's findings and
recommendation)

**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer.

## BLUF

Add mdformat (with the GFM and tables plugins, pinned) to each of the maintainer's
projects' images and `make format`, configured by one root `.mdformat.toml`, so Markdown
is rewrapped to the soft limit automatically and `check-format` CI fails on an
unformatted file. Do the same for the two sandboxes' own `format.sh`, and add it to the
project template for new projects. Done means every owned repo under `/mnt/sda1` with
Markdown runs the step, its first rewrap commit is in `.git-blame-ignore-revs`, and each
repo's gate passes.

## Context

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): "if there is \[an
  automated way\], make a follow up task to implement this across all of my projects,
  newly created ones, and existing projects of mine in /mnt/sda1/".
- The measurements, the tool comparison and the exceptions are in the reference doc
  above. The conventions' rules for changing a line-length limit (config in one place,
  formatter first, verify the build) apply.
- Per-repo counts of lines over 88 and 120 are in the reference doc's survey; the
  largest diffs will be geometricalgebra, runCrushInContainer, runClaudeInContainer,
  Programming3DComputerGraphics, modelviewprojection and imps. Read each repo's own
  `CLAUDE.md` before committing in it; a repo-local commit rule wins over the batch.
- Frozen `tasks/review/` records must not be edited: exclude them.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-02)

Answers: "1) 88 2) yes, archived tasks too. in the future, reviews should be formatted
when they are made, I don't know if runClaude/runCrush need an update. ok, you have
enough info, go ahead and do the work yourself commiting and archiving unsigned on a
branch".

1. **Width 88.**
2. **`tasks/archive/` is formatted too.** Frozen `tasks/review/` records are still
   excluded.
3. **A review record is formatted when it is written**, before it is frozen: the review
   conventions and `/audit-repo` in both sandboxes say so.
4. Workflow: a `soft-line-length` branch in each repo, unsigned commits, the format gate
   run twice (the second run must change nothing) plus the repo's build or tests; this
   task records the per-repo results and is archived when the last repo is done.

## Plan

1. Pin `mdformat`, `mdformat-gfm`, `mdformat-tables` in each project's Python tool layer
   (or add a small venv layer to images without one).
2. Root `.mdformat.toml`; `format.sh` runs `mdformat` over `git ls-files '*.md'` minus
   vendored and frozen paths; `check-format` picks it up.
3. One rewrap commit per repo, its SHA added to `.git-blame-ignore-revs`.
4. Template: the personal overlay's project template gains the step and the config file.
5. Gates: each repo's `make format` twice (idempotent), `make check-format`, and its
   build.
