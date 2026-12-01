# Replace uv with pip in the Python container-image advice, and drop uv from the client image

**Status:** in progress (go-ahead from William Emerison Six <billsix@gmail.com>, 2026-12-01)
**Priority:** 3
**Difficulty:** 2
**Mirror of:** github.com/billsix/runClaudeInContainer `tasks/replace-uv-with-pip-in-python-image-advice.md` (the decision, the measurements and the canonical text)

## BLUF

Mirror the canonical change: Python images install every package into `/venv` with
`pip install --ignore-installed -c constraints.txt`, and `make update-pins` writes
`constraints.txt` as a `pip freeze` of a clean venv. Remove `uv` from the client image. Done means
the client's `CLAUDE.md` paragraph, both copies of `python-coding-standard.md` (byte-identical to
the canonical) and the capability map say pip, and `client/entrypoint/01-install-base.sh` no
longer installs uv.

## Plan

1. Copy the canonical `tasks/reference/python-coding-standard.md` over
   `tasks/reference/python-coding-standard.md` and
   `client/entrypoint/dotfiles/.config/crush/reference/python-coding-standard.md`.
2. Rewrite the "Python deps in a container image" bullet in
   `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, with `~/.config/crush/` paths.
3. Remove `uv` from `client/entrypoint/01-install-base.sh` and from the client's capability map.
