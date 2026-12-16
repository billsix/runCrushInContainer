# Crush v1.0.0 prompts for permission far more often; stop that, and refuse `git push`

**Status:** proposed — needs go-ahead

**Priority:** 2 (every offline session is interrupted)

**Difficulty:** 3

**Created:** 2026-12-16 (William Emerison Six <billsix@gmail.com>)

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

## BLUF

The container is the security boundary: no-internet or full-internet, chosen at launch.
Inside it, the maintainer wants Crush to act without asking, with one exception: it must
never run `git push`. This task finds why v1.0.0 prompts more than v0.89.0 did, fixes
the prompts, and makes Crush itself refuse `git push`. Done means an offline session's
file, shell and LSP tools run without a prompt, and `git push` is refused, both checked
in a real Crush run.

## Context

- **What the client allows today:** `client/entrypoint/crushrc` runs
  `permissions allow view edit multiedit write ls glob grep`. Everything else asks,
  including `bash`, by the 2026-08-22 decision recorded in
  `tasks/reference/architecture.md` ("Permissions") and the archived
  `auto-allow-local-file-tools.md`. That decision predates the maintainer's statement
  above that the container is the only boundary they care about.
- **What v1.0.0 adds (read from its source):**
  - Its tool list grew to 35 (`internal/config/config.go`, `allToolNames`; the list is
    in `tasks/reference/crush-capabilities.md`). New ones, such as `lsp_*`, `job_*`,
    `terminal`, `todos`, `question` and `agent_*`, are not in the allow list, so they
    all prompt.
  - `options.default_mode` = `normal`, `yolo`, `sysadmin` or `plan`. `yolo` never
    prompts and refuses the built-in dangerous commands; `sysadmin` never prompts and
    refuses nothing (`internal/permission/permission.go`).
  - `permissions safe | block | unblock` for shell command lines. The dangerous list
    (`internal/agent/tools/bash.go`, `defaultBlockedCommands`) holds network tools,
    `sudo`, package managers and system tools, matched by command name only. A config
    entry cannot name `git push`, because that needs a subcommand rule
    (`shell.ArgumentsBlocker`), and only code can add one.
- **What already stops a push:** `client/entrypoint/shell.sh` refuses to start when a
  push credential is in the container, so a `git push` would fail for lack of
  credentials. Nothing in Crush stops the attempt.
- **Patches:** `client/patches/*.patch`, applied at image build; the bump that produced
  them is `tasks/archive/2026/12/15/bump-crush-to-v1.0.0.md`.

## Open questions

1. Which mode should sessions start in: `yolo` (no prompts, the dangerous list refused),
   `sysadmin` (no prompts, nothing refused), or `normal` with a longer allow list?
2. How should `git push` be refused: a patch adding a subcommand rule, a PreToolUse
   hook, or a git-side guard (a `pre-push` hook or a push URL that cannot work)?
3. With the internet on, should network commands such as `curl` stay refused by the
   dangerous list?
4. Does the change apply to the RHEL 9 UBI image and the Fedora image alike?
