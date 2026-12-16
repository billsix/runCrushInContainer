# Scala coding standard (shared, cross-project)

**Reference document** — shared cross-project Scala 3 coding standard, the sibling of
`rust-coding-standard.md`, `python-coding-standard.md`, `haskell-coding-standard.md`,
`kotlin-coding-standard.md` and `java-coding-standard.md`. Read on demand (NOT
auto-loaded), before writing or reviewing Scala. Update in place. A project's
`CLAUDE.md`/`README.md` points here and keeps its own repo-specific invariants in its
own additions doc. Portable rules only: this doc names no one project's files. (Written
2026-12-16 — William Emerison Six <billsix@gmail.com> — deduced from the house guides
and the Scala example in github.com/billsix/billsEmacsConfigs `scala/`, plus the Scala
Style Guide, the scalafmt and scalafix docs, the Scala 3 compiler options and the
scala-cli docs; sources at the end. Tool behaviour marked "tested" was run with
scala-cli 1.19.0, Scala 3.8.1 and scalafmt 3.11.5 on 2026-12-16.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/scala-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/scala-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/scala-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/scala-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/scala-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **scalafmt, the Scala 3 compiler and
(optionally) scalafix enforce**; if `scala-cli fmt --check` passes and the build is
clean under `-Werror`, these are done, so don't hand-review them; and (b) the **judgment
calls no tool checks**. Scala's compiler already checks exhaustiveness and unused code,
so tier (b) is mostly the house rules the language leaves to taste.

## (a) Enforced by the toolchain — treat a green format/build as authority

- **scalafmt owns layout, run through `scala-cli fmt`.** Every project commits a
  `.scalafmt.conf` that pins the formatter; without one, scala-cli picks the scalafmt
  version and dialect itself, so the layout changes when scala-cli is upgraded. Since
  scalafmt 3.1 `version` and `runner.dialect` are required keys:

  ```hocon
  version = "3.11.5"
  runner.dialect = scala3
  maxColumn = 100
  rewrite.trailingCommas.style = multiple
  ```

  `maxColumn = 100` is the fleet width (Rust, Java); scalafmt's default is 80.
  `rewrite.trailingCommas.style = multiple` gives the house trailing comma (below). Bump
  `version` deliberately, and land the reformat as its own commit listed in
  `.git-blame-ignore-revs` (`code-style-conventions.md`). `// format: off` /
  `// format: on` is allowed only for deliberate alignment or generated code.

- **The format gate is `scala-cli fmt --check <dirs>`**: it exits non-zero and prints a
  diff when a file would change (tested). `make format` runs `scala-cli fmt <dirs>`; the
  gate runs the `--check` form.

- **The compiler's warnings are errors.** Put the options in a `project.scala` (or the
  build's `scalacOptions`) so every command uses them:

  ```scala
  //> using options -Werror -Wunused:all -Wnonunit-statement -Wshadow:all -deprecation -feature
  ```

  With `-Werror`, a non-exhaustive `match` on a sealed type or enum (E029) and an
  unchecked type test in a pattern (E092) fail the build (tested). `-Wunused:all`
  reports unused imports, locals, privates and parameters. `-Wnonunit-statement` flags a
  discarded non-`Unit` value. `-Wall` turns on `-Wunused:all` but not `-Wshadow`, so
  name both.

- **`-Wshadow:all` covers only two cases**: a private field that shadows an inherited
  one (E227) and a type parameter that shadows a type (E226). Scala has no warning for a
  local, a parameter or a lambda parameter that hides an outer name (tested), which
  suits the house rule on deliberate shadowing in nested helpers (below).

- **scalafix is optional; adopt it per project.** The built-in rules worth running:
  `RemoveUnused` (needs `-Wunused:all`, Scala 3.3.4+), `OrganizeImports`, and
  `DisableSyntax` with `noNulls`, `noReturns` and `noVars` where the project allows. Do
  not enable `DisableSyntax.noValPatterns`: it forbids the typed destructuring `val` the
  annotation rule below asks for. The gate is `scala-cli --power fix --check <dirs>`.
  `ExplicitResultTypes` annotates public members only, and its Scala 3 support is marked
  "recent and not widely tested", so it is not the enforcement for (b).

