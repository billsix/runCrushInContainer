# Ruby coding standard (shared, cross-project)

**Reference document** — shared cross-project Ruby coding standard, the sibling of
`python-coding-standard.md`, `rust-coding-standard.md` and
`javascript-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Ruby**, including a throwaway `tasks/adhoc/` script or a `tools/` tool. Update
in place. A project's `CLAUDE.md`/`README.md` points here and keeps its own
repo-specific invariants and worked examples in its own additions doc. Portable rules
only. (Written 2026-12-16 — William Emerison Six <billsix@gmail.com> — deduced from the
house guides and the billsEmacsConfigs example (github.com/billsix/billsEmacsConfigs
`ruby/`), plus the community Ruby Style Guide, RuboCop's default configuration, the RBS
and Steep documentation, and minitest's README; sources at the end.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/ruby-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/ruby-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/ruby-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/ruby-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/ruby-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two:** (a) what **the toolchain enforces mechanically**
(RuboCop for layout and lint, Steep for types; if both are green these are done), and
(b) the **judgment calls no tool checks**. Ruby is the most dynamic language in the
fleet, so tier (a) is narrower than Rust's and the type checker is an addition the
project opts into; this standard opts in.

## (a) Enforced by the toolchain — treat green RuboCop and Steep as authority

- **RuboCop owns layout and lint.** It is not packaged in Fedora 45. Pin RuboCop, Steep
  and minitest in a `Gemfile` with a committed `Gemfile.lock`; the image runs
  `bundle install` with `BUNDLE_FROZEN=true`, and the gate runs each tool with
  `bundle exec`. Every project has a `.rubocop.yml` at its root, and the settings below
  live there and nowhere else (no per-invocation flags):

  ```yaml
  AllCops:
    NewCops: enable
    TargetRubyVersion: 4.0            # without it (and no gemspec or .ruby-version) RuboCop parses as 2.7
    SuggestExtensions: false
  Layout/LeadingCommentSpace:
    AllowSteepAnnotation: true        # else -a turns `x = 0 #: Integer` into `# : Integer`, which Steep ignores
    AllowRBSInlineAnnotation: true
  Metrics/MethodLength:
    CountAsOne: [array, hash, heredoc, method_call]
  Style/StringLiterals:
    EnforcedStyle: double_quotes      # or single; pick one per project
  Layout/LineLength:
    Max: 120                          # RuboCop's default; the style guide allows it
  Layout/FirstMethodArgumentLineBreak:
    Enabled: true
  Layout/MultilineMethodArgumentLineBreaks:
    Enabled: true
  Layout/MultilineArrayLineBreaks:
    Enabled: true
  Layout/MultilineHashKeyLineBreaks:
    Enabled: true
  Style/TrailingCommaInArguments:
    EnforcedStyleForMultiline: consistent_comma
  Style/TrailingCommaInArrayLiteral:
    EnforcedStyleForMultiline: consistent_comma
  Style/TrailingCommaInHashLiteral:
    EnforcedStyleForMultiline: consistent_comma
  Style/MissingElse:
    Enabled: true
    EnforcedStyle: case
  Style/EmptyElse:
    EnforcedStyle: empty
    AllowComments: true
  Lint/ShadowingOuterLocalVariable:
    Enabled: true
  ```

  Each non-default line is a house rule below: the four line-break cops and the three
  trailing-comma cops stack a wrapped call one argument per line; `Style/MissingElse`
  makes every `case` carry an `else`; `Style/EmptyElse` is narrowed to `empty` because
  its default style (`both`) conflicts with `MissingElse`, and allows a commented empty
  `else` as the explicit no-op; `Lint/ShadowingOuterLocalVariable` (off by default)
  reports a block parameter that hides an outer local. `TargetRubyVersion` and the two
  `LeadingCommentSpace` settings are required: without the first, RuboCop rejects Ruby
  3.1's `size:,` shorthand, and without the others `-a` breaks every Steep `#:`
  annotation. `CountAsOne` stops a call stacked one argument per line from counting as
  many lines.

