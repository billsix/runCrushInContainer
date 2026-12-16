# Racket coding standard (shared, cross-project)

**Reference document** — shared cross-project Racket coding standard, the sibling of
`emacs-lisp-coding-standard.md`, `haskell-coding-standard.md`, `rust-coding-standard.md`
and `python-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Racket**, including a throwaway `tasks/adhoc/` program or a `tools/` tool.
Update in place. A project's `CLAUDE.md`/`README.md` points here and keeps its own
repo-specific invariants and worked examples in its own additions doc. Portable rules
only. (Written 2026-12-16 — William Emerison Six <billsix@gmail.com> — deduced from the
house guides and the billsEmacsConfigs example (github.com/billsix/billsEmacsConfigs
`racket/`), plus the Racket style guide "How to Program Racket", the Typed Racket guide
and reference, and the `fmt` and `review` package docs; sources at the end.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/racket-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/racket-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/racket-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/racket-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/racket-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two:** (a) what **the toolchain enforces mechanically**
(`raco fmt`, `raco review`, `raco make` and, under Typed Racket, the type checker; if
they are clean these are done), and (b) the **judgment calls no tool checks**. Racket is
the Lisp of the fleet: where the Emacs Lisp guide covers configuration files, this one
covers programs, and the house rules arrive through Typed Racket.

## (a) Enforced by the toolchain — treat a clean format, lint and build as authority

- **`raco fmt` owns layout.** It comes from the `fmt` package
  (`raco pkg install --auto fmt`; Racket 8.0 or later); it is not part of the Fedora
  `racket` package, and `racket-langserver` does not pull it in (its formatter
  dependency is `fixw`). Format in place with `raco fmt -i FILE...`. Its default width
  is 80; the Racket style guide allows 102. Pick one per project and pass it once, in
  `format.sh` (`raco fmt -i --width 102 …`), because `fmt` documents no config file.
  Never hand-indent what `raco fmt` lays out. `fmt` depends on `pretty-expressive`,
  which depends on `pretty-expressive-lib`: pin all three by git commit
  (`git+https://github.com/sorawee/pretty-expressive.git?path=pretty-expressive-lib#<commit>`),
  or `--auto` fetches the last one unpinned. The package catalog serves no versions, so
  a commit is the only pin.
- **`raco fmt` has no check mode.** The gate formats to standard output and compares:
  `raco fmt --width 102 f.rkt | diff -u f.rkt -`, non-zero on a difference.
- **`raco review` is the linter** (the `review` package, `raco pkg install review`;
  `raco review FILE`). It reports, among others: an identifier never used; an identifier
  that "shadows an earlier binding"; a `cond` with no `else`; an `if` without an else
  branch; a name provided but not defined. It reads the surface syntax without expanding
  macros, so it can be wrong; suppress a false report with `;; noqa` at the end of its
  line (it accepts only `;; noqa`, `;; lint: ignore` or `;; review: ignore`, as the last
  thing on the line), and put the reason in a comment on the line above. It exits 1 when
  it reports any warning or error, 0 when clean (review 0.2). Installed from git, the
  package is named `racket-review`. One known false report: it reads a module-level
  function's parameters as bindings that same-named `define`s in a later `module+`
  shadow.
- **`raco make` compiles; `raco test` runs the `test` submodules** (below). Compile
  every module in the gate, so an unbound identifier or, in Typed Racket, a type error
  fails it.
