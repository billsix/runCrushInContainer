# Crush's prompt history — how it is loaded, cycled, searched, and stored

**What this is:** the standing description of Crush's prompt-history subsystem — what Up
and Down actually do, what the history list contains, where it is persisted, and what it
would take to add a bash-style reverse search. Written because three separate wants
(bash-like Up, `Ctrl-R`, and history that survives closing the container) all turn out
to be the same subsystem, and each was being re-derived from scratch. Read this before
touching any of them.

**Pinned to:** Crush `v1.0.0` — the `CRUSH_TAG` in `client/Makefile`. §§1-6 were written
against v0.89.0 and re-checked at v1.0.0 (2026-12-15): every symbol named below still
exists with the same behavior, apart from the changes listed under "What v1.0.0 changed"
at the end of §6. The `file:line` numbers are v0.89.0's; search by symbol name at
v1.0.0.

**Re-sync check:** compare `client/Makefile`'s `CRUSH_TAG` to the banner above. If they
differ,
`git diff v1.0.0..<newtag> -- internal/ui/model/history.go internal/db/sql/messages.sql internal/ui/model/keys.go`
and re-verify the anchors here. Line numbers rot; the symbol names below do not.

**Upstream:** `github.com/charmbracelet/crush`. All `file:line` references are at
v0.89.0.

## 1. What the history list actually is

There is no history *file*. The list is rebuilt from the SQLite database on demand by
`loadPromptHistory` (`internal/ui/model/history.go:19`), which returns a
`promptHistoryLoadedMsg` carrying a `[]string`.

Two things go into it, in this order per message:

- the message's text, `msg.Content().Text`, skipped when empty;
- one entry per shell command on the message, stored **with the bang restored** —
  `"!"+sc.Command` (`history.go:40`). That is why recalling a `!ls` puts you back in
  bang mode: `historyPrev` calls `syncBangModeFromTextarea` (`history.go:120`), which
  strips the `!` and flips the editor into bang mode.

**The list is scoped to the current session as soon as one exists**
(`history.go:24-29`): with a session it calls `ListUserMessages(sessionID)`, and only
with no session at all does it call `ListAllUserMessages()`. This is the single biggest
difference from a shell, where there is one history for the user. See §5.

## 2. Cycling with Up and Down

State lives in `m.promptHistory`: `messages []string`, `index int`, `draft string`.
Index `-1` means "not browsing — the editor holds the live draft"; index `0` is the
**most recent** entry.

- `handleHistoryUp` (`history.go:47`) enters history only when the editor is empty or
  the cursor is at the very start (`isAtEditorStart`, `history.go:190`); otherwise Up is
  ordinary cursor movement. This is deliberate and worth keeping: it lets Up navigate a
  multi-line draft.
- `historyPrev` (`history.go:139`) saves the draft on first entry, steps the index
  forward, and replaces the textarea contents. `historyNext` (`history.go:159`) steps
  back, restoring the draft at index `-1`.
- `Esc` while browsing restores the draft (`handleHistoryEscape`, `history.go:93`).
- Typing anything resets to the draft (`updateHistoryDraft`, `history.go:109`).
- The bindings are `up`/`down` with no help text (`internal/ui/model/keys.go:153-158`).

There is **no de-duplication**: the same prompt sent twice appears twice, unlike bash
under `HISTCONTROL=ignoredups`.

## 3. Ordering, and why it is unreliable

Both queries sort newest-first, which is what index-0-is-most-recent requires:

- `listAllUserMessages` and `listUserMessagesBySession`, `internal/db/sql/messages.sql`
  — `WHERE role = 'user' ORDER BY created_at DESC`.

But `CreateMessage` (`internal/db/sql/messages.sql:24`) stamps `created_at` with
`strftime('%s', 'now')` — whole **seconds** — even though the schema comment
(`internal/db/migrations/20250424200609_initial.sql:53`) says "Unix timestamp in
milliseconds". With no tiebreaker in the `ORDER BY`, any two user messages created in
the same wall-clock second come back in an order SQLite does not define. Message ids are
UUIDv4 (`internal/message/message.go:178`), random, so `id` is not a usable tiebreak;
`rowid` is (no migration declares `WITHOUT ROWID`).

**These queries are sqlc-generated.** The source of truth is
`internal/db/sql/messages.sql`, and `internal/db/messages.sql.go` holds the generated
copy as string constants. The build does not run sqlc, so anything that edits one must
edit both.

