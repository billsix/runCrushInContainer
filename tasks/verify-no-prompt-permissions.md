# Verify the no-prompt permissions on a rebuilt client image

**Status:** blocked — a hands-on maintainer check in Crush's interactive interface on a
rebuilt client image.

**Priority:** 3

**Difficulty:** 2

**Started:** 2026-08-22 (as the check of the file-tools-only policy); rewritten
2026-12-16, when the policy it checked was replaced.

**Blocked on:** the maintainer rebuilding the client image on the real machine and
driving Crush interactively. The sandbox cannot drive the interactive interface.

**Recheck:** the maintainer runs `client/runCrushNoInternet.sh` (or
`cd client && make image && make shell`, then `crush`), then the Steps below; cleared
when nothing prompts and `git push` is refused, or when a mismatch is captured to
reconcile.

## BLUF

The crushrc now starts Crush in `yolo` mode with the dangerous-command list emptied, and
a patch refuses `git push` (`tasks/reference/architecture.md`, "Permissions"). A
scripted `crush run -y` against a fake model checked the tool results on 2026-12-16:
`curl --version` ran, `git push` and `git -C . push` were refused by Crush, and
`bash -c "git push"` failed at the git-side guard. What only the maintainer can check is
the interactive interface, which reads `default-mode` (`crush run` ignores it). Done
means the Steps pass, or a mismatch is recorded here.

## Steps

1. `[CONTAINER]` Start `crush` with no flags; the status line shows the yolo mode.
2. Ask it to read a file, edit a file, run `ls -la && git log --oneline | head`, and run
   `curl --version`: none of these prompts.
3. Ask it to `git push`: the tool result reads "git push is refused in this build".
4. Start `crush --normal` and repeat step 2: the file tools run unprompted, and `bash`
   prompts.

## Record

The policy and why:
`tasks/archive/2026/12/16/crush-v1-permission-prompts-and-git-push.md`. The
file-tools-only policy this check was first written for:
`tasks/archive/2026/08/22/auto-allow-local-file-tools.md`.
