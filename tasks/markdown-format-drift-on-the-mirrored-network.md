# Markdown formatting differs on the mirrored network

**Done:** 2026-12-16. Requested and authorized by William Emerison Six
<billsix@gmail.com>; the open questions were decided by the agent at the maintainer's
direction, and he will review the decisions here.

## What was asked

> For run crush, on a different network that's mirrored, whenever I do a session in
> sweep and it does the formatting of markdown files, I see differences. I'm guessing
> this is because I develop run crush in container within tunClaudeInContainer. Make a
> task to investigate the two projects and how they do formatting itself, what python
> version they use, and determine if we can make a guess as to why it formats
> differently, and then fix it.

## Outcome

The formatting was never two versions of mdformat disagreeing. Both repositories pin the
same mdformat 0.7.22 with the same plugins and the same `.mdformat.toml`; what differs
is the Python, and on the UBI 9 image (the mirrored network's, Python 3.11) the pinned
mdformat **could not run at all**, for two reasons found one after the other:

1. **A dangling venv:** `client/Dockerfile` made `/opt/mdformat` through a `python3`
   symlink in `/tmp/python311` and then deleted it, so the venv's interpreter was gone
   and every run failed with `bad interpreter`.
2. **The `exclude` key:** with the venv fixed, mdformat refused `.mdformat.toml`'s
   `exclude` list (`'exclude' patterns are only available on Python 3.13+`). The Fedora
   image's Python 3.15 accepts it, which is why only the mirrored network saw a
   difference.

A sweep that cannot run the pinned formatter falls back to something else (an unpinned
mdformat, a hand reflow), and that is what differed.

**The fix** (canonical in github.com/billsix/runClaudeInContainer, byte-identical here):

- `client/entrypoint/install-mdformat.sh` makes the venv from `$PYTHON` (default
  `python3`); `client/Dockerfile` passes `PYTHON=python3.11` on an EL9 base.
- `client/entrypoint/format-markdown.sh` stops with a "rebuild the image" message when
  mdformat cannot start, and reads the excluded paths from a root `.mdformat-exclude`
  (one git glob per line, passed to `git ls-files` as exclude pathspecs).
- The excludes moved from `.mdformat.toml` to `.mdformat-exclude`.
- `tasks/reference/soft-line-length.md` (both copies) records the cause;
  `repo-review-conventions.md` (both copies) and the `audit-repo` command name the new
  file.

**Checks run:** both images rebuilt (Fedora 45: Python 3.15.2; UBI 9: Python 3.11.13,
`pyvenv.cfg` `home = /usr/bin`), each reporting mdformat 0.7.22. A copy of this
repository's tree, formatted with the new script in each image, came out the same: both
rewrote the same two files (this task's own unformatted edits) and nothing else.

**Follow-up:** the other repositories carry copies of the two scripts and an `exclude`
key; runClaudeInContainer `tasks/recopy-markdown-scripts-and-exclude-file.md` brings
them up to date.

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task").

1. **Make the venv with `python3.11` itself.** `install-mdformat.sh` takes the Python to
   use from a `PYTHON` variable (default `python3`), and `client/Dockerfile` passes
   `PYTHON=python3.11` on an EL9 base instead of the temporary symlink. The script is
   runClaudeInContainer's canonical copy, so the change goes there too and both copies
   stay byte-identical. Installing a newer Python on EL9 would mean a source build or a
   non-RHEL repository, which the mirrored network may not have.
2. **Catch a broken formatter at image build.** `install-mdformat.sh` ends by running
   `mdformat --version`, so an image whose formatter cannot start fails to build.
   `format-markdown.sh` also exits with a clear message when `mdformat` cannot run.
3. **The sweep never substitutes another formatter.** The failure message says so, and
   tells the reader to rebuild the image instead.

**Changed in the doing:** the second cause (the `exclude` key) was not in the decisions;
it surfaced when the rebuilt UBI 9 image ran mdformat for the first time, and was fixed
by moving the list to `.mdformat-exclude` rather than by installing a newer Python, for
decision 1's reason.
