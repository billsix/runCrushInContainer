# Racket: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/racket-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout and wrapped arguments | (a) Enforced by the toolchain | ENFORCED | raco fmt output compared with diff |
| Identifier is used | (a) Enforced by the toolchain | ENFORCED | raco review: identifier is never used |
| cond has an else clause | Total dispatch | ENFORCED | raco review: missing else clause |
| if has both arms | Total dispatch | ENFORCED | raco review, and the compiler |
| cond instead of let or begin nested in if | Total dispatch | ENFORCED | raco review warning |
| Shadowing is marked with noqa | Locals and helpers | ENFORCED | raco review: shadows an earlier binding |
| Annotated types hold, names are bound | (a) Enforced by the toolchain | ENFORCED | raco make under Typed Racket |
| Loop is a named for form | Recursion schemes | LINTER | resyntax for-loop-shortcuts, named-let-loopification (rule files checked, coverage unverified) |
| when or unless for a one-armed effect | Total dispatch | LINTER | resyntax if-void-to-when-or-unless |
| Internal define instead of let | Locals and helpers | LINTER | resyntax let-replacement rules (names unverified) |
| Value returned at once is inlined | Locals and helpers | LINTER | resyntax definition-shortcuts: variable returned immediately and can be inlined |
| Program module is Typed Racket | Type annotations | WRITABLE | Read the #lang line. False reports: the documented untyped exceptions |
| Every define has a (: name T) line above | Type annotations | WRITABLE | Reader pass over module and body forms. False reports: macro-made definitions |
| No inline define : T form | Type annotations | WRITABLE | define form holding a bare colon. Few false reports |
| let and for bindings are typed | Type annotations | WRITABLE | Binding clause without a colon. False reports: untyped modules |
| No Any where a real type exists | Type annotations | WRITABLE | List each Any. False reports: command-line edges |
| Untyped provide has a contract | Type annotations | WRITABLE | provide without contract-out in an untyped module. False reports: macros, structs |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, provided functions |
| case has an else clause | Total dispatch | WRITABLE | case form whose last clause is not else. Few false reports |
| match has a deliberate last clause | Total dispatch | WRITABLE | Last clause is not _ or a bare name. False reports: matches that cover the data already |
| foldl or for/fold only when no named fold fits | Recursion schemes | WRITABLE | Body that is +, max, and, or. False reports: custom combines |
| for clause uses in-list, in-range and similar | Recursion schemes | WRITABLE | Clause expression that is not an in- form. False reports: sequences of unknown kind |
| Accumulator is named acc and comes first | Recursion schemes | WRITABLE | Find the variable updated from itself in a loop or fold and check its name. False reports: accumulators named for what they hold, which most standards allow |
| kebab-case, ? for predicates, ! for mutators, -> for conversions | Naming | WRITABLE | Case by regular expression; suffixes from the result type or a set! call. False reports: FFI names |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Module does not redefine a racket/base name | Naming | WRITABLE | Compare module-level defines with the base export list. Few false reports |
| Raise with the specific constructor | Error handling | WRITABLE | raise of a string, error without a symbol. False reports: user-facing messages |
| with-handlers uses the narrowest predicate | Error handling | WRITABLE | Report exn? and (λ (\_) #t). False reports: the top-level handler |
| exit only in the main submodule | Error handling | WRITABLE | exit call outside module+ main. Few false reports |
| Parameters change through parameterize | Error handling | WRITABLE | Call of a make-parameter name with an argument. False reports: command-line clauses |
| Command-line handling sits in module+ main | Program shape | WRITABLE | command-line form or effect at module level. False reports: registration calls |
| require, then provide, then definitions | Program shape | WRITABLE | Order of top-level forms. False reports: module+ blocks |
| ;; on its own line, ; at line end | Comments and documentation | WRITABLE | Comment tokens by column. False reports: commented-out code |
| Provided function has a purpose line | Comments and documentation | WRITABLE | Provided define with no comment above its type. Few false reports |
| Test submodule follows the function it checks | Tests | WRITABLE | Position of module+ test forms. False reports: tests of several functions |
| noqa has its reason on the line above | (a) Enforced by the toolchain | WRITABLE | noqa line with no comment above. Few false reports |
| cast only at an untyped edge | Type annotations | JUDGMENT | Where the edge lies needs meaning |
| Structured data is taken apart with match, records are structs | Total dispatch | JUDGMENT | Needs the shape of the data |
| Use the module's own type names | Type annotations | JUDGMENT | Which alias fits needs meaning |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
