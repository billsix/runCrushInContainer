# Shell coding standard (shared, cross-project)

**Reference document** — shared cross-project standard for programs written in a POSIX-
family shell: **bash first, with ksh and zsh as deltas**. The sibling of
`python-coding-standard.md`, `rust-coding-standard.md` and the other language standards.
Read on demand (NOT auto-loaded), **before writing or reviewing a shell program**,
including a throwaway `tasks/adhoc/` script or a `tools/` tool. Update in place. **Gate
and format scripts have their own doc, `shell-and-gate-scripts.md`** (exit-status
accumulation, executable bits, host-and-container portability, credential prompts, names
and scope in bash); this guide links it and does not repeat it. Whether a job belongs in
shell at all is `script-language-choice.md`. (Written 2026-12-16 — William Emerison Six
<billsix@gmail.com> — deduced from the house guides and the billsEmacsConfigs examples
(github.com/billsix/billsEmacsConfigs `bash/`, `ksh/`, `zsh/`), plus Google's Shell
Style Guide and the ShellCheck, shfmt, bats-core and zsh manuals; sources at the end.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/shell-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/shell-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/shell-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/shell-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/shell-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two:** (a) what **shfmt and ShellCheck enforce** (if both are
clean these are done), and (b) the **judgment calls they cannot check**. A shell has no
type checker and no compiler, so tier (a) is narrow and ShellCheck is the nearest thing
to a compiler's warnings; zsh does not even have that.

## (a) Enforced by the toolchain — treat clean shfmt and ShellCheck as authority

- **shfmt owns layout** (github.com/mvdan/sh). Fedora 45 no longer packages it; the
  template installs the pinned upstream release binary. Its options live in one place,
  an `.editorconfig` at the repo root, and `format.sh` passes no printer flags (shfmt
  ignores `.editorconfig` when any are given):

  ```ini
  [[shell]]
  indent_style = space
  indent_size = 4
  ```

  Four spaces is the fleet's choice (Google's guide says two). `[[shell]]` is shfmt's
  own section name (outside the EditorConfig spec) and matches every shell script, with
  or without an extension. Format with `shfmt -w FILE...`; check with `shfmt -d FILE...`
  (prints a diff, non-zero on any). shfmt detects the dialect from the file extension or
  the shebang: `bash`, `posix`, `mksh`, `bats` and, since 3.13, `zsh`. **It has no ksh93
  dialect**; a ksh93 script is parsed as mksh, and ksh93-only syntax (compound
  variables, `typeset -T`) fails to parse. Exclude such a file from shfmt with the
  reason in `format.sh`, rather than rewriting working ksh to please the parser.

  shfmt finds `.editorconfig` by walking up from each file, and ShellCheck finds
  `.shellcheckrc` the same way. "Repo root" means the project's root: in a repo of
  several projects (one directory each), each directory carries its own pair. A
  container that bind-mounts single files or directories must also mount the pair where
  the walk finds it, or the tools run on their defaults. shfmt's default leaves a `case`
  pattern at the `case` keyword's indentation; the fleet keeps that default (no
  `switch_case_indent`).

  `shfmt -w` replaces a file by renaming a new one over it, which fails with "device or
  resource busy" on a file bind-mounted alone. Format such a file through the existing
  inode: `shfmt f > tmp && cmp -s tmp f || cat tmp > f`.

- **ShellCheck is the linter** (Fedora `ShellCheck`), for **bash, ksh, dash and POSIX
  sh, not zsh** (it rejects a zsh shebang with SC1071). Every script passes `shellcheck`
  at the default severity (`style`). A repo-root `.shellcheckrc` enables the optional
  checks that carry house rules:

  ```
  enable=add-default-case
  enable=check-extra-masked-returns
  enable=check-set-e-suppressed
  enable=require-double-brackets
  enable=deprecate-which
  ```

  `add-default-case` (SC2249) is total dispatch; `check-extra-masked-returns` and
  `check-set-e-suppressed` catch the places `set -e` silently stops working. Suppress
  one finding on the line above it, `# shellcheck disable=SC2034 # <reason>`, never
  file- or project-wide for one case. `check-extra-masked-returns` (SC2312) flags
  `find … | xargs …`, since `find`'s status is lost; collect the files with a glob
  (`shopt -s globstar nullglob`, `**/*.sh`) instead. ShellCheck also lints `.bats` files
  (shebang `#!/usr/bin/env bats`), so a zsh project, whose scripts it cannot read, still
  lints its tests.

