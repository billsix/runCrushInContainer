# Why every project carries its own `.mdformat.toml` (Crush client)

**Status:** in progress — mirror of the runClaude task

**Priority:** 4

**Difficulty:** 1

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com>, who saw the Crush
client on another system say each project needs its own mdformat config). **Canonical:**
github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/11/mdformat-config-per-project.md`.

## BLUF

Copy runClaude's updated `soft-line-length.md` (which now explains why each project
needs a root `.mdformat.toml`: mdformat has no global configuration) into
`tasks/reference/` and the baked `client/entrypoint/dotfiles/.config/crush/reference/`.
Done = both copies match runClaude's.
