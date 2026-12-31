# Kotlin: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/kotlin-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout and 100 columns | (a) Enforced by the toolchain | ENFORCED | ktlint with max_line_length = 100 |
| Wrapped call stacks one argument per line, trailing comma | Wrapped calls | ENFORCED | ktlint argument-list-wrapping, trailing-comma-on-call-site, trailing-comma-on-declaration-site |
| Compiler warnings, unused names | (a) Enforced by the toolchain | ENFORCED | allWarningsAsErrors, extraWarnings; detekt UnusedVariable |
| when over a closed type covers every case | Total dispatch | ENFORCED | Compiler |
| Library public API has visibility and type | Type annotations | ENFORCED | explicitApi(), libraries only |
| Casing of types, functions, properties, packages, \_name | Naming | ENFORCED | ktlint class-naming, function-naming, property-naming, package-name, backing-property-naming |
| Shadowing is marked as deliberate | Locals and helpers | ENFORCED | detekt NoNameShadowing, only where detekt runs with type resolution |
| No !! without need | Error handling | ENFORCED | detekt UnsafeCallOnNullableType, active by default (needs type resolution); the comment is checked only through the suppression |
| Do not catch Exception broadly | Error handling | ENFORCED | detekt TooGenericExceptionCaught, active by default |
| Preconditions use require and check | Error handling | ENFORCED | detekt UseRequire, UseCheckOrError, active by default |
| No else that hides an unlisted case | Total dispatch | LINTER | detekt ElseCaseInsteadOfExhaustiveWhen: named in the standard but inactive in detekt's default set, needs type resolution |
| Only main exits | Error handling | LINTER | detekt ExitOutsideMain, inactive by default |
| KDoc on public declarations | Comments and documentation | LINTER | detekt UndocumentedPublicClass, UndocumentedPublicFunction, UndocumentedPublicProperty, inactive by default |
| Two-way choice stays if/else | Total dispatch | LINTER | detekt UseIfInsteadOfWhen, inactive by default |
| Long lambda names its parameter instead of it | Type annotations | LINTER | detekt MultilineLambdaItParameter, inactive by default |
| Raw string is trimmed | Multi-line strings | LINTER | detekt TrimMultilineRawString, inactive by default |
| Release resources with use | Error handling | LINTER | detekt MissingUseCall, 2.0 alphas only, inactive by default |
| Local val, var has a type | Type annotations | WRITABLE | Property declaration in a body with no type node. detekt RedundantExplicitType must stay off. False reports: anonymous objects |
| Function states its result type, expression bodies too | Type annotations | WRITABLE | Function with an = body and no type. Few false reports |
| Destructuring, for variable and when subject are typed | Type annotations | WRITABLE | Variable declaration nodes with no type. False reports: the _ name |
| Type argument is written at the binding | Type annotations | WRITABLE | Untyped val with a call holding type arguments. Few false reports |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, members needing this |
| Multi-statement value is built in run { } | Locals and helpers | WRITABLE | Locals used only by the next val. False reports: names that teach a step |
| when on an open subject ends in else | Total dispatch | WRITABLE | when statement with no else and a non-closed subject; needs types to tell. False reports: closed subjects seen without types |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| for, not forEach, for side effects | Map, filter, fold | WRITABLE | forEach call in statement position. False reports: chains ending in forEach, nullable receivers |
| List from optional parts uses buildList or listOfNotNull | Map, filter, fold | WRITABLE | mutableListOf followed by += or add. False reports: true loops with state |
| Most specific collection function before fold | Map, filter, fold | WRITABLE | fold or reduce with a known body. False reports: custom operators |
| Growing recursion is tailrec | Map, filter, fold | WRITABLE | Self call in tail position without tailrec. False reports: small bounded depth |
| trimMargin when a value is interpolated | Multi-line strings | WRITABLE | trimIndent on a raw string holding a template. False reports: single-line values |
| Raw string, not a + chain, for multi-line text | Comments and documentation | WRITABLE | + chain whose literals hold \\n. Few false reports |
| No get or set prefix; toX converts, asX views | Naming | WRITABLE | Prefix test on names; the toX and asX half needs meaning. False reports: Java overrides |
| Do not name a local after a kotlin.\* function | Naming | WRITABLE | Compare names with a list. False reports: harmless names such as first |
| KDoc links [name], no @param or @return tags | Comments and documentation | WRITABLE | Tag scan in KDoc. Few false reports |
| With clikt, throw its exceptions, never exitProcess | Error handling | WRITABLE | exitProcess in a file importing clikt. Few false reports |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Suppression has a reason | (a) Enforced by the toolchain | WRITABLE | @Suppress with no comment beside it. False reports: reason above the function |
| Cases are one table test, not copies | Tests | WRITABLE | Test functions equal apart from literals. False reports: tests that differ in intent |
| Lambda parameter typed where the type is not visible | Type annotations | JUDGMENT | Visible depends on the reader |
| Public example is a @sample test | Tests | JUDGMENT | Which functions need one is a choice |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
