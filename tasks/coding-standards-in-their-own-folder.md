# Move the language coding standards into their own folder

**Status:** in progress (2026-12-31), on branch `coding-standards-in-their-own-folder`,
by the runClaudeInContainer task's Decisions: the files keep their names; paths in
`tasks/archive/` are rewritten, those in `tasks/review/` are not

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/coding-standards-in-their-own-folder.md`. Read it first: it holds the reasons,
the counts for every repository, the two decisions and their reasons.

## BLUF

The 20 `<language>-coding-standard.md` documents move out of `tasks/reference/` into a
folder of their own, as `tasks/reference/coding-standard-checks/` already is, in both
sandboxes (William Emerison Six <billsix@gmail.com>, 2026-12-31). Done here means the
same 20 files are moved with `git mv` to the same folder as in runClaudeInContainer,
every reference in this repository resolves, and the two repositories' copies are still
byte-identical.

## Context

- All 20 standards exist here with the same names, and `python-coding-standard.md` was
  byte-identical to runClaudeInContainer's on 2026-12-31.
- A Crush session reads this folder at `~/.config/crush/reference/`: `make shell` and
  `make shell-exec` mount `tasks/reference/` there (`CLAUDE.md`, "Reference docs"), so a
  subfolder arrives with no change to the mount. Confirm in
  `tasks/reference/container-file-layout.md` and `make -C client manifest` that nothing
  copies single reference files by name.
- Mentions of a standard here, by `git grep -E '[a-z-]+-coding-standard\.md'` on
  2026-12-31: 305, in 62 files under `tasks/reference/`, 13 under `tasks/archive/`, 2
  open tasks (`tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md`,
  `tasks/decide-system-packages-per-project.md`), `CLAUDE.md`, 2 under
  `client/entrypoint/` (the conventions file
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` is one),
  `tools/check_lexical_binding_cookie.sh`, and 1 frozen review record.
- `tools/measure_context.py` measures the preseeded context; if it lists reference files
  by path, it needs the new paths.

## Plan

1. Done 2026-12-31: the maintainer answered the two questions in the
   runClaudeInContainer task (the files keep their names inside the folder; archived
   tasks are rewritten).
2. `git mv` the 20 files, in one commit with nothing else in it.
3. Run the same idempotent rewrite script as runClaudeInContainer (copy it into
   `tasks/adhoc/coding-standards-in-their-own-folder/` here), with this repository's
   path prefix, `~/.config/crush/reference/`, beside `tasks/reference/`.
4. The conventions file `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: its
   coding-standards section, its read-on-demand list and the pattern line for the
   thirteen further languages. Read the result through by eye.
5. Re-copy the shared tools whose docstrings changed, byte-identical to the canonical.
6. Run the link check from the runClaudeInContainer task here, before and after.
7. `cmp` each of the 20 files, and each shared tool, against runClaudeInContainer's.
8. Gates: this repository's format gate; a Crush session asked to open one standard by
   its new path.
