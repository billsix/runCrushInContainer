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
- **This repo is where the failure was seen** (William Emerison Six <billsix@gmail.com>,
  2026-12-22): the first `RUN` of `client/Dockerfile`, which mounts
  `entrypoint/00-install-minimal.sh`, needed `,z`. The committed file has 11 bind mounts
  and has never had the option.
- The likely cause: the files here are `unlabeled_t` (read 2026-12-22), a type confined
  containers are normally refused. The container runs with `label=disable`, so nothing
  ever relabels them. The other ten mounts would fail the same way.
- `client/Makefile` passes the vendored sources to `podman build` as `--volume ...:ro`
  with no label (`CRUSH_VENDOR_FLAGS`). Check these on an enforcing host:
  runClaudeInContainer has no equivalent, so its task does not cover them.
- An EL9 base is also supported here, with older podman and buildah than Fedora's.
  Search results suggest the relabel option's behaviour depends on the buildah version
  and OCI runtime (<https://issues.redhat.com/browse/RUN-3041>), so test both.

## Plan

- [ ] Mirror `tasks/reference/selinux-and-containers.md` once it exists; decide whether
  to bake it (the mapping table in `tasks/reference/container-file-layout.md`).
- [ ] Pass `z` to podman through a build argument, the form chosen (William Emerison Six
  <billsix@gmail.com>, 2026-12-23): `ARG BIND_OPTS=""` after `FROM`, `${BIND_OPTS}` at
  the end of `target=` in all 11 mounts, and `BUILD_MOUNT_FLAGS` on the `build` line of
  `client/Makefile`. The text and its pitfalls are in
  github.com/billsix/runClaudeInContainer
  `tasks/reference/build-time-bind-mounts-for-install-scripts.md`, "SELinux". Replace
  the Dockerfile comment that says "no relabel option". This repo goes first, as the
  test case.
- [ ] Check the launchers and `CRUSH_VENDOR_FLAGS` against the rules.
- [ ] `[HOST]`, enforcing: build the image, including the vendored offline build, and
  start a launcher session.

## Open questions

None.
