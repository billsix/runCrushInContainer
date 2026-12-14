# One reference doc per operating system: mirror runClaude's into the client

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 2

**Mirror of:** github.com/billsix/runClaudeInContainer `tasks/per-os-reference-docs.md`
(the plan, the facts gathered and the open question)

**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>)

## BLUF

runClaudeInContainer will collect what each base operating system needs into one
reference doc per OS (starting with `fedora-45.md`) plus an index doc that lists them.
The work is done there (the maintainer's request, William Emerison Six
<billsix@gmail.com>, 2026-12-14). Done here means the client carries the same two docs,
its copies of the docs that lost OS-specific facts match, and its `CLAUDE.md` points at
the index.

## Plan

1. Wait for the canonical task to finish (it is `proposed — needs go-ahead`).
2. Copy the new docs and the changed ones into `tasks/reference/` here, byte-identical
   where this repo mirrors runClaude's docs, and check the client's baked copies
   (`tasks/audit-baked-reference-doc-drift.md` covers drift).
3. Update this repo's `CLAUDE.md` to point at the index.
