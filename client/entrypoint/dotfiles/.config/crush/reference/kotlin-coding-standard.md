# Kotlin coding standard (shared, cross-project)

**Reference document** — shared cross-project Kotlin (JVM) coding standard, the sibling
of `rust-coding-standard.md`, `python-coding-standard.md`, `haskell-coding-standard.md`,
`scala-coding-standard.md` and `java-coding-standard.md`. Read on demand (NOT
auto-loaded), before writing or reviewing Kotlin. Update in place. A project's
`CLAUDE.md`/`README.md` points here and keeps its own repo-specific invariants in its
own additions doc. Portable rules only: this doc names no one project's files. (Written
2026-12-16 — William Emerison Six <billsix@gmail.com> — deduced from the house guides
and the Kotlin example in github.com/billsix/billsEmacsConfigs `kotlin/`, plus the
Kotlin coding conventions, the Kotlin compiler and Gradle docs, the ktlint and detekt
docs, and the Kotlin JUnit tutorial; sources at the end. Tool behaviour marked "tested"
was run with kotlinc 2.5.0 and ktlint 2.0.0 on 2026-12-16.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/kotlin-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/kotlin-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/kotlin-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/kotlin-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/kotlin-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **ktlint, the Kotlin compiler and detekt
enforce**; if `ktlint` and `detekt` pass and the build is clean with warnings as errors,
these are done, so don't hand-review them; and (b) the **judgment calls no tool
checks**. The compiler already checks null safety and exhaustive `when` over sealed
types, so tier (b) is mostly the house rules.

## (a) Enforced by the toolchain — treat a green format/lint/build as authority

- **ktlint owns layout**, with its default `ktlint_official` code style. Every project
  commits an `.editorconfig` that sets the width:

  ```ini
  root = true

  [*.{kt,kts}]
  max_line_length = 100
  ```

  `100` is the fleet width (Rust, Java). Without it `ktlint_official` uses 140 (a
  120-column line passed unflagged, tested). `make format` runs
  `ktlint --format 'src/**/*.kt' '*.kts'`. Upgrade ktlint deliberately (2.0.0 is
  current; the 1.x line is still common), and land any reformat as its own commit listed
  in `.git-blame-ignore-revs` (`code-style-conventions.md`).

- **The format gate is `ktlint 'src/**/*.kt' '*.kts'`** with no `--format`: it exits 1
  and lists each violation by rule when a file would change (tested). Suppress a rule at
  one site with `@Suppress("ktlint:standard:<rule>")` and a comment saying why.

- **The compiler's warnings are errors.** In `build.gradle.kts`:

  ```kotlin
  kotlin {
      compilerOptions {
          allWarningsAsErrors.set(true)
          extraWarnings.set(true)
      }
  }
  ```

  `allWarningsAsErrors` is `-Werror`; `extraWarnings` is `-Wextra`, K2's additional
  checks. A `when` over a `sealed`, `enum` or `Boolean` subject that misses a case is
  already a compile error, as an expression and, since Kotlin 1.7, as a statement.

- **A library also turns on explicit API mode**: `kotlin { explicitApi() }`
  (`-Xexplicit-api=strict`). It requires a visibility modifier and an explicit type on
  every public declaration, so an implementation change cannot change the public API.

- **detekt is the lint catalog** where a project adopts it (`./gradlew detekt` with
  `io.gitlab.arturbosch.detekt`, or `detekt-cli`). Its default rule set is the gate;
  rules worth naming: `NoNameShadowing` (naming set, active by default, needs type
  resolution), `ElseCaseInsteadOfExhaustiveWhen` (potential-bugs; flags an `else` that
  hides an unlisted sealed or enum case), `UnusedVariable`, `ForbiddenComment`,
  `MagicNumber`. Suppress at the site with `@Suppress("RuleName")` and the reason.
  Version caveat: detekt 1.23.8, the latest stable, is built with Kotlin 2.0.21, and its
  docs advise matching that; the 2.0.0 alphas track current Kotlin (alpha.8 uses 2.5.0).
  A project on a newer Kotlin either runs `detekt-cli` without type resolution or pins a
  2.0 alpha, and says which in its `CLAUDE.md`.