- **The gate script** runs format-check, `raco review`, `raco make` and `raco test`,
  accumulating the exit status so every step reports (`shell-and-gate-scripts.md`, "A
  multi-step check script must propagate every step's failure").

## (b) Judgment calls

### Type annotations — Typed Racket, and annotate every binding

**Decision: a program the maintainer writes is Typed Racket** (`#lang typed/racket/base`
or `#lang typed/racket`). The house rule (`python-coding-standard.md`,
`rust-coding-standard.md`) is that every binding states its type and a tool checks it.
Typed Racket is the only Racket option where an annotation on a *local* is checked at
compile time; contracts are checked at run time, at the boundary they guard, and cannot
reach a local. So contracts are not the annotation vehicle; they remain the boundary
tool for untyped code (below).

Annotate in these forms:

| Binding | Form |
| -- | -- |
| module-level value | `(: size Positive-Integer)` on the line above `(define size 800)` |
| function | `(: run (-> String String * Void))` on the line above `(define (run prog . args) …)` |
| `let` / `let*` | `(let ([path : Path (string->path p)]) …)` |
| internal `define` | the same `(: name T)` line above it, inside the body |
| `lambda` parameter | `(λ ([x : Integer]) …)` |
| `for` loop | `(for/list : (Listof String) ([c : Color (in-list colors)]) …)` |
| expression | `(ann e T)`; `(cast e T)` only at an untyped edge, since it adds a run-time check |

- **Not the inline `define` forms.** Typed Racket accepts `(define x : T …)` and
  `(define (f …) : T …)`, but `raco fmt` (fmt 0.0.3) does not understand them and splits
  the `:` and the type onto lines of their own; the `(: name T)` line keeps both tools
  happy.
- **Exempt by default:** the parameters of a `lambda` passed straight to a higher-order
  function (`(map (λ (x) …) xs)`, the callee's type fixes them) and the variables a
  `match` clause binds (the pattern fixes them). Write the type where it is opaque.
- **Use the module's vocabulary:** the `define-type` aliases and `struct` names the
  module defines; never `Any` where a real type exists.
- **Untyped libraries come in through `require/typed`**, each import with its type. The
  boundary is checked with contracts by default ("Deep" types); that check costs time
  for higher-order values (functions, vectors) that cross it often, so keep such
  crossings out of inner loops.
- **Untyped Racket is the documented exception**, for a macro-heavy library or a
  dependency whose typed wrapper would be most of the work. Say why in the project's
  `CLAUDE.md`, and give every `provide` a contract (`contract-out`), which the style
  guide asks of module interfaces anyway.
- **Scope — whose repo:** convert or sweep a whole module only in a repo the maintainer
  controls; in someone else's repo, type the code you add (in an untyped module, give
  your additions contracts) and leave the rest.

### Locals and helpers — inline what is used once, nest a one-caller helper

The Racket wording of the five rules in `code-style-conventions.md` ("Names: inline what
is used once, declare at the point of use, nest and shadow").

1. **A `define` or `let` used once is inlined**, with a `;` comment above the expression
   naming it. This beats annotating every binding; use `(ann e T)` where the type helps.
   Keep the binding when its value takes several lines (the style guide: "Don't nest
   expressions too deeply. Instead name intermediate results"), when it is an effect
   that must happen at that point, when it reads a mutable value or parameter before a
   later expression changes it, or when the name carries a test's input or expected
   value.
2. **Two uses do not automatically earn a name.** "This value or a fallback" is
   `(or x fallback)`, `(hash-ref h k default)`, `(dict-ref d k default)`; "use it if
   present" is `(cond [(f x) => (λ (v) …)] …)` or a `match` that binds only in its
   clause.
3. **Bind at the point of use.** Prefer an internal `define` over `let` (the style
   guide: "favor define when feasible", one less level of indentation); `let*` stays
   where the sequential scope is the point.
4. **A helper with one caller is an internal `define` inside that caller**, reading the
   caller's parameters rather than taking them again. It stays at module level when it
   is provided, when a test calls it, when another function calls it, or when it is one
   arm of a dispatch. Do neither when it would only reshape control flow.
5. **Shadow deliberately.** A nested helper's parameter may reuse the caller's name for
   the same kind of value; check that the helper never needs the outer one, and mark the
   line `;; noqa` with the reason where `raco review` reports it.

### Total dispatch — `cond` with `else`, `match` with a written last clause

- **Every `cond` ends in an `else` clause** (`raco review` reports one without), and
  every `case` too: a `case` with no match returns `#<void>` silently.
- **Every `match` ends in a deliberate last clause.** Racket checks no coverage at
  compile time; an unmatched value raises `exn:misc:match?` at run time. Over an open
  domain write `[_ (error 'who "unexpected: ~e" v)]` or a commented fallback. Typed
  Racket does not check `match` coverage either; it provides `typecheck-fail`, which a
  macro can use to report "Incomplete case coverage" at compile time, if a project wants
  a checked dispatch form.
- **`when`/`unless` for a one-armed effect; `if` only when both arms are values.** The
  style guide prefers `cond` to `if` once a branch needs a definition or a sequence.
- **Use `match` to take apart structured data** (the style guide), and structs for a
  fixed combination of values rather than positional lists.

### Recursion schemes — `map`, `filter`, `foldl` and the `for` family

- **Reach for the most specific scheme** (`recursive-design.md`). Racket names them
  twice: the functions `map`, `filter`, `filter-map`, `append-map`, `andmap`, `ormap`,
  `foldl`, and the comprehensions `for/list`, `for/sum`, `for/and`, `for/or`,
  `for/first`, `for/hash`, `for/fold`. The style guide counts `for` loops "just as
  functional as programming with map and foldr". `for/fold` and `foldl` are the last
  resort, after a named fold (`for/sum`, `apply max`) has been ruled out.
- **Use explicit sequence constructors in a `for` clause** (`in-list`, `in-range`,
  `in-vector`, `in-hash`): the constructor states what is traversed and lets `for`
  specialize the loop instead of dispatching on a generic sequence.
- **Hand-written recursion follows the data:** a `match` or `cond` on `'()` and
  `(cons x rest)`, head first. Racket has proper tail calls, so a named-`let` loop with
  an accumulator is constant-space; name the accumulator `acc` and put it first.

### Naming

- **kebab-case, full English words** (the style guide; `rndr-st` is its bad example).
  `?` ends a predicate, `!` a mutator, `->` names a conversion (`string->number`), `%` a
  class; a function is prefixed with the type of its main argument
  (`board-free-spaces`), matching `struct` accessors.
- **Shadowing a binding from `racket/base` is an error.** A module-level `define` of
  `list`, `string` or `exp` silently hides the library's binding for the whole module;
  rename yours (`exp-arg`, not `exp`). `raco review` reports shadowing of earlier
  bindings; whether it reports a required one is not documented, so this is also a
  review rule.
- **A name dictated from outside wins** (an FFI symbol, a JSON field); say so where it
  is defined.

### Errors — one strategy per project, stated in its `CLAUDE.md`

- **Raise with the specific constructors** — `raise-argument-error`, `raise-user-error`
  for a command-line program's user mistakes, `error` with a `'who` symbol — and catch
  with `with-handlers` on the narrowest predicate (the style guide: "specify the
  exception as precisely as possible").
- **Or return a value** (`#f`, a result struct) for an expected failure; pick one per
  project.
- **`exit` only from the `main` submodule.** A helper that exits cannot be tested.
- **Parameters change through `parameterize`**, which bounds the change (the style
  guide), not by calling the parameter with a new value from arbitrary code. The one
  exception is `racket/cmdline`'s flag clauses, which set parameters by calling them:
  that is the documented `command-line` idiom.
- **`command-line` gives each flag value the type `Any`.** Narrow it with
  `(assert v string?)`: that is an untyped edge, and `assert` checks without wrapping.

### Program shape — a `main` submodule

- **A runnable program puts its command-line handling in `(module+ main …)`.** Requiring
  the module (from a test or the REPL) then runs nothing; `racket file.rkt` and
  `raco exe` run `main`. The module's top level holds only definitions.
- **The interface sits at the top of the module**: `require`s, then `provide`s (with
  contracts, in untyped code), then definitions (the style guide).

### Comments and documentation

- **`;;` for a comment on its own line, `;` at the end of a line**, describing what the
  code does now; history goes in the commit message. Document a provided function with
  its type (Typed Racket) or contract and a one-line purpose; a library's reference docs
  are Scribble.

### Tests — `(module+ test …)` with rackunit, beside the code

- **The default test is a `test` submodule written directly after the function it
  checks** (`doctests-by-default.md`):
  `(module+ test (require rackunit) (check-equal? (template "x") "…"))`. Several
  `module+ test` forms in one file combine into one submodule, so each check can sit
  beside its function. This places tests where the house rule wants them rather than at
  the end of the module, where the style guide puts its test section; the house rule
  wins.
- **`raco test FILE` runs the `test` submodule.** In Typed Racket use `typed/rackunit`.
- **A separate `tests/` file is the exception**, for the reasons
  `doctests-by-default.md` lists (fixtures, randomized checks, internal regressions).

### Wrapped calls — one argument per line, as `raco fmt` lays it out

- **The style guide's rule matches the house rule:** keep the arguments on one line
  unless it is too long, then put each argument on its own line. `raco fmt` makes the
  decision; accept its layout, including where it keeps two short related arguments on
  one line, rather than hand-formatting.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `racket/` conforms (2026-12-16):
`#lang typed/racket/base` with a `(: name T)` line above every `define`, the logic in
provided functions, the command line in `(module+ main …)`, two `typed/rackunit` checks
in `(module+ test …)`, `--size` validated as an exact positive integer, and a gate of
`raco fmt`, `raco review`, `raco make` and `raco test` with the tools pinned by commit
(`entrypoint/install-racket-gate-tools.sh`). Three `;; noqa` lines cover the false
report named above.

## Cross-links

- `emacs-lisp-coding-standard.md` — the other Lisp; config files rather than programs.
- `haskell-coding-standard.md`, `rust-coding-standard.md`, `ocaml-coding-standard.md` —
  annotate every binding in a typed language; exempt bindings.
- `python-coding-standard.md`, `ruby-coding-standard.md`, `shell-coding-standard.md` —
  sibling standards.
- `code-style-conventions.md` — names and scope, total dispatch, comments describe the
  present.
- `recursive-design.md` — map, filter, fold; structural recursion; accumulators.
- `doctests-by-default.md` — why the inline test is the default.
- `shell-and-gate-scripts.md` — the gate script's exit-status shape.

## Sources

- "How to Program Racket: a Style Guide" — https://docs.racket-lang.org/style/index.html
  (sections "Choosing the Right Construct", "Textual Matters", "Units of Code")
- `fmt` (raco fmt) — https://docs.racket-lang.org/fmt/index.html
- racket-review (raco review) — https://github.com/Bogdanp/racket-review
- Racket reference, `match` — https://docs.racket-lang.org/reference/match.html
- The Typed Racket Guide — https://docs.racket-lang.org/ts-guide/index.html ("Specifying
  Types", "Typed-Untyped Interaction")
- The Typed Racket Reference, special forms and `typecheck-fail` —
  https://docs.racket-lang.org/ts-reference/special-forms.html,
  https://docs.racket-lang.org/ts-reference/Utilities.html
- racket-langserver package dependencies —
  https://github.com/jeapostrophe/racket-langserver (`info.rkt`)
- Racket-dev list, Typed Racket `match` coverage (2011) —
  https://lists.racket-lang.org/dev/archive/2011-December/008462.html
