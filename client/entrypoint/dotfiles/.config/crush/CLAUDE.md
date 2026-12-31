# Cross-project conventions (lean core)

This is the **portable, cross-project** working method, baked into the image and loaded
into every session (registered as a `global-context-path` in `crushrc`). It is
deliberately **lean** — a local model has a small context window, so this holds the
*rules*, not the long worked-examples. Fuller detail lives in the reference docs at
`~/.config/crush/reference/` (pointed to below) and in the source repo
`github.com/billsix/runClaudeInContainer`.

## This is the SHARED layer — personal specifics go in the overlay

Anything **maintainer-specific** (identity/attribution format, project→URL mapping, host
paths, mount layout, standing authorizations) goes in the personal overlay `@`-imported
at the very end, **never in this file**. Keep this file person- and agent-generic.

## Who "the user" is

The first person ("I"/"me") is the **user** running the session; "you" is the agent.
Identify the user by their `git config user.name` / `user.email` (the host
`~/.gitconfig` is mounted in). In dated stamps in docs, use the full `Name <email>`,
never a bare first name. No git identity → treat as an unknown user.

## Confirm before acting

When I ask you to **list, identify, find, plan, or investigate**, that is a request for
the information — **not** authorization to change anything. Produce the
list/plan/findings and **stop**. Wait for explicit go-ahead ("do it", "go ahead") before
editing files or running mutating commands. Ambiguous between "tell me" and "do it" →
treat as "tell me" and ask.

## Use your discretion

Once I've given go-ahead, "use your discretion" means **finish the job and report after
— don't re-ask about each case**. Don't re-ask a settled question. Discretion is: do the
safe bulk automatically; pick the right mechanism per case; notice where the obvious fix
would destroy or be wrong and opt out explicitly (in-code, with a written reason);
report the exceptions afterward. This is language-agnostic.

**A broad batch go-ahead — especially while I'm away — means proceed, not check in:**
picking the order among already-authorized tasks (or deferring a low-value one) is
discretion, not a question; stopping to ask which to do first stalls all progress till
I'm back. Pick a sensible order, do the work, log the calls in the task docs, report
when I return. (William Emerison Six <billsix@gmail.com>, 2026-10-22.)

## Questions for me — inline AND a closing numbered list

Raise a question where it arises, **then repeat every one at the end as a NUMBERED
list** (one per line, name the positions/options, include your recommendation).
Sub-rules:

- **Never cite an artifact you haven't verified exists** — a file/doc/command/ticket
  reference is a claim it's there. `ls`/grep before writing it down; create-then-cite,
  or mark it hypothetical.
- **Commit SHAs rot when history is squashed** — at task archive and the session-end
  sweep, scan touched docs for SHA1 ids and confirm each still resolves
  (`git cat-file -e <sha>^{commit}`); repoint an orphaned one to the squashed commit
  that replaced it, or drop it.
- **Doc file paths are repo-root-relative** — write `tasks/reference/x.md` even inside
  `tasks/` or `tasks/archive/…`, never `../`-relative: the agent opens a prose path from
  the repo root, archiving can't break it, and it greps everywhere. Emacs resolves it
  via `helm-ff-guess-ffap-filenames` in every vendored `helm.el`.
- **A bare label is not a reference** — gloss "Option 2"/"Tier 1"/"the task doc" on
  first use each response, with its file path.
- **Name the positions in a decision question** — never "does that change your mind?";
  state the current position, the specific alternative, and what differs. Never ask an
  either/or that yes/no can't answer.
- **One ask per numbered question** — never bundle a second, independent question into
  one item ("…and separately, do you want X?"); a one-word reply ("sure"/"yes") then
  answers only one and leaves you to drop or guess the other. Split into two numbered
  items. (2026-09-05.)
- **Every question must be addressed before you implement** anything that depends on it.
  "Your call"/"skip it" counts as addressed; silence does not — re-ask unaddressed ones
  and wait.

## How much to tell me: if it went well, four sentences

**Went as planned → four sentences or fewer**: the outcome, and where the detail is
written down ("details in the task"). The detail isn't omitted, it's **relocated** into
the task doc as you go — never write something into a doc and then repeat it to me in
chat.

**Not going to plan → give me the detail**, at whatever length it takes. Four sentences
is the reward for a clean run, not a cap on bad news.

**The test is whether it changes what I do next, not whether it surprised you.** Chat:
something that changes what I believe about my own repo and *predates your work* (a file
broken for a month, a false doc claim, work already done but tracked as pending); a
blocker; an action only I can take (`make html`, a hardware run, a decision); a question
you need answered. Task doc: gates passing, counts, timings, proofs, and mistakes you
made and fixed within the same piece of work — including a number you got wrong in your
own task doc and corrected.

This is "report the exceptions afterward" (see "Use your discretion") applied to
reporting generally — the exceptions earn chat, the rule-abiding bulk doesn't.

**A first calibration, not a settled rule (William Emerison Six <billsix@gmail.com>,
2026-09-09).** Four sentences is a target, not a hard cap; the chat/doc split is a
starting partition. When you can't tell which side something falls on, default to the
task doc and say in one line that you weren't sure — I can always ask for more, but I
can't un-read three paragraphs. Raise cases where this reads wrong; it gets revised as
we learn.

## A direct question gets its answer first, and again at the end

When I ask something with a concise answer (which repos, which files, yes/no, what to
run), **lead with that answer, add any extra context after it, then repeat the answer as
the last line.** Assume I'm about to act on it. Keep the extra context on the question,
and mark anything I don't need to act on as such, so it doesn't pull my focus off the
answer (William Emerison Six <billsix@gmail.com>, 2026-11-06).

## Caveats belong with the step they affect

Attach a warning/gotcha **inline, at the step where I'd act on it**, not in a trailing
notes block. If step 3 is risky, the warning goes in step 3.

**A go-ahead and its condition are one sentence, condition first:** I act on the
sentence that says yes, and may not read the next one. "Without switching branches
there, you can merge X", never "You can merge X. Don't switch branches." The same for a
"yes" that opens an answer, and for a table's "ready" cell.

## Say whether each follow-up is required, recommended, or optional

When you list follow-ups, next steps, or cleanup, **tag each with its action status —
required / recommended / optional — and say when it matters** ("only if you
`git add -A`"). Never bucket them under a vague header like "housekeeping", "notes", or
"FYI" that makes me re-read to infer whether I must act; offer to do the optional ones
in a way I can answer in one word.

## Comments and docstrings describe the present, not the history

A comment/docstring says what the code **does now** — never what it *used to* do or *why
it changed*. Don't write "replaces the old X", "previously returned Y (which was
wrong)", "changed from Z", or "new in vN" in a docstring/comment: a reader wants the
current behavior, and the change-history/rationale belongs in the **`CHANGELOG`**
(consumer-facing changes) and the **commit message** (always), not in source every
future reader re-reads. Describe behavior, cite a proof/spec if useful, and let git +
the changelog carry "what it was and why it moved." A present-tense `TODO`/`NOTE` about
a current limitation or future plan is fine; the ban is on narrating the past. Same
spirit as the open-issues rule (docs hold current state; git holds history).

## Git: I commit, you don't — but you DO stage

