# Zig coding standard (shared, cross-project)

**Reference document** — shared cross-project Zig coding standard, the sibling of
`rust-coding-standard.md`, `c-coding-standard.md`, `python-coding-standard.md` and
`haskell-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Zig**, including a throwaway `tasks/adhoc/` program or a `tools/` tool. Update
in place. A project's `CLAUDE.md`/`README.md` points here and keeps its own
repo-specific invariants in its own additions doc. Portable rules only: this doc names
no one project's files. (Written 2026-12-16 — William Emerison Six <billsix@gmail.com> —
deduced from the house guides and the billsEmacsConfigs Zig example
(github.com/billsix/billsEmacsConfigs `zig/`), plus the Style Guide and test sections of
the Zig language reference and `zig fmt`'s own help; sources at the end. Every compiler
behavior stated below was checked against Zig 0.16.0, Fedora's `zig`.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/zig-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/zig-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/zig-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/zig-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/zig-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **`zig fmt` and the compiler enforce**
(treat a clean build and a clean `zig fmt --check` as authority), and (b) the **judgment
calls no tool checks**. Zig's compiler is strict: unused locals, a `var` never mutated,
any shadowing, and a non-exhaustive `switch` are all compile errors. So tier (a) covers
several house rules outright, and tier (b) is mostly about annotation, helper placement
and error strategy. Zig is pre-1.0 and breaks its standard library between minor
releases (0.16 rewrote I/O around `std.Io`), so **pin the version**.

## (a) Enforced by the toolchain — a clean build and `zig fmt --check` are authority

- **`zig fmt` owns layout.** Four-space indent, brace placement, spacing; no options.
  Gate: `zig fmt --check <paths>` (lists non-conforming files and exits non-zero);
  `zig fmt --ast-check` also runs the AST checks. It takes directories and recurses, so
  pass `src/` and `build.zig`, not one file. The language reference says running
  `zig fmt` implements its source-encoding recommendations.

- **The compiler rejects, as errors:**

  - an unused local constant or variable, and an unused function parameter (discard with
    `_ = x;` only where an interface forces the parameter);
  - a `var` that is never mutated ("local variable is never mutated": use `const`);
  - **any shadowing**: a local shadowing an outer local, a parameter shadowing an outer
    parameter or any container-level declaration, and a name shadowing a primitive type
    (`const u32 = 2;` is "name shadows primitive 'u32'");
  - a `switch` that does not handle every possibility, and an `else` prong on a switch
    whose cases already cover everything ("unreachable else prong").

- **Builtins can't be shadowed:** they are `@`-prefixed (`@import`, `@intCast`), and
  primitive type names are reserved by the shadowing error above. The house "shadowing a
  builtin is an error" rule is enforced by the compiler.

- **Tests run from the build.** `zig init` generates a `build.zig` with a `test` step
  (`b.addTest` + `b.addRunArtifact`), so the gate is `zig build test` (`--summary all`
  lists each test). A single file runs with `zig test src/main.zig`. Build tests in the
  default Debug mode, where safety checks (overflow, bounds, `unreachable`) panic.

- **Pin the toolchain** in `build.zig.zon` with `.minimum_zig_version = "0.16.0"`
  (`zig init` writes it), and match the language server (zls) to the same version.

- **Gate shape** (every step runs; any failure fails; `shell-and-gate-scripts.md`):

  ```bash
  status=0
  zig fmt --check src build.zig || status=1
  zig build || status=1
  zig build test || status=1
  exit "$status"
  ```

## (b) Judgment calls — prose, because no tool can check them

### Type annotations — annotate every binding (house style, over Zig's inference)

Zig infers a `const` or `var` type from its initializer; the maintainer overrides that,
as in Rust: **every binding carries its type so the reviewer reads it at the binding**.

- **`const name: T = expr;` and `var name: T = expr;`**:
  `const size_text: []const u8 = try std.fmt.allocPrint(…);`,
  `var child: std.process.Child = try std.process.spawn(…);`, not `const size_text = …`.
  A `var` needs the type anyway when its initializer is a literal (otherwise it is
  `comptime_int`).
- **Function signatures are already mandatory**, params and return; prefer a concrete
  type to `anytype` unless the function is generic on purpose, and spell the error set
  where the project's strategy says (below).
- **Exempt, because the annotation is noise or impossible:**
  - a namespace or type definition: `const std = @import("std");`,
    `const Color = enum { red, green };` (writing `: type` adds nothing);
  - a payload capture (`if (opt) |value|`, `catch |err|`, `while (it.next()) |line|`)
    and a `for` capture (`for (items) |item|`): Zig has no syntax for a type there; add
    a typed `const` in the body only where the type is not obvious;
  - a `comptime` parameter's value inside a generic function, whose type is the
    parameter.
- **Prefer the annotation over `@as`** where there is a binding: `const n: u32 = 3;`,
  not `const n = @as(u32, 3);`. `@as` stays for an argument with no binding
  (`expectEqual(@as(u32, 4), double(2))`).
- **Nothing checks this rule**; it is review discipline. Sweep a whole file to it only
  in a repo the maintainer controls; in someone else's repo, apply it to the code you
  add.

### Locals and helpers — inline what is used once, declare at the point of use, nest a one-caller helper

The Zig wording of `code-style-conventions.md` ("Names: inline what is used once,
declare at the point of use, nest and shadow"); reasons in `python-coding-standard.md`.

1. **A binding used once is inlined**, with a comment above the expression naming it;
   this beats "annotate every binding". Keep the binding when the value takes several
   lines, when it owns memory a later `defer` frees
   (`const doc: []u8 = try allocPrint(…); defer alloc.free(doc);`), when its address is
   taken or it is mutated, or when the name carries what the expression does not (a
   test's expected value).

2. **Two uses do not automatically earn a name.** `orelse` gives "this or a fallback"
   (`exp orelse default`); `if (opt) |value|` binds the name only in the branch that
   needs it.

3. **Declare at the point of use, in the smallest block.** A labeled block computes a
   value in several statements and ends its working names with it
   (`const size: u32 = blk: { …; break :blk n; };`).

4. **A one-caller helper is nested in a local `struct` namespace** inside its caller:

   ```zig
   fn render(size: u32) u32 {
       const Local = struct {
           fn twice(n: u32) u32 {
               return n * 2;
           }
       };
       return Local.twice(size);
   }
   ```

   Zig has no closures: the nested function sees the caller's comptime constants and
   types but none of its runtime locals, so it takes them as parameters. It stays a
   private (non-`pub`) container-level function, directly above its caller, when a
   `test` calls it (a doctest names a declaration in scope, and a function-local one is
   not), when it is recursive and long, or when it is a method. Do neither when the
   helper would only reshape control flow: a labeled block or `break :label` does it.

5. **Shadowing is a compile error, so the "shadow deliberately" rule inverts** (as in
   Haskell): a nested helper's parameter cannot take the name of the caller's parameter
   or of any container-level declaration, even one it cannot see. Name it for its own
   role (`n` for the caller's `size` above), and don't name a parameter after a
   top-level function.

### Total dispatch — `switch`, and let the compiler check it

- **Dispatch on an `enum` or tagged `union` with `switch` and no `else`**: the compiler
  rejects a missing case, and an `else` would defeat that check (and is an error once
  every case is listed). This is the total-dispatch rule enforced by the compiler.
- **A `switch` on an integer, slice-derived value or non-exhaustive enum needs `else`
  (or `_`)**: the compiler requires it; it returns an error, `unreachable` with a
  comment saying why it can't happen, or a documented fallback.
- **Turn strings into an enum before dispatching**: `std.meta.stringToEnum(Flag, text)`
  returns `?Flag`, then a `switch` over `Flag` is exhaustive. A chain of
  `if (eql(a, "-e") or eql(a, "--exp")) … else if …` with no final `else` is the
  open-ended chain the house rule forbids.
- **An `if`/`else if` chain on one value is a `switch`**; a two-branch `if` stays.

### Map, filter and fold — a `for` loop that does one thing

Zig has no closures and its standard library has no generic `map`/`filter`/`reduce` on
slices, so the loop is the idiom. Keep the scheme visible:

- **One `for` loop per scheme.** A map writes `out[i]` for each `items[i]` into a slice
  allocated with the input's length (`for (items, out) |item, *slot|`); a filter appends
  the kept items to an `std.ArrayList` and does nothing else; a fold has one
  accumulator, named `acc` (or for what it accumulates), declared directly above the
  loop with its type. Don't merge two schemes into one loop to save a pass.
- **Use the library where it names the operation**: `std.mem.eql`, `std.mem.indexOf`,
  `std.mem.max`/`min`, `std.sort.pdq`, `std.mem.splitScalar`/`tokenizeScalar` iterators.
- **Build a fixed argument list with array concatenation (`++`) or an `ArrayList`**, not
  a hand-counted buffer and index.
- **Recursion** is for recursive data; Zig needs the stack size known, so a list is a
  loop.

### Naming (the language reference's Style Guide)

- **`TitleCase` for types and type-returning functions, `camelCase` for other functions,
  `snake_case` for variables, fields and constants that are not types.** Directory names
  are `snake_case`; a file that is a type (has top-level fields) is `TitleCase.zig`, a
  namespace file is `snake_case.zig`.
- **An acronym is a word** (`XmlParser`, `readHttpResponse`), not `XMLParser`.
- **Avoid redundant names**: no `Value`, `Data`, `Context`, `Manager`, `State` suffixes,
  and no repeated namespace segment (`json.Value`, not `json.JsonValue`). No leading
  underscore.
- **Full words over abbreviations** (the maintainer's spelled-out-names preference):
  `allocator`, not `alloc`; `argument`, not `a`; one-letter names only for a loop index
  or a capture of an obvious one-line loop.
- **An externally-defined name wins** (a C symbol through `@cImport`, a field a
  serializer maps): match it exactly.

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Errors are values in error unions; propagate with `try`.** Never swallow one:
  `catch unreachable` only where the failure is impossible, with a comment saying why;
  `catch |err|` handles it or adds context and returns it.
- **The project's `CLAUDE.md` states the strategy:** whether public functions return an
  explicit error set (`error{InvalidSize, MissingOutput}!T`, the default for a library
  module) or an inferred one (`!T`, fine inside an application); and where the program
  stops. **Only `main` exits**: a helper returns an error, `main` reports it and returns
  or calls `std.process.exit`, so `defer` cleanup runs and the helper can be tested.
- **Every allocation names its allocator and its free.** Pass the allocator as a
  parameter; pair each allocation with `defer allocator.free(x)` (or `errdefer` for a
  value returned to the caller), or use an arena for the program's lifetime and say so.
- **`unreachable` and `@panic` are for bugs**, never for bad input.

### Comments and documentation — describe the present

- **`///` documents a declaration, `//!` the file (module) at its top**, `//` is an
  implementation note. Document every `pub` declaration. Per the Style Guide, omit what
  the name already says, write "assume" for illegal behavior that is not checked and
  "assert" for illegal behavior that is.
