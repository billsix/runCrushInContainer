# Fold the one-shot launchers into the client Makefile, documented at its top

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-15 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/document-run-flags-in-readmes-and-examples.md` (do the flag
documentation first; this task moves where some of it lives)

## BLUF

The maintainer asked whether `client/runCrush-common.sh`, `client/runCrushNoInternet.sh`
and `client/runCrushWithInternet.sh` could be Makefile targets, documented at the top of
the Makefile. Done means the two one-command sessions start from `make` targets listed
in `make help` and the Makefile header, `tools/check_launchers.sh` still proves the same
seven cases, and the README shows the `make` form.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-15):** "Actually, as
  a second part, can't those scripts just be part of the Makefile, with them documented
  at the top?" ("those scripts" are the three above; the request called them
  `crush-session-*.sh`, a name no file has.)

- **What the launchers do:** `tasks/reference/client-network-modes-and-launchers.md`,
  "The launchers" and "Why each design choice". In order:

  1. `make image`.
  2. A fresh `mktemp -d`.
  3. A blocking `ssh -f -N -o ExitOnForwardFailure=yes` with a ControlMaster socket.
  4. A poll until the forwards are visible.
  5. `make shell` with `PROJECT=$PWD` and `NESTED_PODMAN` defaulting to 1.
  6. A trap that closes the tunnel (`ssh -O exit`) and removes the temp dir on every
     exit path, with exit codes 130/143/129 for INT/TERM/HUP.

- **The regression gate:** `tools/check_launchers.sh` shims `ssh` and `make` on `PATH`
  and runs seven cases, including SIGINT under `set -m` and the `NESTED_PODMAN=0`
  opt-out.

- **The rule on script language:** process and signal control (`trap`, job control, PATH
  shims) stays shell (github.com/billsix/runClaudeInContainer
  `tasks/reference/script-language-choice.md`).

- **Update (2026-12-23):** the maintainer described the scripts as the main way to run
  Crush, "instead of the makefile directly". Whether this task is still wanted is an
  open question in `tasks/run-scripts-list-common-launches.md`.

## Findings (2026-12-15)

Moving the logic itself into Make recipes is possible, but it fights Make in four
places:

- **Signals.** Make runs each recipe line in its own shell, unless `.ONESHELL` is set
  for the whole Makefile. A `trap` has to live in one shell that spans the tunnel and
  `make shell`, so the lifecycle would become one long recipe of escaped `$$` shell. On
  ctrl-C, make also signals the recipe and then prints its own error and deletes
  targets, which adds a second layer to the exit-code contract the gate tests.
- **The working directory.** The launchers run from the project directory
  (`PROJECT=$PWD`). A target in `client/Makefile` needs
  `make -C /path/to/client crush-offline MAC=… PROJECT=$PWD`, unless the user's shell
  already sits in `client/`.
- **Arguments.** `$1` (the Mac) and `$2` (the required extra podman flags) become
  variables (`MAC=`, `EXTRA_PODMAN_FLAGS=`). The "`$2` required" decision (2026-09-22)
  becomes a `$(error …)` when it is unset.
- **Testing.** `check_launchers.sh` shims `make` itself. If the lifecycle lives in the
  Makefile, the shim must instead stand in for `podman`, and the seven cases need
  rewriting.

The cheaper shape keeps the shell where the signal handling is, and gives Make the front
door:

- **Option A (recommended):** two thin targets, `make crush-no-internet MAC=…` and
  `make crush-with-internet MAC=…`, each one line that runs the existing script. They
  are documented in a block at the top of `client/Makefile` and in `make help`. The
  scripts stay (and `runCrush-common.sh` keeps the lifecycle), so `check_launchers.sh`
  is unchanged; it gains one case for the targets' argument passing.
- **Option B:** the whole lifecycle as a `.ONESHELL` recipe, with the scripts removed
  and the gate rewritten around a `podman` shim.

## Plan (Option A, once decided)

1. Add the two targets to `client/Makefile`. `MAC` is required, and so is
   `EXTRA_PODMAN_FLAGS`, as `$2` is today (an empty value is allowed). `PROJECT`
   defaults to the user's directory. `make -C client` changes `CURDIR` but leaves the
   inherited `PWD` environment variable alone, so `$(PWD)` is where the user ran make.
   Check this against how `client/Makefile` sets `PROJECT` today.
2. Write the header block at the top of `client/Makefile`: the two session targets,
   `shell`/`shell-exec`, and the flags they honour, pointing at the README's flag
   section.
3. Add a case to `tools/check_launchers.sh` for each target's argument passing, and run
   the gate.
4. Change the README's launcher section to the `make` form, keeping the script form as
   the equivalent.

## Open questions

1. Option A (thin targets that run the kept scripts) or Option B (the whole lifecycle in
   the Makefile, scripts removed)? Recommended: A.
2. Should runClaudeInContainer's `exampleRunClaude.sh` get the same treatment, as a
   documented `make` target that holds the maintainer's usual flags? Recommended: no; it
   holds machine-specific paths (`/mnt/sda1`), so it stays an example script.
