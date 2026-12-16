# Markdown formatting differs on the mirrored network

**Status:** in progress — decisions made by the agent, 2026-12-16

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-16 (William Emerison Six <billsix@gmail.com>)

## What was asked

> For run crush, on a different network that's mirrored, whenever I do a session in
> sweep and it does the formatting of markdown files, I see differences. I'm guessing
> this is because I develop run crush in container within tunClaudeInContainer. Make a
> task to investigate the two projects and how they do formatting itself, what python
> version they use, and determine if we can make a guess as to why it formats
> differently, and then fix it.

## BLUF

Both repositories format Markdown with the same pinned mdformat and the same
`.mdformat.toml`, so they should agree byte for byte. They don't, on the mirrored
network. This task finds why and fixes it. Done means a session-end sweep on the RHEL 9
UBI image formats this repository's Markdown exactly as runClaudeInContainer's image
does, with a check that would catch a regression.

## Context

**What is the same in both repositories (checked 2026-12-16):**

- `.mdformat.toml` is identical (wrap 88, compact tables).
- `mdformat-requirements.txt` is identical: mdformat 0.7.22, mdformat-gfm 1.0.0 and
  mdformat-frontmatter 2.1.2, every transitive package pinned.
- `install-mdformat.sh` and `format-markdown.sh` are identical; runClaudeInContainer
  holds the canonical copies.

**Where they differ:** the Python that runs mdformat.

- runClaudeInContainer, and this client's Fedora image, run it on the base's `python3`.
  That was 3.15.2 in the Fedora image built 2026-12-15.
- On an EL9 base (`make image BASE=…ubi9/ubi`, the mirrored network's image),
  `client/Dockerfile` puts a `python3` symlink to `python3.11` in `/tmp/python311`, runs
  `install-mdformat.sh` with that directory first on `PATH`, then deletes it.

**The likely cause, found while writing this task:** the venv records the interpreter it
was made with. `/opt/mdformat/pyvenv.cfg` in the UBI 9 image built 2026-12-15 reads
`home = /tmp/python311`, and `/opt/mdformat/bin/` has no `python3`, so every `mdformat`
run fails with `bad interpreter: No such file or directory`. A sweep on that image then
cannot run the pinned formatter. The agent may then fall back to another one, such as an
unpinned mdformat from pip or a hand reflow, and the output differs. The Fedora image
formats this repository's whole tree with no change.

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task"). The maintainer will
review them in this task and correct any.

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

After the fix, format the whole tree in the UBI 9 image. If anything still changes, the
Python version matters after all, and that difference gets recorded here and fixed.

## Plan

1. Change `install-mdformat.sh` and `format-markdown.sh` in runClaudeInContainer and
   copy them here; change `client/Dockerfile`.
2. Rebuild the UBI 9 image; run the format gate in it on a clean copy of the tree;
   expect no change.
3. Record the cause in `tasks/reference/soft-line-length.md` (runClaudeInContainer, and
   this repository's copy if it has one).
