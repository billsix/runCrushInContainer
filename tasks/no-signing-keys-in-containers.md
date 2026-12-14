# No signing key is mounted into the client container: drop the `~/.gnupg` mount

**Status:** in progress (branch `no-push-credentials-in-containers`, after
`tasks/archive/2026/12/14/no-push-credentials-in-containers.md`)
**Priority:** 2
**Difficulty:** 2
**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>): "is the gpg key still
mounted in either of those in the makefile or somewhere else? ... if so, remove it".
**Companion:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/14/no-signing-keys-in-containers.md` (done first; same change).

## BLUF

`client/Makefile`'s `GNUPG_MOUNT` bind-mounts the host `~/.gnupg` read-write into `make shell`
and `shell-exec`, putting the maintainer's GPG private keys within Crush's reach. Agents commit
unsigned, so remove the mount, add `NO_SIGNING_KEYS` and a `shell.sh` check like the Claude
sibling, and update the docs that list the mount. Done = no `~/.gnupg` mount, guards refuse one,
docs updated, `make format` clean.

## Open questions

None.
