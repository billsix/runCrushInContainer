# Standardize the project container-template (mounts, shell.sh, shell-exec)

**Status:** proposed — needs go-ahead. Sibling of the same-named task in runClaudeInContainer.
William Emerison Six <billsix@gmail.com>, 2026-08-29.

**Priority:** 5

**Difficulty:** 5

## BLUF

Adopt in this repo the same container-template standard (one bind-mounted `shell.sh` path, `REPO_MOUNT`,
whole-repo mount by default, shared `SHELL_RUN_FLAGS`, `PODMAN_RUN_FLAGS`, a decided prereq policy) that
the runClaudeInContainer sibling task defines. "Done" = the three Plan boxes below are checked: the
conformance checklist is in this repo's `CLAUDE.md`, applied to `client/`, and kept in sync with the sibling.

## Context

Read first: `runClaudeInContainer/tasks/standardize-project-container-template.md` (the canonical analysis
and standard). Current state: the decisions are settled and the client's `shell.sh` is already bind-mounted;
the conformance checklist has not been written into this repo's docs.

### Why

runCrushInContainer, like runClaudeInContainer, is a **metaproject that defines how projects are
structured** (the Fedora + Podman container-per-project template). The `make shell-exec` fan-out across
~45 projects (tracked in `runClaudeInContainer/tasks/fan-out-shell-exec-to-projects.md`) exposed that
the template has drifted in accidental ways — `shell.sh` mount path, whole-vs-selective mount, baked-vs-
bind-mounted launcher, `REPO_MOUNT` naming, prereq policy, X11 flag var name. Each divergence turned a
mechanical cross-cutting edit into a per-project judgment call.

The maintainer's instruction (2026-08-29): where projects aren't done in a standard way (e.g. texExpToPng's
selective mount), **formalize a standard in the nested CLAUDE.md** for the projects these meta-repos
manage — in **both** runClaudeInContainer and runCrushInContainer.

## Related, settled 2026-11-27: install scripts are bind-mounted at build

The contract now says a build-only install script is bind-mounted into the `RUN` that executes it,
not `COPY`'d (github.com/billsix/runClaudeInContainer
`tasks/reference/build-time-bind-mounts-for-install-scripts.md`). Each project has its own
`tasks/install-scripts-bind-mount-at-build.md`; that item is not part of the standard below.

## The proposed standard

The full divergence table + the proposed standard (one `shell.sh` path, always bind-mounted; mandatory
`REPO_MOUNT`; whole-repo mount as default with selective as a documented exception; shared
`SHELL_RUN_FLAGS`; `PODMAN_RUN_FLAGS` everywhere; `set -e` + `exec bash "$@"`; a decided prereq policy;
one X11 var name) lives in **`runClaudeInContainer/tasks/standardize-project-container-template.md`** —
adopt the SAME standard here so the two meta-repos agree.

## Plan (runCrushInContainer side)

- [ ] Adopt the agreed standard (decided in the runClaudeInContainer sibling) in **this** repo's
      contract doc / **nested CLAUDE.md** (`CLAUDE.md` here documents the two-part client/server layout
      and the "Conventions for changing this repo" section — the standard's conformance checklist
      belongs alongside it).
- [ ] Apply it to the projects **this** repo manages — notably `client/` (the Crush client image) and
      this repo's own `shell` target when `shell-exec` is ported here (see the fan-out's runCrush phase).
- [ ] Keep the two meta-repos' contract docs in sync (a divergence between them is itself the drift this
      task fights).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-08-29)

Resolved in the sibling task, apply in both:
1. **Whole-repo mount = the default** (selective = documented exception). ✅
2. **`shell-exec` depends on `image`, never `format`** (no source-mutating prereq on a runner). ✅
   (Applied across the fleet on 2026-08-29.)
   **Superseded in part (William Emerison Six <billsix@gmail.com>, 2026-12-01):** "never `format`" stands; the `image`
   prerequisite does not. `shell-exec` has no prerequisite and tests that the image exists (the rule:
   github.com/billsix/dotfiles `.ai-coding-conventions.personal.template.md`). This repository's
   `client/Makefile` `shell-exec` has had no `image` prerequisite since the nested-podman decoupling
   (`tasks/reference/nested-podman-vs-image-content.md`), and has no image-exists test yet; adding it
   is part of github.com/billsix/runClaudeInContainer
   `tasks/shell-exec-checks-image-exists-across-projects.md`.
3. **Outliers get standardized INTO the template, not excluded** — done for `graphicalcontainer`.

**Done 2026-08-29:** the client's `shell.sh` is now **bind-mounted** (`-v ./entrypoint/shell.sh:/shell.sh:Z`
in `client/Makefile`'s `SHELL_RUN_FLAGS`) — so a `shell.sh` edit is live without a 22 GB rebuild; the
Dockerfile `COPY … /shell.sh` stays as the baked fallback. The maintainer's reasoning: this is the tool you
actively develop, so live launcher edits matter here (unlike a dead project). The `CLAUDE.md`
framing/shell-exec notes are also updated. The decisions are settled; the three Plan boxes above are still unchecked because this repo has not yet written the conformance checklist into its own docs (noted 2026-09-10).

## Cross-links

- `runClaudeInContainer/tasks/standardize-project-container-template.md` — the canonical analysis + standard.
- `runClaudeInContainer/tasks/fan-out-shell-exec-to-projects.md` — the fan-out + full kinks log.
- This repo's `CLAUDE.md` "Conventions for changing this repo" — where the conformance checklist lands here.
