# Make the client container build and run on an SELinux-enforcing host

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Mirrors:** github.com/billsix/runClaudeInContainer
`tasks/selinux-support-across-containers.md`, which holds the research, the conflict to
settle about `z` on a `RUN --mount`, and the open questions. Do that one first.

## BLUF

Apply the SELinux rules that task settles to this repo. Done means the new reference doc
is mirrored here, `client/Dockerfile` and `client/Makefile` follow it, and the client
image builds and starts on an enforcing host.

## Context

- `CLAUDE.md` and `README.md` already say to use `:z` or no label, never `:Z`, for extra
  mounts.
- `client/Dockerfile` has 11 `RUN` bind mounts, none with a relabel option (2026-12-22).
- `client/Makefile` passes the vendored sources to `podman build` as `--volume ...:ro`
  with no label (`CRUSH_VENDOR_FLAGS`). Check these on an enforcing host:
  runClaudeInContainer has no equivalent, so its task does not cover them.
- An EL9 base is also supported here, with older podman and buildah than Fedora's.
  Search results suggest the relabel option's behaviour depends on the buildah version
  and OCI runtime (<https://issues.redhat.com/browse/RUN-3041>), so test both.

## Plan

- [ ] Mirror `tasks/reference/selinux-and-containers.md` once it exists; decide whether
  to bake it (the mapping table in `tasks/reference/container-file-layout.md`).
- [ ] Apply the rules to `client/Dockerfile`, `client/Makefile` and the launchers.
- [ ] `[HOST]`, enforcing: build the image, including the vendored offline build, and
  start a launcher session.

## Open questions

None here; the two in the runClaudeInContainer task decide this one too.
