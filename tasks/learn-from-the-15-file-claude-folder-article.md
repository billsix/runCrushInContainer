# What the "15-file `.claude/` setup" article does that this workflow could use

**Status:** ready — no open questions
**Priority:** 4
**Difficulty:** 3
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)
**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer (`tasks/`, same file name); the work is done in
runClaudeInContainer and the result mirrored.

## BLUF

Compare the setup in Himanshu Bhoir's article with this sandbox's conventions machinery, list what we
already do (and how), what we do differently on purpose, and what is worth adopting. Done means a
reference doc `tasks/reference/claude-folder-setup-comparison.md` holds the comparison, and each
"worth adopting" item has its own proposed task (or a note why it is folded into an existing one).

## Source

Himanshu Bhoir, "The 15-File Setup That Turned Claude Code Into My Development Team", Towards AI
(Medium), 2026-03-31,
https://pub.towardsai.net/the-15-file-setup-that-turned-claude-code-into-my-development-team-04bc38da49de
(behind a Cloudflare bot check; the maintainer pasted the text into the session on 2026-12-02).

## Context — what the article describes (summary, in our words)

- **Tree:** `CLAUDE.md` (auto-loaded), `CLAUDE.local.md` (personal, gitignored), and
  `.claude/{settings.json, settings.local.json, rules/, commands/, agents/, skills/}`.
- **Path-scoped rules** — `.claude/rules/*.md` with a `paths:` glob list in frontmatter, loaded only
  when Claude works on matching files (a Python style rule for `**/*.py`, an agent-patterns rule for
  `agents/**`, a security rule for everything).
- **Seven slash commands** over the development cycle: git (conventional commits), fix, explain,
  refactor (impact across call sites), test, review (security-first, `file:line`), deploy checklist.
- **Subagents with assigned models and tools** — `.claude/agents/*.md` with `model:` (haiku for
  read-only exploration, sonnet for review and test writing) and a `tools:` allowlist.
- **Deny rules** in a committed `settings.json`: `rm -rf`, `git push --force`, `git reset --hard`,
  reading `.env`.
- **Auto-triggered skills** — a security checklist that fires when endpoints, config or Dockerfiles
  change.
- Advice: start with `CLAUDE.md`, deny rules, and one rule file; add a file each time you re-explain
  something.

## Context — what this repo has (starting points for the comparison)

- Always-loaded conventions: `entrypoint/dotfiles/.claude/CLAUDE.md` plus the personal overlay and the
  diversion stack (`@`-imports); per-repo `CLAUDE.md`.
- On-demand topic docs: `tasks/reference/*` (mounted at `~/.claude/reference/`), read at named
  triggers. This is the manual cousin of path-scoped rules: a trigger in prose, not a glob.
- Slash commands: `entrypoint/dotfiles/.claude/commands/`.
- Settings / permissions: look at how the sandbox seeds `settings.json` (task
  `tasks/default-allow-file-rw-in-sandbox.md`).
- Token economy rules against spawning subagents (`tasks/reference/token-and-context-economy.md`).
- The soft line-length investigation (`tasks/soft-line-length-limit-automation.md`) is the first
  consumer: the article's per-file-type rules are one of the mechanisms it compares.

## Plan

1. For each article layer: what we have, file paths, and whether it is the same, different by design
   (with the reason), or missing.
2. Check the Claude Code docs for the current `.claude/rules/` `paths:` semantics, agent `model:`
   field and skill auto-triggering, since the article is eight months old.
3. Write the reference doc; propose a task for each item worth adopting (likely candidates:
   path-scoped rules that point at the coding-standard docs, so a `.py` edit loads the Python standard
   without relying on the trigger; deny rules for destructive git commands).
4. Mirror the task and the reference doc to runCrushInContainer, noting where Crush has no equivalent.
