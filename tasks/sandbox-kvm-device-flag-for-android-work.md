# Sandbox launch flag for Android work: pass `/dev/kvm` into the sandbox

**Status:** verified for runClaudeInContainer 2026-12-02 (its copy is archived there as
`tasks/archive/2026/12/02/sandbox-kvm-device-flag-for-android-work.md`); **owed here:**
one Crush client launch with the flag (step 1 and 2 of "Still owed", run under
`make -C client shell NESTED_PODMAN=1 KVM=1`). The mirrored copies differ from
2026-12-02 on: the runClaudeInContainer one is a done-record.

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>)

**Mirrored:** this task is kept byte-identical in
github.com/billsix/runClaudeInContainer and github.com/billsix/runCrushInContainer
(`tasks/`, same file name); change both together.

**Requested by:** the Android port of github.com/billsix/hanoi, tasks
`android-emulator-and-instrumented-tests.md` (blocked on this) and
`android-port-in-kotlin-built-like-the-fossify-apps.md` (its `make local-deploy`).

## BLUF

A project that builds an Android app wants to run the Android emulator inside its build
container, nested in the sandbox. Without hardware virtualisation the emulator is too
slow to use, and the sandbox is not given `/dev/kvm` today (checked 2026-11-30 in a
`NESTED_PODMAN=1` session: the CPU has the virtualisation flags, the device node is
absent). Add a launch flag, off by default, that passes `/dev/kvm` into the sandbox and
tells the session it is there. Done = with the flag, `ls -l /dev/kvm` works inside the
sandbox and inside a nested container given `--device /dev/kvm`, and a KVM-accelerated
guest starts; without the flag nothing changes; both sandboxes carry the same change and
the same docs.

## Context

- Where the launch flags live: `Makefile` in runClaudeInContainer and `client/Makefile`
  in runCrushInContainer. Both build `NESTED_PODMAN_FLAGS` (`--device /dev/fuse`,
  `--device /dev/net/tun`, the capabilities and the store flags) under
  `ifeq ($(NESTED_PODMAN),1)` and export `NESTED_PODMAN=1` into the session. Design and
  history: `tasks/reference/nested-podman-design.md`,
  `tasks/reference/nested-run-and-gates.md`.
- The convention to follow: a host launch flag adds the device and sets an environment
  variable in the session; a project Makefile keys an optional `--device` off the node
  existing (the way hanoi's `python/Makefile` sets `DRI_DEVICE` from `/dev/dri`).
  `NESTED_PODMAN=1` stays a host-only flag and is never passed on a downstream command.
- `/dev/kvm` is mode 0660, group `kvm`, on Fedora. The Makefiles already carry the host
  user's supplementary groups for other 0660 device nodes; confirm that covers `kvm`,
  and that the host user is in that group.
- KVM is useful only together with nesting (the emulator runs in a project's container),
  so the new flag can require `NESTED_PODMAN=1` and say so when it is given alone.
- **USB, for installing an app on a real device.** `adb` reaches a device either over
  USB, which needs `/dev/bus/usb` in the sandbox and in the nested container (and the
  device re-enumerates when it switches modes, so the whole bus directory is mounted,
  not one node), or over the network with Android's wireless debugging (`adb pair`,
  `adb connect`), which needs no device node, only that the nested container can reach
  the device's address on the LAN. Wireless debugging was chosen (decision 2), so this
  task adds no USB flag.
- The capability map `tasks/reference/sandbox-capability-map.md` says what the sandbox
  can do; it gains an entry either way. That doc exists in runClaudeInContainer only
  (checked 2026-11-30).

## Done so far (2026-11-30, in an unattended batch)

- `KVM=1` in both Makefiles (`Makefile` in runClaudeInContainer, `client/Makefile` in
  runCrushInContainer): adds `--device /dev/kvm`, `--group-add keep-groups` (once: the
  runClaudeInContainer Makefile already adds it for game controllers) and
  `-e SANDBOX_KVM=1` to the `shell` / `shell-exec` run line. It stops with a message
  when `NESTED_PODMAN` is not 1, and when the host has no `/dev/kvm`.
- Checked by `make -n` inside a sandbox, which has no `/dev/kvm`: both stop messages
  fire, and without the flag the run line is unchanged. **The success path was never
  executed**: the flags it adds have not been seen on a real command line, and no guest
  has been started.
- Docs: a row in each repository's `tasks/reference/nested-podman-design.md`, a line in
  each `README.md`, and an entry in runClaudeInContainer's
  `tasks/reference/sandbox-capability-map.md`, each saying the flag is unverified.

## Still owed (the maintainer, on the host, then an agent in the relaunched sandbox)

1. `[HOST] make shell NESTED_PODMAN=1 KVM=1` (and
   `make -C client shell NESTED_PODMAN=1 KVM=1 PROJECT=…` for Crush). If podman rejects
   the group flag, check that the host user is in the `kvm` group.
2. In the sandbox: `ls -l /dev/kvm` shows the node and it is writable;
   `echo $SANDBOX_KVM` prints 1.
3. A nested container given `--device /dev/kvm` sees the node, and a KVM guest starts.
4. Plan step 2 below (a nested container reaching a device on the LAN for `adb`).
5. Remove the "not yet verified" notes from the three docs, rewrite this task as a
   done-record and archive it in both repositories; then recheck
   github.com/billsix/hanoi `tasks/android-emulator-and-instrumented-tests.md`, which is
   blocked on this.

## Plan

1. A launch flag `KVM=1` in both Makefiles: adds `--device /dev/kvm` and
   `-e SANDBOX_KVM=1`, fails with a one-line message if the host has no `/dev/kvm` or
   `NESTED_PODMAN` is not 1.
2. Confirm that a nested container can reach a device on the LAN for `adb pair` and
   `adb connect` (the default bridged network should allow it); if it cannot, record
   what is needed.
3. Verify in a relaunched sandbox (the relaunch is the maintainer's): the node is
   present and writable; a nested container given `--device /dev/kvm` sees it; a small
   KVM guest boots (for example `qemu-system-x86_64 -accel kvm` to a prompt, or the
   Android emulator once hanoi's image has it).
4. Docs, in both repositories: the Makefile header comment, `README.md` (one line per
   flag), `tasks/reference/sandbox-capability-map.md` (runClaudeInContainer only),
   `tasks/reference/nested-podman-design.md`, and a line in the shared conventions'
   "Running projects in a nested container" section if a project needs to know the
   variable name.
5. Mirror: apply the same change to the other sandbox and confirm the mirrored docs are
   byte-identical.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every
option that was on the table.

1. **May the sandbox be started with `/dev/kvm`?**
   - Yes, behind a launch flag that is off by default, mirrored in both sandboxes.
     **Chosen.**
   - No, with the emulator run on the host only. Kept as the fallback.
2. **How does the sandbox reach a real Android device for `make local-deploy`?**
   - (a) Wireless debugging only: `adb pair` and `adb connect` over the LAN, no new
     device flag. **Chosen** to start: nothing to pass through, and it works the same
     nested.
   - (b) Also an `ANDROID_USB=1` flag mounting `/dev/bus/usb`, for a cable. Not done
     now; add it in a new task if wireless debugging proves unreliable.
   - (c) Both from the start. Rejected.
