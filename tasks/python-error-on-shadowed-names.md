# Python projects error when a name shadows a builtin (Crush client)

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com>).
**Canonical:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/11/python-error-on-shadowed-names.md` (the decisions, what ruff
can check, and the project sweep).

## What this did

Mirrored runClaude's new Python rule (`A001`, `A002`, `A005`, `PLR1704`, `PLW2901`,
`F402` in each project's ruff `extend-select`; a nested helper reusing its caller's
names stays allowed):

- `python-coding-standard.md` copied from runClaude, byte for byte, into
  `tasks/reference/` and the baked
  `client/entrypoint/dotfiles/.config/crush/reference/`.
- `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: the Python bullet names the
  rule.

No house checker was added (the maintainer chose ruff alone), so there was no tool to
mirror.

## Verification

`client/entrypoint/format.sh` passed in the `crushcontainer` image; both copies match
runClaude's (`cmp`).
