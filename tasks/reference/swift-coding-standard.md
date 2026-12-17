# Swift coding standard (shared, cross-project)

**Reference document** — shared cross-project Swift coding standard, the sibling of
`rust-coding-standard.md`, `python-coding-standard.md`, `haskell-coding-standard.md` and
`csharp-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Swift**. Update in place. A project's `CLAUDE.md`/`README.md` points here and
keeps its own repo-specific invariants in its own additions doc. Portable rules only:
this doc names no one project's files. (Written 2026-12-16 — William Emerison Six
<billsix@gmail.com> — deduced from the house guides and the billsEmacsConfigs example
(github.com/billsix/billsEmacsConfigs `swift/`), plus the Swift API Design Guidelines,
Google's Swift style guide, the swift-format configuration and rule documentation, and
SwiftLint's `explicit_type_interface` rule; sources at the end. Where a rule is drawn
from the Google guide, that guide is the citation.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/swift-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/swift-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/swift-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/swift-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/swift-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **the toolchain enforces mechanically** (the
compiler, swift-format, and SwiftLint where a project adopts it), and (b) the **judgment
calls no tool checks**. Like Rust, Swift's compiler settles a lot: switch
exhaustiveness, optionals instead of null, definite initialization, `let` immutability.
Tier (b) is mostly the house rules the language leaves to taste.

## (a) Enforced by the toolchain — treat a green build, format and lint as authority

- **Build warning-clean, warnings as errors.** In `Package.swift`, give each target
  `swiftSettings: [.unsafeFlags(["-warnings-as-errors"])]` for an application package,
  or run `swift build -Xswiftc -warnings-as-errors` in the gate (unsafe flags are
  refused in a package others depend on, so a library uses the command-line form). Pin
  the toolchain (the image's tarball or package version) and the
  `// swift-tools-version:` line; a tools version of 6.0 or later builds in the Swift 6
  language mode, with complete concurrency checking.

- **swift-format owns layout.** It ships in the Swift 6 toolchain and runs as
  `swift format` (or the `swift-format` binary); its version must match the toolchain.
  Every project carries a `.swift-format` JSON file. The house keys, beside Google's
  defaults (`lineLength` 100, two-space indentation):

  ```json
  {
    "version": 1,
    "lineLength": 100,
    "indentation": { "spaces": 2 },
    "lineBreakBeforeEachArgument": true,
    "rules": {
      "NeverForceUnwrap": true,
      "NeverUseForceTry": true,
      "NeverUseImplicitlyUnwrappedOptionals": true,
      "AllPublicDeclarationsHaveDocumentation": true,
      "ValidateDocumentationComments": true,
      "OmitExplicitReturns": false
    }
  }
  ```

  Run `swift format dump-configuration` to see the full default rule set and start from
  it; keep the file complete, so a toolchain upgrade that changes a default does not
  change the project's rules silently.

- **The gate**, statuses accumulated (`status=0; cmd || status=1; … exit $status`):

  ```sh
  swift format lint --strict --recursive Sources Tests   # --strict: warnings fail
  swift build -Xswiftc -warnings-as-errors
  swift test
  ```

  `entrypoint/format.sh` runs `swift format --in-place --recursive Sources Tests`. A
  format script must **fail** when the formatter is missing, never print "skipping": a
  skipped gate reads as a green one.

- **SwiftLint carries the annotate-every-binding check** (swift-format has none). Where
  a project adopts it, its `.swiftlint.yml` opts in to `explicit_type_interface` with
  nothing excluded, so local, instance, `static` and `class` bindings are all checked,
  and keeps `redundant_type_annotation` off (it demands the opposite):

  ```yaml
  opt_in_rules:
    - explicit_type_interface
  explicit_type_interface:
    excluded: []
    allow_redundancy: false
  ```

  Run `swiftlint lint --strict`. SwiftLint is a separate install: the release's
  `swiftlint_linux_amd64.zip` holds a statically linked `swiftlint-static`, installed
  pinned by version and SHA-256 from a bind-mounted install script (`unzip` needed).
  `swiftlint-static` cannot load SourceKit, so the rules that need it (for example
  `statement_position`) are skipped with a warning; the run still passes. Its default
  `identifier_name` rule (names of 3 to 40 characters) suits the spelled-out-names rule.
  Without SwiftLint, the annotation rule is review discipline, as in Rust.