- **Pin the Scala version** (`//> using scala "3.x.y"`); an unpinned version changes
  warnings between machines. Prefer the current LTS (3.3.x) for a library and a recent
  Next release for an application.

- **scala-cli specifics, tested.** Run `scala-cli fmt --check .` from the directory that
  holds `.scalafmt.conf`: scala-cli reads the file only from the workspace root, and
  `fmt --check src` silently formats with the defaults. Write `//> using jvm system`, or
  scala-cli downloads a Temurin 17 to compile with. Put the project-wide `//> using`
  directives in `src/project.scala` and build `src`. For offline use, run
  `scala-cli fmt` once in an image layer without a cache mount, so the pinned scalafmt
  stays in the image.

## (b) Judgment calls — prose, because no tool checks them

### Type annotations — annotate every binding (house style, over Scala's inference)

**House rule, deliberately stronger than idiomatic Scala.** The Scala Style Guide says
"use type inference where possible … favour explicitness in public APIs", and leaves
locals inferred. The maintainer overrides that, as in Rust: every binding carries its
type so the reviewer reads it at the binding instead of inferring it (the rule in
`rust-coding-standard.md` and `python-coding-standard.md`, "annotate every binding").

- **`val` and `var` get a type**: `val total: Int = 0`,
  `val parser: OParser[Unit, Config] = …`, not `val total = 0`.
- **Every `def` states its result type**, local and private ones included:
  `def run(cmd: Seq[String]): Unit =`. Scala infers it otherwise, and a changed body
  silently changes the type.
- **Lambda parameters: annotate where the type is not visible at a glance**
  (`(m: Move) => m.isLegal`); leave trivial ones bare (`xs.map(_ * 2)`, `x => x + 1`).
  Scala checks a written lambda parameter type against the expected type, so the
  annotation is safe.
- **Destructuring `val`: annotate the whole pattern**, `val (lo, hi): (Int, Int) = pair`
  (tested). Writing `val (lo: Int, hi: Int) = pair` also compiles, but each `: Int`
  inside a pattern is a type test, not an annotation.
- **Pattern variables in `match` and `case` are exempt.** `case Some(n: Int) =>` is a
  runtime type test, and on an erased generic (`case h: List[String]`) it is an
  unchecked warning, an error under `-Werror` (tested). Annotate the scrutinee's binding
  instead. This is the Scala form of Rust's exempt `match`-arm bindings.
- **Generator variables are exempt by default.** `for x: Int <- xs` compiles (Scala 3
  checks that the pattern is irrefutable), but the type is already on `xs`; write it
  only where the element type is opaque.
- **Type arguments are fully written**: `List[Move]`, never a raw or wildcard type a
  reader has to resolve. Prefer the annotation at the binding to a type argument at the
  call: `val v: Vector[Int] = xs.toVector`, not `val v = xs.to(Vector[Int])`.
- **No tool checks this.** It is a review rule, like Rust's.

**Scope** (same as every house standard): in a repo the maintainer controls, sweeping a
file to annotate every binding is welcome; in someone else's repo, annotate the code you
add and leave the rest of the file alone.

### Locals and helpers — inline what is used once, declare at the point of use, nest

The Scala wording of "Names: inline what is used once" in `code-style-conventions.md`;
the reasons are the Python doc's.

