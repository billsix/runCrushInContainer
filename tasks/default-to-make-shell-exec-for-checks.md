# Default to `make shell-exec` for running and checking a project's code

**Status:** proposed — needs go-ahead; open questions below
**Priority:** 3
**Difficulty:** 3
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)
**Touches:** github.com/billsix/runClaudeInContainer (conventions `entrypoint/dotfiles/.claude/CLAUDE.md`,
`tasks/reference/nested-run-and-gates.md`, `tasks/reference/shell-exec-and-container-template.md`),
github.com/billsix/runCrushInContainer (its copies: `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`
and `tasks/reference/nested-run-and-gates.md`; it has no `shell-exec-and-container-template.md`), and the personal overlay's template in github.com/billsix/dotfiles
(`.ai-coding-conventions.personal.template.md`, the `shell-exec` bullet) if its wording changes.

## BLUF

When the agent builds, tests, type-checks or tries out a project's code, its default should be the
project's own container: `make shell-exec CMD='...'` (or `SCRIPT=...`), with `make image` first when the
image does not exist. Running in the sandbox directly, or hand-copying a target's `podman run` line, are
exceptions that need a stated reason. Done means the conventions say so in one rule, the reference docs
that steer elsewhere point at it, and both sandboxes carry the same text.

## Context

**Request (William Emerison Six <billsix@gmail.com>, 2026-12-02):** "I would think by default, you should
be using make shell-exec to test stuff out, and if the image isn't made, make image first. Please take a
look at all the files in runClaudeInContainer and runCrushInContainer to determine why you don't do that
by default, and explain in a task, with the task being that you should default to using make shell-exec,
so that I know stuff will run in container. Now, obviously, there could be exceptions, but I would think
you should default to make shell-exec."

**What happened (the 2026-12-02 overnight batch).** The agent ran checks three ways, none of them
`make shell-exec`:
- github.com/billsix/spimulator: a standalone meson build in the sandbox's scratch directory for every
  example check (its image gate was left for `make ci-local` at the end).
- github.com/billsix/towersofhanoi (`hanoi`): pytest and ruff on the sandbox's Python first, then the
  `podman run` lines copied out of `make -n test` / `make -n type-check`, run by hand against the
  existing `hanoi-python` image.
- The sandbox's own tools (clang, ruff) for formatting and AST discovery.

**Why: what the docs say today (read 2026-12-02).**
1. **The conventions tell the agent to copy `podman run` lines.** `entrypoint/dotfiles/.claude/CLAUDE.md`,
   "Verification gates in nested containers", ends with a gotcha: a gate target declared `: image` can
   re-run the whole `podman build` when nested, so "Run the gate's own `podman run` line against the
   existing image instead." `tasks/reference/nested-run-and-gates.md` repeats it with an example
   command, and extends it to run targets ("never invoke a `: image` target ..."). runCrushInContainer's
   `CLAUDE.md` has the same paragraph. The advice is about avoiding a surprise rebuild; read literally, it
   makes a hand-copied `podman run` the normal way to run anything in a container.
2. **Nothing names `make shell-exec` as the way to run things.** `shell-exec` appears in the conventions
   only as a pointer to `tasks/reference/shell-exec-and-container-template.md`, "read when adding or
   conforming a project's `shell-exec` target", and that doc, like the overlay template's `shell-exec`
   bullet, describes the target's design for whoever writes a Makefile. Since 2026-12-01 every maintained
   project's `shell-exec` has no `image` prerequisite (it checks that the image exists and says so), so
   the rebuild gotcha in point 1 does not apply to it; the docs never draw that conclusion.
3. **Running in the sandbox is made easy.** "A tool is an oracle" pre-authorizes `dnf install` in the
   sandbox, and `sandbox-capability-map.md` lists the toolchains it ships, so a sandbox run is always at
   hand. "Verification gates" does say an in-sandbox build is not the gate, but it only constrains what
   counts as "done", not how the agent works before then.
4. **Project docs offer a standalone path.** spimulator's `CLAUDE.md` gives a standalone meson recipe "for
   quick iteration only"; hanoi's Python `CLAUDE.md` gives a host venv recipe. These are written for a
   person on a host, but nothing tells the agent that inside the sandbox the container is its default.
5. **Token-economy pressure.** "Token & context economy" asks for short, cheap runs; a direct `pytest` in
   the sandbox looks cheaper than a container start, and nothing weighs that against "will it run in
   the container".

## Proposed change

- **Conventions, a new short rule** (both sandboxes), near "Verification gates in nested containers":
  "**Run a project's code in its container by default: `make shell-exec CMD='...'`** (or `SCRIPT=`),
  after `make image` if `podman images` does not list the project's image. This applies to trying things
  out as well as to gates, so every result is one the maintainer can reproduce. Exceptions, each named
  in the task doc or report when used: the project has no `shell-exec` (then its gate target, or ask);
  the sandbox's own tools for work that is not the project's code (reading an AST, a one-off text
  search); and a run that needs something the image lacks, which is then added to the image (as a
  temporary build-file addition) rather than run outside it."
- **Rewrite the `: image` gotcha** so it no longer reads as the default: gates still run through their
  own target when that is cheap, and `make shell-exec CMD='<the gate's command>'` replaces a hand-copied
  `podman run` line, since `shell-exec` has no `image` prerequisite.
- **`tasks/reference/shell-exec-and-container-template.md`**: add a short "Using it" section for the
  agent, linked from the new rule.
- **`tasks/reference/nested-run-and-gates.md`**: replace its example `podman run` command with the
  `make shell-exec` form, keeping the shadowing-base-image diagnosis.
- Optional: a memory entry is not needed; the rule lives in the conventions both sandboxes load.

## Found while switching to it (2026-12-02)

**`CMD=` breaks on a pipe or a quote.** The usage guard every project copies,
`@[ -n "$(SCRIPT)$(CMD)" ] || { echo usage...; exit 2; }`, pastes CMD into a shell test unquoted by
make, so `make shell-exec CMD='cargo test 2>&1 | grep -E "^error|test result"'` fails with
`[: missing ']'` and runs the pieces after `|` as commands (hit in github.com/billsix/towersofhanoi
`rust/`). The workaround was `SCRIPT=` pointing at a script in the gitignored `.container-target/`.
Fix with the rule: test the make variables with make, not the shell, e.g.
`$(if $(SCRIPT)$(CMD),,$(error usage: make shell-exec SCRIPT=<path> | CMD='...'))`, in the template
(`tasks/reference/shell-exec-and-container-template.md`, the overlay template's bullet) and every
project's Makefile (a fan-out). Until then the rule should say: a CMD with `|`, `"` or `$` goes in a
script run with `SCRIPT=`.

## Open questions

1. **Is the exception list right?** Proposed: (a) no `shell-exec` target, (b) the sandbox's tools for
   work that is not running the project's code, (c) nothing else; a missing tool goes into the image.
   Recommendation: yes, as written.
2. **Should a standalone run still be allowed for speed** (spimulator's meson build, about a second per
   rebuild against a container start) when the final check is `make shell-exec`? Recommendation: no
   default exception; the agent names it as an exception when it does so.
3. **Fix the `shell-exec` CMD guard in this task, as a fan-out to every project's Makefile** (see "Found while
   switching to it")? Recommendation: yes, in this task, since the rule makes CMD= the everyday form.
