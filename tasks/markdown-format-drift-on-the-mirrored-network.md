# Markdown formatting differs on the mirrored network

**Status:** proposed — needs go-ahead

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

## Open questions

1. Fix the EL9 install by making the venv with `python3.11` itself, or install Fedora's
   newer Python on EL9?
2. How should a broken formatter be caught: at image build, at run time, or both?
3. Should a session-end sweep refuse to format by any other means when the pinned
   formatter fails?