## 4. When the list is reloaded — and the defect that follows

Four call sites in `internal/ui/model/ui.go`: startup `:521`, after a `!shell` command
finishes `:1313`, on submit `:2593`, and on a new session `:4689`.

The submit site is wrong:

```go
return tea.Batch(m.sendMessage(value, attachments...), m.loadPromptHistory())
```

`tea.Batch` runs its commands concurrently, and `sendMessage` does not write the message
— `AgentRun` is fire-and-forget in both workspace modes
(`internal/workspace/app_workspace.go:106` hands to the agent coordinator;
`client_workspace.go:226` returns on HTTP 202). The row is inserted by the agent side
afterwards, so the reload returns a list **without** the prompt just sent, and
`promptHistoryLoadedMsg` (`ui.go:839`) installs it wholesale. For the rest of the
session, the first Up recalls the prompt *before* the last one.

Fixed by our patch (§7); work record
`tasks/archive/2026/09/09/crush-up-arrow-skips-last-prompt.md`.

`promptHistoryLoadedMsg` also resets `index` and `draft` unconditionally, so a reload
landing mid-browse drops the user back to the draft.

## 5. Persistence — where the history actually lives

**In the project, not in the user's home.** `defaultDataDirectory = ".crush"`
(`internal/config/config.go:24`), resolved by `setDefaults`
(`internal/config/load.go:539-565`): `LookupClosestBounded` walks up from the working
directory to the **git worktree root** (`projectBoundary`, `load.go:1320`) looking for
an existing `.crush`, else uses `<workingDir>/.crush`. The database is
`<dataDir>/crush.db` (`internal/db/connect.go:93`).

For this repo's client that means **`/work/.crush/crush.db`** — and `/work` is the host
bind mount `-v $(PROJECT):/work` (`client/Makefile:223`). So prompt history **already
survives the container exiting**; it is per project, sitting in the project directory on
the host. Nothing in this repo sets `--data-dir` or `option data-directory`.

Two ways to move it, both requiring **no source patch**:

- `crush --data-dir /path` / `-D` (`internal/cmd/root.go:58`);
- `option data-directory /path` in `~/.config/crush/crushrc` (`data_directory` in the
  JSON schema, `internal/config/config.go:326`). **Absolute paths are used as-is**,
  relative ones resolve against the working directory.

**The constraint on sharing one data dir across projects:** Crush takes an exclusive
`flock` on `{dataDir}/crush.lock` at connect (`internal/db/datadirlock.go`), returning
`ErrDataDirLocked` if another process holds it. One shared data dir therefore means
**one Crush at a time** — and the PID written into the lock file is a container PID, so
the diagnostic on a stale lock is misleading. Weigh that before consolidating.

Fixed by our patch (§7); work record
`tasks/archive/2026/09/09/crush-history-across-sessions-and-days.md`.

## 6. What a bash-style `Ctrl-R` would take

There is **no search UI today** — the only history keys are Up and Down (§2).

- **The key is already taken.** `ctrl+r` is the editor's attachment-delete prefix:
  `AttachmentDeleteMode` (`internal/ui/model/keys.go:141-144`), with `ctrl+r+{i}`
  deleting attachment *i* and `ctrl+r+r` deleting all (`DeleteAllAttachments`,
  `keys.go:149`). It is passed into the attachments component's keymap at `ui.go:430`,
  and only advertised in help when attachments exist (`ui.go:3254`) — but it is *bound*
  unconditionally.
- **There is a reusable filtered-list widget**: `internal/ui/list.FilterableList`, used
  by the sessions dialog (`internal/ui/dialog/sessions.go:34`) and the commands and
  models dialogs. A history-search dialog built on it is a new file plus a few lines of
  wiring — which matters, because a patch that adds a file rebases across upstream bumps
  far more easily than surgery inside `ui.go`'s key routing.
- **A literal inline `(reverse-i-search)` prompt** — bash's actual behaviour — instead
  needs a new editor mode: its own key routing, a replaced prompt line, `Ctrl-R` again
  to walk to older matches, `Ctrl-G`/`Esc` to cancel restoring the draft, and Enter to
  accept into the editor.

Added by our patch (§7); work record
`tasks/archive/2026/09/09/crush-ctrl-r-history-search.md`.

### What v1.0.0 changed (2026-12-15)

