# C#: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/csharp-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Local has an explicit type, no var | Type annotations | ENFORCED | IDE0008 with csharp_style_var\_\* = false:warning |
| Nullable value is checked before use | Nullability | ENFORCED | Nullable enable plus TreatWarningsAsErrors (CS86xx) |
| Layout, braces and indent | (a) Enforced by the toolchain | ENFORCED | IDE0055, dotnet format --verify-no-changes |
| Casing, I prefix, \_camelCase fields | Naming | ENFORCED | IDE1006, once dotnet_naming_rule entries are written |
| Switch expression covers every value | Total dispatch | ENFORCED | CS8509, CS8524, CS8846 as errors; IDE0072 for named members |
| Switch statement lists every enum member | Total dispatch | ENFORCED | IDE0010 |
| Inner local does not hide an outer local | Locals and helpers | ENFORCED | Compiler error CS0136 (local function and lambda parameters excepted) |
| Rethrow with throw; | Error handling | ENFORCED | CA2200, a warning by default, so an error here |
| Target-typed new keeps the type on the left | Type annotations | LINTER | IDE0090 raised to warning |
| Collection expression for a collection | Type annotations | LINTER | IDE0300 to IDE0305 raised to warning (IDE0300 checked, others unverified) |
| Language keyword type names (string, not String) | Naming | LINTER | IDE0049 raised to warning |
| Local function that captures nothing is static | Locals and helpers | LINTER | IDE0062 raised to warning |
| Fallback uses ?? instead of a null test | Locals and helpers | LINTER | IDE0029, IDE0030, IDE0270 raised to warning |
| Prefer a switch expression when choosing a value | Total dispatch | LINTER | IDE0066 for switch statements; if chains are not covered |
| Switch statement always has default | Total dispatch | LINTER | SonarAnalyzer S131 |
| Else-if chain ends in else | Total dispatch | LINTER | SonarAnalyzer S126 |
| Loop that filters or maps is LINQ | Map, filter, fold | LINTER | SonarAnalyzer S3267 (some loop shapes only) |
| One declaration per line | Locals and helpers | LINTER | SonarAnalyzer S1659; StyleCop SA1132 for fields |
| Do not catch bare Exception without a filter | Error handling | LINTER | CA1031 (off by default); SonarAnalyzer S2221 |
| Only Main exits the process | Error handling | LINTER | SonarAnalyzer S1147 (also reports exits in Main) |
| XML doc comment on every public member | Comments and documentation | LINTER | CS1591 with GenerateDocumentationFile, or StyleCop SA1600; SA1611 and SA1615 for param and returns |
| Wrapped call puts one argument per line | Wrapped calls | LINTER | StyleCop SA1116 and SA1117 |
| Suppression is narrow and has a reason | (a) Enforced by the toolchain | WRITABLE | Scan #pragma warning disable for a trailing comment and matching restore. False reports: generated files |
| Null-forgiving ! has a comment saying why | Nullability | WRITABLE | Find the postfix ! node with no comment on or above its line. False reports: reason stated one line further up |
| var for an anonymous type becomes a record or tuple | Type annotations | WRITABLE | Find var bound to an anonymous object. False reports: the few cases where it is the right tool |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Async suffix on awaitable methods | Naming | WRITABLE | Methods returning Task or ValueTask whose name lacks Async. False reports: overrides, handlers, tests |
| Method syntax, query syntax only for joins | Map, filter, fold | WRITABLE | Query expression with one from and no join. False reports: few |
| Aggregate only when no named fold fits | Map, filter, fold | WRITABLE | Match Aggregate bodies that are +, max, && or \|\|. False reports: custom operators |
| Raw string literal for multi-line text | Comments and documentation | WRITABLE | + chains or literals holding \\n. False reports: one-line text with one escape |
| Line comments on their own line, sentence case, final period | Comments and documentation | WRITABLE | Read comment tokens. False reports: commented code, URLs, pragma reasons |
| xUnit tests in a sibling project, one class per class | Tests | WRITABLE | Compare file and class names across projects. False reports: integration tests |
| Lambda parameter typed where the type is not obvious | Type annotations | JUDGMENT | Obvious depends on the reader; listing bare multi-line lambdas gives leads |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
