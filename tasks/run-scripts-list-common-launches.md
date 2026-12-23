# The run scripts: common launches to copy, in comments at the top of each

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-23 (William Emerison Six <billsix@gmail.com>)

**Depends on:** runClaudeInContainer `tasks/example-run-script-lists-common-launches.md`
(do that one first and follow its layout)

## BLUF

`client/runCrushNoInternet.sh` and `client/runCrushWithInternet.sh` are how the
maintainer starts Crush. Put the typical launches at the top of each, as complete
commented-out commands to copy, each with a line saying when to use it. Done means every
typical combination can be copied from the script it belongs to, and `CLAUDE.md` tells
agents to keep it that way.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-23):** after asking
  for commented-out variants in runClaudeInContainer's example script: "make a follow-up
  task in runCrushInContainer to do the same thing within runCrush, where we mainly run
  using those scripts instead of the makefile directly. So the comments should go in
  there. Then, somewhere in each of their reference docs, or ideally Claude.md, you
  should put in that these projects are configured via environment variables, and that
  the various permutations should be copied and pasted in comments either in an example
  run script, or at the top of each run script."
- **Read first:** `client/runCrush-common.sh` (the shared body), and
  `tasks/reference/client-network-modes-and-launchers.md`.
- **How a variable reaches the client.** The scripts run `make image`, then
  `make shell`, and both see the caller's environment, so
  `NESTED_PODMAN_STORE=tmpfs client/runCrushNoInternet.sh ...` works for every variable
  that `client/Makefile` sets with `?=`. Four are passed explicitly, so setting them in
  the environment does nothing: `PROJECT` (always the current directory),
  `LOCALHOST_ONLY` and `MUSE_SOCK_DIR` (the script's), and `EXTRA_PODMAN_FLAGS` (the
  second argument).
- **Related:**
  - `tasks/document-run-flags-in-readmes-and-examples.md` puts every variable in the
    README.
  - `tasks/launchers-as-make-targets.md` proposes `make` targets as the way in. This
    request goes the other way: the scripts are the way in (Open question 1).

## The launches to list

From `client/Makefile` on 2026-12-23.

| When | What to put before the script, or in its second argument | Which script |
| -- | -- | -- |
| the ordinary session | nothing; `""` | both |
| more directories | `"-v /host/data:/data:z"` | both |
| an extra environment variable | `"-e NAME=value"` | both |
| no podman inside | `NESTED_PODMAN=0` | both |
| nested builds in RAM | `NESTED_PODMAN_STORE=tmpfs NESTED_PODMAN_TMPFS_SIZE=16g` | both |
| the nested store on another disk | `NESTED_PODMAN_STORE_BASE=/path` | both |
| nothing reused from the host's images | `NESTED_PODMAN_HOST_IMAGESTORE=` (empty) | with internet: without a network, a nested build needs the host's images |
| an emulator in a nested container | `KVM=1` | both |
| a Gemini key kept somewhere else | `GEMINI_API_KEY_FILE=/path` | with internet only |
| Crush without its web tools | `PATCH_OUT_WEB_TOOLS=1` (rebuilds the image) | both |
| an offline rebuild | `CRUSH_VENDORED=1` (after `make vendor`) | no internet |
| Crush's context measurements | `CRUSH_CONTEXT_DEBUG=1` (rebuilds the image) | both |

A variable that changes the image has to be given on every launch, because each launch
runs `make image`: leaving it out next time builds the ordinary image again. Say so
beside those lines.

## Plan

1. Add the block to the top of both scripts, most used first, each script with only the
   launches that make sense for it. Every line is a complete command.
2. Move what is left of the header (what the script does, the arguments) below it.
3. Check each variable with `make -n -C client shell`, then run
   `bash tools/check_launchers.sh`. Keep the scripts' executable bits.
4. Add the rule to `CLAUDE.md`, "Conventions for changing this repo": the project is
   configured through environment variables, and a new or changed one gets its typical
   launches as commented-out commands at the top of each run script, in the same change.
5. Point `README.md`'s launcher section at the scripts' comments, keeping its shortest
   examples.

## Open questions

1. `tasks/launchers-as-make-targets.md` would make `make` targets the way in. Since you
   now say the scripts are, should that task be closed as not wanted? Recommended: yes.
2. The Mac side has no run script: the model server is started with
   `make serve MODEL=...`. Should this task also add an example script there, with a
   commented-out line for each model and tuning option? Recommended: yes, the same idea
   for the other half of the workflow.
