Archive a completed task in the current repo.

Slug: `$SLUG`

Steps:

01. Determine the repo root — prefer `git rev-parse --show-toplevel`, else current
    working directory.
02. **Port-check for legacy flat archives.** Look for any files directly under
    `tasks/archive/*.md` (depth 1 only — anything already nested in `<YYYY>/<MM>/<DD>/`
    is fine). For each one found:
    - Determine its archive date via
      `git log -1 --format=%ad --date=format:%Y/%m/%d -- <file>`.
    - If the file has no git history (untracked or never committed), fall back to its
      mtime (`date -r <file> +%Y/%m/%d`) and flag this as a fallback when surfacing it.
    - Show the user the full list (file → proposed destination, with fallback flags) and
      ask whether to port them. If yes, `git mv` each into
      `tasks/archive/<Y>/<M>/<D>/<slug>.md` (or plain `mv` if untracked), creating
      intermediate dirs as needed. If no, continue without porting — note that the
      prompt will recur next run, since there's no state to suppress it.
03. If `$SLUG` is empty, stop and ask me which task to archive. List the contents of
    `tasks/` (top level only, not `archive/`) so I can pick.
04. Verify `tasks/$SLUG.md` exists. If not, stop, list what's actually in `tasks/`, and
    ask me to pick the right slug.
05. Compute today's date as `<YYYY>/<MM>/<DD>` (zero-padded). Ensure
    `tasks/archive/<YYYY>/<MM>/<DD>/` exists; create it (with intermediate dirs) if
    missing.
06. If `tasks/archive/<YYYY>/<MM>/<DD>/$SLUG.md` already exists, stop and ask whether to
    overwrite or pick a different destination name.
07. **Harvest durable knowledge into a reference doc, and reconcile existing ones** (per
    the "Reference documents" convention in `~/.config/crush/CLAUDE.md` — reference docs
    are an expanded, agent-facing `CLAUDE.md`, and archiving otherwise buries decisions
    in a don't-trawl bucket). Read the task's content and decide:
    - Does it hold **durable decisions / rationale / rejected alternatives /
      how-it-actually-works** that outlive the work? If so, **extract that into
      `tasks/reference/<topic>.md`** (create it, or update an existing reference doc it
      belongs to), **slim the task to a lean work record that points to the reference**,
      and cross-link both. Keep the *work log* (what was done, which gates passed) in
      the task.
    - Independently, **double-check the other `tasks/reference/*` docs** (and, if
      relevant, `CLAUDE.md` / `README.md`): does completing this task make any of them
      **stale** (a claim no longer true) or **incomplete** (a decision/subsystem now
      missing)? Update as appropriate.
    - Surface what you extracted/updated, concisely. If the task is purely mechanical
      with nothing durable to harvest and nothing to reconcile, say so and skip.
08. **Reconcile the project's other open tasks** (per "Reconcile the other open tasks"
    in github.com/billsix/runClaudeInContainer
    `tasks/reference/task-doc-conventions.md`). `git grep` `tasks/*.md` (not
    `tasks/archive/`) for the slug, the files and symbols the task changed, and its
    subject words; read each hit's relevant section. Where the finished work meets a
    prerequisite, makes a claim false, or did planned work, update the open task: an
    `**Update (<date>):**` note or a corrected line, citing the archived record by its
    `tasks/archive/…` path. Never change another task's status, priority or decisions;
    say in the report what you would change. Name, but do not edit, a dependent task in
    another mounted repo. These edits ship with the work (commit 2). Report each changed
    task in one line, or say none needed changing.
09. **Rewrite the task into a lean done-record** (the done-record rewrite — per the
    archiving convention in `~/.config/crush/CLAUDE.md`; done at archive whether or not
    a squash follows, so a scaffolded doc never reaches the archive). Normalize the
    whole doc into **one consistent past-tense voice** and fold the forward-looking
    scaffolding (a plan-shaped BLUF, "Context (read first)", Plan, Open questions; the
    `## Milestones` list stays, in the past tense with each commit, and each SHA is
    checked to resolve) into a short *what this did / what was built / decisions /
    verification* shape; set `**Status:** complete` with a
    `**Completed:** <today, YYYY-MM-DD>` stamp; keep the work log; and replace volatile
    `file:line` anchors with symbol references (they rot). A purely mechanical task with
    no scaffolding to normalize just gets its `Status`/`Completed` set. **Stage the
    rewrite with the work** (it ships in the work commit, commit 2 of the task's three;
    in a task with milestones it is the last milestone, a commit of its own with the
    voice pass over the reference documents the task changed), then check whether that
    work commit exists.
10. **Move the file — only once the work commit exists.** The archive move is its own
    commit (commit 3), after the work commit, never bundled into it. If `git log` does
    not yet show the work commit (the maintainer makes it by default), **stop here**:
    say the move is owed, record it in the task's `Status` (or the stack), and do steps
    10–11 later. Once it exists, `git mv` the file — never a plain `mv`, which leaves
    the old path tracked-deleted and the new one untracked. Outside a git repo, `mv` is
    fine.
11. **Triage the task's ad-hoc scripts — promote or remove** (per the "Ad-hoc scripts"
    convention in `~/.config/crush/CLAUDE.md`). If `tasks/adhoc/$SLUG/` exists, go
    through each script and decide:
    - **Reusable** — a checker / linter / report / proof-harness you would run again
      against future changes → **promote it**: move it to the repo's tools location
      (`tools/` if present — create it, or **fold it into an existing tool** — not a new
      invented dir) with a **light cleanup** (repo-relative, self-contained, a docstring
      saying *when to run it*); **update the relevant `tasks/reference/*` doc** to note
      it (what it checks, when to run it); and **investigate the repo's `Makefile`,
      `Dockerfile`, and entrypoint scripts** to see whether it should run as a make
      target — an existing gate (`format`/`check-*`/`test`), a new `## `-documented
      target, an **in-container step after setup** (checks needing generated/populated
      files live in `entrypoint.sh`, not a host-side target), and/or a Dockerfile
      dependency. Then **propose** the specific wiring, shaped to the gate conventions
      (a multi-step check script must propagate every step's failure; the real gate runs
      in the container) — but do **not** wire it in; leave that for me to approve.
      "Manual tool, documented, not gated" is a valid outcome (an informational audit
      shouldn't fail the build).
    - **One-shot** — a codemod / bulk edit whose job is done → **remove from version
      control**: `git rm -r` it if tracked (history survives in the work commits —
      `git log`/`git show` still recover it); `rm -rf` if untracked (note it had no
      history to preserve).
    - **Default to remove; promote only when the ongoing-use case is clear, and ask me
      when borderline.** After triaging every script you know about, the
      `tasks/adhoc/$SLUG/` dir **should be empty** — drop it. Treat that emptiness as a
      **spot-check**: **if anything is left over, it's a file you didn't account for —
      flag it to me, don't silently delete it.** If the dir didn't exist, skip silently.
      Report what you promoted (with any gate-wiring proposals) and what you removed.
12. Confirm the destination path (any reference-doc created/updated in step 7; any open
    task updated in step 8; any tool promoted / reference-doc updated / gate-wiring
    proposed in step 11; and any `tasks/adhoc/` removal). Then **stage by path**
    (`git add <paths>`, never `git add -A`) what steps 7–11 changed. Do not commit
    unless I authorized committing this session; say which step is owed, if any.
