# Move the language coding standards into their own folder

**Done:** 2026-12-31, on branch `coding-standards-in-their-own-folder` (William Emerison
Six <billsix@gmail.com> asked for it and answered both questions the same day).

**Repos:** this one is the mirror; github.com/billsix/runClaudeInContainer is canonical
and its task of the same name is the same record. Also and 21 project repositories that
named a standard by path.

## What was asked

`tasks/reference/` held 85 entries, 20 of them `<language>-coding-standard.md`. The
maintainer wanted the standards in a folder of their own, the way the per-language check
lists already were (`tasks/reference/coding-standard-checks/`), with every reference to
them updated.

## Decisions

1. **Each file kept its name** inside `tasks/reference/coding-standards/`
   (`python-coding-standard.md`, not `python.md`). A bare mention in prose stayed
   correct, so about two thirds of the mentions needed no edit, and the shared tools'
   docstrings (which name a standard by file name only) did not change: no vendored copy
   in the fleet had to be re-copied.
2. **Paths inside `tasks/archive/` were rewritten**; the frozen records under
   `tasks/review/` were not, and keep the old path.
3. Not rewritten, by the agent's choice: the archive's mentions of
   `client/entrypoint/dotfiles/.config/crush/reference/…`, a baked copy that no longer
   exists anywhere, so no new path would be true of it.

## What was done

Three commits in each sandbox, then a done-record and an archive commit:

1. The worklist (`git grep` for `-coding-standard.md`: 301 lines here, 350 in the
   canonical), the rewrite script, and `tools/check_reference_paths.py`.
2. `git mv` of the 20 files, alone in its commit so `git log --follow` and blame stay
   clean.
3. The rewrite: `coding-standards/` put into every path written as `tasks/reference/…`,
   `~/.claude/reference/…` or `~/.config/crush/reference/…`, including the `<language>`
   pattern line (58 files here, 75 in the canonical), then each repository's format
   script, which rewrapped the lines that grew.

The same script ran in 21 project repositories, each on a branch
`coding-standards-in-their-own-folder` made from its `master` in a separate worktree, so
no checkout or uncommitted work there was touched; one unsigned commit each. Outside
Markdown it changed seven files, comments only (two Dockerfiles, two install scripts, a
`.clang-tidy`, a `pyproject.toml`, a `deno.json` comment key). **Those branches name
paths that exist only once the sandbox branches are merged.**

The script and worklists were one-shot and were removed with this archive move; they are
in the three commits above.

## Checks

- The rewrite script's doctests pass, and a second run changed no file, in both
  sandboxes.
- `tools/check_reference_paths.py`, run before the move and after: no path is unresolved
  afterwards that was not before (83 here, 98 in the canonical, all of them other
  repositories' documents or examples such as `tasks/reference/x.md`).
- The 20 standards are byte-identical between the two sandboxes after the rewrite.
- Each sandbox's format script exits 0.
- A running Claude Code session lists 20 files at
  `~/.claude/reference/coding-standards/` with the branch checked out.

Not checked: a fresh Crush session reading `~/.config/crush/reference/coding-standards/`
(the mount is the same folder mount, but no Crush session was started), and
`make ci-local`, which neither sandbox has.

## Left alone, for the maintainer

- **Upstream projects he does not sweep:** McNopperOpenGL, openglredbook4.5 and sb7code
  each have two archived task documents that name `python-coding-standard.md` by the old
  path.
- **Repositories that were not mounted** (modelviewprojection among them) were not
  searched.
- **`tools/check_reference_paths.py` is not wired into `make format`.** It reports about
  a hundred paths that belong to other repositories, so it is a before-and-after report
  until those are told apart.
- The open tasks that name the standards
  (`tasks/path-scoped-rules-for-coding-standards.md`,
  `tasks/coding-standard-checkers-in-python.md`,
  `tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md`) got the new paths
  from the script. `tasks/check-documents-shared-with-runcrush.md` must compare the two
  `tasks/reference/` folders recursively now that the standards are one level down.