- **Suppress narrowly with the reason at the site**:
  `// swiftlint:disable:next explicit_type_interface — result-builder body` or
  swift-format's `// swift-format-ignore: NeverForceUnwrap` above the line.

## (b) Judgment calls — prose, because no tool can check them all

### Type annotations — annotate every binding (house style, over inference)

**House rule, deliberately stronger than idiomatic Swift.** Swift infers local types,
and the Google guide says to rely on inference where the type is obvious. The maintainer
overrides that, as the Rust guide does: generated code is reviewed heavily, so every
binding shows its type at the binding. Swift can write a type almost everywhere, so the
rule rarely needs an exception:

| Binding | Form |
| -- | -- |
| `let` / `var` | `let total: Int = 0`, `var flags: [String] = ["-D", String(size)]` |
| stored property | `var exp: String?`, `static let configuration: CommandConfiguration = …` |
| optional binding | `if let file: String = file { … }`, `guard let url: URL = … else { … }` |
| `for`-`in` | `for argument: String in arguments { … }` |
| tuple destructuring | `let (low, high): (Int, Int) = bounds()` |
| closure | `{ (line: String) -> Bool in line.isEmpty }` |
| typed throws (Swift 6) | `func parse() throws(ParseError) -> Ast` |

- **Function signatures** already need parameter and return types; nothing to add.
- **Closures: annotate the parameters and the return where the reader cannot see the
  type at the call.** A short closure passed to `map`/`filter` on a typed collection may
  use `$0` (`flags.filter { !$0.isEmpty }`); a closure longer than one line names and
  types its parameters.
- **Where the grammar forbids it, don't contort:** a `case let .some(value)` or
  `case .failure(let error)` pattern binding, and the implicit `error` in a `catch`.
  Annotate the scrutinee or bind the value to a typed `let` inside the arm only when it
  helps the reader. SwiftLint's rule does not check these sites either.
- **Where it would be contorted, leave it:** an opaque `some View` body built by a
  result builder, and a generic type argument the compiler alone can spell. Say why in a
  comment if a reviewer would ask.
- **Prefer the annotation to a conversion or a generic argument at the call**:
  `let sizes: [Int] = names.map { $0.count }`, not `names.map { $0.count } as [Int]`.
- **Scope:** the whose-repo rule every house guide carries (global `CLAUDE.md`): sweep a
  whole project only in a repo the maintainer controls; elsewhere annotate the code you
  add.

### Optionals — `!` and `try!` are claims you justify

- **No force unwrap, force cast or `try!`** outside tests (Google; swift-format's
  `NeverForceUnwrap`/`NeverUseForceTry` above). Where an invariant makes the failure
  impossible, write the reason beside it and suppress the rule at that line. The same
  rule as C#'s `!` and Rust's `expect("why")`.
- **Unwrap with `if let`, `guard let … else`, `??` or optional chaining.** `guard`
  states the early exit at the top, then the happy path runs unindented.
- **No implicitly unwrapped optionals** (`String!`); they defer the crash to a use site.

### Locals and helpers — inline what is used once, nest a one-caller helper

