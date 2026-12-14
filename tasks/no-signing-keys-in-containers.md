# No signing key is mounted into the client container: drop the `~/.gnupg` mount

**Done 2026-12-14** (branch `no-push-credentials-in-containers`, after
`tasks/archive/2026/12/14/no-push-credentials-in-containers.md`). Requested by William
Emerison Six <billsix@gmail.com>: "is the gpg key still mounted in either of those in
the makefile or somewhere else? ... if so, remove it". Companion:
github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/14/no-signing-keys-in-containers.md`, the same change made there
first, with the reasons in that repo's `tasks/reference/git-workflow-conventions.md`
("Signing keys stay out too").

## What was done

- **Removed** `GNUPG_FILE`/`GNUPG_REAL_PATH`/`GNUPG_MOUNT` from `client/Makefile`, and
  the mount from `SHELL_RUN_FLAGS`. `make shell` and `shell-exec` no longer mount the
  host `~/.gnupg`.
- **Guards**, the same as the Claude sibling's:
  - `NO_SIGNING_KEYS`, a second recipe line in `shell` and `shell-exec`, refuses
    `.gnupg` or `S.gpg-agent` in `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS`.
  - `client/entrypoint/shell.sh` exits 1 when `~/.gnupg/private-keys-v1.d` is not empty
    or `~/.gnupg/secring.gpg` exists.
- **Rule:** item 1 of the batch workflow in the baked
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` ("Every commit you make is
  unsigned") now says no signing key enters a container.
- **Docs:** `container-file-layout.md` (repo and baked copies, still byte-identical)
  dropped the `~/.gnupg` row and gained "Nor are signing keys". The mount lists in
  `CLAUDE.md`, `README.md`, `tasks/reference/architecture.md`,
  `tasks/reference/claude-config-layering.md` and the `client/Dockerfile` and
  `client/Makefile` comments no longer name `~/.gnupg`. The `gnupg2` comment in
  `client/entrypoint/00-install-minimal.sh` now says the package is for verifying
  signatures.
- **Kept:** the `gnupg2` package and `GPG_TTY` in
  `client/entrypoint/dotfiles/.extrabashrc`.

## Verification

- `make -n shell-exec CMD=true`:
  - `EXTRA_PODMAN_FLAGS` naming `~/.gnupg` or a gpg-agent socket: refused by the signing
    guard;
  - one naming `~/.ssh`: still refused by the push guard;
  - a plain project mount: ran.
  - The default command line contains no `gnupg`.
- `client/entrypoint/shell.sh` with a fake `HOME`: no `~/.gnupg` or an empty
  `private-keys-v1.d` ran the payload, and a key file in `private-keys-v1.d` exited 1.
- `tools/check_launchers.sh`: ALL PASS. The format gate (`client/entrypoint/format.sh`)
  is clean. It was run with `make format`'s `podman run` against the image built that
  day, because the comment edit to `client/entrypoint/00-install-minimal.sh`
  (bind-mounted into its `RUN`) invalidated the build cache, so the target's `image`
  prerequisite started a full rebuild. `client/entrypoint/shell.sh` keeps mode 755.
