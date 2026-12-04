# Drop procs; keep shfmt (the Fedora 44 leftovers in /usr/local/bin)

**Created:** 2026-11-06 (William Emerison Six <billsix@gmail.com>); investigated
2026-11-15

**Done:** 2026-12-04, in the overnight batch, on branch `overnight-2026-12-04`. The
primary record, with the investigation and the Fedora sources, is
github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/04/consider-dropping-shfmt-procs.md`.

## Decision (William Emerison Six <billsix@gmail.com>, 2026-11-15)

Drop procs and keep shfmt, in both sandboxes: procs is unused and covered by the
packaged `htop`, `btop`, `ps` and `pstree`; shfmt has no Fedora 45 replacement, runs
both `make format` gates, and is what `nodejs-bash-language-server` (declared in
`client/entrypoint/crushrc`) formats shell with.

## What was done here

- `client/entrypoint/01b-install-binary-tools.sh` is runClaude's updated script again
  (shfmt only).
- procs is gone from the `client/Dockerfile` comment,
  `tasks/reference/container-file-layout.md` and
  `tasks/tools-layout-commands-and-shared-sources.md`.
- The baked
  `client/entrypoint/dotfiles/.config/crush/reference/sandbox-capability-map.md` was
  re-copied from runClaude, which also brought in two sections it had missed (the
  history-copy tools and the `KVM=1` flag, both of which this repo has).
- The baked
  `client/entrypoint/dotfiles/.config/crush/reference/container-file-layout.md` was
  re-copied from `tasks/reference/container-file-layout.md`, as that doc requires. It
  had fallen behind: it still listed the install scripts as copied into
  `/usr/local/bin`, from before the 2026-11-27 change that bind-mounts them at build.
- Verified: `client/entrypoint/format.sh` passes; the script itself was checked in a
  fresh `fedora:45` container from runClaude. **Not run:** `make -C client image` (the
  maintainer's to rebuild on the host).