The Swift wording of `code-style-conventions.md` ("Names: inline what is used once,
declare at the point of use, nest and shadow"); the reasons are
`python-coding-standard.md`'s.

1. **A `let` bound once and used once is inlined**, with a comment above the expression
   naming it; this beats "annotate every binding". Keep the binding when its value takes
   several lines (a multi-line string literal), when it reads a value before a later
   statement mutates the source, or when the name carries information (a test's expected
   value, a table).
2. **Two uses do not automatically earn a name.** "This or a fallback" is `??`, a
   default argument or `dictionary[key, default: …]`.
3. **Declare at the point of use, `let` unless reassigned.** The compiler warns on a
   `var` never mutated; keep it a warning-as-error.
4. **A helper with one caller is a nested `func` inside that caller.** Swift's nested
   functions capture the caller's locals and may recurse, so one form covers both of
   Rust's cases; declare it before its first call, after the locals it reads. It stays a
   method when a test calls it, when it is part of a protocol conformance (`run()` in an
   `ArgumentParser` command), or when it is a dispatch arm. Do neither when it would
   only reshape control flow: `guard` and a labelled `do` block give early exits without
   a function.
5. **Shadow deliberately.** Swift lets an inner name hide an outer one:
   `if let file: String = file` rebinds the optional to its unwrapped value under the
   same name. The Swift 5.7 shorthand `if let file` cannot carry a type, so the house
   rule writes the long form. Never reuse a name for an unrelated value. No first-party
   lint reports shadowing, so this is a review rule.

### Total dispatch — exhaustive `switch`, written default only where it adds safety

- **Prefer `switch` over an `if`/`else if` chain** for a decision on one value: the
  compiler requires it to be exhaustive.
- **On the project's own enum, list every case and write no `default`.** Then adding a
  case is a compile error at every switch, which is the check
  `code-style-conventions.md` "Prefer total dispatch" asks for; a `default` would defeat
  it. That doc's own caveat says to let the compiler check where it can.
- **On a non-frozen enum from another module, write `@unknown default:`** with a
  documented fallback or a `fatalError("why")`; the compiler warns when a known case is
  still missing.
- **On an open type (`Int`, `String`), the `default:` is required; write it** to raise,
  return a documented fallback, or `break` with a comment saying why.
- **Every bound case variable gets its own `let`** (swift-format's
  `UseLetInEveryBoundCaseVariable`); no case body of only `fallthrough` (Google).

### Map, filter, fold — over hand loops

`recursive-design.md`'s rule in Swift: `map`, `filter`, `reduce` (and `reduce(into:)`
for a growing collection), with the more specific forms first — `compactMap`, `flatMap`,
`contains(where:)`, `allSatisfy`, `first(where:)`, `min`/`max`, `joined`, `reduce(0, +)`
for a sum. Prefer a `for`-`in` loop to `forEach` (swift-format's
`ReplaceForEachWithForLoop`). Building an argument list by appending under `if let` is
clearer as an array of optional pairs flattened with `compactMap`/`flatMap`, or as a
literal concatenation, than as a `var` mutated in four places.

### Naming

Follow the Swift API Design Guidelines: clarity at the point of use; `UpperCamelCase`
types and protocols, `lowerCamelCase` everything else, constants included (no `k`
prefix); argument labels that read as a phrase (`remove(at:)`); a Boolean reads as an
assertion (`isEmpty`); a mutating method is a verb (`sort()`), its non-mutating twin a
noun or `-ed`/`-ing` form (`sorted()`). Spell names out (`process`, not `p`;
`spelled-out-names-sweep.md`). Identifiers stay ASCII (Google). An externally-defined
name (a `CodingKeys` value, a CLI flag, a protocol requirement) wins
(`code-style-conventions.md`).

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **`throws` for a failure with several causes; an `Optional` return for a single,
  obvious failure or an expected absence** (Google). Swift 6 typed throws
  (`throws(ParseError)`) when the caller must switch on the error. Inside a `do` whose
  body calls only `throws(E)` functions, the `catch` is already typed `E`: write
  `catch { error.… }`. `catch let x as E` is an always-true cast, a warning that
  `-warnings-as-errors` makes an error.
