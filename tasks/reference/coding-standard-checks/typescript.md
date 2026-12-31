# TypeScript: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/typescript-coding-standard.md` on
2026-12-23. What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout, one argument per line, trailing comma | Wrapped calls | ENFORCED | deno fmt --check; prettier on the fallback |
| No implicit any, null checked | Type annotations | ENFORCED | strict |
| Indexed access may be undefined | (a) Enforced by the toolchain | ENFORCED | noUncheckedIndexedAccess |
| Every path returns | (a) Enforced by the toolchain | ENFORCED | noImplicitReturns |
| No switch fallthrough | Total dispatch | ENFORCED | noFallthroughCasesInSwitch; deno lint no-fallthrough |
| Function states its return type | Type annotations | ENFORCED | deno lint explicit-function-return-type |
| Exported function parameters are typed | Type annotations | ENFORCED | explicit-module-boundary-types; strict covers the rest |
| No any | Type annotations | ENFORCED | no-explicit-any (written any only) |
| No non-null ! | Non-null assertions and casts | ENFORCED | no-non-null-assertion |
| const by default, never var | Locals and helpers | ENFORCED | prefer-const, no-var |
| Do not hide undefined, NaN, eval and similar | Locals and helpers | ENFORCED | no-shadow-restricted-names |
| No namespace | Naming | ENFORCED | deno lint no-namespace, in the recommended set |
| ts-comment suppression is described | (a) Enforced by the toolchain | ENFORCED | ban-ts-comment |
| Union switch covers every member | Total dispatch | ENFORCED | The never default through the type checker; switch-exhaustiveness-check on the npm fallback |
| Narrow with instanceof before .message | Error handling | ENFORCED | strict: error is unknown in a catch |
| const and let have a type | Type annotations | LINTER | typescript-eslint typedef with variableDeclaration, which the standard rejects because it is deprecated; a tree check is the lasting form |
| any never flows onward from JSON.parse and similar | Type annotations | LINTER | typescript-eslint no-unsafe-assignment, no-unsafe-member-access, no-unsafe-return |
| No as cast | Non-null assertions and casts | LINTER | typescript-eslint consistent-type-assertions with assertionStyle: never, or no-unsafe-type-assertion |
| Every switch has a default | Total dispatch | LINTER | ESLint default-case; requireDefaultForNonUnion is on only in the fallback |
| Union instead of enum | Total dispatch | LINTER | ESLint no-restricted-syntax on TSEnumDeclaration; erasableSyntaxOnly on the fallback |
| Named exports only | Naming | LINTER | eslint-plugin-import no-default-export; ESLint no-restricted-exports |
| Casing, no I prefix | Naming | LINTER | typescript-eslint naming-convention |
| Throw only Error or a subclass | Error handling | LINTER | typescript-eslint only-throw-error |
| Helper never calls exit | Error handling | LINTER | eslint-plugin-n no-process-exit (Node only, also reports main) |
| Exported item has JSDoc with params and returns, no types | Comments and documentation | LINTER | eslint-plugin-jsdoc require-jsdoc, require-param, require-returns, no-types |
| Shadowing of an outer local is deliberate | Locals and helpers | LINTER | typescript-eslint no-shadow, on only in the fallback |
| Destructuring has one type on the pattern | Type annotations | WRITABLE | Pattern declarator with no type. Few false reports |
| catch (error: unknown) is written | Type annotations | WRITABLE | Catch parameter with no type; strict already types it unknown. Few false reports |
| Generics are parameterized, no bare object | Type annotations | WRITABLE | object or Function in a type node; the compiler already rejects a bare Array. Few false reports |
| Allowed ! or as has a reason | Non-null assertions and casts | WRITABLE | Suppression without text after --. Few false reports |
| Inline form uses satisfies or a type argument, not as | Locals and helpers | WRITABLE | as inside an argument. False reports: as const |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names, await results |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, exports |
| Union default assigns never | Total dispatch | WRITABLE | default on a union subject with no never. Needs types. False reports: open subjects |
| Else-if chain ends in else | Total dispatch | WRITABLE | Walk each else-if chain, report no final else. False reports: a chain of effects with a deliberate no-op |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| Loop that pushes is a map or filter | Map, filter, fold | WRITABLE | for-of whose body is a push. False reports: await in sequence, early exit |
| Argument list is one expression | Map, filter, fold | WRITABLE | const array with conditional pushes. False reports: long conditional bodies |
| Type at the binding, not on reduce | Map, filter, fold | WRITABLE | reduce with a type argument. False reports: a call with no binding |
| reduce only when no specific method fits | Map, filter, fold | WRITABLE | reduce with &&, \|\|, concat or object spread. False reports: custom combines |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Exported function has a runnable doc example | Tests | WRITABLE | Export with no ts code block. False reports: functions with effects |
| Suppression is for one line and has a reason | (a) Enforced by the toolchain | WRITABLE | File-wide ignore comments, or no text after --. Few false reports |
| Callback parameter typed where the type is not visible | Type annotations | JUDGMENT | Visible depends on the reader |
| Outside input is validated at the edge | Type annotations | JUDGMENT | What counts as validation |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
