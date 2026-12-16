# Crush v1.0.0 prompts for permission; make it never prompt, and refuse `git push`

**Done:** 2026-12-16. Requested and authorized by William Emerison Six
<billsix@gmail.com>; the open questions were decided by the agent at the maintainer's
direction, and he will review the decisions here.

## What was asked

> Add a task to look at the patches made for Crush 1.0. Take a look through all
> reference documents and all archived tasks. The purpose of this project is to be able
> to run Crush either with the internet disabled or the internet fully enabled. Those
> are the two main permissions I care about, enforced by the container. I think
> historically, I have made it so that Crush doesn't prompt me to read files, write
> files, anything like that. With the new upgrade to version 1.0, it's prompting me a
> lot, at least on the offline mirror. Study why that is and propose some options to fix
> it. Another just for the project is that because I mount files into the container, I'm
> assuming that the files can all be read or uploaded to any server, and I don't care.
> The only thing I really don't want it to ever to try to do is to do a git push, but I
> believe I've handled that already in the config files. If not, if there's a way to
> enforce it with Crush, I want that to happen too. Make the task.

## Outcome

- **Why v1.0.0 prompts:** v0.89.0 skipped the prompt for any command that *began with* a
  safe-list entry; v1.0.0's `internal/agent/tools/safe.go` matches exact argument
  tokens, restricts flags, needs every command of a pipeline to be safe, and dropped
  `env`, `kill`, `set` and others; and 16 of its 35 tools were in no allow list.
  Recorded in `tasks/reference/crush-capabilities.md`.
- **Never prompt:** the crushrc starts every session in `yolo`
  (`option default-mode yolo`) and empties the dangerous-command list with
  `permissions unblock` (all 61 default names). Crush's built-in argument rules
  (`dnf install`, `go install`, `pip install --user`, `npm install -g`, ...) are code,
  so `yolo` still refuses those; `crush -yy` lifts them for one session.
- **`git push` is refused twice:**
  - In Crush, by `client/patches/crush-refuse-git-push.patch` (flag
    `CRUSH_REFUSE_GIT_PUSH`, default 1). Its `isGitPush` sees through wrappers (`nice`,
    `env`; a push inside `bash -c` is left to the git guard below) and skips git's
    global options (`git -C dir push`, `git -c k=v push`), and the bash tool returns a
    fixed refusal message before any permission check, so it holds in every mode. 17
    test cases.
  - In git, by `client/entrypoint/shell.sh`: `GIT_CONFIG_COUNT=1` with
    `url.git-push-is-refused-in-this-container:.pushInsteadOf` rewrites every push URL
    to one that cannot resolve; fetch is unaffected. It does not cover a remote with an
    explicit `pushurl`. The container already holds no push credential.
- `tasks/reference/architecture.md` ("Permissions"), `CLAUDE.md` (twenty-one patches)
  and `tools/sweep_egress_patch_combos.py` carry the new patch.

**Checks run:**

- The patch set (17 default patches plus the new one) applies to v1.0.0, builds, and the
  `internal/agent/tools` and `internal/shell` tests pass.
- `tools/sweep_egress_patch_combos.sh`: 50 combinations applied, reversed and verified
  byte-identical, the interacting groups compiled, the default set's Go tests green.
- `crush models` with the new crushrc lists the model (the crushrc parses).
- End to end, with a fake OpenAI-compatible server scripting the tool calls and
  `crush run`: `curl --version` ran; `git push origin HEAD:main` and `git -C . push` got
  the refusal message; `bash -c "git push ..."` was stopped by the git guard; the remote
  received nothing. Without `-y` (normal mode) `git push` was refused the same way.
- Both images (Fedora 45 and UBI 9) build with the change.

**Not checked here:** the interactive interface on the maintainer's machines;
`tasks/verify-no-prompt-permissions.md` (blocked on the maintainer) lists the steps.

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task").

1. **Sessions start in `yolo`** (`options.default_mode`, set in the crushrc), **with the
   built-in dangerous list emptied by `permissions unblock`, and `git push` added as the
   one dangerous command.** In `yolo` Crush never prompts and refuses whatever is
   dangerous, so the result is "do anything except push". `sysadmin` would refuse
   nothing, which leaves no place for the push rule. A longer allow list under `normal`
   would still prompt for every new tool a later Crush adds. The container is the
   boundary the maintainer relies on, by their statement in this task.
2. **`git push` is refused by a Crush patch adding a subcommand rule**
   (`shell.ArgumentsBlocker("git", ["push"], nil)`) **to the dangerous checks.** A
   config entry cannot express a subcommand. The rule is judged on the innermost
   command, so `nice git push` and `env git push` are caught too. The patch carries a
   test. The container still holds no push credential, so a push that got past Crush
   would fail anyway; the patch makes Crush refuse before trying.
3. **Network commands are not refused in either network mode.** With the internet off,
   the container stops them. With it on, the maintainer has said uploading what is
   mounted is acceptable. So `curl`, `wget` and the rest come off the dangerous list
   with everything else.
4. **Both images get the same change**: the crushrc and the patch series are shared by
   the Fedora and RHEL 9 UBI builds.

**Changed in the doing:** the patch is `crush-refuse-git-push.patch`, with its own
`isGitPush` rule rather than `shell.ArgumentsBlocker("git", ["push"], nil)`, because the
stock `Rule.Match` reads `-C` as a flag and `.` as the first positional argument, so for
`git -C . push` it compares `[".", "push"]` with `["push"]` and does not match. The bash
tool also checks it before the mode logic, so `sysadmin` (`-yy`), which refuses nothing
else, still refuses a push. The git-side guard in `shell.sh` was added as a second layer
for a push run through `bash -c`, which Crush does not look inside.