1. **A `val` bound once and used once is inlined**, with a comment above the expression
   naming it. This outranks "annotate every binding": don't keep a single-use `val` to
   give it a type. Keep the binding when its value takes several lines, when it is read
   before a later statement changes what it reads, or when its name carries what the
   expression does not (a test's expected value, a step of a method being taught).
2. **Two uses do not automatically earn a name.** "This, or a fallback" is
   `opt.getOrElse(default)`, `opt.fold(ifEmpty)(f)` or `map.getOrElse(k, default)`; a
   cheap expression is repeated.
3. **Declare at the point of use, in the smallest block.** A block is an expression, so
   a value that takes several statements to build is `val x: T = { …; result }` (or an
   indented block in Scala 3 syntax), and its working names end with it.
4. **A helper with one caller is a local `def` inside that caller**, placed before the
   statements that use it. A local `def` may recurse, closes over the caller's
   parameters and earlier `val`s, and costs nothing at the call site. It stays at the
   top level (or as a `private` member) when a test calls it, when it is public, or when
   it is a method other members use. Don't extract a helper that only reshapes control
   flow; a `match` or a block expression does that.
5. **Shadow deliberately.** Give a local `def`'s parameter the caller's name when it
   holds the same kind of value, and check that the helper never needs the outer one. No
   compiler warning fires (above), so nothing needs suppressing.

### Total dispatch — let the compiler check, and write the default it cannot

- **A `match` on a `sealed` trait or an `enum` lists every case and has no `case _`.**
  The compiler checks it (E029, an error under `-Werror`), and a wildcard would hide the
  next added case from that check (`code-style-conventions.md`, "Prefer total
  dispatch").
- **A `match` on an open type (`Int`, `String`, a non-sealed class) ends in `case _`**
  that raises, returns a documented fallback, or is a commented no-op.
- **Model options as an `enum` or a sealed hierarchy, not strings**, so the compiler can
  check the dispatch.
- **Two-way choices stay `if`/`else`** (an expression in Scala); a `match` whose every
  case is a guard is an `if` chain in disguise.

### map, filter, fold — the collection methods over hand loops

Reach for the most specific operation (`recursive-design.md`): `map`, `filter`,
`collect` (a filter and map in one partial function), `flatMap`, then the named
reductions `sum`, `product`, `count`, `exists`, `forall`, `find`, `mkString`, and only
then `foldLeft`. A `while` loop with a `var` is the last resort. Use a `for`
comprehension when it reads better than a chain of `flatMap`/`map`. Recursion that fits
none of these is structural (`head :: tail`) and, where it could grow the stack,
`@tailrec`-annotated so the compiler proves the loop.

### Discarding a result under `-Wnonunit-statement`

When a call's result is deliberately unused, ascribe it: `(expr): Unit`. The ascription
says the discard is intended, and `-Wnonunit-statement` accepts it.

### Naming — the Scala Style Guide

- Classes, traits, objects, enums and type parameters' descriptive names are
  `UpperCamelCase`; methods, values and variables are `lowerCamelCase`; packages follow
  Java's rules. A single-letter type parameter starts at `A`.
- **Constants are `UpperCamelCase`** (`val MaxDepth: Int = 8`) in an `object`, not
  `UPPER_SNAKE`: that is the Scala guide's rule.
- No `get`/`set` prefixes; a setter is `foo_=`. Avoid symbolic method names outside a
  DSL or a purely functional operator.
- A name dictated from outside (a Java interface method, a serialized field, a CLI flag)
  is matched exactly (`code-style-conventions.md`).

### Wrapped calls stack one argument per line

With `rewrite.trailingCommas.style = multiple`, a call or parameter list that does not
fit is laid out one argument per line with a trailing comma, and a short call stays on
one line without one (tested). scalafmt also keeps a call one-per-line when the source
has a newline after the open parenthesis (`newlines.configStyle.callSite.prefer`, on by
default), so a hand-stacked short call is kept stacked; write it on one line unless
stacking reads better. Scala 3 accepts the trailing comma only before a newline, which
scalafmt respects.

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Absence is `Option`; a recoverable failure is `Either[E, A]`** (with `E` an `enum`
  or sealed error type) or `Try` at a Java boundary; a bug or broken invariant is an
  exception (`require`, `assert`, `throw`).
- **Pick one for the project's failures and say which in its `CLAUDE.md`**: an
  application that exits on the first error may throw and catch once in `main`; a
  library returns `Either`. Don't mix the two in one public API.
- **Never use `null`** in Scala code; wrap a Java value that may be null in `Option(x)`
  at the boundary. Release resources with `scala.util.Using`.

### Comments and documentation

- Scaladoc (`/** … */`) on every public member: what it does now, not what it used to do
  (`code-style-conventions.md`). Comments say *why*; history goes in the commit.
- `//> using` directives stay at the top of the file, before the imports.

### Tests — munit, beside the code

Scala has no first-party doctest (decision 4 of the task that wrote these guides). Use
**munit**, which needs no runner configuration under scala-cli:

```scala
//> using test.dep org.scalameta::munit::1.3.6
class ParserSuite extends munit.FunSuite:
  test("parses one term"):
    assertEquals(parse("x"), Term("x"))
```

- **Put the suite beside the file it tests**, named `<name>.test.scala`: scala-cli
  treats a `.test.scala` file as test scope, and `scala-cli test <dir>` runs it
  (tested). Under sbt or Mill the suite goes in `src/test/scala`, in the package it
  tests.
- A table of cases is one test that loops over a `List` of tuples, not copied tests.
- Wire `scala-cli test` into the project's `make test` gate.

## What the billsEmacsConfigs example does today

The example is github.com/billsix/billsEmacsConfigs `scala/src/texExpToPng.scala`, Scala
3.10.1 under scala-cli, with its directives in `scala/src/project.scala` and scalafmt
3.11.5 pinned in `scala/.scalafmt.conf`.

- **Conforms:** every `val` and `def` carries its type; the compiler runs with
  `-Werror -Wunused:all -Wnonunit-statement -Wshadow:all -deprecation -feature`; the
  file is read with `Using.resource`; a failing tool throws `ToolFailed`, which `main`
  catches once, prints and exits 1; `make check` runs `scala-cli fmt --check .`; the
  scalafmt download is in the image, so formatting works offline.
- **Still missing:** tests (munit, `.test.scala`) and a `make test` target.

## Cross-links

- `rust-coding-standard.md` — the model for "annotate every binding" over the language's
  inference default, and for its exempt pattern bindings.
- `kotlin-coding-standard.md`, `java-coding-standard.md` — the other JVM guides.
- `python-coding-standard.md`, `haskell-coding-standard.md`,
  `javascript-coding-standard.md` — sibling standards, same (a)/(b) split.
- `code-style-conventions.md` — the language-agnostic rules (names and scope, total
  dispatch, externally-defined names, comments describe the present).
- `recursive-design.md` — map, filter and fold as named recursion schemes.
- `doctests-by-default.md` — the doctest rule this guide replaces with munit, since
  Scala has no doctest.

## Sources

- Scala Style Guide — docs.scala-lang.org/style/ (naming-conventions.html, types.html).
- scalafmt configuration — scalameta.org/scalafmt/docs/configuration.html (required
  `version`/`runner.dialect`, `maxColumn`, `rewrite.trailingCommas.style`,
  `newlines.configStyle.callSite.prefer`); source of the page:
  github.com/scalameta/scalafmt `docs/configuration.md`.
- scala-cli `fmt` — scala-cli.virtuslab.org/docs/commands/fmt (`--check`, default
  version and dialect).
- scalafix rules — scalacenter.github.io/scalafix/docs/rules/overview.html,
  `RemoveUnused.html`, `ExplicitResultTypes.html`, `DisableSyntax.html`.
- Scala 3 warnings — docs.scala-lang.org/scala3/guides/migration/options-lookup.html;
  scala-lang.org/api/3.x/docs/error-codes/E226.html and E227.html (`-Wshadow`);
  contributors.scala-lang.org/t/scala3-wall-is-inconsistent-with-wshadow-and-wunused/7289.
- munit — scalameta.org/munit/ (version from github.com/scalameta/munit releases).
