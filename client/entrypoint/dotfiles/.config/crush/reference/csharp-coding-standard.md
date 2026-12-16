# C# coding standard (shared, cross-project)

**Reference document** — shared cross-project C# coding standard, the sibling of
`rust-coding-standard.md`, `python-coding-standard.md`, `cpp-coding-standard.md` and
`javascript-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing C#**. Update in place. A project's `CLAUDE.md`/`README.md` points here and
keeps its own repo-specific invariants in its own additions doc. Portable rules only:
this doc names no one project's files. (Written 2026-12-16 — William Emerison Six
<billsix@gmail.com> — deduced from the house guides and the billsEmacsConfigs example
(github.com/billsix/billsEmacsConfigs `csharp/`), plus Microsoft's C# coding
conventions, the .NET code-analysis and `dotnet format` documentation, and the C#
compiler's pattern-matching diagnostics; sources at the end.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/csharp-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/csharp-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/csharp-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/csharp-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/csharp-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **the SDK enforces mechanically** (the
compiler, the Roslyn analyzers, `dotnet format`; if the build is warning-clean with
warnings as errors and `dotnet format --verify-no-changes` exits 0, these are done), and
(b) the **judgment calls no tool checks**. C# is unusual among the house languages: the
headline house rule, annotate every binding, *is* a configurable analyzer (`IDE0008`),
so `dotnet format` writes the explicit types for you.

## (a) Enforced by the toolchain — treat a green build and format check as authority

- **The project file turns the checks on.** Every project carries, in its `.csproj` or a
  shared `Directory.Build.props`: `<Nullable>enable</Nullable>` (nullable reference
  types: a `string` cannot hold `null`, a `string?` can),
  `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` (a warning fails the build),
  `<EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>` (the `IDE` style rules run
  on a command-line build; they are off there by default), and
  `<AnalysisLevel>latest-recommended</AnalysisLevel>` (the `CA` quality rules at the
  "recommended" level instead of the small default set). Pin the SDK in `global.json`
  and the target framework in `<TargetFramework>`, so an image with a newer SDK does not
  change the rules silently.

- **`.editorconfig` holds every style decision, in one place** — formatter and analyzers
  both read it, so they cannot disagree. The house settings:

  ```ini
  [*.cs]
  # Annotate every binding: explicit types, never `var` (IDE0008 on, IDE0007 off).
  csharp_style_var_for_built_in_types = false:warning
  csharp_style_var_when_type_is_apparent = false:warning
  csharp_style_var_elsewhere = false:warning
  dotnet_diagnostic.IDE0008.severity = warning
  dotnet_diagnostic.IDE0007.severity = none
  # Total dispatch: missing enum members in a switch statement / expression.
  dotnet_diagnostic.IDE0010.severity = warning
  dotnet_diagnostic.IDE0072.severity = warning
  # Formatting (IDE0055) and naming (IDE1006) fail the build too.
  dotnet_diagnostic.IDE0055.severity = warning
  dotnet_diagnostic.IDE1006.severity = warning
  ```

  The three `csharp_style_var_*` options already default to `false`; writing them with
  `:warning` (respected at build time from .NET 9) states the decision where a reader
  looks. Naming rules (`dotnet_naming_rule.*`) go in the same file and are checked by
  `IDE1006`.

- **`dotnet format` owns layout and applies the style fixes.** `dotnet format` reads
  `.editorconfig`, fixes whitespace (`IDE0055`: Allman braces, four-space indent — the
  defaults), and applies code fixes for the `IDE` and `CA` rules at `warn` severity or
  above. With `IDE0008` at `warning`, it rewrites `var` to the explicit type. Never
  hand-format; never argue layout. Caveat: `dotnet format` restores, builds and runs
  analyzers from the project, so run it only on trusted code (the docs' own warning).

- **The compiler's pattern diagnostics are the exhaustiveness check.** A `switch`
  expression that misses a value is warning `CS8509` (`CS8524` for an unnamed enum
  value, `CS8846` when only a `when` clause might cover it); with
  `TreatWarningsAsErrors` they are errors. A `switch` statement gets the same check only
  from `IDE0010`, set above.

- **The gate**, in `entrypoint/format.sh` (rewrite) and the CI/`make` check (verify),
  statuses accumulated so one run reports all the red
  (`status=0; cmd || status=1; … exit $status`):

  ```sh
  dotnet format --verify-no-changes   # non-zero if any file would change
  dotnet build --no-restore           # TreatWarningsAsErrors makes it a gate
  dotnet test --no-build              # where the project has a test project
  ```

  `make format` runs plain `dotnet format`; the check target runs the verify form.

- **Suppress narrowly, with the reason at the site**:
  `#pragma warning disable IDE0008 // anonymous type: no name to write` then
  `#pragma warning restore IDE0008`. Never lower a rule's severity project-wide to
  silence one site.

