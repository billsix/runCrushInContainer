# Write American English spelling, with an always-read reference document

**Completed:** 2026-12-26

**Source:** conversation, 2026-12-26

## What was done

This was the runCrushInContainer half of github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/26/american-english-spelling.md`, which holds the research, the
decisions and the full record. The maintainer asked for both and approved them with "go
with your recommendations" (William Emerison Six <billsix@gmail.com>, 2026-12-26).

- `tasks/reference/american-english-spelling.md` (the rule and the word list) and
  `tasks/reference/american-english-spelling-background.md` (why, and the sources) are
  byte-identical copies of runClaudeInContainer's.
- `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` has a short section, "Write
  American English spelling", and ends with a third `@`-import, of the list at
  `~/.config/crush/reference/american-english-spelling.md`. The import patch
  (`client/patches/crush-at-import.patch`) expands every import it finds, to a depth of
  five, so a third one needed no change to it.
- This repository's own prose was swept: 58 files, 147 lines, with the same
  `discover.sh` and `fix.py` as the other repository
  (`tasks/adhoc/american-english-spelling/`). A second run changed nothing. Kept on
  purpose: the `licence = "…"` field of a source outline, the name HarbourMasters, the
  link to `towardsai.net`, and another project's function `labelling_for_round_trip`.

## Checks

- The format gate (`client/entrypoint/format.sh`) passed.
- **Not done:** asking each model the sandbox ships for a paragraph and reading its
  spelling. It needs a Crush session with the models loaded. A local model may follow a
  45-line list less well than the short section; if so, keep the copy identical and
  lengthen the section in `CLAUDE.md`.
