# Go: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/go-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout | (a) Enforced by the toolchain | ENFORCED | gofmt -d . |
| No unused import or local | (a) Enforced by the toolchain | ENFORCED | Compiler |
| Printf formats, copied locks, struct tags | (a) Enforced by the toolchain | ENFORCED | go vet |
| Enum switch lists every constant and has default | Total dispatch | ENFORCED | exhaustive -defrequire |
| Switch and type switch have default, last | Total dispatch | ENFORCED | revive enforce-switch-style, except where every case ends in return or break |
| Do not rebind a builtin name | (a) Enforced by the toolchain | ENFORCED | revive redefines-builtin-id |
| MixedCaps and initialisms | Naming | ENFORCED | staticcheck ST1003, where the project turns it on; revive var-naming |
| Receiver name is the same on every method | Naming | ENFORCED | revive receiver-naming |
| Member name does not repeat the package name | Naming | ENFORCED | revive exported (stutter message) |
| Error is the last result | Error handling | ENFORCED | revive error-return; staticcheck ST1008 |
| Error strings lower case, no final punctuation | Error handling | ENFORCED | revive error-strings; staticcheck ST1005 |
| Handle the error first, no else after return | Error handling | ENFORCED | revive indent-error-flow |
| Exported names and packages have doc comments in name-first form | Comments and documentation | ENFORCED | revive exported and package-comments |
| Example names an exported identifier | Tests | ENFORCED | go vet (tests analyzer) |
| Suppression directive has a reason | (a) Enforced by the toolchain | ENFORCED | staticcheck, for lint:ignore only; nolintlint for golangci-lint directives |
| Accidental shadowing of err or another local | Locals and helpers | LINTER | go vet shadow analyzer (govet enable: shadow in golangci-lint) |
| If chain on one value is a switch | Total dispatch | LINTER | gocritic ifElseChain; staticcheck QF1003 (golangci-lint only, the CLI hides quickfix checks) |
| Error is never dropped with \_ | Error handling | LINTER | errcheck with check-blank: true |
| Error is wrapped with %w and context | Error handling | LINTER | errorlint for %w, wrapcheck for missing context |
| Only main calls os.Exit | Error handling | LINTER | revive deep-exit (also allows init) |
| Named slices or maps operation instead of a loop | Map, filter, fold | LINTER | golangci-lint modernize: slicescontains, slicessort, minmax |
| Map loop fills a slice made with capacity | Map, filter, fold | LINTER | prealloc |
| Example has an Output comment | Tests | LINTER | testableexamples |
| Switch whose cases all return still has default | Total dispatch | WRITABLE | Switch node with no default clause. False reports: a return after the switch that already acts as the default |
| Single-value binding is var name Type = expr | Type annotations | WRITABLE | Short declaration with one left name outside a header, right side not a function literal. False reports: comma-ok forms, which have two names, are already excluded |
| Zero value is written without = 0 | Type annotations | WRITABLE | var with type and a zero literal. Few false reports |
| Function literal is bound with := | Type annotations | WRITABLE | var with a func type and a literal value. False reports: recursive literals |
| Constant carries a type, or a comment why not | Type annotations | WRITABLE | const spec with no type outside an iota block. False reports: untyped numeric constants with a distant comment |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, methods, recursive helpers, hot paths |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| Value read only by an if goes in its header | Locals and helpers | WRITABLE | Assignment directly before an if, name unused after it. False reports: long expressions |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| No Get prefix on a getter | Naming | WRITABLE | Exported method Get\* with no parameters and one result. False reports: interface methods, HTTP GET |
| One loop per scheme, not map and fold together | Map, filter, fold | WRITABLE | Loop body with both an append and a self-update. False reports: loops that need both in one pass |
| Wrapped call has one argument per line | Wrapped calls | WRITABLE | Compare argument line numbers in a multi-line call. False reports: a single function literal argument |
| Deprecated name uses a Deprecated: paragraph | Comments and documentation | WRITABLE | Comment containing deprecated without that form. Few false reports |
| go.sum committed, modules downloaded in a layer | Modules | WRITABLE | File check on git and the Dockerfile. Few false reports |
| Accumulator is named acc or for what it holds | Map, filter, fold | JUDGMENT | The allowed alternative needs meaning |
| Doc links use [pkg.Name] | Comments and documentation | JUDGMENT | Whether a word is a reference needs meaning |
| panic only for a bug | Error handling | JUDGMENT | forbidigo can list every panic; the reason needs reading |
| Default test is an Example; TestX is the exception | Tests | JUDGMENT | Whether a listed exception applies |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
