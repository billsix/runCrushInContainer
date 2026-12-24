# The format gate covers files that git does not track yet

**Status:** proposed — needs go-ahead

**Priority:** 2

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

`make format` rewraps only the Markdown that git tracks. A new task file is not tracked
until it is committed, so formatting before the commit, as the rule asks, skips exactly
that file and says nothing. Done means a new file is formatted like any other, and the
rule says how to be sure.

## Context (read first)

- **What happened, 2026-12-24:** an agent wrote a new task in each of three projects
  (towersofhanoi, geometricalgebra, Programming3DComputerGraphics), ran the formatter,
  saw no complaint, committed, and reported the files as formatted. They were not, and
  were merged like that. The projects' CI format job runs the same script on a checkout,
  where the file is tracked, so it is expected to fail there.
- **The cause:** the last line of `client/entrypoint/format-markdown.sh` takes its files
  from `git ls-files -z -- '*.md'`, which lists tracked files only. All projects carry a
  copy of this script; the canonical one is `entrypoint/format-markdown.sh` in
  github.com/billsix/runClaudeInContainer.
- **A second gap in the same line:** a tracked file that was deleted, with the deletion
  not staged (a plain `mv` does this), is still listed. mdformat then stops with "does
  not exist" and formats nothing at all.
- **What was searched:** every tracked file of both repositories, by text, for what
  lists files through git. Besides the script above, these list tracked files only:
  - `tools/check_lexical_binding_cookie.sh`: a new `.el` file is not checked.
  - The format commands that `tasks/reference/java-coding-standard.md` and
    `tasks/reference/nushell-coding-standard.md` recommend.
  - `tasks/reference/source_coverage.py` does it right:
    `git ls-files -co --exclude-standard`. The shell formatting in `format.sh` uses a
    glob, which is right too.
- github.com/billsix/runClaudeInContainer has the same task.

## Plan

1. In `client/entrypoint/format-markdown.sh`, list
   `--cached --others --exclude-standard`, and leave out names that do not exist. Tried
   on 2026-12-24 in a scratch repository: a new file, a name with a space and a tracked
   file were rewrapped, an ignored file and one named in `.mdformat-exclude` were left
   alone, and a deleted file did no harm. Keep the exit status of mdformat: a
   `while read` in the pipeline needs `pipefail`, which the script does not set.
2. The same change in `tools/check_lexical_binding_cookie.sh` and in the two standards.
3. The rule "Run the repo's format gate before every commit you make", in
   `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and the baked
   `git-workflow-conventions.md`: a new file counts as formatted only if the gate saw
   it, so `git add` it first in a repository whose gate lists tracked files.
4. Keep the script and the shared documents identical to the ones in
   github.com/billsix/runClaudeInContainer: make the change there first, then copy it
   here, to `tasks/reference/` and to the client's baked copies.
