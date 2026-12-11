# C: an `#ifdef` goes inside each function's body by default (Crush client)

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com>).
**Canonical:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/11/c-ifdef-inside-each-function.md`.

## What this did

Mirrored runClaude's new rule (when a macro selects between implementations, the
`#ifdef` goes inside each function's body by default, not around a run of whole
functions):

- `c-coding-standard.md` and `cpp-coding-standard.md` copied from runClaude, byte for
  byte, into both `tasks/reference/` and the baked
  `client/entrypoint/dotfiles/.config/crush/reference/` (all four were identical to
  runClaude's `master` before the copy).
- `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: the C bullet names the rule.

## Verification

`client/entrypoint/format.sh` passed in the `crushcontainer` image; the four copies
match runClaude's (`cmp`).