- **Pin the Kotlin version** (the `kotlin("jvm") version "…"` plugin) and the JVM target
  (`jvmTarget`, or `jvmToolchain(N)`), so a toolchain bump is a visible change.

## (b) Judgment calls — prose, because no tool checks them

### Type annotations — annotate every binding (house style, over Kotlin's inference)

**House rule, deliberately stronger than idiomatic Kotlin.** The Kotlin conventions
require explicit types only on a library's public API and on platform types, and leave
locals inferred. The maintainer overrides that, as in Rust: every binding carries its
type so the reviewer reads it at the binding instead of inferring it (the rule in
`rust-coding-standard.md` and `python-coding-standard.md`, "annotate every binding").
Kotlin can write a type on almost every binding (each form below compiled, tested):

| Binding | Form |
| -- | -- |
| `val` / `var` | `val total: Int = 0` |
| function result | `fun area(s: Shape): Double = …`; an expression body states its type too |
| delegated property | `private val size: Int by option("-s").int().required()` |
| destructuring | `val (lo: Int, hi: Int) = bounds` |
| `for` loop | `for (move: Move in moves)` |
| `when` subject | `when (val shape: Shape = next()) { … }` |
| lambda parameter | `{ move: Move -> move.isLegal }` |
| `catch` | `catch (e: IOException)` (always required) |

- **Lambda parameters: annotate where the type is not visible at a glance**; leave a
  trivial one bare (`xs.map { it * 2 }`), as Rust leaves `|x| x + 1`. A lambda long
  enough to need a type names its parameter instead of using `it`.
- **Smart casts are exempt.** After `is Circle ->` the subject already has the narrowed
  type; don't add a `val c: Circle = shape as Circle`.
- **Type arguments are written at the binding**: `val moves: List<Move> = emptyList()`,
  not `val moves = emptyList<Move>()`. A type argument stays only where there is no
  binding (`listOf<Move>()` passed straight to a call).
- **No tool checks local types.** Explicit API mode covers public declarations only, so
  for locals this is a review rule, like Rust's.

**Scope** (same as every house standard): in a repo the maintainer controls, sweeping a
file to annotate every binding is welcome; in someone else's repo, annotate the code you
add and leave the rest of the file alone.

### Locals and helpers — inline what is used once, declare at the point of use, nest

The Kotlin wording of "Names: inline what is used once" in `code-style-conventions.md`;
the reasons are the Python doc's.

