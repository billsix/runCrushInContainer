# Keep one copy of each reference document, as runClaudeInContainer does

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

The second copy is not necessary. It exists because the image build cannot see
`tasks/reference/`, and a mount, which is what runClaudeInContainer uses, avoids the
problem. Done means `tasks/reference/` is the only folder of reference documents in this
repository, a Crush session reads it at `~/.config/crush/reference/`, and no rule about
keeping copies in sync is left.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-24):** "determine why
  there are 2 copies of reference docs etc that runClaude doesn't have, and either tell
  me that it has to be that way, or decribet to me a plan in the task to make it so that
  there's only one copy per file, like in runClaude."
- **The two folders:** `tasks/reference/`, and
  `client/entrypoint/dotfiles/.config/crush/reference/`, which `client/Dockerfile`
  copies into the image with `COPY entrypoint/dotfiles/ /root/`.
- **runClaudeInContainer** has only `tasks/reference/`. Its `make shell` mounts it:
  `-v ./tasks/reference:/root/.claude/reference:z`.

## Why there are two

- **`COPY` cannot reach the first folder.** The client's build runs in `client/`, and a
  build sees nothing above the directory it runs in. When the conventions were brought
  over (2026-08-20), the documents were copied to where the build could see them.
- **Baking was chosen so that a session has them without the repository mounted**
  (`tasks/reference/container-file-layout.md`). That does not need a second copy: the
  client is always started by `make shell` or a run script of this repository, so the
  folder is there to mount. The airgapped machine carries the whole repository too
  (`README.md`, "Airgapped rebuild").
- The personal overlay and the stack are already mounted over baked files in the same
  way.

## What the second copy costs today (compared 2026-12-24)

- Of the 58 files in the baked folder, 47 are also in `tasks/reference/`. Two of those
  differ (`nested-podman-design.md`, `external-source-outlines.md`), and
  `container-file-layout.md` had fallen 13 rows behind until this morning.
- 11 are only in the baked folder: `bluf-bottom-line-up-front.md`,
  `bulk-edit-shell-first.md`, `code-style-conventions.md`, `command-line-cookbook.md`,
  `diversion-stack-and-scope.md`, `fedora-44.md`, `fedora-45.md`,
  `llm-overused-phrases.md`, `operating-systems.md`, `sandbox-capability-map.md`,
  `shell-and-gate-scripts.md`.
- 30 are only in `tasks/reference/`, so a Crush session working on another project
  cannot read them, `nested-run-and-gates.md` and `codegen-conventions.md` among them.
- Every edit to a shared document is made twice here, and an edit reaches a session only
  after `make image`. A mounted folder is current at the next `make shell`.

## Plan

1. For the two that differ, keep the newer text. Read both; do not assume which it is.
2. `git mv` the 11 baked-only files to `tasks/reference/`, and delete the baked folder.
3. In `client/Makefile`, add the mount beside `PERSONAL_MOUNT`, by absolute path since
   `make -C client` and the run scripts start in different places:
   `-v $(abspath $(CURDIR)/..)/tasks/reference:/root/.config/crush/reference:z`.
   Read-only if question 2 says so.
4. Follow every mention of the baked source folder (`git grep`): the mapping table in
   `container-file-layout.md` goes, and `CLAUDE.md`'s paragraph on baked documents
   becomes one sentence. A session still cites `~/.config/crush/reference/…`.
5. In the shared documents, the banner "three byte-identical copies" becomes two: one
   here, one in runClaudeInContainer. That edit is made in both repositories.
6. Check: `make image`, then a session started from another project's folder reads a
   document that was baked before and one that never was; and `runCrushNoInternet.sh`
   starts.
7. Close `tasks/audit-baked-reference-doc-drift.md`, whose subject is gone, apart from
   drift between the two repositories; keep that part as a task if question 3 says so.
   Point `tasks/tools-layout-commands-and-shared-sources.md` at the new layout.

## What stays

- **The copy in the other repository.** runClaudeInContainer and this one are separate
  repositories that each work alone, so a document both use is in each. Only the copy
  *inside* this repository goes.
- `CLAUDE.md` and `commands/` under `client/entrypoint/dotfiles/.config/crush/` are
  baked, but have one copy each.

## Open questions

1. Which way should a session get the documents? Each leaves one copy.

   - (a) **Mount only**, as in the plan. Someone who runs the image by hand, without
     this repository's Makefile, has no reference documents; runClaudeInContainer is the
     same.
   - (b) **Move `client/Makefile` and `client/Dockerfile` up to the repository's root.**
     The maintainer said this is fine: "the server doesn't use those, so there's no
     conflict" (William Emerison Six <billsix@gmail.com>, 2026-12-24). The build then
     sees `tasks/reference/` and can bake it, the mount is written as in
     runClaudeInContainer, and the two repositories have the same shape. It costs more:
     every `make -C client …` in the README, the run scripts, `vendor.sh` and the
     documents changes, every `COPY entrypoint/…` gets a `client/` in front, and a
     `.dockerignore` at the root must keep `server/` (the models and llama.cpp) and
     `client/vendor/` out of the build.
   - (c) Mount, and also bake from where the files are now, by giving the build a second
     folder (`podman build --build-context`).

   Recommended: (a) now, because it solves the problem by itself; (b) as a task of its
   own if the shared shape is wanted.

2. Should the mount be read-only? runClaudeInContainer's is writable, so that a session
   can correct a document. Recommended: writable, as there.

3. Should a check compare the shared documents between the two repositories? Of the
   baked files that both have, 6 differ, some on purpose. Recommended: yes, as a task of
   its own.
