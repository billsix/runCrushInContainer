# Port the diversion stack as runClaudeInContainer runs it: on the host, loaded every session

**Status:** proposed — needs go-ahead (four open questions)

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com> asked for it: in a
Crush session the other day there was no stack file from the host, while the
runClaudeInContainer sandbox has one).

**Supersedes:** `tasks/force-read-diversion-stack-on-session-load.md` (its force-read is
step 3 here; open question 4 decides whether to archive it).

**Reverses:** `tasks/archive/2026/09/03/stack-in-session-only-harvest-at-sweep.md`, the
maintainer's 2026-09-03 decision that the stack is in-session only. This task records
the new decision.

## BLUF

In runClaudeInContainer the diversion stack is a host file that survives every session,
is seeded if absent, is `@`-imported so it is in context from the first message, is
reconciled at session start and trimmed to pointers at session end. In this client it
lives on the `--rm` overlay and dies at exit, and nothing loads it. Done means the
client has every one of those properties, the slash commands and docs say so, and a
second `make shell` shows the stack pushed in the first.

## Context

How each repository handles the stack today. Every file in both repositories that
mentions the diversion stack was read for this (found with
`git grep -E "stack\.md|diversion (stack|trail)|stack-(push|pop|drop)"`, excluding
call-stack matches).

| Aspect | runClaudeInContainer | runCrushInContainer client |
| -- | -- | -- |
| Host file | `~/.claude/stack.md`, inside the mounted `~/.claude` dir (`Makefile`, `CLAUDE_CONFIG_MOUNT`) | none; `client/Makefile` comment "Diversion stack: intentionally NOT mounted" |
| Seed when absent | `CLAUDE_CONFIG_MOUNT` `printf`s a `# Work stack` starter at parse time | none; `/stack-push` creates it in the container |
| Loaded every session | `@~/.claude/stack.md` on the last line of `entrypoint/dotfiles/.claude/CLAUDE.md` | not loaded; `client/entrypoint/crushrc` registers only `CLAUDE.md` as a `global-context-path` |
| Session start | "reconcile at session start" (`CLAUDE.md` "The diversion trail"; `tasks/reference/diversion-stack-and-scope.md`) | no step |
| Session end | trim to pointers (`CLAUDE.md` "Ending a session"; `tasks/reference/reference-doc-conventions.md` step 8) | harvest into task docs before the container discards it (baked `CLAUDE.md` "Consult the diversion stack as part of the sweep") |
| Sections | Active diversion chain, Owed to the maintainer, Waiting on the maintainer (`commands/stack-push.md`) | Active diversion chain only (`commands/stack-push.md`) |
| `/stack-pop` with leftover git state | records it in the stack's "Owed to the maintainer" section | records it in the task's `Status` only |
| Rationale doc | `tasks/reference/diversion-stack-and-scope.md` (mounted at `~/.claude/reference/`) | not baked; the client's `reference/` has no copy |

Facts that shape the port:

- **Launchers go through `make shell`**
  (`tasks/reference/client-network-modes-and-launchers.md`, step 6), so a mount added to
  `client/Makefile`'s run flags reaches every launch path.
- **The `@`-import patch leaves a missing target as literal text**
  (`client/patches/crush-at-import.patch`: "missing/unreadable target: keep the literal
  reference"). An `@`-import of a file that does not exist does not fail, but the model
  sees a bare `@~/...` line, so the seed is still needed, as in runClaudeInContainer.
- **Context budget:** the local models' windows are 64k (131k for Glimmer), and the
  always-loaded set was deliberately kept lean
  (`tasks/port-runclaude-conventions-systems.md`, P1.2). `tools/measure_context.py`
  measures that set; it reads the personal overlay (`--overlay`) but not a stack file.
  runClaudeInContainer's own stack is about 90 lines (roughly 4k tokens) today, so the
  "keep the stack small" rule matters more here.
- **The slash commands differ from runClaude's in Crush-specific ways that stay:** no
  YAML front matter, and named arguments (`$DIVERSION`, `$ENTRY`) instead of
  `$ARGUMENTS` (`tasks/port-runclaude-conventions-systems.md`, P3.3).

## Plan

01. **`client/Makefile`:** replace the "Diversion stack" comment with a `STACK_MOUNT`
    that, at parse time, creates the host file per open question 1 if absent, seeds it
    with runClaude's starter (`# Work stack`, the read-bottom-up line, the three section
    headers), and mounts it at `/root/.config/crush/stack.md` (`:z`, like
    `PERSONAL_MOUNT`); add `$(STACK_MOUNT)` to the `shell` run flags next to
    `$(PERSONAL_MOUNT)`, and to `shell-exec` if it carries the personal mount. Update
    the header comment ("in-session diversion stack").
