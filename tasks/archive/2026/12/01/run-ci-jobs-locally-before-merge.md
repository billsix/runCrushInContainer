# Mirror: a `make ci-local` target in every project, run before merge

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/run-ci-jobs-locally-before-merge.md` (the design, its
decisions and the rollout are recorded there)

Done 2026-12-01, in an unattended batch the maintainer authorized (William Emerison Six
<billsix@gmail.com>, 2026-12-01).

- The client's conventions (`client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, the
  format-gate section) now say: before asking to merge, run `make ci-local` and put its
  summary in the request. This replaced "run CI's exact format command in a freshly
  built image". The client has no `git-workflow-conventions.md` copy, so the paragraph
  carries the essentials itself and points at the tool's docstring.
- `ci_local.py` was copied byte-identically into `tasks/reference/` and the baked
  `client/entrypoint/dotfiles/.config/crush/reference/`. Its row was added to the
  mapping table in `tasks/reference/container-file-layout.md`, and it was added to this
  repo's `CLAUDE.md` list of mirrored tools.
- The task was first written for a target named `cicd-tests` with a drift check. The
  maintainer named it `ci-local`, and the tool reads the CI files directly, so there is
  no drift check to mirror.
- This repo has no `.github/workflows/`, so it has no `ci-local` target.
