# What the "15-file `.claude/` setup" article does that this workflow could use

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-02.

**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer; the work was done in runClaudeInContainer and
mirrored.

## Outcome

The maintainer asked for an investigation of Himanshu Bhoir, "The 15-File Setup That
Turned Claude Code Into My Development Team", Towards AI (Medium), 2026-03-31,
https://pub.towardsai.net/the-15-file-setup-that-turned-claude-code-into-my-development-team-04bc38da49de
— what this workflow already does similarly and what it could learn. The page was behind
a Cloudflare bot check, so the maintainer pasted its text into the session.

The comparison is in `tasks/reference/claude-folder-setup-comparison.md` (mirrored to
runCrushInContainer). Two ideas were judged worth adopting:

- **Path-scoped rule files** that load each coding standard by file glob: proposed as
  `tasks/path-scoped-rules-for-coding-standards.md` (runClaudeInContainer only; Crush
  has no such feature, so runCrushInContainer received a copy of the reference doc but
  no task).
- **Deny rules** for the absolute prohibitions (`git push`, `git config commit.gpgsign`,
  `git add -A`): folded into the existing `tasks/default-allow-file-rw-in-sandbox.md`,
  which already designs the baked `settings.json` they belong in.

Not adopted, with reasons in the reference doc: per-task subagents with cheaper models
(fork cost), a commit-message command, a deploy checklist, and skills as change triggers
(a skill is picked by the model from its description; a deterministic check belongs in a
hook or the project gate).