02. **Bake a blank default** `client/entrypoint/dotfiles/.config/crush/stack.md` (the
    starter text), as the personal overlay has, so a bare `podman run` without the mount
    still resolves the import.
03. **Load it every session** per open question 2: an `@~/.config/crush/stack.md` line
    next to the personal-overlay import at the end of the baked `CLAUDE.md`, or a second
    `option global-context-path` in `client/entrypoint/crushrc`.
04. **Baked `CLAUDE.md`:** rewrite "The diversion stack" section: persisted on the host,
    loaded every session, reconcile it at session start before other work, sections as
    in runClaude. Replace the sweep's "Consult the diversion stack" paragraph with
    runClaude's "trim back to pointers" step.
05. **Slash commands** (`client/entrypoint/dotfiles/.config/crush/commands/`):
    `stack-push.md` gets runClaude's three-section header; `stack-pop.md` gets back the
    "Owed to the maintainer" handling. Keep the Crush argument names and the missing
    front matter.
06. **Reference doc:** bake `diversion-stack-and-scope.md` into the client's
    `reference/` with paths retargeted (`~/.claude/` → `~/.config/crush/`), add its row
    to the baked-vs-repo mapping table in `tasks/reference/container-file-layout.md`,
    and point the `CLAUDE.md` section at it.
07. **Docs:** `tasks/reference/container-file-layout.md` and its client copy (add the
    mount row, drop the "not a host mount" note), `tasks/reference/architecture.md`
    ("diversion stack — in-session only"), `README.md` ("in-session only"), the root
    `CLAUDE.md` ("What's ported / in use"), and `FORKING.md` if it lists host files a
    forker gets.
08. **`tools/measure_context.py`:** count the stack (a `--stack FILE` option, as for
    `--overlay`), then run it against the real host stack and record the numbers here.
09. **Verify:** `make -n shell` shows the mount; `make -C client image`; in a session,
    `/stack-push` something, exit, `make shell` again, and ask "what is on the diversion
    stack?" without opening a file. The answer must name the pushed entry.
10. Done-record, and archive this task and (per question 4) the superseded one.

## Open questions

1. **Which host file?** (a) a Crush-only stack at host `~/.config/crush/stack.md`, or
   (b) the same host file runClaudeInContainer uses, `~/.claude/stack.md`, mounted into
   this client too, so both agents share one trail? Recommended: (a). With (b), two
   agents on one host could write the same file at once, and the Claude stack is about
   4k tokens that every 64k Crush session would carry.
2. **How to load it:** (a) an `@~/.config/crush/stack.md` line in the baked `CLAUDE.md`,
   the same mechanism runClaude uses and the one this client already uses for the
   personal overlay, or (b) a second `option global-context-path` in `crushrc`, which
   the superseded task recommended because it needs no patch? Recommended: (a), since
   the overlay already depends on the patch and one mechanism keeps the always-loaded
   list in one file.
3. **Context cap:** if `measure_context.py` shows the stack pushing the preseeded set
   past a set fraction of the 64k window, should the session-start step warn and ask for
   a trim? Recommended: no cap; rely on the "keep it small" rule and record the measured
   size here.
4. **The superseded task:** archive
   `tasks/force-read-diversion-stack-on-session-load.md` as superseded by this one when
   this one is done? Recommended: yes.
