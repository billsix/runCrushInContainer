# The "15-file `.claude/` setup" article compared with this sandbox's conventions

What one widely shared `.claude/` setup does, what this sandbox already does for each
part (and where), what it does differently on purpose, and what is worth adopting.
States what is true as of 2026-12-02; mirrored byte-identically in
github.com/billsix/runCrushInContainer, where the Crush column applies.

**Source:** Himanshu Bhoir, "The 15-File Setup That Turned Claude Code Into My
Development Team", Toward AI (Medium), 2026-03-31,
https://pub.towardsai.net/the-15-file-setup-that-turned-claude-code-into-my-development-team-04bc38da49de
(behind a Cloudflare bot check; the maintainer pasted the text into a session on
2026-12-02). Produced by `tasks/learn-from-the-15-file-claude-folder-article.md`
(archived on completion).

## L0

The article's setup is one project's `.claude/` folder: a `CLAUDE.md`, permission
allow/deny rules, three rule files scoped by path globs, seven slash commands, three
subagents with assigned models, and one skill. This sandbox covers the same ground at a
different layer: one shared conventions file for every project, delivered by the
container, plus per-repo `CLAUDE.md` and on-demand reference docs read at named
triggers. Two article ideas are worth adopting: **path-scoped rules** (so editing a
`.py` file loads the Python standard by glob, not by the agent remembering a trigger)
and **deny rules** for the few destructive commands the conventions already forbid in
prose. The rest is either already here in another form or conflicts with a deliberate
choice (subagents per task).

## Layer by layer

| Article layer | This sandbox | Verdict |
| -- | -- | -- |
| `CLAUDE.md` (stack, conventions, never-do list) | Shared conventions `entrypoint/dotfiles/.claude/CLAUDE.md`, mounted over `~/.claude`; personal overlay `@`-imported; per-repo `CLAUDE.md` | Same idea, wider scope: one file teaches every project |
| `CLAUDE.local.md` (personal, gitignored) | The personal overlay (`ai-coding-conventions.personal.md`), mounted from the host, kept out of this repo | Same idea |
| `.claude/rules/*.md` with `paths:` globs | Topic docs in `tasks/reference/` (mounted at `~/.claude/reference/`), each with a prose trigger in the conventions ("read **before** writing Python") | **Adopt**, see below |
| Seven slash commands (git, fix, explain, refactor, test, review, deploy) | Fourteen commands in `entrypoint/dotfiles/.claude/commands/`, all about the task/reference/review/stack workflow; Claude Code's built-in `/code-review`, `/simplify`, `/security-review` cover review | Different by design: the agent commits only in authorized batches, so a commit command adds little; review is built in |
| `.claude/agents/*.md` with `model:` and `tools:` | No subagent definitions; the conventions ("Token & context economy") say default to inline work, because a fork re-reads the whole context | Different by design; a cheap read-only explorer is the one case worth revisiting if subagent cost drops |
| `settings.json` allow list | `~/.claude/settings.json` on the host allows the file tools, Bash and web; `tasks/default-allow-file-rw-in-sandbox.md` proposes a baked, file-scoped allow list | Covered by that task |
| `settings.json` **deny** list (`rm -rf`, `git push --force`, `git reset --hard`, reading `.env`) | None. The conventions forbid destructive git and pushing in prose ("I commit, you don't"; squash only on a backup branch) | **Adopt** for the few rules that are absolute |
| Auto-triggered skill (security checklist on Dockerfile/config edits) | None. Gates run in `make format`/`make test` and CI | A skill is chosen by the model from its description, not triggered by a file change; a deterministic check belongs in a `PostToolUse` hook or the project's gate, which is where this sandbox puts checks |

## Path-scoped rules (adopt)

Claude Code loads a `.claude/rules/*.md` file only when the agent reads or edits a file
matching its `paths:` frontmatter globs; a rule file without `paths:` loads every
session like `CLAUDE.md`. The sandbox's equivalent is a sentence per topic doc in the
conventions ("read `~/.claude/reference/coding-standards/python-coding-standard.md`
**before** writing Python"), which depends on the agent noticing the trigger. The
2026-11-11 incident in the conventions ("two spimulator `tasks/adhoc/` scans written
without opening the Python standard") is the failure a glob prevents.

The shape that fits: user-level rule files in `~/.claude/rules/` (delivered by the
container, like `commands/`), one per language, each a few lines that point at the full
standard rather than copy it, so the always-loaded cost stays small:

```markdown
---
paths:
  - "**/*.py"
---
Before writing or reviewing Python here, read ~/.claude/reference/coding-standards/python-coding-standard.md.
```

Line-length and formatting rules can ride the same files
(`tasks/archive/2026/12/02/soft-line-length-limit-automation.md` compares this with
formatter-based enforcement: a rule tells the agent what to write; only a formatter or
hook rewrites a file). Crush has no path-scoped rules; runCrush keeps the prose
triggers.

## Deny rules (adopt)

Permission rules are checked before a tool call runs, so a deny rule is a guarantee
where prose is a request. The conventions already make these absolute: never `git push`;
never `git config commit.gpgsign`; never a whole-tree `git add -A`; never
`git reset --hard` outside the squash recipe (which first backs up to a branch).
Candidates for a baked `permissions.deny`: `Bash(git push:*)`,
`Bash(git config commit.gpgsign:*)`, `Bash(git add -A:*)`. `git reset --hard` stays
allowed, because the squash recipe needs it. The baked settings file is the subject of
`tasks/default-allow-file-rw-in-sandbox.md`; the deny list belongs in the same file.

## Not adopted, and why

- **Per-task subagents with cheaper models**: the measured cost of a fork (hundreds of
  thousands of tokens re-reading the conversation and conventions) outweighs a cheaper
  model for most tasks here.
- **A `git` commit-message command**: commits are the maintainer's, except in authorized
  batches, where the batch workflow already specifies the message shape.
- **A `deploy` checklist**: no project here deploys to an environment; release steps
  live in each project's tasks and `CHANGELOG.md` rules.
