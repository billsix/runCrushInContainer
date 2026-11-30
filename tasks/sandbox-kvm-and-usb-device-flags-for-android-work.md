# Sandbox launch flags for Android work: pass `/dev/kvm` (and optionally USB) into the sandbox

**Status:** proposed — needs go-ahead (open question below)
**Priority:** 5
**Difficulty:** 3
**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>)
**Mirrored:** this task is kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer (`tasks/`, same file name); change both together.
**Requested by:** the Android port of github.com/billsix/hanoi, tasks
`android-emulator-and-instrumented-tests.md` (blocked on this) and
`android-port-in-kotlin-built-like-the-fossify-apps.md` (its `make local-deploy`).

## BLUF

A project that builds an Android app wants to run the Android emulator inside its build container, nested
in the sandbox. Without hardware virtualisation the emulator is too slow to use, and the sandbox is not
given `/dev/kvm` today (checked 2026-11-30 in a `NESTED_PODMAN=1` session: the CPU has the virtualisation
flags, the device node is absent). Add a launch flag, off by default, that passes `/dev/kvm` into the
sandbox and tells the session it is there. Done = with the flag, `ls -l /dev/kvm` works inside the
sandbox and inside a nested container given `--device /dev/kvm`, and a KVM-accelerated guest starts;
without the flag nothing changes; both sandboxes carry the same change and the same docs.

## Context

- Where the launch flags live: `Makefile` in runClaudeInContainer and `client/Makefile` in
  runCrushInContainer. Both build `NESTED_PODMAN_FLAGS` (`--device /dev/fuse`, `--device /dev/net/tun`,
  the capabilities and the store flags) under `ifeq ($(NESTED_PODMAN),1)` and export
  `NESTED_PODMAN=1` into the session. Design and history: `tasks/reference/nested-podman-design.md`,
  `tasks/reference/nested-run-and-gates.md`.
- The convention to follow: a host launch flag adds the device and sets an environment variable in the
  session; a project Makefile keys an optional `--device` off the node existing (the way hanoi's
  `python/Makefile` sets `DRI_DEVICE` from `/dev/dri`). `NESTED_PODMAN=1` stays a host-only flag and is
  never passed on a downstream command.
- `/dev/kvm` is mode 0660, group `kvm`, on Fedora. The Makefiles already carry the host user's
  supplementary groups for other 0660 device nodes; confirm that covers `kvm`, and that the host user is
  in that group.
- KVM is useful only together with nesting (the emulator runs in a project's container), so the new flag
  can require `NESTED_PODMAN=1` and say so when it is given alone.
- **USB, for installing an app on a real device.** `adb` reaches a device either over USB, which needs
  `/dev/bus/usb` in the sandbox and in the nested container (and the device re-enumerates when it switches
  modes, so the whole bus directory is mounted, not one node), or over the network with Android's
  wireless debugging (`adb pair`, `adb connect`), which needs no device node, only that the nested
  container can reach the device's address on the LAN. See the open question.
- The capability map `tasks/reference/sandbox-capability-map.md` says what the sandbox can do; it gains
  an entry either way. That doc exists in runClaudeInContainer only (checked 2026-11-30).

## Plan

1. A launch flag `KVM=1` in both Makefiles: adds `--device /dev/kvm` and `-e SANDBOX_KVM=1`, fails with a
   one-line message if the host has no `/dev/kvm` or `NESTED_PODMAN` is not 1.
2. Per the open question, a second flag `ANDROID_USB=1` mounting `/dev/bus/usb`.
3. Verify in a relaunched sandbox (the relaunch is the maintainer's): the node is present and writable; a
   nested container given `--device /dev/kvm` sees it; a small KVM guest boots (for example
   `qemu-system-x86_64 -accel kvm` to a prompt, or the Android emulator once hanoi's image has it).
4. Docs, in both repositories: the Makefile header comment, `README.md` (one line per flag),
   `tasks/reference/sandbox-capability-map.md` (runClaudeInContainer only),
   `tasks/reference/nested-podman-design.md`, and a line in
   the shared conventions' "Running projects in a nested container" section if a project needs to know
   the variable name.
5. Mirror: apply the same change to the other sandbox and confirm the mirrored docs are byte-identical.

## Open questions

1. **How should the sandbox reach a real Android device for `make local-deploy`?** (a) Wireless debugging
   only: no new device flag, `adb pair` and `adb connect` over the LAN (recommended to start: nothing to
   pass through, and it works the same nested); (b) also an `ANDROID_USB=1` flag mounting `/dev/bus/usb`,
   for a cable; or (c) both from the start.