- Both history queries stop at the **200** most recent entries (`LIMIT 200`).
- `ListAllUserMessages` **excludes sub-agent sessions**
  (`JOIN sessions … WHERE parent_session_id IS NULL`): a sub-agent's task prompt is
  stored as a user message but was never typed. `ListUserMessagesBySession` (one
  session) is unchanged apart from the limit.
- There are **five** `loadPromptHistory` call sites in `ui.go` instead of four.
- Bang mode gained `!!` (interactive terminal) and `!!!` (private); recall still
  restores the leading `!` as in §1.
- Unchanged: the per-session scoping of §1, the seconds-resolution ordering of §3, the
  reload race of §4 and the `ctrl+r` attachment binding of §6. The patch is still
  needed.

## 7. What our patch changes (`CRUSH_SHELL_HISTORY`, 2026-09-09)

Everything above describes **stock** Crush (v0.89.0, with the v1.0.0 changes just
listed). `client/patches/crush-shell-history.patch`, applied by default, changes four
things — read this section together with §§1-6, which document what it is changing.

1. **The submitted prompt is recorded in memory, not re-read from the database.** A new
   `historyPush` in `internal/ui/model/history.go` puts the text (or `"!"+command`) at
   the front of `promptHistory.messages`, and the submit sites no longer batch a
   `loadPromptHistory` that cannot see the row yet. Fixes §4. Consecutive duplicates are
   skipped, as bash under `HISTCONTROL=ignoredups`.
2. **History spans sessions.** `loadPromptHistory` always calls `ListAllUserMessages`;
   the session-scoped branch in §1 is gone. One history per project, the way a shell has
   one per user.
3. **Ordering is deterministic.** Both queries order by `created_at DESC, rowid DESC`
   (`m.created_at DESC, m.rowid DESC` in the joined all-sessions query) — in the `.sql`
   source and in the sqlc-generated `.go` mirror, since the build does not run sqlc.
   Fixes §3 without touching the seconds-resolution timestamp itself.
4. **`ctrl+r` opens a reverse search.** A new `internal/ui/dialog/history.go` (`History`
   dialog + `HistoryItem`) on `list.FilterableList`: typing filters fuzzily, `enter`
   inserts the entry into the editor unsent, `ctrl+r` again steps to the next match,
   `esc` closes. It reads `m.promptHistory.messages` rather than querying, so it can
   never disagree with what Up shows. **The key is shared, not stolen:** `ui.go` routes
   `ctrl+r` to the dialog only when no attachment is pending, checked before the
   attachments component sees the key; with attachments present it remains the delete
   prefix of §6. Both editor help blocks advertise it under the same condition.

`promptHistory.index` is also **initialized to `-1` at construction**, which stock Crush
never does. The field's sentinel for "not browsing" is `-1` while its zero value is `0`
— a valid-looking "on the most recent entry" — so anything that reads the index before
the first `historyReset()` sees a fresh UI claiming to be mid-browse. Change 4's guard
did exactly that and discarded the startup load, leaving Up dead until the first prompt
was sent.

The patch also extends one test double (`countingWorkspace` in
`internal/ui/model/session_busy_test.go`), which implemented `ListUserMessages` but not
`ListAllUserMessages` — nil once change 2 lands, and a panic in that package's tests.

**Ported to v1.0.0 (2026-12-15).** The dialog's list row embeds v1.0.0's shared
`pickerRow` (render cache, fuzzy match, focus) and draws through `newPickerFrame`, the
same parts as the stock pickers; v0.89.0's hand-rolled cache and sizing helpers are gone
upstream. A row's list ID is its history index, not its text, so a prompt that appears
twice (not consecutively) is two rows rather than a duplicate ID.

Work records: `tasks/archive/2026/09/09/crush-up-arrow-skips-last-prompt.md`,
`tasks/archive/2026/09/09/crush-ctrl-r-history-search.md`,
`tasks/archive/2026/09/09/crush-history-across-sessions-and-days.md`.

## 8. The patch system these changes live in

Every local change to Crush is a `client/patches/*.patch` applied at image build by
`client/entrypoint/03-build-crush.sh` under its own flag, with
`git apply --unidiff-zero`. Feature patches follow `CRUSH_AT_IMPORT`: default `1` in
`client/Makefile` (the maintainer wants it), default `0` in the build script (a bare
`podman build` stays stock). Read that script's header before adding one, and re-verify
every patch on a `CRUSH_TAG` bump (`tasks/archive/2026/12/15/bump-crush-to-v1.0.0.md`).