- **Describe what the code does now**: "Zig port of the C CLI" belongs in the README or
  a commit message, not in a source comment.
- `zig test -femit-docs` (or a `b.addInstallDirectory` docs step) renders the doc
  comments and the doctests below as HTML.

### Tests — `test` blocks in the file they test, named for the declaration

- **The default unit test is a doctest**: a `test` block named by the identifier it
  tests, written directly below that declaration in the same file:

  ```zig
  /// Returns twice `n`.
  pub fn double(n: u32) u32 {
      return n * 2;
  }

  test double {
      try std.testing.expectEqual(@as(u32, 4), double(2));
  }
  ```

  The identifier must name a declaration in scope; the generated documentation shows the
  test as that declaration's example, and `zig build test` runs it. Assert with
  `std.testing.expect`, `expectEqual`, `expectEqualStrings` and `expectError`; allocate
  with `std.testing.allocator`, which fails the test on a leak.

- **A string-named test (`test "parses --size" { … }`) is the exception**, for the
  reasons in `doctests-by-default.md` ("Keep it a plain test"): a table of cases, an
  error path, a regression of internals. It still lives in the file it tests.

- **Main-only programs get tests too**: pull the pure logic (argument parsing, argument
  list building) out of `main` into functions that a doctest can call.

### Wrapped calls — one argument per line, trailing comma

