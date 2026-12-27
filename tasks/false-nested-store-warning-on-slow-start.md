# The nested-store warning at shell start is false when the first `podman info` is slow

**Status:** in progress

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-27 (William Emerison Six <billsix@gmail.com>)

**Sibling:** github.com/billsix/runClaudeInContainer
`tasks/false-nested-store-warning-on-slow-start.md` (the same check, the same fault; the
incident was observed there)

## BLUF

`client/entrypoint/shell.sh` warns "podman is not using it (additional stores: unknown)"
when its `podman info` call does not answer within 10 seconds, although podman is using
the host image store. Done means a slow or failed `podman info` prints a message that
says so, the "not using it" warning appears only when podman answered and the store is
absent from the answer, and `README.md` no longer tells the reader to rebuild the image
for the slow case.

## Context (read first)

- The check: `client/entrypoint/shell.sh`, the block that begins with the comment
  "Nested podman: warn when the host image store is mounted". It runs
  `timeout 10 podman info --format '{{json .Store.GraphOptions.additionalImageStores}}' 2>/dev/null || true`
  and warns unless the output contains `"/var/lib/shared-images"`. Empty output is
  printed as `unknown`.
- The block after it (native overlay diff) runs a second `podman info` under the same
  10-second timeout and has the same weakness: empty output prints "no native overlay
  diff (unknown)".
- What the warning was written for: `tasks/reference/nested-podman-design.md`, "Which
  storage config the nested podman reads" (a vendor drop-in overriding the storage
  config). That case prints `null` or another list, never `unknown`.
- `README.md` (the `>`-note sentence that begins "If the shell prints a
  `[nested podman]` warning at start") tells the reader to rebuild the image. That
  advice is wrong for a timeout.
- The fault has not been observed in this repository. It is inferred from the code,
  which is the same as runClaudeInContainer's.

## The incident (2026-12-27, in runClaudeInContainer)

The maintainer started that sandbox with:

```
make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE=/home/wsix/.local/share/containers/storage EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=1
```

The shell printed:

```
[nested podman] The host image store is mounted at /var/lib/shared-images,
  but podman is not using it (additional stores: unknown).
  Nested builds will not reuse host images. See ~/.claude/reference/nested-podman-design.md.
```

Measured from inside that session:

- The same `podman info` command returned `["/var/lib/shared-images"]` in 0.1 s, and
  `podman info` reported 979 images. The store was in use.
- PID 1 started at 14:36:54. `/var/lib/containers/storage/db.sql` was created at
  14:36:55 (the first podman call began). The `overlay-images`, `overlay-layers` and
  `overlay-containers` directories were created at 14:37:13, 18 seconds later. The
  10-second timeout fell inside that window, so the first call was killed with no
  output.
- The second check printed nothing, so its `podman info` answered `true` in time.

Likely causes of the slow first call, not separated (that needs a cold page cache):

- `NESTED_PODMAN_STORE_BASE` put the inner store on `/dev/sda1`, a rotational disk
  (`/sys/block/sda/queue/rotational` is 1) that was 84% full; the first call creates a
  fresh store there.
- The first call reads the host store's metadata cold: `overlay-images/images.json` is
  1.2 MB, `overlay-layers/layers.json` 347 KB, and `overlay/` holds 918 entries.

`client/Makefile` has the same `NESTED_PODMAN_STORE_BASE` variable (default
`$(HOME)/.cache`), so the same launch choice is available here.

## Plan

1. In `client/entrypoint/shell.sh`, tell the three results apart: podman answered and
   lists the store (silent); podman answered without it (the present warning, with the
   list); podman gave no answer (a different message: "podman info did not answer within
   N s; the store check was skipped", with the exit status, 124 for a timeout).
2. Apply the same split to the native-overlay-diff check.
3. Correct the `README.md` note, and add the timeout case to
   `tasks/reference/nested-podman-design.md`.
4. Verify: a client launch with the inner store on a rotational disk prints the new
   message or nothing, never "not using it"; a launch with the storage drop-in removed
   still prints the "not using it" warning.
5. Keep the wording the same as runClaudeInContainer's (its sibling task), apart from
   the reference-doc path in the message.

## Decisions

- **The timeout stays at 10 seconds and there is no warm-up call** (William Emerison Six
  <billsix@gmail.com>, 2026-12-27). The question was whether, besides the separate
  message for "no answer", the check should also raise the timeout or run one untimed
  `podman info` first. Either makes every shell start on a slow disk wait for podman,
  and the separate message already removes the false statement.
