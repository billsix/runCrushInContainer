# Nushell coding standard (shared, cross-project)

**Reference document** — shared cross-project Nushell coding standard, the sibling of
`python-coding-standard.md`, `rust-coding-standard.md`, `haskell-coding-standard.md` and
`javascript-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Nushell** (`.nu` scripts and modules), including a throwaway `tasks/adhoc/`
script or a `tools/` tool. Update in place. A project's `CLAUDE.md`/`README.md` points
here and keeps its own repo-specific invariants in its own additions doc. Portable rules
only: this doc names no one project's files. (Written 2026-12-16 — William Emerison Six
<billsix@gmail.com> — deduced from the house guides and the billsEmacsConfigs Nushell
example (github.com/billsix/billsEmacsConfigs `nushell/`), plus the Nushell book's style
guide, custom-commands and testing chapters and the command reference; sources at the
end. Behavior stated below was checked against Nushell 0.114.0, the version the
example's image installs.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/nushell-coding-standard.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/nushell-coding-standard.md`. Copies in runCrushInContainer
> (github.com/billsix/runCrushInContainer): its
> `tasks/reference/nushell-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/nushell-coding-standard.md` —
> delivered to a Crush session at
> `~/.config/crush/reference/nushell-coding-standard.md`. Edit the canonical, then
> re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **the parser enforces** (treat a clean
`nu-check` as authority), and (b) the **judgment calls no tool checks**. Nushell is a
typed, structured shell, not a POSIX one: its parser type-checks annotated bindings and
command signatures before a line runs. But it has **no stable formatter and no linter**,
so tier (a) is narrow and tier (b) carries more than in the other guides. Bash, ksh and
zsh are `shell-coding-standard.md`'s job.

## (a) Enforced by the parser — treat a clean `nu-check --debug` as authority

- **`nu-check --debug <file>` is the gate.** It parses the file without running it and,
  with `--debug`, raises the parse error and exits 1. **Without `--debug` it returns
  `false` and exits 0**, so a gate that only prints its result never fails. With
  `--debug` a clean file prints `true`. Add `--as-module` for a module file
  (`export def …`).

- **What the parser rejects:** a value of the wrong type in an annotated `let`, `mut` or
  `const` (`let n: int = "s"` is "expected int, found string"), an argument of the wrong
  type for a typed command parameter, a pipeline input or output that does not match a
  declared `input -> output` signature, an unknown flag, and an undefined variable.

- **Deprecated commands warn at parse time** (`filter` since 0.105: use `where` with a
  closure). Treat a deprecation warning as a failure to fix.

- **No formatter is stable.** The official `nufmt` warns users to test it and use it
  with caution, and `topiary-nushell` is a community Topiary configuration; neither is
  adopted. Layout follows the book's style guide by hand (below). Adopting one later is
  a whole-tree reformat, its own commit.

- **A failing external command stops the script.** Since Nushell made non-zero exit
  codes errors, `^false` aborts the script with exit 1; `| complete` captures `stdout`,
  `stderr` and `exit_code` instead, for code that reports the failure itself.

- **Gate shape** (every file checked; any failure fails; `shell-and-gate-scripts.md`).
  In a container that mounts the source without its `.git`, use a glob
  (`src/*.nu tools/*.nu`) in place of `git ls-files`:

  ```bash
  status=0
  # -co --exclude-standard: new files too, before their first commit.
  for file in $(git ls-files -co --exclude-standard '*.nu'); do
      nu --no-config-file --commands "nu-check --debug '$file'" || status=1
  done
  exit "$status"
  ```

## (b) Judgment calls — prose, because no tool can check them

### Type annotations — annotate every binding

Nushell checks every annotation it is given and infers the rest; the house rule writes
them all, so the reviewer reads the type at the binding and the parser checks it.

- **Every `let`, `mut` and `const` gets a type**: `let doc: string = …`,
  `mut expression: string = $exp`, `let args: list<string> = …`. Parameterize
  collections (`list<string>`, `record<name: string, size: int>`), never a bare `list`
  where the element type is known.
- **Every command parameter and flag gets a type**, and **every command its input/output
  signature**: `def render [size: int, --output (-o): string]: nothing -> nothing`. A
  switch (a flag with no value) takes no type: the parser rejects `bool` there.