## (b) Judgment calls — prose, because no tool can check them

### Type annotations — annotate every binding (house style, over `var`)

**House rule, deliberately stronger than Microsoft's convention.** Microsoft's samples
use `var` "when the type of the variable is obvious from the right side"; the maintainer
overrides that, as the Rust guide overrides Rust's inference: LLM-generated code is
reviewed heavily, so every binding shows its type where the reviewer reads it. Here the
analyzer enforces it, so the rule costs nothing to keep.

- **Locals:** `int total = 0;`, `List<string> args = [];`,
  `string text = File.ReadAllText(path);` — never `var`. `IDE0008` reports each `var`;
  `dotnet format` fixes it.
- **Target-typed `new` keeps the type on the left:** `ProcessStartInfo psi = new(file);`
  rather than `ProcessStartInfo psi = new ProcessStartInfo(file);` — the type is written
  once, at the binding. Collection expressions do the same for collections
  (`string[] flags = ["-D", size];`).
- **Every other declaration form takes a type too:** `foreach (string arg in args)`
  (Microsoft's guidance agrees for `foreach`), `for (int i = 0; …)`,
  `using Process process = Process.Start(psi)!;`, `out int count`, a deconstruction
  `(int lo, int hi) = Bounds();`, a pattern `if (shape is Circle circle)`.
- **Lambda parameters: annotate where the type is not obvious at the call.** C# allows
  `(string line) => line.Trim()` and, from C# 10, an explicit return type
  (`int (string s) => s.Length`). A LINQ step on a sequence whose element type is
  visible one line up may stay bare (`names.Select(n => n.Length)`); a lambda passed to
  an API whose delegate type the reader cannot see gets its parameter types.
- **Where the language forbids it: anonymous types.** An anonymous type has no name, so
  its binding must be `var`. Don't contort: project to a named `record` or a named tuple
  (`(string Name, int Count)`) instead, which can be written; keep `var` only where an
  anonymous type is the right tool, with the `#pragma` above.
- **Prefer the annotation to a generic argument at the call** —
  `List<int> ids = rows.Select(r => r.Id).ToList();`, not
  `var ids = rows.Select(r => r.Id).ToList<int>();`.
- **Scope:** the whose-repo rule every house guide carries (global `CLAUDE.md`): sweep a
  whole project only in a repo the maintainer controls; in someone else's repo, apply it
  to the code you add and leave the rest.

### Nullability — `?` means absent, `!` is a claim you justify

- **Nullable warnings are errors** (above); fix them with a real check, `??`, `?.`, or a
  `required` member, not with `!`.
- **The null-forgiving `!` is the C# force-unwrap.** Allowed only where an invariant
  makes `null` impossible, with a comment saying which
  (`// Start returns null only when UseShellExecute reuses a process; it is false.`).
  The same rule as Swift's `!` and Rust's `expect`.

### Locals and helpers — inline what is used once, nest a one-caller helper

The C# wording of the rules in `code-style-conventions.md` ("Names: inline what is used
once, declare at the point of use, nest and shadow"); the reasons are
`python-coding-standard.md`'s.

1. **A local bound once and used once is inlined**, with a comment above the expression
   naming it. This takes precedence over "annotate every binding". Keep the binding when
   its value takes several lines, when it is a `using` declaration (the binding is the
   disposal scope), when it reads a value before a later statement changes the source,
   or when the name carries information (a test's expected value, a table).
2. **Two uses do not automatically earn a name.** "This or a fallback" is `??`, `??=`,
   `TryGetValue` in an `if`, or `GetValueOrDefault`.
3. **Declare at the point of use, in the smallest block.** One declaration per line
   (Microsoft's layout rule).
4. **A helper with one caller is a local function inside that caller**, after the
   statements that use it or at the end of the body (C# local functions may be called
   before their declaration). Make it **`static`** when it reads none of the caller's
   locals: the compiler then forbids capture, so the reader knows it depends only on its
   parameters (the analogue of Rust's nested `fn` versus a closure). It stays a private
   method when a test calls it, when it is a framework callback (`MapResult(Execute, …)`
   names a phase), or when it is one arm of a dispatch. Do neither when it would only
   reshape control flow.
5. **Shadowing is mostly decided by the compiler.** A local that hides an enclosing
   local or parameter is error `CS0136`. From C# 8 a local function's or lambda's
   parameter may reuse the caller's name; do that deliberately for the same kind of
   value, and check the helper never needs the outer one. C# has no builtins to shadow:
   its type names (`string`, `int`) are keywords.

### Total dispatch — switch expressions with a written default

- **Prefer a `switch` expression** to an `if`/`else if` chain when choosing a value: it
  must produce a value for every input, so the compiler checks it (`CS8509`).
- **List every enum member, then write the default arm**:
  `_ => throw new UnreachableException($"unhandled {mode}")`. A C# enum can hold any
  value of its underlying type, so the compiler requires the discard anyway (`CS8524`);
  `IDE0072`/`IDE0010` still report a *named* member you missed despite the discard.
- **A `switch` statement always has `default:`** (raise, documented fallback, or a
  commented no-op), per `code-style-conventions.md` "Prefer total dispatch".
- **Model closed alternatives as a `record` hierarchy or an enum**, never as strings.

### Map, filter, fold — LINQ over hand loops

`recursive-design.md`'s rule in C#: `Select` is map, `Where` is filter, `Aggregate` is
fold. Reach for the most specific: `Sum`, `Count`, `Any`, `All`, `Max`, `First`,
`ToDictionary` before `Aggregate`, and `Aggregate` before a loop with an accumulator.
Use **method syntax**; query syntax (`from … select`) is for joins and multiple `from`
clauses, where it reads better. Keep chains short; a long one is bound to a typed local
per phase. A loop stays a loop when it does I/O per element or exits early with state.

### Naming

Casing is checked by `IDE1006` once the naming rules are in `.editorconfig`. The parts
no rule checks: `PascalCase` types, methods, properties and constants; `camelCase`
locals and parameters; `_camelCase` private fields; `I` prefix on interfaces; `Async`
suffix on awaitable methods; language keywords for types (`string`, not `String`). Spell
names out — `options`, not `o`; `process`, not `p` (`spelled-out-names-sweep.md`). An
externally-defined name (a JSON field, a CLI flag, an overridden method) wins over the
casing rules (`code-style-conventions.md`).

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Exceptions are the .NET default**; catch only what you can handle, never bare
  `Exception` without a filter (Microsoft's rule), and rethrow with `throw;`.
- **A command-line program converts failures to an exit code in one place** — `Main` or
  the top-level handler — not by calling `Environment.Exit` from a helper, which skips
  `finally` blocks and `using` disposal. A helper throws; `Main` reports.
- **A `Try…(out T)` method or a nullable return** is for an expected absence, as in the
  BCL. Don't mix a `Result<T>` library with exceptions in one public API.

### Comments and documentation

- **`///` XML doc comments on every public member** (`<summary>`, `<param>`,
  `<returns>`, `<exception>`); `//` comments on their own line, sentence case, ending
  with a period (Microsoft's comment style).
- Comments describe the code as it is now; history goes in the commit message (global
  `CLAUDE.md`, "Comments and docstrings describe the present").
- **Prefer raw string literals** (`"""…"""`) to escape sequences or `+` concatenation
  for multi-line text such as a template.

### Tests — no doctest; xUnit in a sibling test project

C# has no first-party doctest: `<example>` blocks in XML docs are not compiled or run.
So, per decision 4 of the task that wrote these guides, tests use **xUnit** (`[Fact]`,
`[Theory]` + `[InlineData]` for parametrized cases) in a sibling `tests/<Project>.Tests`
project that references the code under test, run by `dotnet test`. Keep test classes
one-to-one with the classes they test, so the test is one jump away. A project already
on NUnit or MSTest keeps it.

### Wrapped calls — stack one argument per line, by hand

`dotnet format` does not wrap long lines: its wrap options only preserve single-line
statements and blocks, and it has no line-width setting. So stack the arguments of a
call or the parameters of a signature yourself when they do not fit, one per line,
closing parenthesis on the last argument's line; the formatter keeps the breaks you
write. (CSharpier, a prettier-derived formatter with a `printWidth` setting, would do
this mechanically; the maintainer's projects use `dotnet format`, so CSharpier is not
part of the gate.)

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `csharp/` (input to the follow-on task
`tasks/apply-language-coding-standards.md` there; nothing here edits it):

- **Conforms:** `<Nullable>enable</Nullable>`; `dotnet format` as the formatter via
  `entrypoint/format.sh`; `using var` for the process; explicit `string?` on the first
  local; one error message per failing tool.
- **Needs changing:**
  - Four `var` locals (`dvipng`, `psi`, `a`, `p`) become explicit types; add the
    `.editorconfig` above and `dotnet format` does most of it.
  - The `.csproj` lacks `TreatWarningsAsErrors`, `EnforceCodeStyleInBuild` and
    `AnalysisLevel`, and there is no `global.json`.
  - The image installs `dotnet-sdk-10.0` while the `.csproj` targets `net8.0` and the
    example's `CLAUDE.md` says .NET 8: pick one.
  - `Run` calls `Environment.Exit` from a helper; throw, and map to exit code 1 in
    `Main`/`Execute`.
  - `Process.Start(psi)!` uses `!` with no comment.
  - Short names `o`, `a`, `p`, `psi` should be spelled out.
  - The template is `+` concatenation; a raw string literal reads as the file it writes.
  - `format.sh` rewrites but nothing verifies (`--verify-no-changes`), and the Makefile
    `format` target passes `-it` to a batch run.
  - No tests.

## Cross-links

- `rust-coding-standard.md` — the model: house style over the language's inference
  default, the (a)/(b) split, nested `fn` versus closure (here `static` local function
  versus capturing one).
- `javascript-coding-standard.md`, `typescript-coding-standard.md`,
  `swift-coding-standard.md`, `python-coding-standard.md`, `haskell-coding-standard.md`
  — siblings; same rules in other spellings.
- `code-style-conventions.md` — comment reflow, externally-defined names, extraction,
  names, total dispatch.
- `recursive-design.md` — map/filter/fold as named recursion schemes.
- `doctests-by-default.md` — the inline-test default and its exceptions; C# has no
  doctest runner, so the plain-test form above applies.
- `shell-and-gate-scripts.md` — the accumulate-every-status shape of the gate script.

## Sources

- Microsoft, ".NET Coding Conventions — C#":
  https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions
- IDE0007/IDE0008 `var` preferences and the `csharp_style_var_*` options:
  https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/style-rules/ide0007-ide0008
- IDE0010, add missing cases to switch statement:
  https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/style-rules/ide0010
- Code analysis overview (`EnforceCodeStyleInBuild`, `AnalysisMode`/`AnalysisLevel`,
  warnings as errors):
  https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview
- `dotnet format` (`--verify-no-changes`, `--severity`, subcommands):
  https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format
- C# formatting options (no line-width or argument-wrap option):
  https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/style-rules/csharp-formatting-options
- Pattern-matching diagnostics (CS8509, CS8524, CS8846):
  https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/compiler-messages/pattern-matching-warnings
- Local functions (parameter shadowing from C# 8, `static` local functions):
  https://learn.microsoft.com/dotnet/csharp/programming-guide/classes-and-structs/local-functions
  and CS0136: https://learn.microsoft.com/en-us/dotnet/csharp/misc/cs0136
- CSharpier: https://csharpier.com/docs/About and
  https://csharpier.com/docs/Configuration
- xUnit.net v3: https://xunit.net/docs/getting-started/v3/getting-started
