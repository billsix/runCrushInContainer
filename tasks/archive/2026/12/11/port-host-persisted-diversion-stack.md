# Ported the diversion stack as runClaudeInContainer runs it: on the host, loaded every session

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com> asked
for it after a Crush session had no stack file from the host, while the
runClaudeInContainer sandbox had one; the agent did it on branch
`port-host-persisted-diversion-stack`).

**Reversed:** `tasks/archive/2026/09/03/stack-in-session-only-harvest-at-sweep.md`, the
maintainer's 2026-09-03 decision that the stack is in-session only.

**Superseded:**
`tasks/archive/2026/12/11/force-read-diversion-stack-on-session-load.md`, archived with
this one; its force-read became step 3 below.

## Where the two repositories differed

Every file in both repositories that mentions the diversion stack was read (found with
`git grep -E "stack\.md|diversion (stack|trail)|stack-(push|pop|drop)"`, call-stack
matches excluded). Before the port:

| Aspect | runClaudeInContainer | runCrushInContainer client, before |
| -- | -- | -- |
| Host file | `~/.claude/stack.md`, inside the mounted `~/.claude` dir (`Makefile`, `CLAUDE_CONFIG_MOUNT`) | none; the stack lived on the `--rm` overlay |
| Seed when absent | `CLAUDE_CONFIG_MOUNT` `printf`s a `# Work stack` starter at parse time | none; `/stack-push` created it in the container |
| Loaded every session | `@~/.claude/stack.md` on the last line of `entrypoint/dotfiles/.claude/CLAUDE.md` | not loaded |
| Session start | reconcile the stack before other work | no step |
| Session end | trim to pointers | harvest into task docs before the container discards it |
| Sections | Active diversion chain, Owed to the maintainer, Waiting on the maintainer | Active diversion chain only |
| `/stack-pop` with leftover git state | records it in "Owed to the maintainer" | records it in the task's `Status` only |
| Rationale doc | `tasks/reference/diversion-stack-and-scope.md` | not baked |

Facts that shaped the port: the launchers go through `make shell`
(`tasks/reference/client-network-modes-and-launchers.md`), so one Makefile mount covers
every launch path; the `@`-import patch leaves a missing target as literal text
(`client/patches/crush-at-import.patch`), so the file is still seeded; and the slash
commands keep their Crush-specific forms (no YAML front matter, `$DIVERSION` / `$ENTRY`
arguments).

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-12-11:

1. **The client has its own host file,** `~/.config/crush/stack.md`, not
   runClaudeInContainer's `~/.claude/stack.md`: two agents on one host never write one
   file, and the Claude stack never loads into a Crush session.
2. **It loads through an `@~/.config/crush/stack.md` line in the baked `CLAUDE.md`,**
   the mechanism the personal overlay already uses, rather than a second
   `global-context-path` in `crushrc`.
3. **No context cap;** the "keep it small" rule governs, and the size was measured
   (below).
4. **The superseded force-read task was archived** with this one.

## What was done

1. **`client/Makefile`:** `STACK_MOUNT` creates `~/.config/crush/` on the host, seeds
   `stack.md` with runClaude's starter if absent, and mounts it at
   `/root/.config/crush/stack.md`; it is in `SHELL_RUN_FLAGS`, so `shell` and
   `shell-exec` both carry it.
2. **Baked starter** `client/entrypoint/dotfiles/.config/crush/stack.md`, so a bare
   `podman run` resolves the import.
3. **Baked `CLAUDE.md`:** the `@~/.config/crush/stack.md` line before the personal
   overlay's; "The diversion stack" section rewritten (persisted, loaded every session,
   reconciled at session start, three sections, kept small); the session-end sweep's
   "consult the stack" paragraph replaced by runClaude's "trim back to pointers".
4. **Slash commands:** `stack-push.md` creates the three sections; `stack-pop.md`
   records leftover git state in "Owed to the maintainer"; `archive-task.md` may record
   an owed move in the stack again.
5. **Reference doc:** `diversion-stack-and-scope.md` baked as an adapted copy of
   runClaudeInContainer's (path and load mechanism retargeted; kept in sync by hand),
   with its row in the mapping table of `tasks/reference/container-file-layout.md`.
6. **Docs:** `container-file-layout.md` (both copies: the starter, the mount, the doc;
   the stale "not a host mount" note removed; command and reference file counts
   corrected to 14 and 40), `architecture.md`, `README.md`, the root `CLAUDE.md`,
   `FORKING.md`, and the deferred stack test in
   `tasks/port-runclaude-conventions-systems.md` (it now expects the stack to persist).
7. **`tools/measure_context.py`:** a `--stack FILE` option, defaulting to the host's
   `~/.config/crush/stack.md` when present, else the baked starter; documented in
   `tasks/reference/crush-context-assembly.md`.

## Verification

- `make -n shell` and `make -n shell-exec` with a throwaway `HOME`: the mount is
  present; the starter is written when the file is absent and an existing file is left
  alone.
- `make -C client image` rebuilt the image from step 4 of 43 (the merged 2026-12-11 HDL
  packages in `01-install-base.sh` invalidated the base layer); exit 0.
- In the new image: both `@` lines are baked (`CLAUDE.md` lines 950 and 957), the
  starter and `reference/diversion-stack-and-scope.md` are present, and `stack-push.md`
  names the "Owed" section. `make shell-exec` with a throwaway `HOME` seeded the host
  file, showed it at `/root/.config/crush/stack.md`, and a line appended inside the
  container was in the host file after exit. Without the mount the image shows the
  starter.
- Context cost (`measure_context.py`, Crush's `(bytes + 3) / 4`): the starter is 24
  tokens; a 9.4 KB stack, the size runClaudeInContainer's had that day, is 2,346 tokens,
  taking the preseeded set from 50% to 54% of a 64k window.
- **Not verified:** a live session asking the model what is on the stack. It needs the
  model served on the Mac; the `@` expansion is the same patched path the personal
  overlay already uses, which `measure_context.py` reproduces.