1. **A `val` bound once and used once is inlined**, with a comment above the expression
   naming it. This outranks "annotate every binding": don't keep a single-use `val` to
   give it a type. Keep the binding when its value takes several lines, when it is read
   before a later statement changes what it reads, or when its name carries what the
   expression does not (a test's expected value, a step of a method being taught).
2. **Two uses do not automatically earn a name.** "This, or a fallback" is the elvis
   operator (`exp ?: default`), `getOrElse`, `getOrDefault` or `map.getOrPut(k) { … }`;
   "use it if present" is `x?.let { … }`. A cheap expression is repeated.
3. **Declare at the point of use, in the smallest scope.** A value that takes several
   statements to build is `val x: T = run { …; result }`, so its working names end with
   the block.
4. **A helper with one caller is a local `fun` inside that caller**, declared before the
   statements that use it. A local function may recurse, closes over the caller's
   parameters and earlier `val`s, and names a phase better than a lambda stored in a
   `val`. It stays a top-level `private fun` or a member when a test calls it, when it
   is public, or when it needs `this` from several members. Don't extract a helper that
   only reshapes control flow; `when`, `?:` and `return@label` do that.
5. **Shadow deliberately.** Give a local function's parameter the caller's name when it
   holds the same kind of value, and check that the helper never needs the outer one.
   kotlinc 2.5.0 does not warn on a local function parameter, lambda parameter or nested
   `val` that hides an outer name, even with `-Wextra` (tested). detekt's
   `NoNameShadowing` does: suppress it at the deliberate site,
   `@Suppress("NoNameShadowing") // same value as the caller's, which is out of play`.

### Total dispatch — let the compiler check, and write the default it cannot

- **A `when` over a `sealed` type, an `enum` or a `Boolean` lists every case and has no
  `else`.** The compiler checks it, and an `else` would hide the next added case from
  that check (detekt's `ElseCaseInsteadOfExhaustiveWhen` agrees;
  `code-style-conventions.md`, "Prefer total dispatch").
- **A `when` on an open subject (`Int`, `String`) or with no subject ends in `else`**,
  even as a statement, where the compiler does not require it. The `else` throws,
  returns a documented fallback, or is a commented no-op.
- **Model options as an `enum class` or a `sealed interface`, not strings.**
- **Two-way choices stay `if`/`else`** (an expression); the Kotlin conventions put the
  switch to `when` at three or more branches.

### map, filter, fold — the collection functions over hand loops

The Kotlin conventions say the same: "Prefer using higher-order functions (`filter`,
`map` etc.) to loops." Reach for the most specific (`recursive-design.md`): `map`,
`filter`, `mapNotNull`, `flatMap`, then the named reductions `sum`, `sumOf`, `count`,
`any`, `all`, `none`, `firstOrNull`, `joinToString`, and only then `fold`/`reduce`.
Build a list from optional parts with `buildList { … }` or `listOfNotNull`, not a
`mutableListOf` grown by `+=`. Use a `for` loop, not `forEach`, for side effects (the
conventions' exception), and a `Sequence` for a long chain over a large collection.
Recursion that fits none of these, and could grow the stack, is a `tailrec fun`.

### Multi-line strings — `trimMargin` when a value is interpolated

`trimIndent()` measures the indent after interpolation, so a multi-line value spliced in
at the left margin defeats it; write the template with `|` margins and `trimMargin()`.

### Naming — the Kotlin coding conventions

- Packages are lowercase with no underscores; classes and objects `UpperCamelCase`;
  functions, properties and locals `lowerCamelCase`; `const val` and top-level immutable
  values `UPPER_SNAKE_CASE`; a backing property is `_name`.
- No `get`/`set` prefixes on properties; a function that converts is `toX()`, one that
  returns a view is `asX()`.
- A name dictated from outside (a Java interface method, a CLI option name, a serialized
  field) is matched exactly (`code-style-conventions.md`).
- Kotlin has no builtin namespace to shadow the way Python does; `kotlin.*` names are
  ordinary imports. Don't name a local after one (`val listOf: …`); no tool flags it.

### Wrapped calls stack one argument per line

ktlint does this without help: a call that does not fit is laid out one argument per
line with a trailing comma (`argument-list-wrapping`, `trailing-comma-on-call-site`),
and a call that fits is joined onto one line with the comma removed (tested). The same
holds at the declaration site (`trailing-comma-on-declaration-site`), which matches the
conventions' advice to use trailing commas at declarations.

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Absence is a nullable type** (`T?`, handled with `?.`, `?:` and smart casts), never
  `!!` after a check the compiler could have done; a `!!` needs a comment saying why it
  cannot be null.

- **A recoverable failure is either an exception or a typed result** (a `sealed` result
  type, or `Result<T>` with `runCatching` at a boundary). Pick one for the project and
  state it in its `CLAUDE.md`; an application that exits on the first error may throw
  and catch once in `main`. Don't catch `Exception` broadly except at that one boundary.

- **Release resources with `use { }`.** Preconditions are `require`/`check`, which throw
  with a message.

- **With clikt, throw clikt's exceptions**: `UsageError` for a usage problem (a missing
  option), `CliktError("<message>")` for a failure at run time. clikt's `main` prints
  either and exits 1, so nothing calls `exitProcess`.

### Comments and documentation

- KDoc (`/** … */`) on public declarations, describing what the code does now
  (`code-style-conventions.md`). Following the Kotlin conventions, describe parameters
  in the prose and link them as `[name]` rather than listing `@param`/`@return` tags.
