# Show the release-on-a-tag workflow: container image, documentation, other files

**Status:** blocked

**Blocked on:** the first tag-triggered release of programmingFromTheGroundUp succeeding
(image on ghcr.io, PDF/EPUB/HTML on its GitHub Release).

**Recheck:** ask the maintainer, or read
`https://api.github.com/repos/billsix/<repo>/actions/runs?event=push` for
programmingFromTheGroundUp's GitHub repository (its name is not confirmed: the local
checkout has no `github` remote). Cleared when the release run for the first `v*` tag
reports `"conclusion": "success"` and the Release carries the three files.

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-21 (William Emerison Six <billsix@gmail.com>)

## BLUF

The maintainer wants this repository to show, as a convention other projects copy, how
a project releases its work products on a version tag: push the container image to the
GitHub container registry and attach built files (a book's PDF, EPUB and HTML, or other
outputs) to a GitHub Release. Done means a reference doc describing the pattern, with
the tested workflow and `make` targets as its example, and a pointer from the
conventions that projects follow.

## Context

- The worked example is programmingFromTheGroundUp's
  `tasks/archive/2026/12/21/release-on-tag.md` (branch `release-on-tag`):
  `.github/workflows/release.yml` wraps `make release-artifacts` (files into `dist/`)
  and `make image-push` (tag and push `:<tag>` and `:latest`); only the registry login
  and `softprops/action-gh-release` are YAML. Its prerequisites are the general lessons:
  batch targets without `-it`, no interactive step in a build (its `docs/Makefile` ran
  `aspell check`), and an image that bakes its source so a pulled image runs.
- An earlier, untested instance of the same pattern:
  github.com/billsix/Programming3DComputerGraphics `.github/workflows/release.yml` and
  its `tasks/github-actions-release-ci.md`.
- `make ci-local` already skips `release.yml` (github.com/billsix/runClaudeInContainer
  `tasks/reference/git-workflow-conventions.md`).
- Pushing stays the maintainer's: the agent stages the workflow and targets; the
  maintainer pushes the tag from the host.

## Plan

1. Wait for the first real run; record what it needed (fixes, package visibility on
   ghcr.io, runner disk space).
2. The reference doc is written first in github.com/billsix/runClaudeInContainer (its
   `tasks/release-on-tag-workflow.md`); here, copy it into the client's baked
   references (`client/entrypoint/dotfiles/.config/crush/reference/`) as the other
   shared docs are, so a Crush session sees it. Its content: the `make` targets, the workflow, the
   permissions block, what is GitHub-only, how to test locally (`make
   release-artifacts RELEASE_VERSION=v0.0.0-test < /dev/null`), and the first-run
   checklist.
3. Point at it from the client's baked `CLAUDE.md`, as runClaudeInContainer's
   `CLAUDE.md` does.
