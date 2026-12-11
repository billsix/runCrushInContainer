# Why every project carries its own `.mdformat.toml` (Crush client)

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com>, who saw
the Crush client on another system say each project needs its own mdformat config).
**Canonical:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/11/mdformat-config-per-project.md` (the finding, the survey and
the decision).

## What this did

Copied runClaude's updated `soft-line-length.md` byte for byte into `tasks/reference/`
and the baked `client/entrypoint/dotfiles/.config/crush/reference/`. It now explains the
Crush client's claim: mdformat has no global configuration, so a project needs its own
root `.mdformat.toml`, or mdformat wraps nothing and renumbers ordered lists to `1.`.

## Verification

`client/entrypoint/format.sh` passed in the `crushcontainer` image; both copies match
runClaude's (`cmp`).