- Use a raw string with `trimIndent()` for multi-line text, not a chain of `+`.

### Tests — kotlin.test on JUnit, examples linked from KDoc

Kotlin has no first-party doctest (decision 4 of the task that wrote these guides). Use
**kotlin.test on the JUnit Platform**, as the Kotlin JUnit tutorial does (JUnit 6, whose
minimum Kotlin is 2.2):

```kotlin
dependencies {
    testImplementation(kotlin("test"))
}

tasks.test {
    useJUnitPlatform()
}
```

- Tests live in `src/test/kotlin`, in the package of the code they test, one test class
  per production class. `gradle test` runs them; wire it into `make test`.
- **The closest thing to a doctest is KDoc's `@sample`**: point it at a test function
  (`@sample texexptopng.TemplateTest.wrapsExpression`) and Dokka shows that function's
  body as the example. The sample is compiled with the tests and, being a test, runs
  with them, so the doc example cannot go stale. Use it for the public examples.
- A table of cases is one test over a `listOf` pairs, or a JUnit `@ParameterizedTest`,
  not copied tests.

## What the billsEmacsConfigs example does today

The example is github.com/billsix/billsEmacsConfigs
`kotlin/src/main/kotlin/TexExpToPng.kt` (Kotlin 2.2.20, Gradle, clikt; ktlint 1.8.0 and
detekt-cli 1.23.8 pinned by `kotlin/entrypoint/install-gate-tools.sh`).

- **Conforms:** every binding is annotated, delegated properties and `main` included;
  the file is named for its class, as detekt's `MatchingDeclarationName` requires
  (`Main.kt` holding `class TexExpToPng` fails it); the template is a raw string with
  `trimMargin()`; the `dvipng` arguments are one expression built with `listOfNotNull`;
  no `!!`; errors are clikt's `UsageError` and `CliktError`; `.editorconfig` sets 100
  columns; the build has `allWarningsAsErrors` and `extraWarnings`; `make check` runs
  ktlint without `--format`, then detekt.
- **detekt runs without type resolution.** 1.23.8 is built against Kotlin 2.0.21 and
  still runs on 2.2 sources that way, but the rules that need types (`NoNameShadowing`)
  are off until a detekt built for 2.2 ships.
- **Still missing:** tests (`kotlin("test")`) and a `make test` target.

## Cross-links

- `rust-coding-standard.md` — the model for "annotate every binding" over the language's
  inference default.
- `scala-coding-standard.md`, `java-coding-standard.md` — the other JVM guides.
- `python-coding-standard.md`, `haskell-coding-standard.md`,
  `javascript-coding-standard.md` — sibling standards, same (a)/(b) split.
- `code-style-conventions.md` — the language-agnostic rules (names and scope, total
  dispatch, externally-defined names, comments describe the present).
- `recursive-design.md` — map, filter and fold as named recursion schemes.
- `doctests-by-default.md` — the doctest rule this guide replaces with kotlin.test and
  `@sample`, since Kotlin has no doctest.

## Sources

- Kotlin coding conventions — kotlinlang.org/docs/coding-conventions.html (naming,
  trailing commas, higher-order functions over loops, `when`, KDoc, library types).
- Kotlin Gradle compiler options — kotlinlang.org/docs/gradle-compiler-options.html
  (`allWarningsAsErrors`, `extraWarnings`); `kotlinc -X` for `-Xexplicit-api`.
- Kotlin JUnit tutorial — kotlinlang.org/docs/jvm-test-using-junit.html.
- KDoc — kotlinlang.org/docs/kotlin-doc.html (`@sample`).
- ktlint — pinterest.github.io/ktlint/ and github.com/pinterest/ktlint releases.
- detekt — detekt.dev/docs/rules/naming (`NoNameShadowing`),
  detekt.dev/docs/rules/potential-bugs (`ElseCaseInsteadOfExhaustiveWhen`),
  detekt.dev/docs/introduction/compatibility (Kotlin versions per release).
- JUnit 6 release notes — docs.junit.org/6.0.0/release-notes/ (Java 17, Kotlin 2.2).
