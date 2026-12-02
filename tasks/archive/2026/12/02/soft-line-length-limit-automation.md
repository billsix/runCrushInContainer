# A soft maximum line length (about 88 columns), applied automatically

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>). **Done:** 2026-12-02.

**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer; the work was done in runClaudeInContainer and mirrored.

## Outcome

The maintainer asked whether a soft line-length limit (about 88 columns, 120 acceptable) could be made
automatic across all projects, especially for Markdown with very long lines, perhaps in `make format`,
and for a follow-up task to apply it everywhere if so (2026-12-02). Decided the same day: investigate and
write the follow-up, without rolling it out.

It can. The findings are in `tasks/reference/soft-line-length.md` (mirrored): a survey of long Markdown
lines per repo, and a test of mdformat, prettier and deno fmt at width 88 on five real docs (rendered
HTML compared before and after, idempotence, lines left over the width, other changes). deno fmt was
ruled out because it damaged ASCII diagrams in code blocks; prettier rewrote all emphasis and needs npm;
**mdformat** (with its GFM and tables plugins, `--number --compact-tables`) kept the rendering of every
sample, validates that itself before writing, and installs with pip like ruff. The recommendation is
mdformat in each project's `make format`, configured by one root `.mdformat.toml`; tables, code blocks
and long URLs stay long as the "soft" exceptions. A path-scoped rule or hook can only tell the agent the
width; the formatter does the rewriting.

The rollout, with two open questions (88 or 120; whether to include `tasks/archive/`), is
`tasks/soft-line-length-rollout.md` (proposed, mirrored). The comparison harness was
`tasks/adhoc/soft-line-length-limit-automation/compare_formatters.py`, removed as one-shot in the
archive commit.
