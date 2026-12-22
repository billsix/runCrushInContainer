# Convention: check script-generated code against the coding standard, then fix it

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 2

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Mirrors:** github.com/billsix/runClaudeInContainer `tasks/check-generated-code.md`,
which holds the reason, the two cases (one-shot script, repeatable generator) and the
wording. Do that one first.

## BLUF

Carry the rule into the Crush conventions: after a script writes code, read the result
against the language's standard and apply the corrections, in later commits if that is
clearer. Done means the client's shared conventions and the mirrored and baked reference
docs state it.

## Plan

- [ ] Add the rule to the client's conventions file under
  `client/entrypoint/dotfiles/.config/crush/`.
- [ ] Mirror the reference-doc changes; for the baked ones follow the mapping table in
  `tasks/reference/container-file-layout.md`.
- [ ] Name the checkers by the paths they have inside the client container.

## Open questions

None.