- **`precondition`/`fatalError("why")` for a programmer error**, never for input.
- **A command-line program turns errors into an exit status in one place** — the `run()`
  of an `ArgumentParser` command throws `ExitCode(1)` or a `ValidationError`; a helper
  throws rather than calling `exit` itself.

### Comments and documentation

- **`///` documentation comments**, never `/** */` (Google): a one-sentence summary,
  then `- Parameter(s):`, `- Returns:`, `- Throws:` in that order. Every `public`
  declaration has one (`AllPublicDeclarationsHaveDocumentation`).
- `//` line comments rather than block comments (`NoBlockComments`). Comments describe
  the present code; history goes in the commit message (global `CLAUDE.md`).

### Tests — no doctest; Swift Testing in `Tests/`

Swift has no first-party doctest: DocC code listings are not compiled or run. So, per
decision 4 of the task that wrote these guides, tests use **Swift Testing**
(`import Testing`, `@Test`, `#expect`, `#require`; `@Test(arguments:)` for a
parametrized case), shipped with the Swift 6 toolchain and run by `swift test`. They
live where SwiftPM looks, `Tests/<Target>Tests/`, one file per source file. Put the
logic in a library target and keep the `@main` executable target thin, so the tests
import the library. A project already on XCTest keeps it; the two run side by side.

### Wrapped calls — one argument per line, by the formatter

`lineBreakBeforeEachArgument: true` (above) makes swift-format put every argument on its
own line once a call or signature does not fit, which is also Google's rule ("each
argument is written on its own line"). From Swift 6.1 a trailing comma is allowed after
the last argument; write it on a stacked list, as Google requires for multi-line array
and dictionary literals.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `swift/` conforms (2026-12-16): swift-tools 6.1,
swift-argument-parser pinned exact at 1.8.2 with `Package.resolved` committed,
`-warnings-as-errors`, every binding typed, and a gate of swift-format (its full
`.swift-format`, dumped from the image's toolchain) and SwiftLint 0.65.1 with
`explicit_type_interface`. The two-letter names became `background` and `foreground`;
the `--bg`/`--fg` flags keep their spelling. There is still no library target to test.

## Cross-links

- `rust-coding-standard.md` — the model: house annotation rule over inference, the
  (a)/(b) split, exhaustive matching.
- `csharp-coding-standard.md`, `typescript-coding-standard.md`,
  `javascript-coding-standard.md`, `python-coding-standard.md`,
  `haskell-coding-standard.md` — siblings.
- `code-style-conventions.md` — total dispatch (and its let-the-compiler-check caveat),
  names and nesting, externally-defined names, comment reflow.
- `recursive-design.md` — map/filter/fold as named recursion schemes.
- `doctests-by-default.md` — the inline-test default; Swift has no doctest runner, so
  the plain-test form above applies.
- `shell-and-gate-scripts.md` — the accumulate-every-status gate shape.

## Sources

- Swift API Design Guidelines:
  https://www.swift.org/documentation/api-design-guidelines/
- Google Swift Style Guide: https://google.github.io/swift/
- swift-format configuration (`lineLength`, `indentation`,
  `lineBreakBeforeEachArgument`, `multiElementCollectionTrailingCommas`):
  https://github.com/swiftlang/swift-format/blob/main/Documentation/Configuration.md
- swift-format rules:
  https://github.com/swiftlang/swift-format/blob/main/Documentation/RuleDocumentation.md
- swift-format in the Swift 6 toolchain and `lint --strict`:
  https://sources.debian.org/src/swiftlang/6.1.3-1/swift-format/README.md
- SwiftLint `explicit_type_interface`:
  https://realm.github.io/SwiftLint/explicit_type_interface.html and its source,
  https://github.com/realm/SwiftLint/blob/main/Source/SwiftLintBuiltInRules/Rules/Idiomatic/ExplicitTypeInterfaceRule.swift
- Swift Testing: https://developer.apple.com/documentation/testing
- Shadowing in Swift (permitted by design; optional binding as the main use):
  https://developer.apple.com/forums/thread/61307
