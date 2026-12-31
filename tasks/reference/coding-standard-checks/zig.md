# Zig: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/zig-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout | (a) Enforced by the toolchain | ENFORCED | zig fmt --check |
| No unused local or parameter | (a) Enforced by the toolchain | ENFORCED | Compiler |
| var is mutated, otherwise const | (a) Enforced by the toolchain | ENFORCED | Compiler |
| No shadowing at all | Locals and helpers | ENFORCED | Compiler |
| Switch is exhaustive, no needless else | Total dispatch | ENFORCED | Compiler |
| Function signature is typed | Type annotations | ENFORCED | Compiler |
| Error is not ignored | Error handling | ENFORCED | Compiler rejects an unused error union |
| Wrapped call with trailing comma is stacked | Wrapped calls | ENFORCED | zig fmt, once the comma is written |
| Annotation instead of @as at a binding | Type annotations | LINTER | zlint avoid-as |
| Error is not swallowed, catch unreachable needs a reason | Error handling | LINTER | zlint suppressed-errors |
| Functions are camelCase | Naming | LINTER | zlint case-convention (functions only) |
| const and var have a type | Type annotations | WRITABLE | Declaration with no type. False reports: @import, type definitions, type-returning calls |
| No anytype unless generic on purpose | Type annotations | WRITABLE | List anytype parameters. False reports: writers and format arguments |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names, memory freed by a later defer, addresses |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, recursive helpers, methods |
| No else on a non-exhaustive listing of an enum | Total dispatch | WRITABLE | else prong beside enum literal cases. False reports: non-exhaustive enums, large sets |
| Else on an integer returns an error or has a reason | Total dispatch | WRITABLE | else => unreachable with no comment. Few false reports |
| String is turned into an enum before dispatch | Total dispatch | WRITABLE | Chain of std.mem.eql on one value. False reports: two-way tests |
| If chain on one value is a switch | Total dispatch | WRITABLE | Chain comparing one name with constants. Few false reports |
| One loop per scheme | Map, filter, fold | WRITABLE | Loop body with both an append and a self-update. False reports: loops that need both |
| Use std.mem and std.sort operations | Map, filter, fold | WRITABLE | Loops matching eql, indexOf, max. False reports: loops with extra work |
| Argument list uses ++ or ArrayList, not a counted buffer | Map, filter, fold | WRITABLE | Fixed array with an index incremented by hand. False reports: true ring buffers |
| TitleCase types, snake_case variables and file names | Naming | WRITABLE | Regular expression by declaration kind; type or value needs a guess for calls. False reports: C names |
| Acronym is a word | Naming | WRITABLE | Runs of capitals in a name. False reports: C names |
| No Value, Data, Manager, State suffix; no repeated namespace; no leading \_ | Naming | WRITABLE | Suffix and prefix test. False reports: State as a true domain word |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Public library function names its error set | Error handling | WRITABLE | pub fn returning !T with no set. False reports: applications, where it is allowed |
| Only main exits | Error handling | WRITABLE | std.process.exit outside main. Few false reports |
| Allocation is paired with defer or errdefer free | Error handling | WRITABLE | alloc, dupe or allocPrint with no free following. False reports: arenas, values returned to the caller |
| pub declaration has ///, file has //! | Comments and documentation | WRITABLE | pub node with no doc comment. False reports: re-exports |
| Function has a test block named for it, directly below | Tests | WRITABLE | pub fn with no test of that name next. False reports: functions with effects |
| Too-long call is given the trailing comma | Wrapped calls | WRITABLE | Call line over 100 columns with no final comma. False reports: long string literals |
| Accumulator is named acc or for what it holds | Map, filter, fold | JUDGMENT | The allowed alternative needs meaning |
| unreachable and @panic only for bugs | Error handling | JUDGMENT | Needs the origin of the value |
| Doc omits what the name says; assume and assert used correctly | Comments and documentation | JUDGMENT | Needs meaning |
| String-named test is the exception | Tests | JUDGMENT | Whether an exception applies |
| Pure logic is outside main | Tests | JUDGMENT | Needs meaning; the length of main gives leads |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
