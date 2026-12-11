# C: an `#ifdef` goes inside each function's body by default (Crush client)

**Status:** proposed — waits on the runClaude task

**Priority:** 4

**Difficulty:** 1

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com>). **Canonical:**
github.com/billsix/runClaudeInContainer `tasks/c-ifdef-inside-each-function.md`.

## BLUF

Mirror runClaude's new C rule (when a macro selects between implementations, put the
`#ifdef` inside each function's body by default, not around a run of whole functions)
into the Crush client's baked `c-coding-standard.md`
(`client/entrypoint/dotfiles/.config/crush/reference/`), and into the baked
`cpp-coding-standard.md` too if the runClaude task's question 1 says yes. Done = the
baked copies match runClaude's wording.

## Plan

1. After the runClaude task lands, copy its wording.
2. Run `client/entrypoint/format.sh` in the `crushcontainer` image; stage.

## Open questions

None of its own: it takes the runClaude answers.
