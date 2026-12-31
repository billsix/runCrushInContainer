# Python: wrapped calls stack one argument per line (trailing commas)

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-04, overnight batch, branch `overnight-2026-12-04`.

## What was done

The shared Python coding standard says a wrapped call, signature or display stacks its
items one per line, by a trailing comma after the last item
(github.com/billsix/runClaudeInContainer
`tasks/reference/coding-standards/python-coding-standard.md`, "A wrapped call stacks its
arguments one per line"). The shared tool `add_trailing_commas.py` (same repository,
`tasks/reference/`) added the commas, and `ruff format` stacked them.

- **Scope:** the repository's own Python: `tools/`, `server/tools/checksum.py` and the
  `tasks/adhoc/` script, at ruff's defaults (no ruff configuration, no Python format
  gate). Left out: the shared tools mirrored from runClaudeInContainer
  (`tasks/reference/` and the baked client copies), which must stay byte-identical to
  the canonical copies; runClaudeInContainer
  `tasks/shared-python-tools-trailing-commas.md` does them.
- **Baseline:** 2 file(s) had drifted from the pinned ruff; commit `1904c52` formatted
  them first.
- **Commits:** 14 commas in 5 files, then `ruff format` (`5a3707e`). A second run of the
  tool added nothing. The format commits are in `.git-blame-ignore-revs`.
- **Gates:** no Python gate exists here; every file compiles (`python3 -m py_compile`)
  and `ruff format --check` is clean. `ruff check` reports one finding that predates
  this work, `EXE002` (`tools/verify_history_copy.py` is executable with no shebang),
  left as it was.