- **The gate:** `rubocop` (check: non-zero on any offense) in CI and `make format`'s
  check; `rubocop -a` (safe autocorrections) in `format.sh`. **`-A` also applies the
  unsafe corrections**, which can change behavior; run it only by hand and read the
  diff. Suppress a false positive on its line, `# rubocop:disable Cop/Name -- reason`,
  never by disabling the cop project-wide for one case. `rubocop -a` exits 1 only when
  an offense remains uncorrected, so in `format.sh` it is the check as well.

- **Steep checks types** (`gem install steep`; `steep check`), against RBS signatures
  (below). A `Steepfile` names the code and signature directories:

  ```ruby
  target :app do
    check "src"
    signature "sig"
  end
  ```

- **`ruby -wc FILE`** is the syntax check with warnings, for a file no other step loads.
  The gate script runs RuboCop, Steep and the tests, accumulating the exit status so
  every step reports (`shell-and-gate-scripts.md`, "A multi-step check script must
  propagate every step's failure").

## (b) Judgment calls

### Type annotations — RBS with Steep, and annotate every binding

**Decision: RBS signatures, checked by Steep; not Sorbet.** RBS is the type language the
Ruby core team maintains (the `rbs` gem ships with Ruby, and Fedora packages it as
`rubygem-rbs`); its annotations are comments or `.rbs` files, so the program runs the
same without them and needs no run-time gem. Sorbet's `sig` blocks and `T.let` are Ruby
calls that need the `sorbet-runtime` gem and execute at run time. Both can type a local;
RBS does it without changing the program.

- **Every method has a signature**, in `sig/<file>.rbs` mirroring the source tree
  (`def run: (*String cmd) -> void`). RBS 4.0 adds an experimental inline form, a
  `#: (String) -> String` comment above the `def`; use it only when the installed `rbs`
  is 4.0 or later and the project says so in its `CLAUDE.md`.
- **Every local gets a trailing Steep type assertion on its first assignment:**
  `count = 0 #: Integer`, `args = [] #: Array[String]`, `path = nil #: String?`. It
  reads like Rust's `let count: u32 = 0` and Steep checks it. Where a variable's type
  must be stated before any assignment, or narrowed inside a branch, use the annotation
  comment `# @type var other: Phone`.
- **Instance variables, constants and attributes are typed** in the class's RBS
  (`@size: Integer`, `attr_reader name: String`).
- **Exempt by default:** block parameters (the method's block type fixes them:
  `xs.map { |x| … }`), variables bound by a `case … in` pattern, and the `=> e` of a
  `rescue`. Write a type where it is opaque, and don't add a local just to carry one.
- **Parameterize generics** (`Array[String]`, `Hash[Symbol, Integer]`), never a bare
  `Array` or `untyped` where a real type exists.
- **Scope — whose repo:** sweep a whole project only where the maintainer controls it;
  in someone else's repo type what you add, and only if the project already runs Steep.

### Locals and helpers — inline what is used once; a one-caller helper is private

The Ruby wording of the five rules in `code-style-conventions.md` ("Names: inline what
is used once, declare at the point of use, nest and shadow").

1. **A local assigned once and used once is inlined**, with a comment above the
   expression naming it; this beats annotating every binding. Keep it when its value
   takes several lines, when it is a call made for its effect at that point, when it
   reads a mutable value before a later statement changes it, or when the name carries a
   test's input or expected value.
2. **Two uses do not automatically earn a name.** "This value or a fallback" is `||`,
   `Hash#fetch(key, default)`, `&.` or `Array#fetch(i) { … }`; "use it if present" is
   `if (v = h[:k])` or a `case … in` that binds only in its branch.
3. **Assign at the point of use**, inside the branch that needs it.
4. **Nesting a helper inside its caller does not carry over to methods.** A `def` inside
   a `def` defines a method on the class each time the outer one runs; it is not scoped
   to the caller. So a one-caller helper is a `private` method of the same class (in a
   script, a top-level method defined directly above its caller), and it earns its place
   by naming a phase. A lambda local (`step = ->(x) { … }`) is the nested form when the
   helper must close over the caller's locals.
5. **Shadow deliberately, and say so.** A lambda or block parameter that reuses an outer
   local's name hides it; `Lint/ShadowingOuterLocalVariable` reports it, so a deliberate
   shadow carries `# rubocop:disable Lint/ShadowingOuterLocalVariable -- <reason>` on
   its line.

### Total dispatch — `case` with a written `else`; `case … in` for structure

- **Every `case … when` has an `else`** (`Style/MissingElse`, `case` style): a `case`
  that matches nothing returns `nil` silently. The `else` raises, returns a documented
  fallback, or holds a comment saying why nothing happens. An `if … elsif` chain that
  decides among cases ends in `else` too (RuboCop does not check `if`; review it).
- **`case … in` (pattern matching) for structured data.** With no `else`, an unmatched
  value raises `NoMatchingPatternError`, so the default is never silent; still write an
  `else` that raises a domain error with a message when the reader benefits.
- **Options are symbols checked against a fixed set, or a module of constants**, not
  free strings; validate them once at the boundary.

### Recursion schemes — `map`, `select`, `reduce` over `each` with an accumulator

- **Reach for the most specific `Enumerable` method** (`recursive-design.md`): `map`,
  `select`/`filter`, `reject`, `filter_map`, `flat_map`, `any?`/`all?`/`none?`, `find`,
  `sum`, `min_by`/`max_by`, `group_by`, `tally`, `each_with_object` for a hash built
  from a sequence, and `reduce`/`inject` last.
- **`each` is for effects only.** An `each` that pushes into an array built above it is
  a `map` or `select`; one that adds into a counter is a `sum` or `count`.
- **No `for` loops** (the style guide; `Style/For` enforces it): `for` leaks its
  variable into the enclosing scope.
- **Ruby has no guaranteed tail calls**, so hand-written recursion is for bounded
  structures (a tree, a parse); iterate over anything long.

### Naming

- **`snake_case` methods, locals and symbols; `CamelCase` classes and modules;
  `SCREAMING_SNAKE_CASE` constants** (the style guide; RuboCop's `Naming` cops check the
  casing). A predicate ends in `?`; a method ends in `!` only when a safe version of the
  same name exists.
- **Don't shadow a method with a local** (the style guide: "avoid shadowing methods with
  local variables unless they are both equivalent"), and don't define a method that
  hides a `Kernel` one (`format`, `puts`, `exit`, `test`). No RuboCop cop reports
  either, so this is a review rule.
- **A name dictated from outside wins** (a JSON key, a CLI flag, a framework hook);
  suppress the cop at the site with the reason.
- **Source files are `snake_case.rb`** (`Naming/FileName` rejects a camel-case file
  name); install a script under whatever command name it needs.

### Errors — one strategy per project, stated in its `CLAUDE.md`

- **Raise specific exceptions** (a project error class under `StandardError`,
  `ArgumentError`, `KeyError`), with `raise`, not `fail` (the style guide). Rescue the
  narrowest class; never rescue `Exception` (it includes `Interrupt` and `SystemExit`),
  and name the class on a bare `rescue` (`Style/RescueStandardError`).
- **`exit`/`abort` only at the entry point.** A method that exits cannot be tested; it
  raises, and the entry point turns the error into a message on stderr and an exit
  status.
- **Run external programs with the argument-list form** (`system("latex", path)`,
  `Open3.capture3(*cmd)`), never a single interpolated string, which goes through a
  shell.

### Program shape

- **`# frozen_string_literal: true` on line 1 or 2 of every file**
  (`Style/FrozenStringLiteralComment`).
- **A script's run sequence lives in a method (`main`) called under
  `if $PROGRAM_NAME == __FILE__`**, the Ruby form of Python's `__main__` guard, so a
  test can `require` the file without running it.
- **A record is a `Data.define` or `Struct`**, with its fields typed in RBS, not a hash
  of symbol keys passed around. Steep 2.2 checks `Options = Data.define(...)` against an
  RBS `class Options < Data` with an `attr_reader` per field and a `self.new`. It does
  not narrow `x || File.read(file)` when `file` is `String?`; raise in the fallback
  instead: `File.read(file || raise(Error, "…"))`.

### Comments and documentation

- **Comments describe what the code does now**; history goes in the commit message.
  Document a class and each public method with a `#` comment block above it (YARD tags
  where a project generates docs); types live in RBS, not in prose.

### Tests — minitest, in `test/`

- **Ruby has no first-party doctest**, so the house "doctest by default" rule
  (`doctests-by-default.md`) becomes: one minitest file per source file,
  `test/test_<name>.rb`, using `Minitest::Test` and `require "minitest/autorun"`.
  Fedora's `ruby` package does not install minitest (`require "minitest/autorun"` fails
  on a bare Fedora 45); it is the separate `rubygem-minitest`, and a project pins it in
  its `Gemfile`. Run one file with `ruby -Isrc:test test/test_<name>.rb`, or all of them
  with a `Minitest::TestTask` in a `Rakefile`.
- **A test per behavior a reader would want documented**, named for that behavior; use a
  table of cases iterated inside one test instead of copied tests.

### Wrapped calls — one argument per line, with the trailing comma

- **RuboCop is a checker, not a reflowing formatter**: it does not choose where a line
  breaks. With the four line-break cops and `consistent_comma` above, a call, array or
  hash that spans lines must put every element on its own line, the first one included,
  with a comma after the last. That is the house rule from `python-coding-standard.md`,
  enforced instead of produced; `rubocop -a` corrects most of it.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `ruby/` conforms (2026-12-16):
`src/tex_exp_to_png.rb` holds a `TexExpToPng` module with an `Options` `Data` record, a
`#:` type on every local, and a `main` behind the `$PROGRAM_NAME` guard that rescues the
module's `Error`; `sig/tex_exp_to_png.rbs` and a `Steepfile` type it; three minitest
tests; RuboCop 1.93.0, Steep 2.2.0 and minitest 6.1.0 are locked in `Gemfile.lock`. One
`# rubocop:disable Metrics/AbcSize` covers the option parser.

## Cross-links

- `python-coding-standard.md` — the trailing-comma rule and the `__main__` guard this
  guide's versions mirror; annotate every binding.
- `rust-coding-standard.md`, `javascript-coding-standard.md` — annotate every binding
  where the language infers (Rust) or has no types (JSDoc).
- `ocaml-coding-standard.md`, `racket-coding-standard.md`, `shell-coding-standard.md` —
  sibling standards.
- `code-style-conventions.md` — names and scope, total dispatch, comments describe the
  present.
- `recursive-design.md` — map, filter, fold.
- `doctests-by-default.md` — the inline-test default and when a plain test is right.
- `shell-and-gate-scripts.md` — the gate script's exit-status shape.

## Sources

- The Ruby Style Guide — https://rubystyle.guide/
- RuboCop default configuration (cop names, defaults, `Style/MissingElse` vs
  `Style/EmptyElse`) — https://github.com/rubocop/rubocop/blob/master/config/default.yml
- RuboCop cop reference — https://docs.rubocop.org/rubocop/latest/cops_layout.html
- RBS inline declarations (RBS 4.0, experimental) —
  https://github.com/ruby/rbs/blob/master/docs/inline.md
- Steep README and annotations manual (`# @type var`, `#:` type assertion) —
  https://github.com/soutaro/steep,
  https://github.com/soutaro/steep/blob/master/manual/annotations.md
- Sorbet type assertions (`T.let`) — https://sorbet.org/docs/type-assertions
- minitest README — https://github.com/minitest/minitest
- Fedora 45 package query (`rubygem-rbs`, `rubygem-minitest`; no `rubocop` or `steep`),
  `dnf repoquery`, 2026-12-16.
