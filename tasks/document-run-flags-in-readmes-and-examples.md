# Document the run flags (NESTED_PODMAN and the rest) in the READMEs and every example

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/document-run-flags-in-readmes-and-examples.md`; keep the two in step.

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-12-15 (William Emerison Six <billsix@gmail.com>)

## BLUF

Find every knob that changes how runClaudeInContainer and runCrushInContainer are built
or launched: `NESTED_PODMAN` and its store variables, `LOCALHOST_ONLY`, `KVM`,
`EXTRA_PODMAN_FLAGS`, the credential guards and the rest. Make sure each one is
documented where a user looks: the README, the example run scripts and the launchers'
usage text, not only the Makefile comments and the reference docs. Done means every
user-facing variable has one README line (what it does, its default, an example), every
example command uses only documented variables, and a check fails when a new variable is
added without one.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-15):** "find out in
  runClaudeinContainer, and runCrushInContainer, how NESTED_PODMAN type flags are
  defined and used, and make sure that and other relevant options are documented, not
  just in the documents, but in the READMEs as appropriate, and all of the examples that
  show how to run the respective projects. For example, crush-session-common.sh
  crush-session-no-internet.sh crush-session-with-full-internet.sh."

- **The scripts named in the request** are runCrushInContainer's
  `client/runCrush-common.sh`, `client/runCrushNoInternet.sh` and
  `client/runCrushWithInternet.sh`. No file named `crush-session-*` exists in either
  repository or in github.com/billsix/dotfiles (searched 2026-12-15). runClaude's
  equivalent example is `exampleRunClaude.sh`.

- **Folding those scripts into the Makefile** is a separate task, in runCrushInContainer
  only: `tasks/launchers-as-make-targets.md`. Do this one first; whatever that task
  decides, the flags keep the same names.

- **Mirror:** this task is mirrored in runCrushInContainer `tasks/`; work on both
  repositories from this copy.

- **Update (2026-12-23):** the example scripts are done (step 3's examples):
  `exampleRunClaude.sh`, and runCrushInContainer's two run scripts and
  `server/exampleServe.sh`, list the typical launches. The README tables, `make help`
  and the check remain. `launchers-as-make-targets` was closed as not wanted.

## Findings (2026-12-15)

### How NESTED_PODMAN is defined and used

- **runClaudeInContainer:**
  - `Makefile` sets `NESTED_PODMAN ?= 0`. At `1` it adds the nested-podman flags to the
    `shell` targets (`/dev/fuse`, capabilities, the inner store from
    `NESTED_PODMAN_STORE` = `dir` or `tmpfs`, `NESTED_PODMAN_STORE_BASE`,
    `NESTED_PODMAN_TMPFS_SIZE`) and mounts `NESTED_PODMAN_HOST_IMAGESTORE` read-only
    when that directory exists.
  - `entrypoint/shell.sh` reads `NESTED_PODMAN` to configure the inner podman and to
    warn when the host image store is not visible.
  - Inside the sandbox the variable is exported, so a project Makefile's
    `PODMAN_RUN_FLAGS` adds `--cgroups=disabled` without anyone passing it.
  - Image content is a separate flag: `MINIMAL_IMAGE` (shared reference doc
    `tasks/reference/minimal-nested-images.md`).
- **runCrushInContainer:**
  - `client/Makefile` defines the same five `NESTED_PODMAN*` variables.
  - The launchers default `NESTED_PODMAN` to `1` (`client/runCrush-common.sh`), while a
    bare `make shell` defaults to `0`. Users need to see that difference.
  - `tools/check_launchers.sh` case 7 tests the `NESTED_PODMAN=0` opt-out.
  - Why run capability and image content are separate:
    `tasks/reference/nested-podman-vs-image-content.md` there.

### Variables the root README never mentions

Found by listing every `VAR ?=` and `VAR =` in each repository's Makefiles and grepping
the root `README.md` for each name. Some are internal and need no README line; sorting
them is part of the work.

- **runClaudeInContainer** (12): `CONTAINER_CMD`, `CONTAINER_NAME`, `FILES_TO_MOUNT`,
  `NO_PUSH_CREDENTIALS`, `NO_SIGNING_KEYS`, `PROJECT_DIR`, `REPO_MOUNT`,
  `REQUIRE_IMAGE`, `SHELL_EXEC_ARGS`, `USE_CONTROLLER`, `WAYLAND_FLAGS_FOR_CONTAINER`,
  `X_FLAGS_FOR_CONTAINER`. `exampleRunClaude.sh` uses `USE_CONTROLLER` and
  `EXTRA_PODMAN_FLAGS`, but its header documents only the `NESTED_PODMAN*` five.

- **runCrushInContainer** (38), among them:

  - all twelve `PATCH_OUT_<X>` flags and `CRUSH_LSP_ASYNC`;
  - `LLAMACPP_TAG`/`LLAMACPP_REPO`/`LLAMACPP_DIR`, `ELAN_VERSION`/`LEAN_TOOLCHAIN`, and
    `MODEL_DIR`, `DRAFT_N_MAX`, `EXTRA_MOUNTS`;
  - `NO_PUSH_CREDENTIALS`/`NO_SIGNING_KEYS`, `REQUIRE_IMAGE`, `SHELL_EXEC_ARGS`.

  Several are documented in `tasks/reference/architecture.md` or
  `tasks/reference/dependency-network-audit.md`, but not where a user starts.

## Plan

1. For each repository, list every variable from the Makefiles and the launchers' env
   reads (`${VAR:-…}`), and mark each as user-facing or internal. Save the discovery
   command as `tasks/adhoc/document-run-flags-in-readmes-and-examples/discover.sh`.
2. Write a "Flags" section in each root README: one line per user-facing variable, with
   its default and a one-line example, and a link to the reference doc for detail
   (commands-forward README rule). Mark host-only and sandbox-only flags.
3. Bring every example up to date: `exampleRunClaude.sh`'s header, the launchers' usage
   text, and the README's command blocks. Each example names only documented variables
   and says which machine it runs on.
4. Make `make help` print the user-facing variables with their defaults: a
   `## VAR:`-style comment convention next to each `?=`, read by the help target.
5. Add a check, `tools/check_documented_flags.sh` in each repository: every `?=`
   variable not on an explicit internal list appears in the README. Wire it into
   `make format` or the check targets only with the maintainer's yes.
6. Mirror any shared result into the personal template's conformance list in
   github.com/billsix/dotfiles, if the maintainer wants the same rule for every project
   (Open question 2).

## Open questions

1. Should README flag documentation be one table per repository, or grouped by task
   (launch, nested podman, network, image build, egress patches)? Recommended: grouped,
   with the egress patch flags as a single table that links to the audit.
2. Should "every user-facing Makefile variable is in the README" become a template rule
   for all projects, with the check vendored like `ci_local.py`? Recommended: decide
   after the two pilots here.
