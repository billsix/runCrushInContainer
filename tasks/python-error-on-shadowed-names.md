# Python projects error when a name shadows another (Crush client)

**Status:** proposed — the runClaude task's questions are answered; waits on its rule
landing

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com>). **Canonical:**
github.com/billsix/runClaudeInContainer `tasks/python-error-on-shadowed-names.md` holds
the rule's open questions, what ruff can and cannot check, and the project sweep.

## BLUF

Mirror the runClaude rule into the Crush client's baked Python standard,
`client/entrypoint/dotfiles/.config/crush/reference/python-coding-standard.md`, and into
`tasks/reference/` if a repo copy exists, plus any house checker the runClaude task adds
(mirrored byte-identically, like `check_local_annotations.py`). Done = the baked
standard matches runClaude's wording and any new tool is mirrored.

## Plan

1. After the runClaude task settles its four open questions and lands, copy its rule.
2. Run `client/entrypoint/format.sh` in the `crushcontainer` image; stage.

## Open questions

None of its own: this task takes the runClaude answers unchanged.
