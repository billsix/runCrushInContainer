# A soft maximum line length (about 88 columns), applied automatically

**Status:** ready — investigation only; the fleet rollout is a follow-up task
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)
**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer (`tasks/`, same file name); the work is done in
runClaudeInContainer and the result mirrored.

## BLUF

Find out whether a soft line-length limit (about 88 columns; 120 is acceptable) can be applied
automatically across the maintainer's projects, by file type, with room for exceptions, especially for
Markdown, where many files have very long lines. Done means a reference doc records the mechanisms
(per language and for prose), where each would live (the project's `make format`, the sandbox
conventions, the personal overlay, a Claude Code hook), a recommendation, and a follow-up task to
implement it in this repo, runCrushInContainer, the project template for new projects, and every
existing project of the maintainer's under `/mnt/sda1`.

## Context

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): "see if there's a way, both for the
  projects themselves, but also for all mounted projects, to make a soft-maximum line length of 88
  characters or so, and to make it automatic ... I say soft-maximum because exceptions can be made,
  but, if it can be formatted to a decent width (to be honest I picked 88 arbitrarily, 120 would be
  fine too), I'd like it to be. some of the markdown files across my repos have very long lines ...
  perhaps as part of make format".
- Decided 2026-12-02: this task investigates and writes the follow-up task; it does not roll the
  change out across the fleet.
- The existing rules on changing a line-length limit (one config place, formatter first, paragraph-wise
  residue, never reflow tables/lists/diagrams/markers, verify the build): `CLAUDE.md` "Changing a
  line-length limit without causing that" and `tasks/reference/code-style-conventions.md`.
- The related article (path-scoped rule files): `tasks/learn-from-the-15-file-claude-folder-article.md`.
  Such a rule only tells the agent what to write; it does not reformat a file. The automatic part has to
  come from a formatter in `make format` and/or a Claude Code `PostToolUse` hook.
- Candidate tools to evaluate: `mdformat --wrap N` (with the GFM/tables plugins; does it keep tables,
  lists, HTML, code blocks intact?), `prettier --prose-wrap always --print-width N`, `deno fmt
  --line-width N --prose-wrap always` (Deno is already the house JS gate), `fmt`/`par` (unsafe for
  Markdown), and per-language formatters already in use (ruff `line-length`, clang-format
  `ColumnLimit`, rustfmt `max_width`, ormolu has none, `shfmt` has none). An `.editorconfig`
  `max_line_length` is read by some of these.
- Do not take a line-length claim from a doc on faith; try each tool on a real long-line Markdown file
  from a project and diff the result.

## Plan

1. Survey: the current limits per project and language (`ruff`, `.clang-format`, `rustfmt.toml`,
   none for Markdown), and how many Markdown lines exceed 88 / 120 per repo (`git ls-files '*.md'`
   with `awk`, per repo, no recursive grep at `/mnt/sda1`).
2. Try mdformat, prettier and `deno fmt` on sample files (task docs with tables, a README with
   code blocks, a reference doc with ASCII diagrams); record what each breaks or keeps.
3. Decide where it lives: a `format.sh` step per project, the project template, the conventions file,
   and whether a Claude Code hook helps.
4. Write `tasks/reference/soft-line-length.md` and the follow-up task
   (`tasks/soft-line-length-rollout.md`); mirror both to runCrushInContainer.