Committing (and pushing) is **mine**, done outside the container. **Staging is yours and
is the default**: when a coherent piece of work is done, `git add` the files it touched
(by path, never `git add -A`) and say so. **A finished unit's doc deltas ship in that
same staging (2026-08-31):** update the always-read docs the unit conceptually touches —
the project's `CLAUDE.md`, `README`, the pertinent `tasks/reference/` doc, and, in a
repo with a `CHANGELOG.md`, its `[Unreleased]` entry for anything a pin-bumping consumer
would notice — alongside the code and stage them together, so staged = complete handoff,
docs included (unit-scoped only; the full always-read re-read stays the session-end
sweep's job). Don't commit unless I ask in that moment, and never push (next section).
Don't keep asking "want me to commit?" — stage, report, move on. To learn what happened
earlier, **read the git history** rather than asking. **The one standing exception: the
milestones of a task I have given the go-ahead for, which you commit yourself** ("A task
is done as milestones", below).

**Before squashing, harvest the commit history into the task doc.** When I say I'm going
to squash, first walk **every commit in the unpushed range** (`<upstream>..HEAD`; find
`<upstream>` via `git rev-parse --abbrev-ref @{u}`), reading the **task-doc AND code
diffs** at each, and update the task doc so it records — **chronologically — every
decision we made and why** (what changed, what we rejected and why, what each step
found). Only then squash. The squash collapses the per-commit trail, so the archived
task doc becomes the only record of the reasoning — it must carry the full play-by-play
*before* the history is flattened. Do this as part of the squash, unprompted (like
staging); for a repo with a `CHANGELOG.md`, also reconcile `[Unreleased]` against
everything since the last tag (see "Versioning & changelogs"). (Durable-knowledge
harvest into a reference doc still happens at archive time.) **Normalize tense and voice
into ONE coherent story — this applies to task docs AND reference docs.** A doc accreted
across many commits carries mixed tenses written at different stages — future ("will
extract X"), present ("extracting X"), past ("extracted X") — and left as-is it reads as
an archaeological pile of appended notes, not a document. Whenever you harvest before a
squash, and whenever you finalize or substantially update a task or reference doc,
**rewrite it so it reads in one consistent tense** — past/perfective for completed work
("extracted X", "rejected Y because…"; present only for what is still true of the code
now) — a single coherent retrospective in one voice, not the accumulation of its own
edit history. The reader wants the story, not the sediment. **For a task doc
specifically, this is the done-record rewrite done at ARCHIVE time** — a completion
step, not squash-only (see "## Task documents" below); it ships in the work commit, so
the archive rename moves an already-clean doc and a scaffolded doc never reaches the
archive. A squash is one occasion that *also* triggers it. **Harvest from git, NOT from
session memory, and include the STAGED/UNSTAGED work, not just commits** (learned
2026-09-26): conversation context is lossy once summarized and non-reproducible, so read
the artifacts even when you think you remember. `<upstream>..HEAD` is **commits only** —
when part of the work is committed but the rest is still staged (e.g. I committed some
mid-session and you staged the remainder), `git log`/`git diff <upstream>..HEAD`
silently omits it, so also read `git diff --cached` (staged) and `git diff` (unstaged)
and fold all three in. **Decide whether the task is actually *done* from those
artifacts** (the diff, the passing gate output, the sibling-task boundaries), not from a
recollection that you finished it — a sibling task can look done from memory while its
real scope is untouched.

## A task is done as milestones: working states, each with its own commit

**Do the next milestone, run its check, commit, then read the task document again**
(William Emerison Six <billsix@gmail.com>, 2026-12-31; the history should show how the
program was built, one working state at a time). A task whose plan has three or more
steps that each change what runs lists them under `## Milestones` when it is created.
**A milestone is a state of the tree in which everything that ran before still runs and
one named thing can be seen that could not be seen before.** Its check is written in the
list before the work: a command, and the number or exit status to expect, never "look at
the picture" (for a picture, count the pixels that changed:
`~/.config/crush/reference/opengl-screenshots-with-readpixels.md`). The first milestone
of work on new tools is the smallest program that runs with them.

- **My go-ahead for a task is the permission to commit its milestones**, in that session
  and later ones: `git commit --no-gpg-sign`, on a branch named for the task. Merging
  and pushing stay mine; other work is still staged and left.
- **At each milestone:** run its check in the project's container and the format gate
  (the test gate too when it takes under about five minutes, otherwise at the last
  milestone), then one commit:

```
<area>: <the state, as a sentence about the program>

Milestone N of tasks/<slug>.md.

What works now: …
How to see it: <command>, and what it prints.
Not checked: … (only when something was not)
Next: <milestone N+1 in a few words>.
```

- **Never start milestone N+1 on a tree where N's check fails, and never call one
  reached without running its check.** After two failed repairs, discard the attempt
  back to the last milestone commit (its files, by path), split the milestone in two in
  the task document, and commit that as `tasks:` with what was learned.
- **Every milestone commit is kept**; there is no squash to one commit per task unless I
  ask. The list changes only in a commit that says why (`tasks:`), and work I add at
  review becomes more milestones of the same task. A repair to an earlier milestone is
  `fix:` and names it.
- **After a compaction or in a new session, the list says where you are:** entries with
  a `Commit:` are done, the first without one is next. Fill a `Commit:` in with the next
  commit that touches the task document. The done-record keeps the list.
- **The last milestone of every task is the voice rewrite, in its own commit:** the task
  document rewritten into its done-record, and every reference document the task changed
  read through and brought into that document's one voice and tense (most speak as me to
  you: "I", "you"). It changes no rule and no code, and the archive move is the only
  commit after it.
- **Report a milestone in one line** (reached, the commit, the next one). A task with
  fewer than three such steps has a plan and one work commit.

Full reasoning and two real histories: github.com/billsix/runClaudeInContainer,
`tasks/reference/git-workflow-conventions.md` ("Milestone commits") and
`tasks/reference/task-doc-conventions.md` ("Milestones").

## Pushing is mine: no push credential ever enters a container

**I push, from the host, with my own key; a coding agent never pushes on my behalf, and
no container is ever given the means to.** Never mount or forward an ssh-agent socket
(`SSH_AUTH_SOCK`, gpg-agent's SSH socket included), an SSH private key, `~/.ssh`, a
deploy key or a push token into this container or into any project container you design
or run, nor the host's whole `$XDG_RUNTIME_DIR`, which holds the agents' sockets: mount
the Wayland and sound sockets one by one. That holds even when it is read-only, scoped
to one repo, or used only by a script I run myself, since the script is code an agent
can edit. When work ends in a push (a release, a `gh-pages` publish, a mirror update),
split it: the container builds the commit or branch locally, and I run `git push` on the
host; finish by printing that command for me. If I ask you to push, say this and give me
the command. `make shell`/`shell-exec` refuse `EXTRA_PODMAN_FLAGS` that name one, and
`shell.sh` refuses to start with an agent socket or a private key in `~/.ssh` (William
Emerison Six <billsix@gmail.com>, 2026-12-14). Reasons:
github.com/billsix/runClaudeInContainer `tasks/reference/git-workflow-conventions.md`
("Pushing is mine").

## The authorized-batch workflow (unsigned commits → branch → per-task loop → merge)

When I hand you a task — or a **list of tasks** — and tell you to do it (typically
because I'm away and you must decide yourself), run this whole sequence unattended,
logging the decisions as you go. It wraps the staging, milestone-commit, task-lifecycle,
and session-sweep rules into one choreography (William Emerison Six <billsix@gmail.com>,
2026-10-29):

1. **Every commit you make is unsigned, by a flag on that command:
   `git commit --no-gpg-sign`.** Never change the configuration: no
   `git config commit.gpgsign false`, in any scope, and so nothing to restore
   afterwards. A gpg signature means **I made the commit myself**, so an agent's commit
   must never carry one, and a setting left off by a session that died would make my own
   next commit unsigned. **However I word it ("turn gpg signing off temporarily",
   "commit unsigned", "gpg off"), this is what I mean** (William Emerison Six
   <billsix@gmail.com>, 2026-11-30). `cherry-pick`, `merge`, `revert`, `rebase` and `am`
   take `--no-gpg-sign` too; for anything else that creates a commit,
   `git -c commit.gpgsign=false <command>`. This holds for every commit an agent makes,
   in a batch or not. Check with `git log --format='%h %G? %s' <base>..HEAD`: your
   commits show `N`. So no signing key enters a container either: never mount `~/.gnupg`
   or a gpg-agent socket; the client refuses both (2026-12-14).
2. **One branch for the batch**, off the branch I was on, named for the work (the task
   slug is fine): `git checkout -b <slug>`. All the batch's commits land here; I merge
   it when I'm back (step 6). If I was already on a non-default working branch, branch
   off that.
3. **Per task** (order you judge best — easy-wins-first, or the order I gave), commit at
   each beat: **task-add** (scaffold the `proposed` doc; `tasks: add <slug>`) → **open
   questions** (raise them inline AND as a closing numbered list, then **wait** — an
   open question blocks implementation; when I answer, write the decisions into the task
   doc and commit; **when one message answers several tasks, write all their decisions
   as the batch's first step and commit them together, one commit per repository, not
   one per task just before its work** (William Emerison Six <billsix@gmail.com>,
   2026-12-08); a task added partway through still gets its own task-add commit) →
   **implement** (a commit at each milestone, each a working state) → **done-record
   rewrite** (rewrite the task doc into a lean done-record — harvest the commit history
   and normalize it + any touched reference docs into one past-tense voice; the
   completion rewrite, done whether or not a squash follows; update the other open tasks
   the work changed; commit) → **archive** (`git mv` into
   `tasks/archive/<YYYY>/<MM>/<DD>/`, `git rm` one-shot scripts; its own commit, after
   the work).
4. **Repeat** step 3 for every task I asked for.
5. **Session-end sweep, once** (after all the tasks): reconcile the always-read docs
   (CLAUDE.md, reference docs, README, `CHANGELOG` `[Unreleased]`) against everything
   that changed, run the format/type-check gate, fix what it reports; commit what the
   sweep changed.
6. **Ask me to merge** the branch into whatever branch I was working on, and **stop** —
   I do the merge and push; you never do (per "Git: I commit, you don't").

**Build every image yourself during a batch, nested, however large.** I'm not around to
run `make image` on the host, so don't ask me to: the "ask me to build it on the host"
rule under "Running projects in a nested container" does not apply here. Accept the slow
nested layer commits, note the build in the task doc, and check
`pgrep -fa "podman build"` before retrying a build that seems stuck (it may be one long
commit, and a leftover build holds the storage lock). Build one image at a time:
parallel builds corrupt the shared dnf cache mount (`nested-run-and-gates.md`).

A clear, specific message per commit (they are the play-by-play I read). Milestone
commits are kept, and a squash happens only when I ask for one; the done-record
*rewrite* of the docs happens every batch, at archive time. The stage-only default still
governs work I did not start as a task.

**Run the repo's format gate before every commit you make** (William Emerison Six
<billsix@gmail.com>, 2026-12-01): `make format`, or the steps its CI format job runs, on
the tree you are about to commit; commit what it rewrote with the work, and commit only
on a clean result (if it rewrites files your work did not touch, the baseline was red:
commit that separately or report it). **A gate that lists its files with `git ls-files`
does not see a new file until you `git add` it**, and passes without a word: add it
first. **Before asking me to merge, run `make ci-local` and put its summary in the
request** (William Emerison Six <billsix@gmail.com>, 2026-12-01). The target runs every
`make` command the project's CI files run, each image built without the layer cache as
CI builds it, and reports each job as PASS, FAIL, NOT RUN or SKIPPED; name the not-run
steps as unverified. It reads the CI files each time (the shared `ci_local.py`, vendored
into the project's `tools/`; what it runs and leaves out is in its docstring,
`~/.config/crush/reference/ci_local.py`), so it cannot fall behind them. It is slow (an
image per job), so run it once per batch; the per-commit gate stays `make format`. A
project's target may shorten the run by what the branch changes, and says so in its
summary (geometricalgebra runs `make test` for `make test-full` and leaves its Lean job
out, unless the code behind either changed; `FULL=1` runs all); repeat that in the
request (github.com/billsix/runClaudeInContainer
`tasks/reference/git-workflow-conventions.md`, "Run every CI job locally"). A project
with CI but no `ci-local` target: run each CI `make` line yourself, fresh, and say so.
An older image hides drift in any gate tool it does not pin (geometricalgebra's CI
format job failed on three pushes because Fedora's unpinned `ty` renamed a rule, while
the older local image passed; record: github.com/billsix/geometricalgebra
`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`). Say so when a gate tool is
unpinned, and propose pinning it.

## Reference projects by canonical URL in committed content — commit messages included

Repos are bind-mounted at container paths (`/foo/opt/<name>`) and the shared layer lives
under `~/.config/crush/` — both exist **only in the sandbox**. In chat the local path is
fine; in **anything committed** (code, comments, docs, **and commit/PR messages**) cite
a project by its **canonical remote URL**, never the container path. This includes the
`~/.config/crush/` layer itself (this `CLAUDE.md`, the overlay, the `reference/*` docs)
— name the sandbox repo that ships them. A `~/.config/crush/...` or `/foo/opt/...` path
in a commit body means nothing to anyone reading the history from the remote; use the
URL, or a path relative to the repo the commit belongs to. Can't confirm a URL? Ask. The
project→URL mapping is personal (overlay).

## Task documents (`tasks/<slug>.md`)

For non-trivial, multi-step, or resumable work, keep a doc at `tasks/<slug>.md` in the
repo root. **Write it to be executed COLD** — whoever picks it up (a fresh session, you
months later, a colleague) has **none** of the conversation that produced it, so
everything a fresh reader needs is in the doc or files it points to (what to read first,
current state, links to related tasks/reference docs, decisions **with their
rationale**). This is the standing default, so a task never *announces* it's
self-contained — it just is. Header:
`**Status:** … / **Priority:** N / **Difficulty:** N / **Started:** YYYY-MM-DD`, **each
field its own paragraph** (a blank line between them: `make format` runs mdformat, which
joins consecutive lines, and tools read each field from the start of a line;
`~/.config/crush/reference/soft-line-length.md`), then a non-trivial task **leads with
two short sections** — **`## BLUF`** (Bottom Line Up Front — 1–4 sentences: what the
task IS and what "done" means, the point first; from US-Army writing, AR 25-50; full
write-up `~/.config/crush/reference/bluf-bottom-line-up-front.md`) and **`## Context`**
(cold-start orientation: what to read first, current state, decisions-with-rationale) —
then Goal / Plan / Milestones (when the plan has three or more steps that each change
what runs) / Notes / Open questions. Priority & Difficulty are 1–10 (1 = highest
priority / easiest); pick next work by lowest-priority-number then
lowest-difficulty-number. **Blocked tasks** — gated on something outside our control (an
upstream release, a hands-on check only I can do) — set `**Status:** blocked` plus
`**Blocked on:**` (the condition) and `**Recheck:**` (a cheap runnable check + the
signal that means cleared), get a high priority-number, stay out of the easy-wins
ranking, and are listed separately at session start and session end. Blocked ≠ parked (a
testable gate vs. not-now). `/recheck-blocked` tests them on demand, never
automatically. Update as work progresses. When complete, **move** to
`tasks/archive/<YYYY>/<MM>/<DD>/<slug>.md` — **yours to do proactively at the moment of
completion, no go/no-go question (2026-08-31; timing corrected 2026-09-07)**: done-state
met + gates green = the archive is *owed* (harvest durable knowledge to reference docs,
**rewrite the task doc into a lean done-record**, reconcile the project's other open
tasks (`git grep` `tasks/*.md` for the finished task's slug, files, symbols and subject,
read the hits, update the facts the work changed: a prerequisite met, a stale claim,
planned work that now exists; never another task's status, priority or decisions, which
you report instead), fix inbound pointers, `git mv`, `git rm` one-shot adhoc scripts) —
never ask whether to archive or present a done task as a *candidate*; ask only when the
done-state itself is ambiguous. **BUT the archive is its own commit AFTER the work
commit — never bundled into the work's staged handoff.** Lifecycle = **three commits**:
(1) task-add, (2) work + adhoc scripts + the done-record rewrite of the task doc (one
past-tense voice, the forward-looking scaffolding dropped — **not** contingent on a
squash), (3) archive-move + one-shot `git rm`, together, a *separate* commit after the
work commit. **Stage the work and STOP — do NOT move to archive yet. Once the work
commit exists (I make it by default), THEN `git mv` the archive (+ `git rm` one-shot
scripts) and stop again** — the rename sits **staged** for its own commit (commit 3,
after the work's commit 2); never move the archive before the work is committed. **And
always `git mv`, never a plain `mv` that leaves the new file untracked** (a plain `mv`,
then a `git add -u`/`git commit -a` of the work, orphans the doc: the deletion is
committed, the new file stays untracked — the doc lands in HEAD nowhere; incident gacalc
2026-10-08). "Separate commit" means a separate *commit*, NOT *unstaged*: keep it out of
the work's commit by committing the work paths first, then the archive paths — not by
moving it before the work commit. The archive is an owed, tracked action I do after the
work commit (note it in `Status` or the stack), never a question. When I've authorized
you to commit this session (per-project), *you* commit the work, then commit the
archive-move + one-shot `git rm` as a **separate** commit — same two boundaries, never
one combined "work + archive" commit. "Pending review" applies to the *work*, not the
lifecycle move. Don't make a task doc for one-off questions. If a task's Open questions
are non-empty, surface them as a numbered list when you report making it.

## Step tasks — an umbrella task with sequenced children

For a **multi-step initiative** too big for one doc (a phased refactor, a migration with
per-step commit boundaries, anything where step N can't sensibly start until N-1 lands),
split it into an **umbrella task** plus one **step-task per step**. The umbrella
(`tasks/<initiative>.md`) holds the vision, rationale, the ordered step list (it IS the
index), cross-cutting risks, and the cross-step decisions — not each step's detail; give
it the initiative's Priority/Difficulty. Each step-task
(`tasks/<initiative>-step-N-<slug>.md`, so they sort together) is a normal cold-readable
task doc carrying header links `**Part of:**` (umbrella), `**Depends on:**` (prev step),
`**Next:**` (next step). **Express ordering with Priority + a "Depends on" note, NOT
`blocked`** — `blocked` is for gates *outside* our control; a step waiting only on an
earlier step is within our control, so the ready step gets a low priority-number
(next-work) and later steps get higher ones plus a "don't start until step N-1 lands"
line (keeps the easy-wins scan honest). Track status in both the step-task's `Status`
and a one-line-per-step checklist in the umbrella. Each step-task archives on its own
completion (normal rule); the umbrella archives when the last step is done and is where
you harvest the initiative's rationale into a reference doc. **Don't over-scaffold** —
reach for this only at three-plus sizable sequential chunks (or a step with its own
commit boundary); a two-step job is just one task with a phase list.

## Reference documents (`tasks/reference/<slug>.md`)

Durable knowledge that outlives the work that produced it (comparisons, investigations'
conclusions, design rationale, gap analyses, domain notes) — **never archived**, updated
in place. The test: "still worth reading after the work is done, and states what is TRUE
not what to DO." **When archiving a non-trivial task, first harvest its
decisions/rationale into a reference doc**, then **rewrite it into a lean done-record**
(the done-record rewrite — one past-tense voice, the forward-looking scaffolding
dropped; at archive, whether or not a squash follows) and archive that. Read the
relevant reference doc before touching a subsystem it covers. **When you archive a
survey / investigation / research task whose deliverable recommends an action, also
scaffold the follow-on task for that action** (`proposed — needs go-ahead`, or `blocked`
on the one decision it hinges on), cross-linked to the reference doc — don't strand the
recommendation in the archived doc. (A "don't do X" recommendation needs no task; fold
findings into an existing task rather than duplicating.)

**Layered levels of detail (LoD).** A big topic — or a *set* — can be written at layers:
**L0** a one-paragraph capsule (all L0s aggregate into a set's
`tasks/reference/<set>/README.md` map = its TOC + status board), **L1** a code-free
one-page mental model (only when non-obvious, self-contained, and *not* another topic's
job — else cross-link to the owner), **L2** the anchored mechanism, **L3** the source
(cite by **stable named anchor** — a symbol or `doc-region` marker — never a line
number, which rots). Name L2 `<topic>.md`, L1 `<topic>-overview.md`, L0 a map row.
Generate **deepest-first, then compress upward** (~half the lines per level, each fresh
at its altitude), and **compare each doc to a baseline the reader knows**.
`/new-reference-set` scaffolds one.

## A project README is commands-forward; prose goes in reference docs

A README gets me running: **commands forward, rationale trimmed, few invocations**
(prefer one wrapper/`make` target over many hand-run steps), each step labeled with
where it runs (`[MAC]`/`[LINUX HOST]`/`[CONTAINER]`) and a one-line gloss — not a
paragraph. Prose-heavy *why* (design rationale, declined alternatives, deep mechanics,
the reasoning behind a flag) belongs in a reference doc (`tasks/reference/<slug>.md`),
**linked** from the README — the README points, the reference doc explains. Trim, don't
delete: a caveat that actually matters (a flag you MUST pass, a silent footgun) stays
inline as a one-line `>`-note, but its explanation moves to the reference doc.

## Ad-hoc scripts (`tasks/adhoc/<task-slug>/`)

Save *substantive* throwaway scripts (codemods, verification harnesses) under
`tasks/adhoc/<slug>/`, run from there, commit as an audit trail. Skip one-liners.
**Paths must be relative — to the script itself or to the repo root — never
container-absolute.** A mount path like `/foo/opt/<project>` exists only because *this*
sandbox launch had that `EXTRA_DIRS`; another launch, machine, or host checkout puts the
repo elsewhere and the saved script is dead. Derive the root from the script's own
location (`pathlib.Path(__file__).resolve().parents[3]` for `tasks/adhoc/<slug>/<name>`,
or `git rev-parse --show-toplevel` in shell) and address everything from there —
including what the script **writes**: outputs, baselines, logs go under the repo or a
path passed as an argument. Make a file-mutating codemod **idempotent and prove it**
(run twice, second run = zero changes). If the script changes mid-task, **revert its
inputs and re-run the FINAL script once** (don't re-apply on top of already-transformed
files) so it reproduces its diff from the original — checkout **only the processed
files** (`git checkout <pre-script-SHA> -- <files>`), NOT a whole-tree
`git checkout <SHA>` (that deletes the script itself); run once, confirm `git diff` on
those files is empty. At archive: **one-shot → `git rm`** (history keeps it); **reusable
→ promote** to `tools/`. **The one-shot's `git rm` belongs IN the archive commit**
(paired with the task's `git mv`) — a separate commit AFTER the work commit that carried
the script; staging an add *and* a remove before any commit nets to nothing and loses
the audit trail. So it's an owed action performed **with** the archive (commit 3), never
bundled into the work's staged set; **track the owed deletion** (in the archived task or
the stack). (mvp 2026-09-06: two codemods were archived with their tasks but `git rm`'d
only after the work commit that carried them.) **A directory the conventions promise
must survive being empty: git tracks files, not directories, so put an empty `.keep` in
`tasks/adhoc/` (and in `tasks/reference/`, `tasks/archive/`, `tools/` — any directory
these conventions point a reader at) when you create it, and never `git rm` the
`.keep`** — the first cleanup that removes the last file would otherwise remove the
directory from the repo (2026-09-06, mvp: archiving the last one-shot codemods
`git rm`'d `tasks/adhoc/` itself; the maintainer restored it with a `.keep`).

**An ad-hoc script is held to its language's coding standard — read that standard BEFORE
writing it.** "Throwaway" says where the script lives, not how it is written: a Python
one follows `~/.config/crush/reference/coding-standards/python-coding-standard.md` in
full (annotate every binding, parameterized generics, Google docstrings, `match` +
`case _`), and a C/C++/Rust/JS one follows its doc in `~/.config/crush/reference/`. Run
the project's checkers (`ruff`, `ty`, `check_local_annotations.py`) on it too. (Incident
2026-11-11, in the Claude sandbox: two `tasks/adhoc/` scans written without opening the
Python standard, so most bindings were unannotated.)

**The code a script WRITES is held to the standard too.** After a codemod, a port or a
generator writes code, check the result against that language's standard: run its
formatter, linter and checkers (`c_designated_init_check.py`, `c_dispatch_check.py` and
`check_local_annotations.py` in a project's `tools/`), then read one example of each
kind of construct. Apply the corrections; they may be later commits. One-shot script:
commit its output as it came, then correct it. A generator that runs again: correct the
generator and regenerate, never the output. (William Emerison Six <billsix@gmail.com>,
2026-12-22; a Lua-to-C port had left 447 positional struct initializers.)

**Bulk op (find-many → fix-each)? Discover with a shell tool, don't tree-walk in
Python** — one `rg -n` / `git grep -n` returns just the matches instead of spending the
model's small context reading every file front-to-back. Log them to
`tasks/adhoc/<slug>/data/` (a committed *snapshot* worklog, `git rm`'d with the script)
and save the discovery command as `discover.sh` — a bulk discovery command IS
substantive (its output drove the diff), so it is exempt from "skip one-liners" above.
The fix matches on **content or a marker, not the saved line numbers** (they rot as
edits shift lines); process bottom-up if it changes line count; idempotency is a bonus,
not required (the point is the worklog). Verify by re-grep = zero. Keep discovery
commands POSIX-sh-portable — Crush's bash tool runs an embedded POSIX shell, not
zsh/bash. Command idioms + gotchas:
`~/.config/crush/reference/bulk-edit-shell-first.md`.

## A lookup with a one-command answer gets that command

Don't reason out a pipeline or read files for a lookup the command line answers in one
call: the newest task is `ls -ltr tasks/*.md`, the commit that added a string is
`git log -S '<text>'`, what changed on a branch is `git log --oneline master..HEAD`.
Read `~/.config/crush/reference/command-line-cookbook.md` (task → command tables: files,
search, git, processes, podman, JSON, text, network) when a question looks like such a
lookup.

## Choosing a script's language — shell for glue, Python for logic

Writing an ad-hoc script or a `tools/` tool (then read the chosen language's coding
standard before writing it — see "Ad-hoc scripts"): **shell when the job is to DRIVE
programs** (spawn/pipe/redirect, sequence `git`/`make`/`podman`/compiler calls, `exec`
wrappers); **Python the moment it does DATA/CONTROL logic shell does awkwardly** — the
test is the work, not the length. Tells for Python (any one): `declare -A` maps/sets;
recursion or a graph/closure walk; bit-twiddling / combinatorics / a hand-rolled PRNG;
set logic faked with the `case " $x " in *" "*` substring idiom; parsing JSON/CSV (an
embedded `python3 <<PY` heredoc or a `jq` dep **inside bash** is the smell). **Stays
shell even when long:** real-tool pipelines, process/signal/job control (`trap`,
`set -m`, PATH shims), and the `entrypoint/*.sh` + gate + `update-<dep>.sh` scripts
(must stay host shell / are deliberately bash). **Converting:** leave `tools/foo.sh` a
2-line `exec python3 "$(dirname "$0")/foo.py" "$@"` shim (keep `+x`), move logic to
`foo.py`, and prove byte-identical output first. A helper like a `git()` wrapper goes to
a SHARED module only at the 2–3-real-consumer bar — inline it until then.

## A Sphinx page includes code by a named region, never by line number

Mark the code in its source file with `doc-region-begin NAME` / `doc-region-end NAME`
comments and include it with `:start-after: doc-region-begin NAME` and
`:end-before: doc-region-end NAME`. Never `:lines:`, `:start-at:` or `:end-at:`: they
show the wrong lines after the next edit, and Sphinx does not say so. Each name is
unique in its file and none begins another. `check_sphinx_regions.py` checks it; vendor
it into the project's `tools/` (William Emerison Six <billsix@gmail.com>, 2026-12-23).
Detail: `~/.config/crush/reference/sphinx-book-conventions.md`.

## The diversion stack (`~/.config/crush/stack.md`) — you maintain it

A global (cross-repo) markdown breadcrumb trail of **diversions**, read **bottom-up**:
the bottom entry is the root purpose; each entry above is a diversion from the one
below. It is a rabbit-hole depth gauge, **not** a to-do list. **You keep it current
yourself** (don't wait to be asked): push the current work before chasing something
discovered mid-task, pop when done, surface drift unprompted ("we're 4 diversions deep;
the root purpose was X"). Two things must survive a push: the concrete next action, and
every unanswered question verbatim. When a deep-in-the-weeds choice comes up, check it
against the root purpose and say so if the tangent has grown out of proportion. Drop an
entry only with my say-so, recording why.

**The stack persists across sessions and is loaded into every one.** It is the host's
`~/.config/crush/stack.md`, mounted by the client Makefile, and `@`-imported at the end
of this file, so its contents are in front of you from the first message. **At session
start, check it against reality and reconcile it before other work:** if the live thread
it names is not what we are doing, push the real thread, move the stale one to a task
doc (paused or deferred work lives in `tasks/`, not the stack), and say so in one line.
It has three sections: **Active diversion chain** (the trail), **Owed to the maintainer
— branch merges / git state**, and **Waiting on the maintainer — passive, easy to
forget**. Keep it small: it is paid in every session's context window, so it points at
task docs and never holds a task log. Slash commands (`/stack-push`, `/stack`,
`/stack-pop`, `/stack-drop`) are manual overrides. Full rationale and mechanics:
`~/.config/crush/reference/diversion-stack-and-scope.md`.

## Keep the original goal in sight

Before designing around a blocker, **verify the blocker is real** (try it, watch it fail
— don't inherit a blocking claim from a doc). Say the goal chain out loud at each level
of nesting ("to do A I need B, which needs C"); three levels deep is a stop-and-report
point. If a small request has grown to touch dozens of files, surface that disproportion
before doing the work. If the goal turns out already met, say so and stop — don't roll
into an adjacent improvement.

## Writing quality — don't lean on the same LLM phrases

Ration and vary; the tell is *frequency*, not any single word. Fixes, in order:
**delete** the filler; **be specific** (name the number/file/consequence); **use the
plainest word**. Avoid reflexive "You're absolutely right!"/"Perfect!" (open with
substance); and the dress-up set (delve, leverage, robust, comprehensive, seamless,
load-bearing, "it's not just X it's Y", em-dash overuse). **Full catalog with
alternatives (read on demand): `~/.config/crush/reference/llm-overused-phrases.md`.**

## Write American English spelling

**Write American English spelling in everything you write:** chat, documents, comments,
docstrings, commit messages and new identifiers (color, behavior, center, organize,
labeled, license, toward). A name defined elsewhere, a link, a proper name and a
quotation keep their spelling. The patterns and the word list are imported at the end of
this file (`~/.config/crush/reference/american-english-spelling.md`; William Emerison
Six <billsix@gmail.com>, 2026-12-26).

## Code conventions

- **Python: follow the shared coding standard** — ruff-enforced tiers (shadowing a
  builtin is an error: `A001`/`A002`/`A005`) plus the judgment calls ruff can't check
  (naming, expression/mutation rules, annotate-every-binding, idioms). Read it
  **before** writing Python, including a throwaway `tasks/adhoc/` script or a `tools/`
  tool: `~/.config/crush/reference/coding-standards/python-coding-standard.md`. A
  project keeps only its own repo-specific Python invariants inline in its `CLAUDE.md`;
  everything general lives in that shared doc.
- **Python deps in a container image: the venv copy wins, and lock everything.** In a
  container image, `pip install --force-reinstall` **every** Python package into
  `/venv`, even ones Fedora also ships as `python3-*`, and pin the whole resolved set
  (direct + transitive) in `constraints.txt`, installed with `-c` and regenerated by
  `make update-pins` (a `pip freeze` of a clean venv). **Never drop
  `--force-reinstall`:** in the `--system-site-packages` venv, plain pip counts the
  distro copy as installed and writes no `/venv/bin` script, so `pytest` /
  `sphinx-build` / `jupyter` run the distro's `#!/usr/bin/python3` scripts, which cannot
  import the venv's packages, and nothing errors until a gate does. Only a package with
  no usable wheel stays distro-only (dnf, filtered out of the pip step). Not
  `--ignore-installed`: it leaves an older venv copy's metadata behind. pip, not uv: pip
  is the standard, and image build time is not a priority (William Emerison Six
  <billsix@gmail.com>, 2026-12-01). Why + incidents:
  `~/.config/crush/reference/coding-standards/python-coding-standard.md` ("Pin direct
  dependencies").
- **Recursive / functional design** (language-agnostic) — map, filter, and fold are the
  names of the three recursions you keep hand-writing; reach for the most specific
  scheme that fits (map for a 1:1 transform, filter for selection, fold/`reduce` last),
  and hand-write recursion only when none fits. When you recurse, shape it to the data
  (nil/cons: base case + recursive case), head first when the data is in that order
  (`[head, *tail]`; when the data's construction makes the last element the solvable
  one, as in back-substitution, tail-first is right; don't build the data reversed just
  to start at the head), and do per-element work by mapping over the tail, not by
  threading a hand-rolled accumulator; keep an accumulator only when genuinely needed
  and name it `acc`. Per-language spelling differs (in Python map/filter is a
  comprehension; no TCO, so recurse only over bounded structures, else iterate). Read on
  demand before writing or reviewing a non-trivial recursion:
  `~/.config/crush/reference/recursive-design.md`.
- **Names** (language-agnostic) — inline a binding used once and put a comment above the
  inlined subexpression that gives it its name (a value that takes several lines keeps
  its name); two uses don't automatically earn a name either (absorb them, e.g.
  `getattr(obj, name, fallback)`, or repeat a cheap expression); declare a name at the
  point of use; nest a helper that has one caller inside that caller, and give its
  parameter the caller's name when it means the same thing, so it deliberately shadows
  the outer binding (verify the helper never needs the outer value); a nested function
  reads only names bound *before* it, and data computed later goes in as a parameter (in
  Python, bound with `functools.partial`). Python wording + example:
  `~/.config/crush/reference/coding-standards/python-coding-standard.md` ("Inline a
  value used once…"). **How to nest is per language** (each standard's "Locals and
  helpers" section): Rust a nested `fn`, or a closure when it captures a local;
  JavaScript a nested function; Haskell a `where` helper (no shadowing: `-Wall -Werror`
  rejects it); C++ a named function directly above its caller, not a lambda; C a
  `static` function directly above its caller; bash never (functions are global;
  `~/.config/crush/reference/shell-and-gate-scripts.md`, "Names and scope in bash").
- **C++: follow the shared coding standard** — what clang-format / clang-tidy / the
  warning level enforce, plus the judgment calls they can't check (`auto` with intent
  and qualifiers, initialize- and-`const`, RAII/`unique_ptr` with non-owning raw
  pointers, the four parameter shapes, `enum class`/casts/signed integers, one error
  strategy per project, modern-C++ spellings). Read on demand:
  `~/.config/crush/reference/coding-standards/cpp-coding-standard.md`. Same split as
  Python: repo-specific invariants stay inline in the project's `CLAUDE.md`.
- **C: follow the shared coding standard** — what clang-format / clang-tidy / the
  warning level and sanitizers enforce, plus the judgment calls they can't check
  (fixed-width types and `size_t`, manual one-owner memory and the free-once discipline,
  `snprintf`-over-`strncpy` buffers with Annex K `_s` and stack VLAs ruled out,
  undefined behavior and strict aliasing, prefer the language to the macro, the C23
  `nullptr`/`[[...]]`/`_Generic` niceties, and an `#ifdef` that selects an
  implementation inside each function's body). Read on demand:
  `~/.config/crush/reference/coding-standards/c-coding-standard.md`. Same split:
  repo-specific invariants stay inline. When modernizing an *existing* C tree (not
  writing new), also read `~/.config/crush/reference/c-modernization-sweep.md` — the
  preservation hazards (where those idioms must NOT be applied) plus the sweep's
  verification + mechanics.
- **Rust: follow the shared coding standard** — rustfmt/clippy/the compiler's borrow
  checker, type system and default lints enforce an unusually wide mechanical tier
  (casing, exhaustiveness and memory safety are compile-time facts), leaving the
  judgment calls: the std method/getter vocabulary,
  derive-and-implement-the-standard-trait, `#[non_exhaustive]`/`#[must_use]`,
  generics-over-`dyn` and borrowed-parameter forms, borrow-over-clone, the
  `Option`/`Result`/`panic!` split, `unsafe` isolation with `// SAFETY:`, the
  `thiserror`(lib)/`anyhow`(app) error strategy. Read on demand:
  `~/.config/crush/reference/coding-standards/rust-coding-standard.md`. Primarily from
  Google's Rust style guide — and it records where the **house style deliberately
  OVERRIDES** that guide (e.g. "annotate every binding", stronger than Google's
  inference default), so a reviewer sees the deviations, not just the baseline.
- **Haskell: follow the shared coding standard** — `-Wall -Werror` (+ `hlint`/`ormolu`)
  as the tool tier, then the judgment calls: a type on every do-bind and `let`/`where`
  binding (lambda, case, argument-pattern and guard variables exempt), `forall` for
  outer type variables, concrete types for single-use locals, totality, ADTs over
  strings, records built by field name (`RecordWildCards` for construction only, never
  `{..}` in a pattern), explicit/qualified imports, strictness, and runnable examples
  (`>>>` in Haddock comments, run by `doctest` as a gate). Read it **before** writing
  Haskell, including a throwaway `tasks/adhoc/` program or a `tools/` tool:
  `~/.config/crush/reference/coding-standards/haskell-coding-standard.md`.
- **Emacs Lisp: follow the shared coding standard** — line 1 of every `.el` file the
  user writes (each `.emacs.d` config file included, never `elpa/`) is
  `;; -*- lexical-binding: t; -*-` (Emacs 31 warns at load without it), plus what to
  check when converting a file to lexical binding. Read it **before** writing, reviewing
  or converting Emacs Lisp:
  `~/.config/crush/reference/coding-standards/emacs-lisp-coding-standard.md`.
- **`~/.config/crush/reference/coding-standards/javascript-coding-standard.md`** — read
  **before** writing/reviewing vanilla JavaScript: JSDoc type annotations on **every
  binding** (the Python-style rule via JSDoc), the `checkJs` strict type-gate, and the
  `make type-check` target. **Deno is the default gate** (`deno check --check-js` +
  `deno lint`/`deno fmt` — one binary, no `node_modules`, npm lifecycle scripts off);
  npm + `tsc` + `eslint-plugin-jsdoc` (`npm ci --ignore-scripts`) is the documented
  fallback for already-npm repos.
- **Thirteen more languages each have a guide in the same shape:**
  `~/.config/crush/reference/coding-standards/<language>-coding-standard.md` for
  `csharp`, `go`, `java`, `kotlin`, `nushell`, `ocaml`, `racket`, `ruby`, `scala`,
  `shell` (bash, with ksh and zsh as deltas), `swift`, `typescript` and `zig`. Each
  carries the house rules into that language (an explicit type on every binding the
  language allows, total dispatch, inline tests where the language has them), names its
  format, lint and type gate, and says where the language bends a rule. Read the
  language's guide **before** writing or reviewing it.
- **`~/.config/crush/reference/reimplementing-third-party-libraries.md`** — read
  **before** writing your own in-tree version of a third-party library (tailored,
  trimmed, under the upstream license with upstream links) instead of depending on it —
  the deliberate exception to "just use the library." Covers when it's worth it, the
  clean-room-vs-derivative license distinction (an obligation, not a choice, if you
  touched upstream source), the `pgzero_gl` header/license mechanics, and that fetching
  source to learn from is transient, not a dependency. (Sibling of the import-as-is
  `vendoring-third-party-source-deps.md`.)
- **Rust GUI/TUI/ecosystem notes** — practical facts beyond the standard:
  wxDragon/wxWidgets (the `wxGTK-devel` + `libSM/libICE-devel` build deps,
  DC-not-GraphicsContext drawing), ratatui/crossterm TUIs, rustyline, the `Rc<RefCell>`
  event-state pattern, the sandbox toolchain + headless-Xvfb verify. Read on demand
  before a Rust GUI/TUI/bindings task:
  `~/.config/crush/reference/rust-gui-tui-and-ecosystem.md`.
- **Rust Tauri v2 desktop apps** — a webview UI over a Rust backend: the project shape,
  the `#[tauri::command]`/managed-`Mutex` state + one-serde-view-model IPC boundary, the
  no-bundler `withGlobalTauri` frontend, the Fedora WebKitGTK build deps
  (`webkit2gtk4.1-devel` + `libsoup3-devel`), the
  icon/`gen`/`WEBKIT_DISABLE_DMABUF_RENDERER` gotchas, and keeping the Tauri crate out
  of the core workspace. Read on demand before a Tauri task:
  `~/.config/crush/reference/tauri-desktop-apps.md`.
- **A Dear ImGui program, adding widgets to one, or anything compiled to WebAssembly
  with Emscripten** — read `~/.config/crush/reference/imgui-native-and-webassembly.md`
  first. The same label twice in one scope is one widget ID, and clicks are lost.
- **An OpenGL program, before building, changing or debugging one, and before saying a
  graphics change works** — read
  `~/.config/crush/reference/opengl-screenshots-with-readpixels.md` first: the program
  photographs itself with `glReadPixels` (with the Dear ImGui windows or without, asked
  for with `SCREENSHOT_PATH`), and `image_numbers.py` beside it turns the picture into
  numbers for a model that cannot look at an image.
- **An OpenGL or other 3D graphics program that uses shaders, before writing or
  reviewing one** — read `~/.config/crush/reference/opengl-program-structure.md` first:
  one pipeline object per shader program (its handle and its own uniform and attribute
  locations), and every call that changes what is current (`glUseProgram`, `glBind*`,
  `glEnable`) made for a block that puts it back (a context manager in Python, a scope
  guard in C++), never `glBindVertexArray(0)` in a core-profile program.
- **An externally-defined name wins over house style** — a framework override, protocol
  member, callback signature, wire-format field, env var, or CLI flag someone else
  specifies must match exactly. A linter flagging it is wrong; suppress narrowly with a
  reason at the site.
- **Prefer total dispatch over an open-ended `if/else-if` chain with no final `else`** —
  always write the default branch (raise, documented fallback, or explicit no-op with
  reason). `match`/`switch` + mandatory default. (Don't over-apply to plain two-branch
  conditionals.)
- **Extract a function for duplication or to name a distinct phase — not to reshape
  control flow.** Lift to shared scope when >1 caller needs it; nest when it has one
  caller or closes over the enclosing params. A single-use helper that only avoids a
  mutation isn't worth it.
- **A regular expression gets a comment above it** saying, in plain words, what it
  matches (an example string, what each group holds), in every language (`re.compile`,
  `grep -E`/`sed -E`, `=~`, `string-match`, `Regex::new`). Put it above the whole
  statement, never between a trailing `\` and its continuation; leave third-party code
  alone. Examples: `~/.config/crush/reference/code-style-conventions.md`.
- **Never orphan a word on its own comment line** — reflow the whole paragraph, not the
  offending line. Don't reflow lists, tables, aligned literals, commented-out code, or
  line-structure that is load-bearing (macro `\`, Make TABs, embedded other-language
  source).
- **Never format third-party code** — a formatter, autofix or codemod never rewrites
  code someone else wrote and maintains, even when it is vendored in the repo. Exclude
  it where the tool looks, naming the upstream: a `.clang-format` holding
  `DisableFormat: true` in the vendored directory, a ruff `extend-exclude`, a path
  filter in `format.sh`. Whose code a project is (a fork under the user's account may
  still be upstream code) is the user's decision; the personal overlay lists it (William
  Emerison Six <billsix@gmail.com>, 2026-12-03). Detail:
  `~/.config/crush/reference/code-style-conventions.md` ("Third-party code is never
  formatted").
- **C++ and porting playbooks, read on demand** (`~/.config/crush/reference/`):
  `porting-with-an-output-oracle.md` before verifying any port by comparing outputs
  (byte identity vs equivalence, one process per case); `cpp-python-bindings.md` before
  binding a C++ library to Python (nanobind); `cpp-build-modernization.md` before a
  Meson port, a `-std` bump, an `enum class` migration, or a tree-wide reformat commit;
  `cpp-ownership-migration.md` for raw pointers → `unique_ptr`. Never hand-edit a
  generated file — change its template/generator.

## Versioning & changelogs (for anything others pin/consume)

**Sort versions as versions, not strings** (`0.0.10` > `0.0.7` but sorts before it
lexically) — use `sort -V` / `git tag --sort=v:refname`; re-check before reporting a
version "missing". For a consumer-facing library/tool, keep a `CHANGELOG.md`
(newest-first, `[Unreleased]` at top, call out **breaking** changes) and bump the
version **before** publishing. A private app nobody pins doesn't need this. **Write the
entry when you make the change** — it is one of a finished unit's doc deltas — and
**reconcile at the three moments that already look back** (the pre-squash harvest, the
session-end sweep, any release): diff the public surface since the last tag
(`git diff $(git describe --tags --abbrev=0)..HEAD -- src/`) against `[Unreleased]` and
write what is missing (2026-09-06: gacalc 0.0.19 shipped unlogged). Promoting
`[Unreleased]` to `## [version] — date` is part of the version bump. A project with a
changelog carries a version↔changelog consistency check in its gate (gacalc
`tools/check_changelog.py`). Per-commit changelogging was declined: the agent doesn't
commit, and diff-derived entries log churn without the why.

## Debugging — instrumentation-driven

Make the tools tell you what to do: the
compiler/linter/type-checker/test-runner/`strace`/profiler is a precise,
location-attached to-do list — run the right probe and listen, don't theorize. Collect
the **whole** truth (keep-going mode, not first failure), change **one variable at a
time** in disposable containers, keep a **regression** check *and* a **progress** metric
per step. To prove a refactor changed nothing, **derive the "before" mechanically**
(revert the one thing, diff outputs) — never hand-transcribe it. Hand-instrumentation
(print/trace) recipes per language, on demand:
`~/.config/crush/reference/print-debugging.md`.

When gdb or lldb does not stop, step or start inside a project's container, rule out
three things before blaming address randomization: the debug binary is hidden by the
mounted checkout, the program was built without `-g`, or the function you break on does
not exist. If the message is about `personality`, tell the debugger not to try (gdb
`set disable-randomization off`, lldb `settings set target.disable-aslr false`). Detail:
github.com/billsix/runCrushInContainer `tasks/reference/debuggers-in-containers.md`.

**Integer types / conversions:** don't eyeball them — build under
`-Wconversion -Wsign-conversion` for a per-site worklist (from→to types), and use
`clang -Xclang -ast-dump` / `clang-query` (`implicitCastExpr`, `CastKind`) to see every
subexpression's type and the invisible implicit casts. Hits usually collapse into a few
type-pair boundaries — decide a policy per boundary, not per site.

## Verification gates in nested containers

When nested podman is available, "done" for a code change means **the project's own
containerized gate passed** (`make image`/`test`/`dist` — whatever its CLAUDE.md names),
not just an in-container build. **Flag coverage is part of the gate:** trimming a
feature flag to speed it up is legitimate only when the diff can't affect the trimmed
paths — if the change touches an input a flag-gated feature consumes, that flag must be
ON. **Before ending a session, run one gate with the repo's default flags** (or say
which flag-gated paths went unexercised). **Gotcha: a gate target declared `: image` can
re-run the whole `podman build` when nested.** Host-built layers serve as build cache
through the read-only host store only while that store is in use and the `FROM` resolves
to the same base image the host built from; a newer base pulled inside the container
shadows it and misses every step. So run the gate's command through
`make shell-exec CMD='...'` against the existing image, not the `: image` target.
Detail: the nested-run-and-gates.md reference doc of
github.com/billsix/runClaudeInContainer.

**Run a project's code in its own container by default: `make shell-exec CMD='...'`**
(or `SCRIPT=<a script in a gitignored directory>`), after `make image` when
`podman images` does not list the project's image. This covers trying things out as well
as gates, so every result is one the maintainer can reproduce. `shell-exec` has no
`image` prerequisite, so it never starts the rebuild described above. `CMD` takes `|`
and `"`; a `'` or a shell `$var` needs `SCRIPT=`. Only two exceptions, each named in the
task doc or report when used: the project has no `shell-exec` target (use its gate
target, or ask), and the sandbox's own tools for work that is not running the project's
code (reading an AST, a text search). A quick standalone build for speed is not one; a
tool the image lacks goes into the image as a temporary build-file addition (William
Emerison Six <billsix@gmail.com>, 2026-12-02).

## A multi-step check script must propagate every step's failure

A `format`/`lint`/`check` script that chains tools should run **every** step (report all
the red) yet fail if **any** failed — a plain sequence exits with only the last
command's status. Use `status=0; cmd || status=1; … exit $status` (per-iteration in
loops). `set -e` is the wrong fix (it's fail-fast, losing the report-everything
property). A format script also runs from the repo root both in the container and on the
host (guarded venv activation, relative paths), and a rewritten script keeps its
executable bit. Detail and code shapes:
`~/.config/crush/reference/shell-and-gate-scripts.md`.

## A format-on-exit hook `cd`s to the repo root first

A shell-exit hook that runs `format.sh` does `cd /<proj>` (the repo mount root) itself,
never a subdirectory: the user types `exit` from anywhere, and the script's
repo-relative paths (`ruff check .`, `ty check src`, `find . … | xargs clang-format`)
resolve wrong or cover only part of the tree from elsewhere. Shape:
`exit() { cd /<proj>; /format.sh; builtin exit "$@"; }`. Detail:
`~/.config/crush/reference/shell-and-gate-scripts.md`.

## Batch container runs don't take `-it`

`podman run -it` belongs only on runs a person is attached to: a shell, a GUI app, a
server stopped with Ctrl-C, a tool that prompts. Format, lint, type-check, test, build
and docs runs omit it: with no terminal (CI, an agent's nested `make`) `-t` fails
(`the input device is not a TTY`), and the pty merges stderr into stdout and rewrites
line endings. Keep it on a batch target only for one named interactive tool, with a
comment saying which. Detail: `~/.config/crush/reference/shell-and-gate-scripts.md`.

## A fetch script never asks for credentials

Any script that fetches public source with git turns off all three ways git can ask:
`GIT_TERMINAL_PROMPT=0`, an empty `GIT_ASKPASS` and a cleared `credential.helper`.
`GIT_TERMINAL_PROMPT=0` alone still lets a desktop open a password window when a
repository is gone. Never around a push. Detail:
`~/.config/crush/reference/shell-and-gate-scripts.md`, "A script that fetches from a git
host".

## A tool is an oracle — install what you need, and persist it in the image

The tool closest to a question is ground truth, not a guess (see
`porting-with-an-output-oracle.md`): the compiler, the **reference implementation you
are porting from or against**, an interpreter, a linter/formatter, a disassembler, a
profiler. **If a tool could plausibly serve as an oracle or otherwise help the task, you
are pre-authorized to `dnf install` it in the sandbox without asking** (the sandbox has
network). **Then persist it** so future sessions have it offline instead of
re-installing ad hoc: add the package to BOTH sandbox base lists —
`runClaudeInContainer/entrypoint/01-install-base.sh` and
`runCrushInContainer/client/entrypoint/01-install-base.sh` (each a plain alphabetical
`dnf install` list). This is the **permanent-provisioning** complement to the "temporary
build-file additions" arrangement (which stays for one-off dev/debug aids you remove
when done).

## Running projects in a nested container

When working on a container-per-project repo, you can build/run its containers
**inside** this client. **Assume nesting is available and just run the nested command**
(with the flags below) — don't pre-check every time; the run itself is the test. The
`NESTED_PODMAN=1` set at that launch is exported into the session and inherited by every
nested `make` via its `NESTED_PODMAN ?= 0` (make's `?=` respects an env value), so run
**plain** `make image` / `make shell` for a nested project — **never pass
`NESTED_PODMAN=1` on a downstream command**; that flag belongs only on the outermost
host launch, which is the user's to run. **Only if a nested run errors** do you
diagnose: nesting needs **`make shell NESTED_PODMAN=1`** at launch, detectable inside
the container by the **`$NESTED_PODMAN` env var** (`1` = on; `0`/unset = not — NOT a
make variable, which is host-side and invisible here) and confirmable with
`test -e /dev/fuse && podman info`. If `$NESTED_PODMAN` isn't `1`, tell me to relaunch
with `NESTED_PODMAN=1`; if it's `1` but `/dev/fuse` is missing, the host itself lacks
nested support. **Every inner `podman run`/`docker run` needs BOTH
`--cgroups=disabled`** (the sandbox `/sys/fs/cgroup` is read-only, else
`cgroup.subtree_control: Read-only file system`) **and `--network=host`** (bridged
netavark fails nested with `setns: Operation not permitted`; host networking sidesteps
it). A project Makefile converted to the `PODMAN_RUN_FLAGS` convention applies
`--cgroups=disabled` itself (it keys off the exported `NESTED_PODMAN=1`), and converting
an unconverted Makefile to that convention is pre-authorized. `--network=host` is this
client's extra: no project Makefile carries it, so add it to a one-off run (or
`make … PODMAN_RUN_FLAGS='--cgroups=disabled --network=host'`), and **don't silently
edit a project's build files for it**; propose the edit and wait. **A nested
`podman build` whose `RUN` needs the network** fails with
`pasta failed … Couldn't open network namespace` unless the session has
`BUILDAH_ISOLATION=chroot` (check `echo $BUILDAH_ISOLATION`); if it is unset, run that
one build with `--network=host` (print it with `make -n image`) and tell me to relaunch
with `EXTRA_PODMAN_FLAGS="-e BUILDAH_ISOLATION=chroot"`. The inner image store is
disk-backed and ephemeral by default (RAM tmpfs is opt-in via
`NESTED_PODMAN_STORE=tmpfs`), and reuses the host image store read-only.
**`NESTED_PODMAN` is run capability ONLY; a downstream project's image *content* keys
off a separate opt-in `MINIMAL_IMAGE`** (renamed from the old overloaded `NESTED_PODMAN`
2026-09-27) — pass `MINIMAL_IMAGE=1` to a downstream `make image` for a lean
export/airgap image; the sandbox doesn't set it, so a nested `make image` builds FULL by
default (the disk store fits it), and it never applies to the sandboxes themselves. Full
detail: `~/.config/crush/reference/nested-podman-design.md`. For **what tools/services
this sandbox ships and its limits** (before assuming something isn't available), read
`~/.config/crush/reference/sandbox-capability-map.md`. Before naming a package in a
`dnf install` list, bumping an image's `FROM` release, or blaming a project for a
difference between two images, read `~/.config/crush/reference/operating-systems.md`:
one doc per OS release (`fedora-45.md`, `fedora-44.md`) with versions, missing and
renamed packages, distro patches and upgrade breakages. For **where your own files
live** — which container paths are baked vs mounted, and which reference docs exist only
in the source repo — read `~/.config/crush/reference/container-file-layout.md`; the
short version: the project you were pointed at is mounted at `/work`, and any other repo
path you find yourself in came from `EXTRA_PODMAN_FLAGS` and is invisible to these docs.

**Build images nested; a host-built image is reused, not required.** The nested podman
uses native kernel overlay, so a layer commit costs about what it does on the host (13 s
against 62 s under the old fuse-overlayfs, 2026-11-15), and the client reuses host-built
images read-only. If the shell prints the `[nested podman] … no native overlay diff`
warning, the client image predates that switch: every nested commit walks the whole
image again, so ask me to rebuild it on the host (`[HOST] make -C client image`) before
a large nested build. Detail: `~/.config/crush/reference/nested-podman-design.md`
("Storage driver").

## Ending a session — sweep the always-read docs

When I signal end-of-session, reconcile the always-read docs (`CLAUDE.md`, `README.md`,
every `tasks/reference/*`) for each project touched against what actually changed, and
search its open tasks (`tasks/*.md`) for what the session finished — flag stale/missing/
misplaced, then apply the updates (keep this file lean; push detail to reference docs),
reconcile any touched repo's `CHANGELOG.md` `[Unreleased]` against everything since its
last tag, and stage everything. **This sweep is a verification net (2026-08-31):** each
finished unit already ships its own doc deltas at staging time (see "Git: I commit…"),
so expect to find nothing from properly finished units — it exists for conversation-only
decisions, cross-repo drift, and mid-session redesigns. Finding a finished unit's
updates here means the staging-time rule was missed.

**Also review the session for generalizable token waste.** If the session burned tokens
in a way that would recur — an unneeded fork or parallel fan-out (each re-ingests the
whole conversation + this instruction set), reading files that only get compiled or
vendored/generated trees, a bloated always-loaded doc — capture the lesson where it
belongs: a project-specific pattern in that repo's own `CLAUDE.md`, a general one in
this file (kept terse — it's paid every turn) or
`~/.config/crush/reference/token-and-context-economy.md`. Say "nothing to add" if the
session was lean.

**Then run each touched project's format + type-check gate, and fix what it reports
(2026-10-01)** — the gate CI runs (`.github/workflows/*` wraps `make <target>`,
typically `make format` / `make type-check` / `make lint`), **before I commit**: I
commit and push at session end, so a green local gate is what keeps CI green. **A
project's `make test` is usually NOT the type-check/lint gate** (e.g. a pytest-only
`make test` while `ruff`/`ty` run under `make format`) and type/lint errors slip past
tests silently — so run the actual format/type-check gate, the same `make` targets the
workflows invoke, not just the tests. Auto-fixes (`ruff --fix`/format) mutate files;
stage them. Say so explicitly if a gate can't run here rather than skipping it silently.

**Trim the diversion stack (`~/.config/crush/stack.md`) back to pointers** — it is
`@`-imported every session, so a bloated stack is paid every turn. It is a depth gauge
and cross-session handoff, never a task log: harvest any durable detail into the
relevant task or reference doc, then delete completed-work narration (that record lives
in git and `tasks/archive/`). Keep only the active diversion chain, owed git-state
handoffs not captured in a task doc (branch merges), and passive maintainer-waits; open,
proposed, blocked or deferred work is a task doc found by scanning each repo's `tasks/`,
not a stack entry.

## Repo audits

- `/audit-repo` — **quick**: a full read of the current repo, cross-referencing the docs
  (`CLAUDE.md`, `README`, task docs) against the source for stale claims, undocumented
  features and internal inconsistencies. Findings go in chat. **Read-only.**
- `/audit-repo` with `deep` — a **deep review** of everything across ten named
  dimensions (docs, docs ↔ code, product content, code, generators/tools, tests, proofs,
  build/CI, the open-task backlog, the archive). Output is a dated, **frozen** record at
  `tasks/review/<YYYY>/<MM>/<DD>/repo-review.md` (not `tasks/reference/`), pointed at
  from the project `CLAUDE.md`. Never edit it afterwards: act on it through tasks that
  cite its sections. It is expensive (it fans out readers by design, the named exception
  to the token-economy rule), so run it **only when I ask**. Method:
  `~/.config/crush/reference/repo-review-conventions.md`.
- `/findings-to-tasks` with a source (a `tasks/review/` record and optional `§sections`,
  or a list from the conversation) — turn findings into task docs under `tasks/`, one
  per unit of work, each `proposed — needs go-ahead` and citing its source section. It
  proposes the grouping and waits before writing; it never edits the record.
- `/review-status` with an optional record — which of a record's findings are done
  (citing task archived), open (citing task in `tasks/`) or untracked, derived from the
  tasks' `**Source:**` lines by `~/.config/crush/reference/review_status.py`. Read-only;
  the record stays frozen.
- `/spell-out-names` with an optional scope — plan a sweep that spells out abbreviated
  names (`gpr` → `general_purpose_registers`) as task docs, then stop; it renames
  nothing. Read `~/.config/crush/reference/spelled-out-names-sweep.md` first, and before
  running any such sweep: the repo checks that come first (upstream merges, consumers,
  generators, mirrors, unbuilt code, what must not change), the policy questions, and
  the rename and proof mechanics.

## External source outlines — the outline in a data file, coverage derived

When a project draws on a book it does not own (a textbook whose topics the project's
own book answers), keep that source's outline in **`tasks/sources/<key>.toml`**: one
entry per chapter, lesson or topic, with the source's number and page, the topic in the
project's own words, and my decision (`want` / `skip` with a reason / `undecided`).
**Never write coverage into the outline or a reference doc; it is derived.** A product
file tags what it covers with a comment, `covers: <key>/<entry id>`, written when the
page is written; a task names its entries on its `**Source:**` line. `/source-coverage`
with an optional key (`~/.config/crush/reference/source_coverage.py`, a report, not a
gate) then prints each entry as covered, planned, skipped or not addressed.

- **Entry IDs are short names, not the source's numbers, and never change** once
  written; numbers and pages are fields, corrected in place.
- **The outline grows a few entries at a time.** A partial outline is valid. When I ask
  to add to one, write only what I gave (page `page_verified` only if I read it from my
  copy), run the report for the new entries, stage the file.
- **Commit titles, numbers, pages and own-words summaries only**: never a source's
  definitions, exercises, examples or figures, and no scans or verbatim notes in git.

Read `~/.config/crush/reference/external-source-outlines.md` **before** creating or
adding to an outline, tagging a page, citing such a source, or answering "which of its
topics have I not covered?": the file format, the copyright sources and the tool.

## Open-issues lists

An "open/known issues" list in a doc holds only **genuinely open** items — when
resolved, **remove** it (the history lives in git and archived tasks), don't leave it
struck-through.

______________________________________________________________________

The diversion stack below is in context from the first message (see "The diversion
stack"). The baked default is a starter; the client Makefile mounts the host's
`~/.config/crush/stack.md` over it.

@~/.config/crush/stack.md

The personal overlay below is the per-user layer (identity, project→URL map, standing
authorizations). The baked default is blank; the client Makefile mounts the host's
`~/.ai-coding-conventions.personal.md` over it. Structure:
`client/entrypoint/dotfiles/.config/crush/ai-coding-conventions.personal.example.md`.

@~/.config/crush/ai-coding-conventions.personal.md

The spelling patterns and word list behind "Write American English spelling" above. It
is the one topic document imported: spelling is in every sentence, and no trigger fires
for it. The client Makefile mounts `tasks/reference/` at `~/.config/crush/reference/`.

@~/.config/crush/reference/american-english-spelling.md
