# JavaScript: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/javascript-coding-standard.md` on
2026-12-23. What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Types are correct, no implicit any | (a) Deno | ENFORCED | deno check --check-js with strict and noImplicitAny |
| Layout | (a) Deno | ENFORCED | deno fmt --check |
| Built-in lint | (a) Deno | ENFORCED | deno lint, recommended rules |
| A ts-expect-error has a reason | (a) Deno | WRITABLE | Text scan for the comment with nothing after it. deno lint ban-ts-comment is recommended; whether it covers plain .js was not tested |
| ts-expect-error over ts-ignore, no ts-nocheck | (a) Deno | WRITABLE | Text scan; no false reports |
| JSDoc block with a type for every parameter and return | (b) JSDoc types | LINTER | eslint-plugin-jsdoc require-jsdoc, require-param, require-param-type, require-returns, require-returns-type; only in the npm fallback. deno lint has none |
| A sentence on what the function does | (b) JSDoc types | LINTER | eslint-plugin-jsdoc require-description |
| Type every local | (b) JSDoc types | WRITABLE | TypeScript AST: const or let without a leading @type; false reports: the obvious literals the rule leaves alone |
| Type an opaque source (JSON.parse, fetch, invoke, DOM lookup) | (b) JSDoc types | WRITABLE | TypeScript checker API: untyped variable whose initializer type is any. strict accepts an untyped JSON.parse result (tested); almost no false reports |
| Type an empty [] or {} | (b) JSDoc types | ENFORCED | noImplicitAny reports an array whose type never settles; an array filled later is inferred and passes |
| A repeated object shape is a typedef | (b) JSDoc types | WRITABLE | Same inline object type written twice; no false reports of note |
| No bare Array, object or Promise | (b) JSDoc types | ENFORCED | strict reports bare Array and Promise in JSDoc (TS2314, tested with tsc 5); bare object is accepted, so it needs a text scan |
| Inline a const used once | (b) Locals 1 | WRITABLE | AST scope analysis; many false reports: values taken before an await, side effects, named data |
| ?? and ??= for a fallback | (b) Locals 2 | LINTER | ESLint logical-assignment-operators covers ??= only |
| Two uses do not automatically earn a name | (b) Locals 2 | JUDGMENT | Meaning |
| const by default, never var | (b) Locals 3 | ENFORCED | deno lint prefer-const, no-var (both recommended) |
| Declare at the point of use | (b) Locals 3 | WRITABLE | Scope analysis: distance to first use; false reports: values taken before an await |
| One-caller helper is nested | (b) Locals 4 | WRITABLE | Scope analysis; survey_names_and_scope.py gives textual leads; false reports: handlers named in HTML, per-frame callers |
| No function declaration inside a block | (b) Locals 4 | ENFORCED | deno lint no-inner-declarations (recommended) |
| Nested function reads only names bound above it | (b) Locals 4 | LINTER | ESLint no-use-before-define (variables on, functions off); not in deno lint |
| Per-frame helper stays at module level with a reason | (b) Locals 4 | JUDGMENT | Meaning |
| No helper that only reshapes control flow | (b) Locals 4 | JUDGMENT | Meaning |
| Shadow on purpose and verify | (b) Locals 5 | JUDGMENT | ESLint no-shadow lists them; intent is meaning |
| No unused variables | (b) Locals | ENFORCED | deno lint no-unused-vars (recommended) |
| Gate accumulates every step's status | type-check target | WRITABLE | Read the make recipe for cmd \|\| s=1; false reports: single-command targets |
| npm ci --ignore-scripts, never plain npm install | npm fallback | WRITABLE | Scan Dockerfile, Makefile and scripts; false reports: the one-time lock creation |