- **`bash -n`, `ksh -n`, `zsh -n`** parse without running; for zsh, `zsh -n` plus shfmt
  is the whole of tier (a).

- **The gate** runs shfmt's check, ShellCheck (on bash and ksh files) and the tests,
  accumulating the exit status so every step reports; the shape, and why `set -e` is
  wrong in a gate script, are in `shell-and-gate-scripts.md` ("A multi-step check script
  must propagate every step's failure").

## (b) Judgment calls

### Strict mode — `set -euo pipefail` in a program, not in a gate script

- **A program starts with `set -euo pipefail`** after the shebang: stop on an unhandled
  failure, on an unset variable, and on a failure anywhere in a pipeline. All three
  shells accept the line.
- **Know where `-e` does not apply**, because the script will carry on there: a command
  tested by `if`, `while`, `&&` or `||` (and every command in a function called from
  such a test); a command substitution inside another command's arguments; and
  `local x="$(cmd)"`, which returns `local`'s own status. Assign a command whose failure
  matters in a statement of its own, and in bash add `shopt -s inherit_errexit` so `-e`
  reaches into `$( … )`.
- **Test a command whose failure you handle explicitly**: `if ! latex "$tex"; then …`. A
  bare `[[ -n "$x" ]] && cmd` is fine mid-script but fails the script when it is the
  last command of a function or of the file and the test is false; write an `if`.
- **The exception is a multi-step check script**, which must run every step and fail if
  any failed: no `set -e` there (`shell-and-gate-scripts.md`).

### Type annotations — every variable declared, with its attribute

A shell variable has no type, but bash, ksh and zsh can declare attributes, and the
declaration is the nearest thing to the house rule "annotate every binding"
(`python-coding-standard.md`, `rust-coding-standard.md`). So **every variable is
declared before or at its first assignment**, with the attribute that says what it
holds:

| Holds | bash | ksh93 | zsh |
| -- | -- | -- | -- |
| a string | `local name` / `declare name` | `typeset name` | `local name` |
| an integer it computes | `local -i n` | `typeset -i n`, `integer n` | `local -i n`, `integer n` |
| an indexed array | `local -a files` | `typeset -a files` | `local -a files` |
| an associative array | `local -A seen` | `typeset -A seen` | `local -A seen` |
| a constant | `readonly NAME=…`, `local -r` | `typeset -r NAME=…` | `readonly NAME=…`, `local -r` |
| a float | none | `typeset -F x` | `float x` |

- **`-i` only for values the script computed or has validated.** Assigning to an integer
  variable evaluates the right side arithmetically, so a user's string is evaluated as
  an expression (an unknown name becomes 0, and an array subscript in it can run a
  command). Check user input against a pattern (`[[ $size =~ ^[0-9]+$ ]]`) before it
  reaches a `-i` variable.
- **A function's variables are declared in the function**, which also makes them local
  (below). Top-level variables are declared at the top of the script with `declare`
  (bash) or `typeset` (ksh, zsh), constants `readonly`.
- **No tool checks this.** In zsh, `setopt warn_create_global` warns when a function
  assigns a global it did not declare, which catches a missing `local`; turn it on while
  testing.

### Locals and helpers

**`shell-and-gate-scripts.md`, "Names and scope in bash", is the rule** for every shell
program: inline a value used once, two uses do not automatically earn a name, assign at
the point of use, a one-caller function stays at top level directly above its caller
(functions are global; nesting does not scope them), and every function variable is
`local`. The deltas:

- **ksh93: only a function written `function name { … }` has local variables.** In a
  POSIX-style `name() { … }` function, `typeset` creates a global. ksh93's locals are
  also statically scoped: a called function does not see its caller's locals, unlike
  bash. So every ksh function uses the `function` keyword.
- **zsh:** `local` and `typeset` work as in bash; functions are global. An anonymous
  function `() { local x; … }` runs at once with its own scope, so it can hold a block
  of working variables, but it is not a reusable helper. Start a function that changes
  options with `emulate -L zsh` so the options revert when it returns.

### Program shape

- **A program with more than one function has a `main`**, called on the last line
  (Google's guide). A script with no functions takes no `main`; it declares its
  variables with top-level `typeset` (or `declare`). In bash, call it behind a source
  guard, `if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then main "$@"; fi`, so a bats test can
  `source` the file and call its functions.
- **Settings and constants sit in one block at the top**, `readonly`, with defaults the
  environment may override (`: "${IMAGE_TAG:=latest}"`).
- **Past about 100 lines, or once data logic appears** (maps, parsing, arithmetic), the
  program belongs in Python (`script-language-choice.md`; Google's guide draws the same
  line).

### Total dispatch — `case` with a `*)` arm

- **Every `case` ends in a `*)` arm** that reports and exits, or carries a comment
  saying why nothing happens (`add-default-case` reports a missing one). An `if … elif`
  chain that decides among cases ends in `else`.
- **Argument parsing is one `case` per flag in a `while (( $# ))` loop**, with `*)`
  rejecting an unknown flag, and a flag that takes a value checks it has one
  (`[[ $# -ge 2 ]]`) before reading `$2`, so `set -u` does not stop the script with an
  "unbound variable" message instead of a usage line.

### Recursion schemes — pipelines are map and filter

- **A transform over lines is a pipeline**: `sed`/`awk` for map, `grep` for filter,
  `awk`, `sort | uniq -c` or `wc` for the common folds; `mapfile -t arr < <(…)` (bash)
  collects the result. A `while read` loop that pushes into an array is a pipeline
  written by hand.
- **A `for` loop is for running a command per element**
  (`for f in "${files[@]}"; do …; done`), not for computing a value.
- **Recursion and accumulators are a signal to switch to Python**
  (`script-language-choice.md`).

### Naming

- **`lower_snake_case` for functions and locals; `UPPER_SNAKE_CASE` for constants and
  exported variables** (Google's guide); a library may namespace functions as
  `pkg::name`.
- **Don't name a function or variable after a builtin or a common command** (`test`,
  `cd`, `exit`, `echo`, `PATH`, `IFS`, `RANDOM`). No linter reports a function that
  shadows a builtin, so this is a review rule. A deliberate wrapper, such as the
  template's `exit()` that formats on shell exit, calls the original with `builtin` and
  says why in a comment.
- **A name dictated from outside wins** (an environment variable another tool reads).

### Errors — one strategy per project, stated in its `CLAUDE.md`

- **Strict mode plus explicit checks where the message matters**:
  `if ! cmd; then echo "cmd failed" >&2; exit 1; fi`, or a `die()` function that prints
  to stderr and exits. Pick one per project and use it throughout.
- **Errors go to stderr; output to stdout**, so the output can be piped.
- **Check `PIPESTATUS` immediately** after the pipeline when one stage's status matters
  (any other command overwrites it).

### Quoting and arrays

- **Quote every expansion** (`"$var"`, `"${arr[@]}"`, `"$(cmd)"`); ShellCheck reports
  most misses. zsh does not split an unquoted expansion by default (`SH_WORD_SPLIT` is
  off), but quote anyway so the code means the same in all three.
- **Build a command line in an array**, one element per line where it wraps, never in a
  string: `args=(-D "$size" -T tight)`, then `cmd "${args[@]}"`. zsh arrays index from 1
  unless `KSH_ARRAYS` is set; don't index arrays in a script meant to run in more than
  one of the shells.
- **`[[ … ]]` over `[ … ]`** in bash, ksh and zsh (Google's guide; the
  `require-double-brackets` check).

### Comments and documentation

- **A function with a non-obvious contract gets a header comment** naming its `Globals`,
  `Arguments`, `Outputs` and `Returns` (Google's guide), describing what it does now.
  History goes in the commit message.

### Tests — bats-core

- **There is no inline test form for shell, so tests are bats files** (bats-core, Fedora
  `bats`): `test/<name>.bats`, one `@test` per behavior, run by `bats test/`. bats was
  chosen because it is packaged, runs plain shell, and reports TAP; its test files are
  bash.
- **Unit-test a bash function by sourcing the script** (the source guard above) in
  `setup`, then calling the function; use `run` and check `$status` and `$output`.
- **Test a ksh or zsh program as a whole**: `run ksh src/prog …` or `run zsh src/prog …`
  and check the result, since bats cannot source a non-bash file.

### Wrapped commands — one argument per line, by hand

- **shfmt does not wrap long lines**, so the house rule "a wrapped call stacks one
  argument per line" is done by hand: put a long command's arguments in an array, one
  element per line (shfmt keeps that layout and aligns the elements), or break with a
  trailing `\` and one argument per continuation line. Never insert a bare line break in
  a command: a newline ends it (`code-style-conventions.md`, "Changing a line-length
  limit without causing that").

## What the billsEmacsConfigs examples do today

github.com/billsix/billsEmacsConfigs `bash/`, `ksh/` and `zsh/` conform (2026-12-16).
Each has an `.editorconfig` and a `.shellcheckrc` at its root, every variable declared,
a value check before a flag's argument is read, a `*)` arm on every `case`, and a gate
that fails when a tool is missing. bash and ksh have a `main` (ksh93 `function name {`
form, `typeset` locals, failures through `die`) and run ShellCheck on the script; zsh,
which has no functions, declares with top-level `typeset` and runs ShellCheck only on
its three bats tests. shfmt is pinned at v3.14.1 by `entrypoint/install-shfmt.sh`.

## Cross-links

- `shell-and-gate-scripts.md` — gate and format scripts, and "Names and scope in bash",
  which this guide applies to every shell program.
- `script-language-choice.md` — when a script should be Python instead.
- `python-coding-standard.md`, `rust-coding-standard.md` — annotate every binding; the
  trailing-comma stacking rule.
- `ocaml-coding-standard.md`, `racket-coding-standard.md`, `ruby-coding-standard.md` —
  sibling standards.
- `code-style-conventions.md` — names and scope, total dispatch, line-length changes
  around line breaks the syntax depends on.
- `doctests-by-default.md` — why tests sit next to code where a language allows it;
  shell does not.

## Sources

- Google Shell Style Guide — https://google.github.io/styleguide/shellguide.html
- ShellCheck manual (`--shell`, `--enable`, `.shellcheckrc`) —
  https://github.com/koalaman/shellcheck/blob/master/shellcheck.1.md
- ShellCheck wiki: optional checks, SC1071, SC2249 —
  https://github.com/koalaman/shellcheck/wiki/Optional,
  https://github.com/koalaman/shellcheck/wiki/SC1071,
  https://github.com/koalaman/shellcheck/wiki/SC2249
- shfmt manual and changelog (dialects, `-d`, EditorConfig, zsh support) —
  https://github.com/mvdan/sh/blob/master/cmd/shfmt/shfmt.1.scd,
  https://github.com/mvdan/sh/blob/master/CHANGELOG.md
- bats-core, "Writing tests" —
  https://bats-core.readthedocs.io/en/stable/writing-tests.html
- zsh manual, options (`WARN_CREATE_GLOBAL`, `PIPE_FAIL`, `SH_WORD_SPLIT`, `KSH_ARRAYS`,
  `LOCAL_OPTIONS`) — https://zsh.sourceforge.io/Doc/Release/Options.html
- ksh93 local-variable scoping (`function` vs `name()`): the ksh93 COMPATIBILITY notes
  and bug-bash discussion —
  https://lists.gnu.org/archive/html/bug-bash/2018-03/msg00034.html,
  https://github.com/ksh93/ksh/issues/123
- Fedora 45 package query (`ShellCheck` 0.11, `bats` 1.14, `ksh` 1.0.10, `zsh` 5.9; no
  shfmt), `dnf repoquery`, 2026-12-16.
