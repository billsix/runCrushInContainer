# The run scripts: common launches to copy, in comments at the top of each

**Status:** done 2026-12-23 (asked for by William Emerison Six <billsix@gmail.com>, the
same day)

**Priority:** 4

**Difficulty:** 3

## What was asked

The same as runClaudeInContainer
`tasks/archive/2026/12/23/example-run-script-lists-common-launches.md`, in the scripts
the maintainer starts Crush with, and a rule about it in `CLAUDE.md`.

## What was done

- `client/runCrushNoInternet.sh` and `client/runCrushWithInternet.sh` start with the
  launches to copy, each script with the ones that make sense for it. The launches that
  change the image are apart, with the warning that a launch without the variable builds
  the ordinary image again.
- `server/exampleServe.sh` is new: the Mac's `make serve` for each model, less or more
  context, speculative decoding, and fetching the files.
- `CLAUDE.md`, "Conventions for changing this repo", has the rule. `README.md` points at
  the scripts.

## Decisions

- **The scripts are the way in** (William Emerison Six <billsix@gmail.com>, 2026-12-23),
  so `launchers-as-make-targets` was closed as not wanted and archived beside this.
- `PROJECT`, `LOCALHOST_ONLY`, `MUSE_SOCK_DIR` and the extra podman flags are passed by
  the scripts themselves, so an environment variable of those names does nothing; the
  scripts say so.

## Verification

Every `make` line of `exampleServe.sh` and every variable shown in the client scripts
passed `make -n`; shellcheck is clean; `tools/check_launchers.sh` passes all its cases.
Nothing was run on a Mac.
