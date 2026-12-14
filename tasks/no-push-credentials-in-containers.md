# No push credential is ever mounted into the client container: no ssh-agent socket, no SSH key

**Status:** in progress (branch `no-push-credentials-in-containers`)
**Priority:** 2
**Difficulty:** 2
**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>). From the maintainer:
"update runClaudeInContainer and runCrushInContainer that ssh-agent functionality should
never be mounted into a container because I do the pushing, coding agents should never do
that on my behalf."
**Companion:** github.com/billsix/runClaudeInContainer, `tasks/no-push-credentials-in-containers.md`
(the shared rule, written first there; this task ports it).

## BLUF

The maintainer pushes; Crush, like any coding agent, never can. So the client container never
receives a push credential: no forwarded ssh-agent socket (`SSH_AUTH_SOCK`), no SSH private key,
no `~/.ssh`. Port the rule into the baked conventions (`client/entrypoint/dotfiles/.config/crush/CLAUDE.md`)
and enforce it like the Claude sibling: `make shell`/`shell-exec` refuse an
`EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS` that names one, and `client/entrypoint/shell.sh` refuses to
start with an agent socket or a private key in `~/.ssh`. Done = rule baked and documented, both
guards in place and tested, `make format` clean.

## Context

- **Audit (2026-12-14), every tracked file searched** for the same terms as the companion task:
  **nothing mounts or passes an ssh-agent socket, `~/.ssh` or an SSH key today.**
- **The launchers' `ssh` is host-side and stays.** `client/runCrush-common.sh` (sourced by
  `runCrushNoInternet.sh`/`runCrushWithInternet.sh`) runs `ssh -f -N -L …` **on the Linux host**
  to forward the Mac's model ports; the container receives only the forwarded TCP ports or unix
  sockets (`/run/muse`), never the ssh connection, the agent or a key. It uses no `-A` (agent
  forwarding to the Mac), and needs none.
- The image's `openssh-clients` stays, for the reason the companion task gives.
- Out of scope, raised separately with the maintainer: the `~/.gnupg` mount (`GNUPG_MOUNT`).

## Plan

1. `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: the rule, next to "Git: I commit, you
   don't".
2. `tasks/reference/client-network-modes-and-launchers.md`: the launchers' ssh is host-only, and
   why the container never needs a key.
3. `tasks/reference/container-file-layout.md`: what is never mounted, and the guards.
4. `client/Makefile` and `client/entrypoint/shell.sh`: the two guards.
5. `CLAUDE.md`/`README.md`: one line each.
6. Verify both guards; `make format`.

## Open questions

None.
