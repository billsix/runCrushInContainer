# OCaml coding standard (shared, cross-project)

**Reference document** — shared cross-project OCaml coding standard, the sibling of
`rust-coding-standard.md`, `haskell-coding-standard.md` and `python-coding-standard.md`.
Read on demand (NOT auto-loaded), **before writing or reviewing OCaml**, including a
throwaway `tasks/adhoc/` program or a `tools/` tool. Update in place. A project's
`CLAUDE.md`/`README.md` points here and keeps its own repo-specific invariants and
worked examples in its own additions doc. Portable rules only: this doc names no one
project's files except the example it was checked against. (Written 2026-12-16 — William
Emerison Six <billsix@gmail.com> — deduced from the house guides and the
billsEmacsConfigs example (github.com/billsix/billsEmacsConfigs `ocaml/`), plus the
OCaml.org programming guidelines, the OCaml manual's warning list, and the dune and
ocamlformat documentation; sources at the end.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/ocaml-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/ocaml-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/ocaml-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/ocaml-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/ocaml-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two:** (a) what **the toolchain enforces mechanically**
(ocamlformat, the compiler's warnings under dune, the exhaustiveness checker; if
`dune build @fmt` and `dune build` are clean these are done — don't hand-review them),
and (b) the **judgment calls no tool checks**. OCaml resembles Rust here: the type
checker and the pattern-match checker settle at compile time what is a style debate in
C, so tier (b) is mostly about making the inferred types visible and choosing the named
scheme.

## (a) Enforced by the toolchain — treat a clean `dune build` and `@fmt` as authority

- **Build with dune.** A project has a `dune-project` (`(lang dune 3.x)`, pinned) and a
  `dune` file per directory. `dune build` is the build; `dune runtest` runs the tests.

- **Warnings are errors, with an explicit warning set.** Dune's default `dev` profile
  treats warnings as errors, and the `release` profile turns that off; the warning set
  itself depends on the dune language version. Don't depend on either default: state the
  flags in each `dune` stanza, or once in the root `dune` file's `env` stanza:

  ```
  (env
   (_
    (flags (:standard -w +a-40-41-42 -warn-error +a -strict-sequence))))
  ```

  `+a` enables every warning; 40–42 (`name-out-of-scope`, `ambiguous-name`,
  `disambiguated-name`) are about type-directed constructor disambiguation and fire on
  ordinary code. The set turns on, among others:

  - 8 `partial-match` (non-exhaustive match) and 4 `fragile-match` (a wildcard that
    would silently absorb a constructor added later; see total dispatch below);
  - 9 `missing-record-field-pattern`, 26/27 unused variables, 32 unused value, 33 unused
    open, 69 unused field;
  - 44/45 `open-shadow-identifier` / `open-shadow-label-constructor` (an `open` that
    hides a name already in scope — the OCaml form of "shadowing a builtin is an
    error");
  - 70 `missing-mli` (a module with no interface file; see annotations below).

  Suppress a warning **narrowly at the site** with an attribute and the reason in a
  comment: `[@warning "-4"]` on one expression, `[@@warning "-32"]` on one binding,
  never a project-wide `-w -N` for one case.

- **`ocamlformat` owns layout.** Every project has a `.ocamlformat` at its root; without
  one ocamlformat refuses to format (it is disabled outside a detected project), and
  `dune build @fmt` then changes nothing. Pin the version in it so every contributor
  formats the same way:

  ```
  version = 0.30.0
  profile = default
  break-fun-decl = fit-or-vertical
  break-fun-sig = fit-or-vertical
  ```

  Margin is the default 80 (the OCaml.org guidelines' page width); set `margin` here and
  nowhere else if a project wants another width. Never hand-format; write the clearer
  form and let ocamlformat lay it out.

- **The gate.** Format with `dune fmt` (it runs `dune build @fmt --auto-promote`); check
  with `dune build @fmt` (non-zero on a diff, writes nothing). A project's `format.sh`
  runs the formatter, then `dune build` and `dune runtest`, accumulating the exit status
  so every step reports (`shell-and-gate-scripts.md`, "A multi-step check script must
  propagate every step's failure"). Don't hide a step's stderr with `2>/dev/null`: an
  error message is the gate's output. `dune fmt` exits 1 when it promoted a change, so
  `format.sh` ignores its status and lets the `dune build @fmt` that follows decide.

- **Fedora 45 packages `ocaml` (5.5.1), `ocaml-dune` (3.24.2) and the `-devel` package
  of each library a build needs (`ocaml-cmdliner-devel`, `ocaml-ppx-expect-devel`), but
  not ocamlformat**; install it with opam against the system compiler
  (`opam install ocamlformat.<version>` matching `.ocamlformat`), as the template
  already does for `ocaml-lsp-server`. The native `.cmxa` archives are in the `-devel`
  packages: install the `-devel` package of every Fedora OCaml library in the image
  before running opam over `ocaml-system`, or an opam build that finds the Fedora
  library fails on a missing `.cmxa` (ocamlformat 0.30.0 does, on `cmdliner.cmxa`).

## (b) Judgment calls

### Type annotations — annotate every binding (house style, over OCaml's inference)

OCaml infers every type, and idiomatic OCaml writes almost none outside `.mli` files.
The maintainer overrides that, as the Rust guide does for `let`: LLM-generated code is
reviewed heavily, so **every binding carries its type where it is bound**, and the
reader never infers one (the house rule of `python-coding-standard.md`,
`rust-coding-standard.md` and `haskell-coding-standard.md`). Concretely:

- **Every module has a `.mli`** (warning 70 enforces it). It states each exported
  value's type and is where the documentation lives (OCaml.org: "For each module, you
  must explicitly write an interface"). An executable's entry module gets an empty
  `main.mli` (with a comment saying it exports nothing), which also lets warning 32
  report every unused top-level value. dune's generated inline-test runner has no
  interface, so turn 70 off for it alone:
  `(inline_tests (executable (flags (:standard -w -70))))`.
- **Every top-level `let` in the `.ml` annotates its parameters and result**, even when
  the `.mli` states the same type: `let template (expr : string) : string = …`. The
  reader of the `.ml` sees the type at the binding, and the compiler checks that both
  agree. Labelled parameters: `~(size : int)`.
- **Every local `let … in` gets a type:** `let argv : string array = … in`,
  `let (lo, hi) : int * int = bounds in`. A destructuring `let` takes one annotation for
  the whole pattern.
- **Exempt by default** (the type is fixed by something right beside the binding; the
  analog of Rust's pattern bindings and Haskell's lambda parameters): the parameters of
  an anonymous `fun` passed to a higher-order function (`List.map (fun x -> …)`), the
  variables bound by a `match` or `function` arm (the constructor fixes them), and `for`
  loop indices. OCaml *can* annotate these in place (`| Some (e : string) -> …`); do it
  only where the type is opaque, and don't add a `let` just to carry a type.
- **A type variable in an annotation is not a promise of polymorphism.**
  `let id (x : 'a) : 'a = x + 1` compiles and means `int -> int`, because `'a` there is
  a unification variable. To state that a binding *is* polymorphic, use an explicit
  polymorphic annotation, `let id : 'a. 'a -> 'a = fun x -> x`, or a locally abstract
  type, `let id (type a) (x : a) : a = x`; the checker then rejects a body that is not.
  Otherwise give a local the concrete type it is used at.
- **Use the module's vocabulary:** the type abbreviations the module defines, and the
  qualifier it uses (`Unix.process_status`, not a re-derived structure).
- **No checker exists**, so this is a review rule. A project that wants one can read the
  typed tree in dune's `.cmt` files, as the Haskell guide's `.hie` checker does.

**Scope — whose repo:** sweep a whole file or project to this rule only in a repo the
maintainer controls; in someone else's repo annotate the code you add and leave the rest
(the same rule as every house standard).

### Locals and helpers — inline what is used once, nest a one-caller helper

The OCaml wording of the five rules in `code-style-conventions.md` ("Names: inline what
is used once, declare at the point of use, nest and shadow"); the reasons are
`python-coding-standard.md`'s.

1. **A `let … in` used once is inlined**, with a comment above the expression naming it.
   This takes precedence over annotating every binding; where the type helps, use a type
   constraint on the expression, `(Unix.getpid () : int)`. Keep the binding when its
   value takes several lines, when it is an effect that must happen at that point in the
   sequence (`let oc : out_channel = open_out path in`), when it reads a mutable value
   before a later statement changes it, or when the name carries a test's input or
   expected value.
2. **Two uses do not automatically earn a name.** "This value or a fallback" is
   `Option.value ~default`, `Option.fold`, `Result.value`, or a `match` that binds the
   name only in the arm that needs it.
3. **Bind at the point of use, in the smallest scope.** A `let … in` sits directly above
   the expression that needs it, inside the branch that needs it.
4. **A helper with one caller is a local `let` (or `let rec`) inside that caller**,
   reading the caller's parameters instead of taking them again; this is the worker
   idiom (`let rec go … in go …`). It stays at the top level when the `.mli` exports it,
   when a test calls it, when another function also calls it, or when it is one arm of a
   dispatch (one function per command, each called once from the `match`). Do neither
   when it would only reshape control flow.
5. **Shadow deliberately.** Rebinding a name to its next form
   (`let line = String.trim line in`) is idiomatic and the compiler does not warn;
   prefer it to `line_trimmed` when the old value is out of play. Never reuse a name for
   an unrelated value, and never `open` a module that shadows a name in use (warnings
   44/45).

### Total dispatch — exhaustive `match`, no catch-all over a variant

- **Match a variant by listing its constructors, not with `_`.** The compiler checks
  exhaustiveness (warning 8), and warning 4 reports a wildcard that would swallow a
  constructor added later; OCaml.org says the same ("without using a catch-all clause
  such as `| _ -> …`"). This is the house total-dispatch rule with the compiler as the
  check: let it check rather than defeat it with a default.
- **Over an open domain (an `int`, a `string`, an exit status), the last arm is a
  written default** that raises, returns a documented fallback, or is a commented no-op.
  An `if … then … else if …` chain always ends in a final `else`.
- **Never a refutable `let`.** `let (Some x) = …` is a partial match (warning 8 already
  fails it); use a `match`. No `List.hd`, `List.tl` or `Option.get` where a match is
  total.

### Recursion schemes — `List.map`, `filter`, `fold` before `let rec`

- **Reach for the most specific scheme** (`recursive-design.md`): `List.map`,
  `List.filter`, `List.filter_map`, `List.concat_map`, `List.exists`/`for_all`,
  `List.iter` for an effect, and `List.fold_left` last. The same names exist in `Array`,
  `Seq`, `Option` and the `Map`/`Set` functors.
- **Hand-written recursion follows the data's shape:** `[] -> … | x :: rest -> …`, head
  first. Keep an accumulator only for a genuine left fold or to make a long list's
  recursion tail-recursive; name it `acc` and put it first. A structural recursion that
  builds a list can be made stack-safe with `[@tail_mod_cons]` instead of an accumulator
  and a `List.rev`.
- **A `for`/`while` loop is for effects over an array or a counted range**, not for
  building a value in a `ref`.

### Naming

- **`snake_case` for values, types and labels; `Capitalized` constructors and modules;
  module types `UPPERCASE` or `S` by convention.** OCaml.org: underscores, not camel
  case; don't abbreviate a global name; give arguments with the same meaning the same
  name. Predicates read as questions (`is_empty`, `has_suffix`).
- **Options and states are variants, not strings or `int` codes or `bool` flags**; a
  misspelled constructor does not compile.
- **A name dictated from outside wins** (a C stub's symbol, a wire field) — say so where
  the type is defined.
- **Don't bind a top-level name that hides a `Stdlib` value** (`exp`, `compare`, `min`):
  no warning reports a `let` that does, only an `open` (warnings 44 and 45).
  `open Cmdliner` itself trips 44 by shadowing `Stdlib.Arg`, so write `Cmdliner.Arg`
  instead.

### Errors — one strategy per project, stated in its `CLAUDE.md`

- **Pick one and say which:** `result` with binding operators
  (`let ( let* ) = Result.bind`) for a library or for failures a caller handles, or
  exceptions caught once at the program's edge for a small executable. Don't mix them in
  one module's interface. A function whose name ends `_opt` returns an `option`; one
  without the suffix may raise (the Stdlib convention).
- **Catch specific exceptions** (`with Not_found ->`); a bare `with _ ->` belongs only
  at the top of `main` (OCaml.org).
- **Release resources on every path:**
  `In_channel.with_open_bin path In_channel.input_all` and `Out_channel.with_open_text`,
  or `Fun.protect ~finally`; never an `open_in` whose `close_in` an exception can skip.
- **`exit` only from the entry point.** A helper that calls `exit 1` cannot be tested;
  it raises or returns an error, and `main` turns that into an exit status.

### Comments and documentation

- **Document in the `.mli`**, with `(** … *)` doc comments (odoc) on each value and
  type: what it does now, the exceptions it raises. History goes in the commit message
  and `CHANGELOG.md`, not the comment.
- **Comment only what the code doesn't say**; OCaml.org calls the rest "nocuous".

### Tests — inline expect tests under dune (`ppx_expect`)

- **The default test is an inline expect test** in the `.ml` beside the code it checks
  (`doctests-by-default.md`: the example sits next to the code and runs in the gate):

  ```ocaml
  let%expect_test "template wraps the expression" =
    print_string (template "x^2");
    [%expect {| ... |}]
  ```

  Write the `[%expect]` empty, run `dune runtest`, read the diff, and accept it with
  `dune promote`. Never hand-edit a promoted expectation to make a test pass.

- **Inline tests run only in a `library` stanza**, not an `executable`, so put the logic
  in a library and keep the executable a thin `main.ml` that calls it:

  ```
  (library
   (name texexptopng)
   (inline_tests)
   (preprocess (pps ppx_expect)))
  ```

- **A plain test is the exception**, for the reasons `doctests-by-default.md` lists (a
  randomized or tolerance-based check, an internal invariant): `ppx_inline_test`'s
  `let%test` for a boolean, or an `alcotest` suite in `test/`.

### Wrapped calls — one argument per line where ocamlformat allows it

- **ocamlformat stacks a wrapped definition's parameters one per line** under
  `break-fun-decl = fit-or-vertical` and `break-fun-sig = fit-or-vertical` (set above),
  and lists, arrays and records are `fit-or-vertical` by default. It has **no option to
  stack the arguments of a wrapped function application**, so for calls the house rule
  does not apply: accept ocamlformat's wrap, or name a phase to shorten the line.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `ocaml/` conforms (2026-12-16): a library
(`src/texexptopng.ml` and `.mli`) holding the logic and two `let%expect_test`s, a thin
`src/main.ml` with an empty `main.mli`, every binding annotated, errors raised as
exceptions and caught once in `main`, and a gate of ocamlformat 0.30.0,
`dune build @fmt`, `dune build` and `dune runtest`. Labelled arguments inside Cmdliner
terms are not stacked one per line: ocamlformat has no option for it.

## Cross-links

- `rust-coding-standard.md` — the model: annotate every binding over the language's
  inference default; the compiler's exhaustiveness as total dispatch.
- `haskell-coding-standard.md` — the other ML-family guide: exempt bindings, outer type
  variables, a `.hie`-file checker.
- `python-coding-standard.md`, `racket-coding-standard.md`, `ruby-coding-standard.md`,
  `shell-coding-standard.md` — sibling standards.
- `code-style-conventions.md` — names and scope, total dispatch, comments describe the
  present.
- `recursive-design.md` — map, filter, fold and structural recursion.
- `doctests-by-default.md` — why the inline test is the default.
- `shell-and-gate-scripts.md` — the `format.sh` exit-status shape.

## Sources

- OCaml.org, "OCaml Programming Guidelines" — https://ocaml.org/docs/guidelines
- The OCaml manual, "Batch compilation (ocamlc)", warning list and default set —
  https://ocaml.org/manual/latest/comp.html
- Dune, "Writing and Running Tests" (inline expect tests, `dune promote`) —
  https://dune.readthedocs.io/en/stable/tests.html
- Dune, build profiles (dev: warnings as errors; release: not) —
  https://dune.readthedocs.io/en/stable/reference/dune-workspace/profile.html
- ocamlformat, "Getting started" (`.ocamlformat`, `version`, `dune build @fmt`) —
  https://ocaml.org/p/ocamlformat/latest/doc/getting_started.html
- ocamlformat manpage (margin, `break-fun-decl`, `break-collection-expressions`,
  `--enable-outside-detected-project`) —
  https://ocaml.org/p/ocamlformat/0.28.1/manpage_ocamlformat.html
