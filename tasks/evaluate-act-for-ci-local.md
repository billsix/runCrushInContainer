# Should `act` (nektos/act) replace `make ci-local`?

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/evaluate-act-for-ci-local.md`; keep the two in step.

**Status:** proposed — research done; needs a pilot and the maintainer's decision

**Priority:** 6

**Difficulty:** 4

**Created:** 2026-12-15 (William Emerison Six <billsix@gmail.com>)

## BLUF

`act` runs GitHub Actions workflows locally, in containers. The maintainer asked whether
it should replace `make ci-local`, the target that runs the `make` lines of a project's
CI files through the shared `tools/ci_local.py`. Done means a pilot of `act` on one
project, on the host and nested in the sandbox, and a recorded decision applied to
runClaudeInContainer, runCrushInContainer, and the personal overlay and template in
github.com/billsix/dotfiles.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-15):** "Make a task
  in runClaude and mirror in runCrush and in dotfiles personal .ai files and template,
  to see if we should replace our ci-local with act https://github.com/nektos/act".
- **What `ci-local` is:** `tasks/reference/git-workflow-conventions.md`, "Run every CI
  job locally before asking to merge: `make ci-local`", and the canonical tool
  `tasks/reference/ci_local.py`.
  - It reads `.github/workflows/*.yml` and `.gitlab-ci.yml` on each run.
  - It runs only the steps whose commands are all `make` lines, with `CI=true`, images
    built without the layer cache (`BUILDAH_LAYERS=false`).
  - It reports every other step as NOT RUN, with the reason.
- **Where the rule lives:** the shared `CLAUDE.md` ("Before asking me to merge, run
  `make ci-local`"); the personal template's `ci-local` target spec
  (github.com/billsix/dotfiles `.ai-coding-conventions.personal.template.md`, the
  `ci-local` bullet and the conformance checklist); and the vendored copies listed in
  this repository's `CLAUDE.md`.
- **Mirrors:** runCrushInContainer `tasks/` and github.com/billsix/dotfiles `tasks/`
  carry copies of this task; work from this one.

## Findings (2026-12-15)

- **The release:** act v0.2.99 (2026-11-28), a Go binary from github.com/nektos/act.
  Fedora 45 does not package it; its `act` package is Autodesk's unrelated Automatic
  Component Toolkit.
- **What act does that `ci_local.py` does not:**
  - It runs every step, not only `make` lines: `uses:` actions such as
    `actions/checkout`, `setup-python` and `upload-artifact`, `apt-get` and `cmake`
    steps.
  - It expands `matrix` and evaluates `${{ }}` expressions and `if:`.
  - It can take secrets from a file.
- **What it costs here:**
  - **Podman is not officially supported.** act's installation guide says it does not
    support Podman. Users point `DOCKER_HOST` (and sometimes
    `--container-daemon-socket`) at a rootless `podman.socket`, which needs a running
    Podman API service; reports differ on which of the two is enough.
  - **Nested in the sandbox,** that service has to run inside the sandbox's podman. This
    is unverified.
  - **Jobs run in act's runner images, not GitHub's.** The default is a small Ubuntu
    image; the near-complete one is tens of GB. Our jobs then call `make image`, which
    builds the project's Fedora image inside that job container through the mounted
    socket: one more level of containers than `ci_local.py` uses.
  - **It needs the network.** It pulls runner images and clones every `uses:` action
    from GitHub at run time.
  - **GitHub only.** It reads `.github/workflows/`, not `.gitlab-ci.yml`, which
    `ci_local.py` also reads (no project here uses GitLab CI as of 2026-12-15).
  - **Steps that act would now run** but that `ci_local.py` skips on purpose need flags
    or `if: ${{ !env.ACT }}` guards: the `mxschmitt/action-tmate@v3` debug step (8 uses
    across the projects' workflows), `softprops/action-gh-release` and
    `upload-artifact`.
- **By the template's design, the gap is small.** The workflows are thin wrappers over
  the Makefile. A job's real work is its `make` line, which `ci_local.py` already runs
  the way CI does. What act adds is coverage of the wrapper itself: checkout, setup
  actions, matrix rows.

## Plan

1. Pilot on github.com/billsix/towersofhanoi (four jobs, no matrix), on the host:
   install act, run `systemctl --user start podman.socket`, then
   `act -P ubuntu-latest=<runner image>` with `DOCKER_HOST` set. Record the wall time,
   disk use, and whether each job matches CI.
2. Try the same nested in the sandbox; record what the Podman service needs there.
3. Compare with `make ci-local` on the same commit: results, time, and which steps each
   one ran.
4. Write the decision into `tasks/reference/git-workflow-conventions.md` and mirror it.
   If the decision changes the rule, also update the shared `CLAUDE.md`, the template's
   `ci-local` spec and conformance line, and the overlay in github.com/billsix/dotfiles.

## Open questions

1. Is the goal (a) to replace `ci-local` with act, (b) to keep `ci-local` as the merge
   gate and add an optional `make ci-act` for workflows with non-`make` steps or
   matrices, or (c) to keep `ci-local` only? Recommended: decide after the pilot; the
   expected answer is (b) or (c), because the template keeps CI logic in the Makefile.

## Sources

- act repository and releases: https://github.com/nektos/act and
  https://github.com/nektos/act/releases
- act user guide, installation (Podman not supported) and custom engine:
  https://nektosact.com/installation/ and https://nektosact.com/usage/custom_engine.html
- Podman with act: https://github.com/nektos/act/issues/2016,
  https://github.com/nektos/act/issues/2393 and
  https://github.com/nektos/act/discussions/5879
