# No push credential is ever mounted into the client container: no ssh-agent socket, no SSH key

**Done 2026-12-14** (branch `no-push-credentials-in-containers`). Requested by William
Emerison Six <billsix@gmail.com>: "update runClaudeInContainer and runCrushInContainer
that ssh-agent functionality should never be mounted into a container because I do the
pushing, coding agents should never do that on my behalf." Companion:
github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/14/no-push-credentials-in-containers.md`. That task wrote the
rule first, and its reasons are in that repo's
`tasks/reference/git-workflow-conventions.md` ("Pushing is mine").

## What was done

- **The rule** is now baked into the conventions,
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, as "Pushing is mine: no push
  credential ever enters a container". The Git section's "Don't commit or push unless I
  ask" became "Don't commit unless I ask, and never push".
- `tasks/reference/container-file-layout.md` and its baked copy
  `client/entrypoint/dotfiles/.config/crush/reference/container-file-layout.md` (kept
  byte-identical) gained "What is never mounted: push credentials".
  `tasks/reference/client-network-modes-and-launchers.md` gained a note: the tunnel's
  `ssh` runs on the Linux host and never reaches the container.
- **The same two guards as the Claude sibling:**
  - `client/Makefile`'s `NO_PUSH_CREDENTIALS`, the first recipe line of `shell` and
    `shell-exec`, refuses an `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS` that names an agent
    socket or `.ssh`, including the host's own `$SSH_AUTH_SOCK` value.
  - `client/entrypoint/shell.sh` exits 1 before any setup when `SSH_AUTH_SOCK` is set or
    `~/.ssh` holds a private key.
- `README.md` (the `make shell` examples) and `CLAUDE.md` ("Conventions for changing
  this repo") each gained one line.

## Findings

- **Audit, every tracked file searched** (the companion's terms). Nothing mounted or
  passed an ssh-agent socket, `~/.ssh` or an SSH key.
- **The launchers' ssh is host-side and needed no change.** `client/runCrush-common.sh`
  runs `ssh -f -N -L …` on the Linux host. The container receives only the forwarded TCP
  ports or unix sockets (`/run/muse`), and the launchers use no `-A`.
- `openssh-clients` stays in the image, for the companion's reason.
- **Not changed here:** `GNUPG_MOUNT` mounted the host `~/.gnupg` read-write; the
  maintainer had it removed in the follow-up task `no-signing-keys-in-containers`.

## Verification

- `make -n shell-exec CMD=true EXTRA_PODMAN_FLAGS=…` refused a `/tmp/ssh-…/agent.N`
  mount, `-e SSH_AUTH_SOCK=…`, the gpg-agent SSH socket, the GNOME keyring socket and
  `~/.ssh`. `EXTRA_MOUNTS` with `~/.ssh` was refused too. A plain project mount with
  `-e FOO=1` and empty flags both reached the `podman run`. `make help` still parses.
- `client/entrypoint/shell.sh` with a fake `HOME`: a `~/.ssh` holding only `known_hosts`
  runs the payload. `SSH_AUTH_SOCK` set exits 1, and so does a `PRIVATE KEY` file under
  `~/.ssh`.
- `tools/check_launchers.sh`: ALL PASS.
- `make format` (shfmt and mdformat in the freshly built `crushcontainer` image) is
  clean. `client/entrypoint/shell.sh` keeps mode 755.
