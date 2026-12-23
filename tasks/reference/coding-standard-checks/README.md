# Which coding-standard rules a program can check

**Reference set.** One table per language standard, listing every rule and how it could
be checked. Read it before writing a checker or turning on a linter rule, and update the
row when a rule gains a checker. Made for `tasks/coding-standard-checkers-in-python.md`
(William Emerison Six <billsix@gmail.com>, 2026-12-23).

## The classes

- **ENFORCED:** the standard's own compiler, formatter or linter settings already fail
  on it.
- **LINTER:** an existing tool has a rule for it that the standard does not turn on.
- **TOOL:** one of this repo's scripts checks it.
- **WRITABLE:** a program could check it; the row says how, and what it would report
  wrongly.
- **JUDGMENT:** it depends on meaning. No check.

| Language | ENFORCED | LINTER | TOOL | WRITABLE | JUDGMENT |
| -- | -- | -- | -- | -- | -- |
| [C](c.md) | 26 | 6 | 5 | 35 | 15 |
| [C++](cpp.md) | 26 | 45 | 0 | 47 | 16 |
| [C#](csharp.md) | 8 | 14 | 0 | 14 | 6 |
| [Emacs Lisp](emacs-lisp.md) | 0 | 5 | 1 | 4 | 1 |
| [Go](go.md) | 15 | 8 | 0 | 16 | 9 |
| [Haskell](haskell.md) | 10 | 5 | 0 | 28 | 4 |
| [Java](java.md) | 16 | 12 | 0 | 16 | 8 |
| [JavaScript](javascript.md) | 8 | 4 | 0 | 10 | 4 |
| [Kotlin](kotlin.md) | 10 | 7 | 0 | 23 | 7 |
| [Nushell](nushell.md) | 2 | 19 | 0 | 17 | 7 |
| [OCaml](ocaml.md) | 9 | 3 | 0 | 21 | 10 |
| [Python](python.md) | 9 | 18 | 4 | 35 | 12 |
| [Racket](racket.md) | 7 | 4 | 0 | 27 | 8 |
| [Ruby](ruby.md) | 17 | 2 | 0 | 19 | 8 |
| [Rust](rust.md) | 12 | 21 | 0 | 32 | 14 |
| [Scala](scala.md) | 7 | 4 | 0 | 24 | 9 |
| [Shell](shell.md) | 9 | 0 | 0 | 34 | 7 |
| [Swift](swift.md) | 20 | 5 | 0 | 17 | 8 |
| [TypeScript](typescript.md) | 15 | 11 | 0 | 18 | 7 |
| [Zig](zig.md) | 8 | 3 | 0 | 22 | 10 |

**How far to trust a row.** The tables were written by reading the standards and the
tools' rule lists. Where a row says "tested", the rule was run on a sample. Most other
linter rules were only confirmed to exist, and the note on false reports is an estimate.
Deno, pyright, package-lint, ESLint and nearly all the linters of the languages after
the first eight (C, C++, Python, Rust, Haskell, JavaScript, Emacs Lisp, shell) were not
installed.

## Ranked: what is worth doing

By how often the maintainer's repositories break the rule and how many reports would be
wrong. Counts are from 2026-12-23, over tracked files in the repositories the maintainer
owns, leaving out vendored code. "Read" is how many hits were read by hand.

**Turn on an existing rule** (no tool to write):

|  | Rule | Hits | What reading them showed |
| -- | -- | -- | -- |
| 1 | Python: a type on every parameter and return, ruff `ANN001`, `ANN201`, `ANN202` | 444 | exact by construction; mostly imps, Craft and multivariate-math |
| 2 | C at `-std=c23`: `nullptr`, clang-tidy `modernize-use-nullptr` | about 1,000 `NULL`s, comments included: smalltalk 610, apue 231, Craft 127, spimulator 26, gltron 7 | exact, and clang-tidy can fix it |
| 3 | Python: `with` for files, ruff `SIM115` | 13 | nearly all in imps |
| 4 | Python: `pathlib`, ruff `PTH` | 907, half in OpenGLSuperBibleV4Code | exact, but a large change with little gain for paths handed to a C library |

**Write a small checker:**

|  | Rule | Hits | What reading them showed |
| -- | -- | -- | -- |
| 5 | Python: every `if`/`elif` chain ends in `else`, every `match` in `case _` | 176 and 6 | 8 read, all break the rule as written; most would gain an `else: pass`. The twin of `c_dispatch_check.py` |
| 6 | Any language: a suppression (`noqa`, `NOLINT`, `#[allow]`, `shellcheck disable`) names its rule and gives a reason | not counted | a text scan; the reason may be on the line above |
| 7 | C and C++: no `strcpy`, `strcat`, `sprintf`, `strncpy` | about 320 | not read; teaching and book code (OpenGLSuperBibleV4Code 116, spimulator 60) needs an exemption |
| 8 | C and C++: `while (true)`, not `for (;;)` | 133: apue 49, smalltalk 46, duckgamevst 25 | exact |
| 9 | Python: not `range(len(x))` | 16 | not read; index arithmetic is a legitimate use |

**Looked promising and is not:**

- **Rust, a type on every `let`.** A text search finds 117 once closures (whose type
  cannot be written) and `let _ =` are left out, but 113 are in hanoi and the ones read
  there are in tests. A one-time cleanup there does it; no checker is needed.
- **Shell, a function's variable not `local`.** 63 assignments in 57 files. The ones
  read are mostly the same function in impo's `apply.sh` files, setting a variable for
  the caller on purpose.

**One checker for many languages.** Nine rules appear in most standards and need only a
syntax tree, so one tree-sitter program could carry them: a local used once, declaring
at the point of use, a helper with one caller, a binding without a type, abbreviated
names, dispatch on strings, a chain without `else`, exiting outside the main function,
and a suppression without a reason. The first three need the reader's judgment most of
the time (`survey_names_and_scope.py` already lists leads for them). Outside the first
eight languages the maintainer has little code to check: the Emacs setups in
billsEmacsConfigs, 41 Kotlin files in hanoi and 5 Go files in impo.

## Where a standard says more than its gate does

- **Rust:** the standard lists `clippy::exhaustive_enums` as covered, but clippy leaves
  it off by default (tested). `imports_granularity` and `format_macro_matchers` need a
  nightly rustfmt.
- **JavaScript:** strict checking accepts an untyped `JSON.parse` result (tested with
  `tsc`, not with Deno).
- **Kotlin:** `ElseCaseInsteadOfExhaustiveWhen` is off by default in detekt.
- **Nushell:** the standard says there is no linter; nu-lint exists and covers 19 of the
  rules.
- **C:** `bugprone-macro-parentheses` did not report `x*x` in a sample macro.
