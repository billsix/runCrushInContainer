# Why nested runs turn cgroups off, how to turn them back on, and what that would cost

**Status:** in progress (William Emerison Six <billsix@gmail.com>, 2026-12-21: "Figure
out why cgroups stuff is turned off and how to turn it back on, and what we would lose".
Away batch: questions answered by the agent, logged below.)

**Priority:** 5

**Difficulty:** 4

## BLUF

Every project Makefile passes `--cgroups=disabled` to `podman run` when
`NESTED_PODMAN=1` (`PODMAN_RUN_FLAGS`). Find out exactly why the nested podman cannot
use cgroups, what it would take to give it cgroups again (host flags, cgroup delegation,
a cgroup namespace), and what each way would cost or gain (resource limits,
`podman stats`, systemd in containers, security). Done means a section in
`tasks/reference/nested-podman-design.md` with the answer, tested where the sandbox can
test it, and a follow-up task if turning them on is worth doing.

## Context (read first)

- `tasks/reference/nested-podman-design.md` (the flags, "the two read-only walls"
  `/proc/sys` and `/sys/fs/cgroup`, the `PODMAN_RUN_FLAGS` convention).
- `tasks/reference/nested-run-and-gates.md`.
- The `shell` target's `NESTED_PODMAN` flags in `client/Makefile`.
- The sibling task in github.com/billsix/runClaudeInContainer
  (`tasks/nested-cgroups-why-off-and-how-to-restore.md`): the answer is written there
  first and mirrored here.

## Decisions (agent, 2026-12-21, away)

1. The answer goes into the existing nested-podman reference doc, not a new one.
2. Anything that needs a host change is described and labelled `[HOST]`, not done.

## Open questions

None.
