# Show the release-on-a-tag workflow: container image, documentation, other files

**Status:** proposed — needs go-ahead (unblocked 2026-12-21: the first release run
passed)

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-21 (William Emerison Six <billsix@gmail.com>)

## BLUF

The maintainer wants this repository to show, as a convention other projects copy, how a
project releases its work products on a version tag: push the container image to the
GitHub container registry and attach built files (a book's PDF, EPUB and HTML, or other
outputs) to a GitHub Release. Done means a reference doc describing the pattern, with
the tested workflow and `make` targets as its example, and a pointer from the
conventions that projects follow.

## Context

- The worked example is programmingFromTheGroundUp's
  `tasks/archive/2026/12/21/release-on-tag.md` (branch `release-on-tag`):
  `.github/workflows/release.yml` wraps `make release-artifacts` (files into
  `output/release/`) and `make image-push` (tag and push `:<tag>` and `:latest`); only
  the registry login and `softprops/action-gh-release` are YAML. Its prerequisites are
  the general lessons: batch targets without `-it`, no interactive step in a build (its
  `docs/Makefile` ran `aspell check`), and an image that bakes its source so a pulled
  image runs.
- An earlier, untested instance of the same pattern:
  github.com/billsix/Programming3DComputerGraphics `.github/workflows/release.yml` and
  its `tasks/github-actions-release-ci.md`.
- `make ci-local` already skips `release.yml` (github.com/billsix/runClaudeInContainer
  `tasks/reference/git-workflow-conventions.md`).
- Pushing stays the maintainer's: the agent stages the workflow and targets; the
  maintainer pushes the tag from the host.

## First run (2026-12-21)

- github.com/billsix/programmingFromTheGroundUp tag `v0.0.1`: run 50794710654 passed
  every step (build, `podman login`, image push, Release). The Release
  (`/releases/tag/v0.0.1`) carries the PDF (0.90 MB), EPUB (0.85 MB) and HTML zip (1.18
  MB). No fix was needed; the image went to ghcr.io (a new package starts private; its
  visibility is the maintainer's setting).
- The first push of the tag started no run: GitHub creates no event for any tag when one
  push sends more than three tags, and the repo carries seven upstream tags. Deleting
  the remote tag and pushing it alone started the run. The doc should say: push the
  release tag by itself, never with `--tags`.
- Release files moved to `output/release/` afterwards (the maintainer's choice: one
  gitignored artifacts folder, as the template has for book projects;
  Programming3DComputerGraphics still uses `dist/`, impo writes into `output/`).
- Status is readable without a login at
  `https://api.github.com/repos/billsix/<repo>/actions/runs`; the anonymous API can
  serve a cached empty list for a minute (add a dummy query parameter).

## Plan

1. Done: the first real run is recorded under "First run" above.
2. The reference doc is written first in github.com/billsix/runClaudeInContainer (its
   `tasks/release-on-tag-workflow.md`); here, copy it into the client's baked references
   (`client/entrypoint/dotfiles/.config/crush/reference/`) as the other shared docs are,
   so a Crush session sees it. Its content: the `make` targets, the workflow, the
   permissions block, what is GitHub-only, how to test locally
   (`make release-artifacts RELEASE_VERSION=v0.0.0-test < /dev/null`), and the first-run
   checklist.
3. Point at it from the client's baked `CLAUDE.md`, as runClaudeInContainer's
   `CLAUDE.md` does.
