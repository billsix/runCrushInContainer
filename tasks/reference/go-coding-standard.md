# Go coding standard (shared, cross-project)

**Reference document** — shared cross-project Go coding standard, the sibling of
`rust-coding-standard.md`, `python-coding-standard.md`, `haskell-coding-standard.md` and
`javascript-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Go**, including a throwaway `tasks/adhoc/` program or a `tools/` tool. Update
in place. A project's `CLAUDE.md`/`README.md` points here and keeps its own
repo-specific invariants in its own additions doc. Portable rules only: this doc names
no one project's files. (Written 2026-12-16 — William Emerison Six <billsix@gmail.com> —
deduced from the house guides and the billsEmacsConfigs Go example
(github.com/billsix/billsEmacsConfigs `go/`), plus Effective Go, Go Code Review
Comments, the Google Go Style Guide and the gofmt / go vet / staticcheck / revive /
exhaustive documentation; sources at the end. Tool behavior was checked against Go
1.27.5, revive 1.17.1, staticcheck 2026.2.2 and exhaustive 0.18.0.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/go-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/go-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/go-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/go-coding-standard.md` — delivered
> to a Crush session at `~/.config/crush/reference/go-coding-standard.md`. Edit the
> canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **the toolchain enforces mechanically**
(gofmt, the compiler, go vet, staticcheck, revive, exhaustive; if the gate below is
green, these are done — don't hand-review them), and (b) the **judgment calls no tool
checks**. Go's compiler already rejects unused imports and unused locals, so tier (a)
starts wider than C's. The main deviation from idiomatic Go is the same as Rust's:
**every binding carries its type** (decision 3 of the task that produced this guide).

## (a) Enforced by the toolchain — treat a green gate as authority

- **`gofmt` owns layout.** Tabs, spacing, brace placement, import grouping and, since Go
  1.19, doc-comment layout (lists, headings, code blocks). Never hand-format. It has no
  options and no line-length limit: it never wraps or joins a line, so wrapping is yours
  (see "Wrapped calls" below). Gate: `gofmt -d .` (exits 1 when a file would change).
  **`gofmt -l .` is not a gate**: it lists the files but exits 0.

- **The compiler is a lint.** An unused import or an unused local is a compile error, so
  `go build ./...` clean means none exist. Pin the language version with the `go` line
  in `go.mod` (`go 1.22` or later); it changes loop-variable semantics and which library
  calls exist.

- **`go vet ./...`** catches printf-format mismatches, copied locks, unreachable code,
  bad struct tags and more. `go test` runs a subset of it automatically; run the full
  set in the gate.

- **staticcheck** (`go install honnef.co/go/tools/cmd/staticcheck@latest`, then
  `staticcheck ./...`) is the bug-pattern catalog. Configure in `staticcheck.conf`
  (TOML, per directory subtree). Its default set is
  `["all", "-SA9003", "-ST1000", "-ST1003", "-ST1016", "-ST1020", "-ST1021", "-ST1022", "-ST1023"]`;
  turn `ST1003` (naming, initialisms) on in a project the maintainer controls. Suppress
  at the site with `//lint:ignore SA1234 reason` (the reason is required, and
  staticcheck reports a directive that suppresses nothing).

- **revive** (`go install github.com/mgechev/revive@latest`) carries the golint rules
  plus house-specific ones. Run it as
  `revive -config revive.toml -set_exit_status ./...`; **without `-set_exit_status` it
  exits 0 on findings**. The house `revive.toml`:

  ```toml
  enable-default-rules = true

  # House style annotates every binding (go-coding-standard.md, "Type annotations"),
  # so this rule's "should omit type T from declaration" is the advice it overrides.
  [rule.var-declaration]
  Disabled = true

  # A switch needs a default clause (total dispatch).
  [rule.enforce-switch-style]
  ```

  `redefines-builtin-id` (a name such as `len`, `copy`, `new`, `error` rebound) is in
  the default set and is the "shadowing a builtin is an error" rule; keep it on.
  `enforce-switch-style` skips a switch whose every case ends in `return` or `break`;
  the house rule still writes the default there (tier b).

- **exhaustive** (`go install github.com/nishanths/exhaustive/cmd/exhaustive@latest`)
  checks that a switch over an enum type (a named type with a block of constants) lists
  every constant. Run it as `exhaustive -defrequire ./...`: every enum switch lists
  every case **and** has a default, which catches a value cast in from outside the
  constant set. Don't pass `-d` (a default satisfies the missing cases), which would
  bring back the silent hole.

- **One runner is fine.** golangci-lint v2 bundles staticcheck, revive and exhaustive
  behind one `.golangci.yml` (`version: "2"`); a project may use it instead of the
  separate binaries, configured to the same settings. Either way the gate is one
  `make lint` (or `make format` + `make lint`) the CI runs.

- **Gate shape** (a multi-step check runs every step and fails if any failed, per
  `shell-and-gate-scripts.md`):

  ```bash
  status=0
  gofmt -d . || status=1
  go vet ./... || status=1
  staticcheck ./... || status=1
  revive -config revive.toml -set_exit_status ./... || status=1
  exhaustive -defrequire ./... || status=1
  go test ./... || status=1
  exit "$status"
  ```

## (b) Judgment calls — prose, because no tool can check them

### Type annotations — annotate every binding (house style, over Go's inference)

Go infers a local's type from `:=` and the Google guide prefers that; the maintainer
overrides it, as in Rust: **every binding carries its type so the reviewer reads it at
the binding, not by inferring it**.

- **A single-value binding is `var name Type = expr`**:
  `var doc string = fmt.Sprintf(template, expression)`, not `doc := fmt.Sprintf(...)`. A
  zero value is `var count int` (no `= 0`).
- **`:=` stays where the grammar or the callee states the type:**
  - an `if`, `for`, `switch` or `range` header (`if err := run(); err != nil`,
    `for i, line := range lines`), which accepts only a short declaration;
  - a multi-value result (`data, err := os.ReadFile(path)`), whose types the callee's
    signature states;
  - a type switch (`switch value := x.(type)`), where each case gives the type.
- **A function literal is bound with `:=`.**
  `double := func(n int) int { return n * 2 }` states its whole type in the literal;
  `var double func(int) int = func(n int) int {…}` repeats it. A recursive literal needs
  the `var name func(...)` declaration first anyway.
- **Constants carry a type** (`const template string = ...`), except a numeric constant
  that must stay untyped to combine with several numeric types; say so in a comment.
- **revive's `var-declaration` is off** (tier a) because it flags exactly this rule.
  Nothing checks the rule itself; it is review discipline.
- **Scope:** sweep a whole file to this rule only in a repo the maintainer controls; in
  someone else's repo, apply it to the code you add.

### Locals and helpers — inline what is used once, declare at the point of use, nest a one-caller helper

The Go wording of `code-style-conventions.md` ("Names: inline what is used once, declare
at the point of use, nest and shadow"); the reasons are in `python-coding-standard.md`.

1. **A binding used once is inlined**, with a comment above the expression naming it.
   This beats "annotate every binding": don't keep a single-use `var` to give it a type.
   Keep the binding when the value takes several lines, when it is read before a later
   statement changes its source, when its address is taken (`&x`), when it is an `error`
   that is checked (`if err != nil`), or when the name carries what the expression does
   not (a test's input or expected value).
2. **Two uses do not automatically earn a name.** A cheap expression (`len(xs)`) is
   repeated; "use it if present" is the comma-ok header
   (`if value, ok := table[key]; ok`), which scopes the name to the branch.
3. **Declare at the point of use, in the smallest scope.** Prefer the `if`-header form
   for a value only the `if` reads. A `var` block at the top of a function is not Go.
4. **A helper with one caller is nested as a function literal**, declared at the point
   of use, when it reads the caller's locals or is short. Go has no nested named
   functions, so it stays an unexported package-level function, placed directly above
   its caller, when it is recursive and long, when an `Example` or test calls it (a
   second caller), when it is a method, or on a hot path (a capturing literal can
   allocate). Do neither when the helper would only reshape control flow: an early
   `return` or a labeled `break` does that.
5. **Shadow deliberately.** Go permits shadowing, and a shadowed `err` in an inner block
   is a classic bug, so never shadow by accident: rebind `err` with `=` in the same
   scope rather than `:=` in a nested one. A function literal's parameter may take the
   caller's name for the same kind of value; check that the literal never needs the
   outer one.

### Total dispatch — a `switch` with a written `default`

- **Every `switch` has a `default`**, last: it panics with the unexpected value for a
  case that cannot happen (`panic(fmt.Sprintf("unknown color %d", c))`), returns a
  documented fallback, or is an explicit no-op with a comment. Go's switch never falls
  through to the next case and has no exhaustiveness check of its own, so the default is
  the only place the unhandled case shows.
- **An enum is a named type with a `const` block** (`type Color int` + `iota`);
  exhaustive then checks every switch over it (tier a). Options are enums, not strings.
- **A chain of `if`/`else if` on one value is a `switch`**; a tagless
  `switch { case cond: … default: … }` replaces a long boolean chain. A two-branch
  `if`/`else` stays.
- **A type switch has a `default`** too, for the dynamic type nobody listed.

### Map, filter and fold — the `slices` package first, then a loop that does one thing

Go has no generic `Map`/`Filter`/`Reduce` in its standard library (`slices` and `iter`
as of 1.27), and adding a project helper package for them is not idiomatic Go. So:

- **Reach for the named operation where `slices`/`maps` has it:** `slices.Contains`,
  `slices.IndexFunc`, `slices.ContainsFunc` (any), `slices.Max`/`Min`,
  `slices.DeleteFunc` (a filter, in place), `slices.Sorted(maps.Keys(m))`,
  `slices.Collect`.
- **Otherwise one `for range` loop per scheme**, shaped as that scheme: a map loop fills
  a slice made with `make([]T, 0, len(xs))` and does nothing else; a filter loop appends
  the kept items and nothing else; a fold has one accumulator, named `acc` (or for what
  it accumulates), declared directly above the loop. Don't merge a map and a fold into
  one loop to save a pass.
- **Recursion** is for recursive data (trees, nested structures); Go has no tail calls,
  so a list is walked with a loop.

### Modules — commit `go.sum`, download into a layer

Commit `go.sum` beside `go.mod`. In a Dockerfile, `go mod download` in a committed
layer, not under a cache mount: a cache mount is gone when the build ends, so gopls and
`go build` in `make shell` would need the network.

### Naming

- **Casing is mechanical (MixedCaps; exported starts upper-case)**; initialisms keep one
  case (`URL`, `appID`, `ServeHTTP`). staticcheck `ST1003` checks it where enabled.
- **Full words over abbreviations** (the maintainer's spelled-out-names preference);
  Go's short-name habit applies only to a receiver (one or two letters, the same on
  every method of a type) and a loop index. Name a range variable for what it holds.
- **No `Get` prefix on a getter**; package names are one lower-case word and don't
  repeat in member names (`texexp.Render`, not `texexp.TexexpRender`).
- **An externally-defined name wins** (a JSON tag's field, an interface method, a CLI
  flag): match it exactly and suppress any linter at the site with the reason.

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Errors are values, returned last.** Never discard one with `_` (revive's
  `unhandled-error` can enforce it where a project wants); handle it, or return it with
  context: `fmt.Errorf("read %s: %w", path, err)`. Error strings are lower-case with no
  trailing punctuation.
- **The project's `CLAUDE.md` states the strategy:** which errors are sentinel values
  (`errors.Is`), which are types (`errors.As`), and where the program stops. In a
  command, **only `main` calls `os.Exit`**: helpers return an error, `main` prints it
  and exits non-zero. A deep `os.Exit` skips deferred cleanup and can't be tested.
- **`panic` is for a bug** (a violated invariant, the impossible `default`), never for a
  recoverable failure. A `Must…` constructor that panics is for package-level
  initialization of a constant input only.
- **Handle the error first and return early** ("indent error flow"); the success path
  stays at the left margin.

### Comments and documentation — describe the present

- **Doc comments are full sentences starting with the name** (`// Render writes …`);
  every package has one `// Package x …` comment (a command:
  `// Texexptopng renders …`), and every exported name has a doc comment. revive's
  default `exported` and `package-comments` rules check presence.
- **Describe what the code does now**, never what it used to do ("mirrors the C
  original" belongs in the README or a commit message). A deprecated name gets a
  `Deprecated:` paragraph.
- Link other names with `[pkg.Name]` doc links; gofmt formats the comment.

### Tests — `Example` functions with `// Output:` by default

- **The default unit test is a testable example**: `func ExampleRender()` in the
  package's `_test.go` file, ending in an `// Output:` comment that `go test` compares
  against stdout (`// Unordered output:` for map iteration). `go doc` and pkg.go.dev
  show it on the function it names (`Example`, `ExampleF`, `ExampleT_M`, a lower-case
  `_suffix` for several). An unexported function's example is `Example_name`
  (`Example_dvipngArgs` for `dvipngArgs`); `go vet` rejects `ExampleDvipngArgs`, which
  names no exported identifier. An example without an output comment is only compiled,
  so always write one.
- **Go allows no test in the source file**: test code lives in `_test.go`, which a
  normal build excludes. The example file sits beside its source file (`render.go` →
  `render_test.go`), the nearest Go gets to an inline test.
- **A plain `TestX` is the exception**, for the reasons in `doctests-by-default.md`
  ("Keep it a plain test"): a table of cases (a table-driven test with `t.Run`), an
  error path, tolerance or randomness, a regression of internals.

### Wrapped calls — one argument per line, trailing comma

gofmt keeps the line breaks you write, so the house rule applies by hand: **a call or
signature too long to read on one line puts each argument on its own line, with a
trailing comma after the last** (the compiler requires the comma when the `)` moves to
its own line). Don't pack several arguments on a continuation line. Prefer a shorter
call when one exists; Go Code Review Comments' advice holds that a line is broken for
meaning, not for a column count.

```go
fmt.Fprintf(
	os.Stderr,
	"Error reading file '%s': %v\n",
	path,
	err,
)
```

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `go/main.go` (a pflag CLI) with its example test
`go/main_test.go`; the lint tools are pinned by `go/entrypoint/install-go-tools.sh`
(staticcheck 2026.2.2, revive v1.17.1, exhaustive v0.18.0).

- **Conforms:** every binding is `var name Type = …`; helpers return an `error` and only
  `main` prints one and exits 1; `Example_dvipngArgs` with an `// Output:` comment tests
  the argument building; the gate runs `gofmt -d`, `go vet`, staticcheck (`ST1003` on,
  in `go/staticcheck.conf`), revive (`go/revive.toml`), `exhaustive -defrequire` and
  `go test`, every step even after a failure; `go.sum` is committed and the module
  download is in an image layer.

## Cross-links

- `rust-coding-standard.md` — the closest sibling: the same "annotate every binding over
  the language's inference default" deviation and the same (a)/(b) split.
- `python-coding-standard.md`, `haskell-coding-standard.md`,
  `javascript-coding-standard.md`, `c-coding-standard.md`, `cpp-coding-standard.md` —
  the other house standards.
- `code-style-conventions.md` — the language-agnostic rules (names and scope, total
  dispatch, externally-defined names, comments describe the present).
- `recursive-design.md` — map/filter/fold as named schemes, and when to hand-roll.
- `doctests-by-default.md` — the test-form rule `Example` functions implement here.
- `shell-and-gate-scripts.md` — the gate script shape.

## Sources

- Effective Go — https://go.dev/doc/effective_go
- Go Code Review Comments — https://go.dev/wiki/CodeReviewComments
- Go Doc Comments — https://go.dev/doc/comment
- Google Go Style Guide, decisions — https://google.github.io/styleguide/go/decisions
- `testing` package (examples, `Output:`) — https://pkg.go.dev/testing
- staticcheck configuration — https://staticcheck.dev/docs/configuration/
- revive rules — https://revive.run/r and
  https://github.com/mgechev/revive/blob/master/RULES_DESCRIPTIONS.md
- exhaustive — https://pkg.go.dev/github.com/nishanths/exhaustive
- golangci-lint configuration — https://golangci-lint.run/docs/configuration/file/
