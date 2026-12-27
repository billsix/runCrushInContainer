# The nested-store warning at shell start was false when the first `podman info` was slow

**Created:** 2026-12-27 (William Emerison Six <billsix@gmail.com>)

**Completed:** 2026-12-27

**Sibling:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/27/false-nested-store-warning-on-slow-start.md` (the same check,
the same change; the incident was observed there)

## Summary

`client/entrypoint/shell.sh` warned "podman is not using it (additional stores:
unknown)" when its `podman info` call did not answer within 10 seconds, whether or not
podman was using the host image store. The check now has three results: silent when
podman lists the store, the "not using it" warning when podman answers without it, and a
separate "gave no answer" message (with the exit status) when podman is stopped by the
timeout or fails. The native-overlay-diff check after it was split the same way. The
durable description is in `tasks/reference/nested-podman-design.md` ("Which storage
config the nested podman reads", the paragraph "The check has three results").

The fault was never observed in this repository. It was inferred from the code, which
was the same as runClaudeInContainer's.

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
  output, and the old check printed empty output as `unknown`.
- The second check printed nothing, so its `podman info` answered `true` in time.

Likely causes of the slow first call, not separated (that needs a cold page cache):

- `NESTED_PODMAN_STORE_BASE` put the inner store on `/dev/sda1`, a rotational disk
  (`/sys/block/sda/queue/rotational` is 1) that was 84% full; the first call creates a
  fresh store there.
- The first call reads the host store's metadata cold: `overlay-images/images.json` is
  1.2 MB, `overlay-layers/layers.json` 347 KB, and `overlay/` holds 918 entries.

`client/Makefile` has the same `NESTED_PODMAN_STORE_BASE` variable (default
`$(HOME)/.cache`), so the same launch choice is available here.

## Decisions

- **The timeout stayed at 10 seconds and no warm-up call was added** (William Emerison
  Six <billsix@gmail.com>, 2026-12-27). The question was whether, besides the separate
  message for "no answer", the check should also raise the timeout or run one untimed
  `podman info` first. Either makes every shell start on a slow disk wait for podman,
  and the separate message already removes the false statement.
- **A failed `podman info` (a status other than 0 or 124) gets the "no answer" message
  too**, since it says as little about the store as a timeout does. The message prints
  the status.
- **When podman answers with an empty value**, the warnings print `none` (stores) and
  `no value` (native overlay diff) in place of `unknown`, which now cannot mean a
  timeout.
- **The wording matches runClaudeInContainer's**, apart from the reference-document path
  and the rebuild command in the two older warnings.

## What changed

- `client/entrypoint/shell.sh`: both checks capture the exit status of
  `timeout 10 podman info` and dispatch on status and output in a `case` with a default
  branch.
- `README.md`: the nested-podman note tells the two messages apart, and says the "no
  answer" one needs no rebuild.
- `tasks/reference/nested-podman-design.md`: the paragraph "The check has three
  results".

`client/entrypoint/shell.sh` is bind-mounted over the image's copy by `make shell`, so
the change is live at the next launch with no `make image`.

## Verification

`tasks/adhoc/false-nested-store-warning-on-slow-start/try_shell.sh client/entrypoint/shell.sh`
(removed in the archive commit) ran the script's interactive path four times inside the
runClaudeInContainer sandbox, with `/var/lib/shared-images` mounted:

- the real podman: no `[nested podman]` message;
- a stand-in podman that sleeps 30 s: both "gave no answer" messages, status 124;
- a stand-in that answers `null` and `false`: both original warnings;
- a stand-in that exits 125: both "gave no answer" messages, status 125.

`shfmt -d -i 4` and `mdformat --check` were clean on the changed files.

Not verified: a launch of the client container itself, with the inner store on a
rotational disk. The expected result there is the "gave no answer" message or nothing.