- **Closure parameters stay bare when a built-in command calls the closure.** `each`,
  `where`, `reduce` and the rest declare their closure as taking `any`, and 0.114
  rejects a narrower annotation (`{|n: int| …}` after `each` is "parameter n needs to be
  'any' instead of 'int'"). Annotate the list the closure walks instead. A closure bound
  to a name and called with `do` may annotate its parameters.
- **A `for` loop variable can't be annotated**; prefer `each` (below), or annotate the
  list.
- **Nothing checks that annotations are present**; it is review discipline. Sweep a
  whole file to it only in a repo the maintainer controls.

### Locals and helpers — inline what is used once, declare at the point of use, nest a one-caller helper

The Nushell wording of `code-style-conventions.md` ("Names: inline what is used once,
declare at the point of use, nest and shadow"); reasons in `python-coding-standard.md`.

1. **A `let` used once is inlined** into the pipeline that reads it, with a `#` comment
   above naming it; this beats "annotate every binding". Keep it when the value takes
   several lines, when it is a `complete` record read field by field, or when the name
   carries what the expression does not.
2. **Two uses do not automatically earn a name.** `default` gives "this or a fallback"
   (`$env.SIZE? | default 800`); `?` makes a missing field `null` instead of an error.
3. **Declare at the point of use.** Prefer `let` to `mut`: a value computed once by an
   `if`/`match` expression (`let expression: string = if … { … } else { … }`) is not a
   variable updated later.
4. **A one-caller helper is a `def` nested in its caller's body**: Nushell scopes a
   `def` to the block that defines it, so the helper is invisible elsewhere. A `def`
   captures nothing (the caller's locals are passed as parameters); a closure bound with
   `let` captures them but cannot recurse. It stays at script or module level when a
   test or `@example` calls it, when it is `export`ed, or when `main` and another
   command both use it. Do neither when the helper would only reshape control flow.
5. **Shadow deliberately.** A nested `def`'s parameter may take the caller's name for
   the same kind of value (allowed, and the parameter hides the outer one); a second
   `let` of the same name rebinds it to its next form. Never reuse a name for an
   unrelated value.

### Shadowing a built-in command is an error — and nothing reports it

A script-level `def ls [] { … }` replaces the built-in `ls` for the rest of the scope,
silently (checked on 0.114). No linter flags it, so: **never `def` a name that is a
built-in command or a `std` command**; check with `which <name>` before choosing one,
and prefer a kebab-case name with a project word in it (`render-png`, not `render`). An
externally-defined name (a `def --wrapped` that deliberately wraps an external command
of the same name) is the one exception, with a comment saying so.

### Total dispatch — `match` with `_`

- **Dispatch on one value with `match` and write the `_` arm**: it returns an error
  (`error make { msg: $"unknown format ($format)" }`), a documented fallback, or is an
  explicit no-op with a comment. Nushell checks no exhaustiveness, so `_` is the only
  place the unhandled case shows.
- **A chain of `if`/`else if` on one value is a `match`**; a two-branch `if`/`else`
  stays. Options are a fixed set of strings checked in `match`, or a flag per option.
- **Validate flags at the top of `main`**, every combination in one `if`/`else` decision
  or `match`, each failure an `error make` with the flag in its message.

### Map, filter and fold — the pipeline is the idiom

- **`each` maps, `where` filters, `reduce` folds** (`reduce --fold <init>` with the
  closure written `{|item, acc| …}`: element first, accumulator second, as Nushell
  defines it; name it `acc`). Reach for the most specific: `where` over `each` +
  `compact`, `math sum`/`math max`/`length`/`any`/`all` over a `reduce`.
- **`for` and `mut` accumulators are the exception**, for a loop whose body only has
  side effects (printing, writing files). Building a list by
  `$list = ($list | append …)` in a loop is a map or a filter written by hand.
- **Build an argument list as one pipeline** of `append`s and spread it to the external
  command with `...$args`.

### Naming (the Nushell book's style guide)

- **Commands, sub-commands and flags are kebab-case** (`render-png --output-dir`);
  **variables and parameters snake_case**; **environment variables
  SCREAMING_SNAKE_CASE**.
- **Full words over abbreviations** (the style guide asks the same, and the maintainer
  spells names out): `$expression`, not `$exp`; a flag keeps a one-letter short form
  (`--expression (-e)`), and the long name is the full word.
- **At most two positional parameters**; give every flag a long and a short form, as the
  style guide recommends.
- An externally-defined name (a field of JSON an API returns, an environment variable
  another program reads) is matched exactly. So is a flag name a shared command-line
  contract dictates: the billsEmacsConfigs ports all take `--exp`, `--bg` and `--fg`,
  and the Nushell one keeps them, saying so in a comment above `main`.

### Layout — the style guide by hand, one item per line when wrapped

- **One-line form for a short pipeline; multi-line in scripts** once a pipeline, list or
  record passes 80 characters or nests: one `| command` per line, one list item or
  record field per line. No commas between list items; one space around `|`; no trailing
  spaces.
- **A call too long for one line goes in parentheses with one argument or flag per
  line**, the house wrapped-call rule. Nushell has no trailing comma to drive a
  formatter, so this is by hand.

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **The project's `CLAUDE.md` states the strategy**, from these two: let a failing
  external command stop the script (the default, fine for a build step); or capture it
  with `| complete` and report `stderr` with a message that names the command. Use one
  consistently.
- **Raise with `error make { msg: …, label: … }`** from the command that finds the
  problem, not `print -e` followed by `exit 1` in a helper: `error make` carries a
  source span and can be caught with `try`/`catch`. **Only `main` calls `exit`**, with
  the code the caller sees.
- **`try { … } catch {|err| … }`** handles a failure the script can recover from; an
  empty `catch` that discards it needs a comment saying why.

### Comments and documentation — the comments are the help text

- **The `#` comment block directly above a `def` is its `help` description**, and a `#`
  comment after a parameter on the same line is that parameter's help. Document every
  command, and every `export def` especially; the style guide asks for the same.
- **Describe what the command does now**: "Nushell port of the C CLI" belongs in the
  README or a commit message.
- A file starts with the shebang (`#!/usr/bin/env nu`) when it is run directly, then the
  comment describing it.

### Tests — `@example` with `--result` as the doctest, `std/assert` for the rest

Nushell's toolchain runs no inline test. The nearest equivalent is the **`@example`
attribute**: it shows in `help <command>`, and `scope commands` exposes each one as
`{description, example, result}`, so a short project script can run them.

- **The default unit test is an `@example … --result`** above the command it tests:

  ```nu
  # Returns twice the number.
  @example "double two" { double 2 } --result 4
  export def double [n: int]: nothing -> int { $n * 2 }
  ```

- **Run them with a checker in the project's `tools/`** (checked on 0.114).
  `use <script>.nu *` works on a script that also defines `main`, so a script can carry
  an `export def` with `@example`s without becoming a module. The checker loads the
  module, evaluates each example in a fresh `nu`, and exits 1 on a mismatch:

  ```nu
  # Runs every `@example ... --result` of a module's commands; exits 1 on a mismatch.
  def main [module: path]: nothing -> nothing {
      # each command's examples, tagged with the command's name
      let examples: list<record> = (
          nu --no-config-file --commands $"use ($module) *; scope commands | where type == custom | select name examples | to nuon"
          | from nuon
          | each {|command| $command.examples | where result != null | insert command $command.name }
          | flatten
      )
      let failures: list<record> = (
          $examples
          | each {|example|
              let actual: any = (
                  nu --no-config-file --commands $"use ($module) *; ($example.example) | to nuon"
                  | from nuon
              )
              if $actual == $example.result { null } else { $example | insert actual $actual }
          }
          | compact
      )
      if ($failures | is-not-empty) {
          print -e ($failures | table)
          exit 1
      }
  }
  ```

  The first promotion of this script into a project's `tools/` should record it in that
  project's reference docs, and propose it as a shared tool here.

- **A plain test is the exception**, for the reasons in `doctests-by-default.md` ("Keep
  it a plain test"): a test file using `use std/assert` (`assert equal`,
  `assert str contains`, `assert error`), run with `nu tests/<file>.nu` from
  `make test`. The book's `testing.nu` runner (`use std/testing *`, `@test`) is
  downloaded from the Nushell repository, not shipped in `nu`; a project that adopts it
  vendors it.

- **A `main`-only script gets tests too**: move the logic into an `export def` in a
  module the script `use`s, so the examples can call it.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `nushell/src/texExpToPng.nu` (Nushell 0.114)
conforms (2026-12-16): typed `let`s and command signatures, optional flags read as
`null`, validation in one `if`/`else if`/`else` chain raising `error make`, the external
command run by a `def` that raises with its stderr, and an exported
`texexptopng-dvipng-args` whose `@example` `tools/check-examples.nu` checks. The gate is
`nu-check --debug` on every file, then the example checker. Nothing calls `exit`.

## Cross-links

- `shell-coding-standard.md` — bash, ksh and zsh; Nushell is kept separate because it is
  typed and structured.
- `shell-and-gate-scripts.md` — the gate script shape, and gate scripts in bash.
- `python-coding-standard.md`, `rust-coding-standard.md`, `haskell-coding-standard.md` —
  the "annotate every binding" rule this guide carries.
- `code-style-conventions.md` — names and scope, total dispatch, comments describe the
  present.
- `recursive-design.md` — map/filter/fold as named schemes (Nushell spells them
  `each`/`where`/`reduce`).
- `doctests-by-default.md` — the test-form rule `@example --result` approximates here.

## Sources

- Nushell book, style guide — https://www.nushell.sh/book/style_guide.html
- Nushell book, custom commands (signatures, attributes, comments as help) —
  https://www.nushell.sh/book/custom_commands.html
- Nushell book, testing (`std/assert`, `testing.nu`) —
  https://www.nushell.sh/book/testing.html
- Command reference: `nu-check` — https://www.nushell.sh/commands/docs/nu-check.html;
  `attr example` — https://www.nushell.sh/commands/docs/attr_example.html
- nufmt — https://github.com/nushell/nufmt; topiary-nushell —
  https://github.com/blindFS/topiary-nushell
- Nushell 0.114.0 behavior (annotation errors, closure-parameter errors, `def`
  shadowing, `filter` deprecation, `nu-check` exit codes, external-command failure, the
  example checker) — run locally in the billsEmacsConfigs Nushell image.