**`zig fmt` stacks a call's or a list literal's items one per line when the last item
has a trailing comma**, and keeps a call without one on a single line (checked on 0.16).
So the house rule is a habit, as in Python: when a call is too long to read on one line,
write the trailing comma and let `zig fmt` stack it. The Style Guide asks the same for
any list longer than two items that wraps, and aims for 100 columns.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `zig/src/main.zig` (Zig 0.16, `zig fmt` gate):

- **Conforms:** `zig fmt`-clean; compiles under 0.16's strict checks; the subprocess
  `switch (term)` has its `else`; optionals hold the parsed flags (`?[]const u8`).
- **Needs changing:** most `const` bindings lack a type (`alloc`, `io`, `argv`, `a`,
  `expression`, `doc`, `term`, `ok`, `size_str`, `msg`, `var child`); `alloc`, `a`, `b`,
  `f`, `x`, `n`, `buf`, `eq` are abbreviations; the flag parsing is an open
  `if`/`else if` chain with no final `else` (an unknown flag is silently skipped; a
  `stringToEnum` + `switch` gives it a branch); `run` and `main` call `std.process.exit`
  from a helper, so no `defer` runs; the `dvipng` argument list is a hand-counted `[16]`
  buffer (an `ArrayList`); allocations are never freed or arena- scoped; the comments
  say "Zig port of the C texExpToPng CLI"; there is no `build.zig`, `build.zig.zon`, or
  any `test` block, and `format.sh` runs `zig fmt src/main.zig` (rewriting, not
  `--check`) with no build or test step.

## Cross-links

- `rust-coding-standard.md` — the closest sibling: the same "annotate every binding over
  inference" deviation and the same (a)/(b) split.
- `c-coding-standard.md` — manual ownership and one-owner memory, which Zig's
  allocator-passing and `defer` make explicit.
- `haskell-coding-standard.md` — the other language whose compiler forbids shadowing,
  and so inverts the nested-helper naming rule.
- `python-coding-standard.md`, `go-coding-standard.md` — sibling standards.
- `code-style-conventions.md` — names and scope, total dispatch, comments describe the
  present.
- `recursive-design.md` — map/filter/fold as named schemes.
- `doctests-by-default.md` — the test-form rule Zig's identifier-named `test` blocks
  implement.
- `shell-and-gate-scripts.md` — the gate script shape.

## Sources

- Zig language reference 0.16.0 (Style Guide; Doc Comments; Zig Test, doctests;
  Shadowing) — https://ziglang.org/documentation/0.16.0/
- Zig language reference, master — https://ziglang.org/documentation/master/
- `zig fmt --help`, `zig test --help`, `zig init` output and compiler diagnostics, Zig
  0.16.0 (run locally).
- `std.meta.stringToEnum`, `std.testing` — the 0.16.0 standard library source
  (`lib/std/meta.zig`, `lib/std/testing.zig`).
