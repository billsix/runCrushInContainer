# Write American English spelling, with an always-read reference document

**Status:** approved 2026-12-26; in progress

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-26 (William Emerison Six <billsix@gmail.com>)

**Source:** conversation, 2026-12-26

## BLUF

The agent writes British spellings ("colour", "behaviour") and the maintainer writes
American English. This is the runCrushInContainer half of
github.com/billsix/runClaudeInContainer `tasks/american-english-spelling.md`, which does
the research and writes the reference document. Done here means: this repository holds a
byte-identical copy of `tasks/reference/american-english-spelling.md`, its shared
`CLAUDE.md` `@`-imports it so Crush reads it at the start of every session, its own
prose is swept to American spelling, and a new Crush session writes "color".

## Context (read first)

- **The decision** (William Emerison Six <billsix@gmail.com>, 2026-12-26): make the task
  in runClaudeInContainer and mirror it here. Nothing has been done yet.
- **Depends on** the runClaudeInContainer task: its steps 1 to 4 (the research online,
  the scope of the rule, the document) come first. That repository's file is the
  canonical one, and this one is a copy.
- **Where the shared layer is here:**
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and `tasks/reference/`. Read how
  the reference folder is mounted in the client before writing the import path.
- **Crush reads `@`-imports through a patch,** `client/patches/crush-at-import.patch`
  (an MVP; `tasks/crush-at-import-parity.md` lists what it does not do). Confirm a third
  import is read before relying on it.
- **A local model follows a long list less well than a short rule.** If the document
  proves too long for the models this sandbox runs, keep the copy identical and put a
  two-sentence rule inline in `CLAUDE.md` as well.

## Plan

1. Copy `tasks/reference/american-english-spelling.md` from runClaudeInContainer,
   byte-identical.
2. Add the `@`-import and the short inline section to
   `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, and update its section on which
   documents are imported.
3. Sweep this repository's own prose with the same discovery command (`CLAUDE.md`, the
   dotfiles' `CLAUDE.md`, `tasks/reference/`, the commands, comments in `tools/` and
   `client/`); leave third-party text, quotations, externally defined names, archived
   tasks and review records.
4. In a new Crush session, ask for a paragraph that needs "color", "behavior", "center"
   and "organize", with each model the sandbox ships, and read what comes back. Run the
   format gate.

## Decisions

The maintainer answered "go with your recommendations" (William Emerison Six
<billsix@gmail.com>, 2026-12-26). The three decisions are recorded in the
runClaudeInContainer task: a short always-read document, the project repositories swept
later as their own task, and the American form for every word.
