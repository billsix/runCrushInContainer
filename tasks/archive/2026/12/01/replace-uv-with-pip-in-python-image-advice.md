# Replace uv with pip in the Python container-image advice, and drop uv from the client image

**Archived:** 2026-12-01

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/replace-uv-with-pip-in-python-image-advice.md` (the decision,
the measurements and the per-project rollout)

The maintainer, William Emerison Six <billsix@gmail.com>, decided on 2026-12-01 that
Python images use pip, not uv: pip is the standard, and image build time is not a
priority. The client now says so:

- `tasks/reference/coding-standards/python-coding-standard.md` and
  `client/entrypoint/dotfiles/.config/crush/reference/python-coding-standard.md` were
  re-copied byte-identical from the canonical. Images install every package into `/venv`
  with `pip install --force-reinstall -c constraints.txt` (not `--ignore-installed`,
  which leaves an older venv copy's metadata behind); `make update-pins` writes
  `constraints.txt` as a `pip freeze` of a clean venv.
- The "Python deps in a container image" bullet in
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` was rewritten to match.
- `uv` was removed from `client/entrypoint/01-install-base.sh` (it leaves the image at
  the next host rebuild) and from the client's capability map.

`README.md`'s mention of `uv` (downloading model files on the Mac) is about the host,
not an image, and stays.
