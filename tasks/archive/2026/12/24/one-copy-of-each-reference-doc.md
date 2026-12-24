# One copy of each reference document, as in runClaudeInContainer

**Done:** 2026-12-24. **Asked for by** William Emerison Six <billsix@gmail.com>,
2026-12-24.

`tasks/reference/` is the only folder of reference documents in this repository. The
client mounts it at `~/.config/crush/reference/`; before, a second copy under
`client/entrypoint/dotfiles/` was baked into the image.

## Why there were two

The client's build runs in `client/` and sees nothing above it, so when the conventions
were brought over (2026-08-20) the documents were copied to where `COPY` could reach
them. A mount avoids that. The client is always started from this repository's Makefile,
on the airgapped machine too, so the folder is always there to mount.

The second copy had cost: 2 of 47 pairs differed, 30 documents could not be read from a
session on another project, and an edit needed `make image`.

## Decisions

All William Emerison Six <billsix@gmail.com>, 2026-12-24:

- **Mount only.** Not chosen: moving `client/Makefile` and `client/Dockerfile` to the
  repository's root ("it's fine", but it changes many more files), and baking through a
  second build folder.
- **Writable**, as in runClaudeInContainer, so a session can correct a document.
- **A check of the documents both repositories have** is its own task:
  github.com/billsix/runClaudeInContainer
  `tasks/check-documents-shared-with-runcrush.md`.

## What was done

- `REFERENCE_MOUNT` in `client/Makefile`, for `make shell` and `make shell-exec`.
- 11 documents that were only in the baked folder moved to `tasks/reference/`. Of the
  two that differed, `external-source-outlines.md` kept the baked text (it had the `url`
  field) and `nested-podman-design.md` kept the other (it had the `/dev/kvm` row).
- The banners of 28 shared documents, and five tools' headers, name two copies, in both
  repositories. `ci_local.py`'s header still mentions the baked copy, because the same
  bytes are vendored into every project; the task above has it.
- `container-file-layout.md`, `CLAUDE.md`, `architecture.md` and the open tasks that
  described the baked copy were corrected.
- `tasks/archive/2026/12/24/audit-baked-reference-doc-drift.md` was closed with this.

## Checks

- A session on another project, with the host's network and with none: 90 files,
  writable, `review_status.py` runs, and every `~/.config/crush/reference/` path in the
  delivered `CLAUDE.md` and commands exists.
- The same on an image built with this tree's `COPY entrypoint/dotfiles/` step, which
  has no such folder. A full `make image` was not run: it had no layer cache and the
  build files did not change.
- `tools/check_launchers.sh`: all pass. The launchers were not run against a model.
