# Why nested podman runs turn cgroups off, and how to turn them back on

**Completed:** 2026-12-21, on branch `cgroups-and-regex-comments` (William Emerison Six
<billsix@gmail.com>: "Figure out why cgroups stuff is turned off and how to turn it back
on, and what we would lose"), mirroring the sibling task in
github.com/billsix/runClaudeInContainer.

## What was done

The investigation ran once, in a runClaudeInContainer sandbox, and its answer is that
repository's `tasks/reference/nested-podman-design.md`, "What `--cgroups=disabled`
costs, and turning cgroups back on (measured 2026-12-21)" (archived task:
`tasks/archive/2026/12/21/nested-cgroups-why-off-and-how-to-restore.md` there). The
Crush client runs the same nested podman, so the answer holds here:

- this repository's `tasks/reference/nested-podman-design.md` and its baked copy in
  `client/entrypoint/dotfiles/.config/crush/reference/` say what the flag costs and
  point at the measurements and at the proposed fleet change;
- `client/Makefile`'s nested-podman comment no longer claims the sandbox's
  `/sys/fs/cgroup` is read-only.

## Decisions

1. No separate measurement in a Crush client: the client's nested flags match
   runClaudeInContainer's, and the question is about the inner podman.
2. The fleet change (add the flag only when the tree is not writable) is tracked once,
   in runClaudeInContainer
   `tasks/archive/2026/12/22/nested-cgroups-probe-instead-of-flag.md`, which names this
   repository's `client/Makefile` among the places to change.

## Verification

`make -C client -n help` parses; the two reference copies were formatted with the pinned
mdformat.
