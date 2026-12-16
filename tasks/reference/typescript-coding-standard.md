# TypeScript coding standard (shared, cross-project)

**Reference document** — shared cross-project TypeScript coding standard, the sibling of
`javascript-coding-standard.md` (whose Deno gate it reuses), `rust-coding-standard.md`
and `python-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing TypeScript**. Update in place. A project's `CLAUDE.md`/`README.md` points here
and keeps its own repo-specific invariants in its own additions doc. Portable rules
only: this doc names no one project's files. (Written 2026-12-16 — William Emerison Six
<billsix@gmail.com> — deduced from the house guides and the billsEmacsConfigs example
(github.com/billsix/billsEmacsConfigs `typescript/`), plus Deno's check/lint/fmt/test
documentation, the typescript-eslint rule documentation, dprint's TypeScript formatter
options, Node's type-stripping documentation and Google's TypeScript style guide;
sources at the end.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/typescript-coding-standard.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/typescript-coding-standard.md`. Copies in runCrushInContainer
> (github.com/billsix/runCrushInContainer): its
> `tasks/reference/typescript-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/typescript-coding-standard.md` —
> delivered to a Crush session at
> `~/.config/crush/reference/typescript-coding-standard.md`. Edit the canonical, then
> re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **the toolchain enforces mechanically** (the
type checker in strict mode, the linter, the formatter), and (b) the **judgment calls no
tool checks**. The difference from the JavaScript guide: in TypeScript the types are
syntax (`const n: number = 0`), not JSDoc comments, so annotate-every-binding is written
inline and the checker reads it directly.

## (a) Enforced by the toolchain — treat a green check, lint and format as authority

### Default: Deno, one binary, no `node_modules`

The gate is the JavaScript guide's ("Default: Deno", and "The `make type-check`
target"), pointed at `.ts` files; read it there rather than here. In short: a pinned
Deno binary baked into the image, and

```sh
deno check src/                 # type-check, strict by default
deno lint src/
deno fmt --check src/
deno test --doc src/            # unit tests and the code blocks in doc comments
```

statuses accumulated (`status=0; cmd || status=1; … exit $status`). TypeScript needs no
`--check-js` and no `checkJs`: Deno type-checks `.ts` files as they are.

- **`deno.json` turns on the strict extras** beyond `strict` (which Deno already sets,
  together with `noImplicitOverride`):

  ```json
  {
    "compilerOptions": {
      "strict": true,
      "noUncheckedIndexedAccess": true,
      "exactOptionalPropertyTypes": true,
      "noImplicitReturns": true,
      "noFallthroughCasesInSwitch": true,
      "noPropertyAccessFromIndexSignature": true
    },
    "lint": {
      "rules": {
        "tags": ["recommended"],
        "include": ["explicit-function-return-type", "explicit-module-boundary-types",
                    "no-non-null-assertion"],
        "exclude": ["no-inferrable-types"]
      }
    },
    "imports": { "commander": "npm:commander@12.1.0" }
  }
  ```

  `noUncheckedIndexedAccess` types `xs[i]` as `T | undefined`, the hole strict mode
  leaves open. `no-inferrable-types` reports `const total: number = 0`, which is the
  house style, so it stays excluded (it is not in Deno's recommended set; the exclude
  guards against a tag that adds it). The recommended set already includes
  `no-explicit-any`, `no-var`, `prefer-const`, `no-fallthrough`, `ban-ts-comment` and
  `no-shadow-restricted-names`.

- **Third-party packages come in as pinned `npm:`/`jsr:` specifiers in `deno.json`**;
  Deno resolves them without a `node_modules` tree and does not run npm lifecycle
  scripts, so the JavaScript guide's supply-chain argument holds unchanged. Commit
  `deno.lock`.

- **`deno run` does not type-check unless asked**; the gate's `deno check` is the check,
  and a `make run` target passes `--check` if it should refuse ill-typed code.

### Fallback: npm + `tsc` + typescript-eslint + prettier (a repo already on npm)

For a project that must stay on Node and npm (a bundler, a published npm package):

- **`tsc --noEmit`** with the same `compilerOptions` in `tsconfig.json`, plus
  `"verbatimModuleSyntax": true`. A Node program that runs `.ts` directly (Node strips
  types without a flag from 22.18 and 23.6) also sets `"erasableSyntaxOnly": true`,
  which rejects `enum`, `namespace` and parameter properties, the syntax Node cannot
  strip.
- **ESLint with typescript-eslint**: `explicit-function-return-type`,
  `explicit-module-boundary-types`, `no-explicit-any`, `no-non-null-assertion`,
  `switch-exhaustiveness-check` (type-aware) with `requireDefaultForNonUnion: true`, and
  `no-shadow`. Not the `typedef` rule: typescript-eslint marks it deprecated, to be
  removed in a future major version.
- **prettier** formats (`prettier --check` in the gate).
- **Install safely:** `npm ci --ignore-scripts` from a committed `package-lock.json`,
  baked into the image (the JavaScript guide, "Fallback (npm)").

Suppress one line with `// @ts-expect-error <reason>` or
`// deno-lint-ignore <rule> -- <reason>` (ESLint:
`// eslint-disable-next-line <rule> -- <reason>`); never a file-wide or project-wide off
switch for one site.

## (b) Judgment calls — prose, because no tool checks them all

### Type annotations — annotate every binding (house style, over inference)

**House rule, deliberately stronger than idiomatic TypeScript.** The Google guide says
to leave out annotations "when types are trivially inferred"; the maintainer overrides
that, as the Rust guide overrides Rust: generated code is reviewed heavily, so every
binding shows its type at the binding. Strict mode enforces only part of it (no implicit
`any`); the lint rules above enforce function returns; the rest is review.

- **`const`/`let`:** `const total: number = 0;`, `const moves: Move[] = [];`,
  `let expression: string | undefined = options.exp;`.
- **Functions:** every parameter and the return type, including `: void`;
  `explicit-function-return-type` checks the return.
- **Destructuring:** one annotation on the whole pattern,
  `const { exp, file }: Options = program.opts<Options>();`,
  `const [low, high]: [number, number] = bounds();`.
- **Arrow functions passed as callbacks:** annotate the parameters when the element type
  is not visible on the same or previous line; a short callback on a typed array may
  stay bare (`names.map((name) => name.length)`).
- **Where the grammar forbids it:** a `for (const x of xs)` loop variable (annotating it
  is error TS2483) and a `catch (error)` binding, which accepts only `unknown` or `any`
  — write `catch (error: unknown)` and narrow. Don't add a second binding just to carry
  a type; annotate the iterable instead.
- **Opaque sources are where it matters most:** `JSON.parse`, `fetch(...).json()`, a DOM
  lookup, a CLI parser's option bag. Give the result a declared type
  (`const opts: Options = program.opts<Options>();`), validate untrusted input at the
  boundary, and never let `any` flow onward.
- **No `any`; `unknown` for "not yet known"**, then narrow. Fully parameterize generics
  (`Map<string, Recipe>`, `Promise<void>`); never a bare `Array` or `object`.
- **Scope:** the whose-repo rule every house guide carries (global `CLAUDE.md`).

### Non-null assertions and casts — claims you justify

`x!` and `x as T` are unchecked (Google: "unsafe"). Narrow with a check or `??` instead;
where an invariant makes the assertion true, write the reason beside it and suppress
`no-non-null-assertion` at that line. The same rule as Swift's `!` and C#'s `!`.

### Locals and helpers — inline what is used once, nest a one-caller helper

The JavaScript guide's section of the same name applies unchanged (snapshot before an
`await`, side-effecting calls stay statements, `const` by default, never `var`, a nested
`function` at the top of its caller or a `const` arrow at the point of use, module level
when exported or imported by a test). The TypeScript differences:

- **The inline form carries its type with `satisfies` or a generic argument, not a JSDoc
  cast:** `render(await invoke<Snapshot>("do_move", { from, to }));`. Avoid `as`, which
  asserts rather than checks.
- **A nested helper's signature is fully typed**, like any function.
- **Shadowing:** Deno's recommended `no-shadow-restricted-names` forbids hiding
  `undefined`, `NaN`, `Infinity`, `arguments` and `eval`; that is the builtin-shadowing
  error here. Hiding an outer local is allowed and, in a nested helper, deliberate (the
  house rule); a project on ESLint's `no-shadow` suppresses it at the site with the
  reason.

### Total dispatch — a checked `never` default

- **Model closed alternatives as a union of string literals or a discriminated union**
  (`type Mode = "exp" | "file"`), not as free strings, and switch on it.

- **Every `switch` has a `default`** (Google requires one). Over a union, the default
  proves exhaustiveness, because adding a member turns it into a type error at every
  switch:

  ```ts
  switch (mode) {
    case "exp":
      return options.exp;
    case "file":
      return readFileSync(options.file, "utf8");
    default: {
      const unreachable: never = mode;
      throw new Error(`unhandled mode ${unreachable}`);
    }
  }
  ```

  Over an open type (`string`, `number`), the default raises, returns a documented
  fallback, or is a commented no-op.

- **`noFallthroughCasesInSwitch`** and lint's `no-fallthrough` cover the other hole.

- **Prefer a union to `enum`.** Deno and Node's type stripping both prefer erasable
  syntax, and Google forbids `const enum`.

### Map, filter, fold — array methods over hand loops

`recursive-design.md`'s rule in TypeScript: `map`, `filter`, `reduce`, with the more
specific forms first — `flatMap`, `some`, `every`, `find`, `findIndex`, `includes`,
`Object.fromEntries`, `join`. Type the result at the binding
(`const sizes: number[] = names.map(…)`), not with a generic argument on `reduce`. A
`for … of` loop stays for I/O per element, `await` in sequence, or an early exit with
state. Build an argument list as one expression (spread conditional arrays:
`...(bg ? ["-bg", bg] : [])`) rather than a `const` array mutated by `push` in three
places.

### Naming

Google's casing: `UpperCamelCase` for classes, interfaces, type aliases, enums and type
parameters; `lowerCamelCase` for variables, parameters, functions, methods and
properties; `CONSTANT_CASE` for module-level constants. No `I` prefix on interfaces.
Named exports only, no default export; no `namespace`. Spell names out
(`spelled-out-names-sweep.md`); an externally-defined name (a JSON field, a CLI flag)
wins (`code-style-conventions.md`).

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Throw only `Error` or a subclass** (Google), never a string.
- **`catch (error: unknown)`** and narrow with `instanceof Error` before reading
  `.message`.
- **A command-line program maps errors to an exit status in one place**: `main` catches,
  prints, and sets `Deno.exitCode`/`process.exitCode`; a helper throws rather than
  calling `exit`. A project that returns result objects instead
  (`{ ok: true, value } | { ok: false, error }`) says so in its `CLAUDE.md` and does not
  also throw across that API.

### Comments and documentation

`/** … */` JSDoc on every exported item: a summary sentence, then `@param name`
descriptions and `@returns`, without types (the signature carries them). `//` for
implementation notes. Comments describe the present code; history goes in the commit
message (global `CLAUDE.md`).

### Tests — doc-comment examples, run by `deno test --doc`

Per decision 4 of the task that wrote these guides, the inline form is a ```` ```ts ````
code block in a JSDoc comment: `deno test --doc` extracts each block, imports the
module's exports into it under their own names, and runs it as a test.

````ts
/**
 * Joins a dvipng flag with its value when the value is present.
 *
 * ```ts
 * import { assertEquals } from "jsr:@std/assert";
 * assertEquals(flag("-bg", "Transparent"), ["-bg", "Transparent"]);
 * assertEquals(flag("-bg", undefined), []);
 * ```
 */
export function flag(name: string, value: string | undefined): string[] {
  return value === undefined ? [] : [name, value];
}
````

A block marked ```` ```ts ignore ```` is skipped. Keep a plain `Deno.test` in a
`*_test.ts` file beside the module for the exceptions `doctests-by-default.md` lists
(fixtures, randomized or tolerance checks, regressions). On the npm fallback there is no
doctest runner; use `node --test` with `*.test.ts` files.

### Wrapped calls — one argument per line, by the formatter

`deno fmt` is built on dprint's TypeScript formatter, whose defaults put each argument
on its own line once an argument list breaks (`arguments.preferHanging: "never"`,
`linePerArgument: true`), and Deno's `trailingCommas` defaults to `always`. So the house
stacking happens mechanically. Prettier, on the fallback, also breaks a call that does
not fit into one argument per line.

## What the billsEmacsConfigs example does today

github.com/billsix/billsEmacsConfigs `typescript/` (input to the follow-on task
`tasks/apply-language-coding-standards.md` there; nothing here edits it):

- **Conforms:** `"strict": true` in `tsconfig.json`; typed `run` signature with a
  `: void` return; one typed local (`expression`); `const` throughout except where
  reassigned; errors reported once per failing tool.
- **Needs changing:**
  - **The toolchain.** npm + `tsc` + prettier through `npx`, with caret ranges and no
    committed lockfile, so each image build may resolve different versions. Two ways to
    reconcile with the house Deno gate:
    - **(preferred) move to Deno:** `deno.json` above with `commander` as a pinned
      `npm:` import, `node:` builtins as they are, `deno check`/`lint`/`fmt`/`test` as
      the gate, `deno run --allow-read --allow-write --allow-run src/main.ts` (or
      `deno compile`) instead of a `tsc` build, and no `node_modules`, `package.json` or
      prettier;
    - **(fallback) stay on Node:** commit `package-lock.json`, install with
      `npm ci --ignore-scripts`, pin exact versions, and add typescript-eslint.
  - `program.opts()` returns an untyped bag, so `opts.exp`, `opts.file` and the rest are
    effectively `any`; declare an `Options` interface and use `program.opts<Options>()`.
  - Untyped locals: `program`, `opts`, `result`, `dvipng`.
  - `expression!` asserts with no comment.
  - The `dvipng` array is mutated by three `push` calls; build it as one expression.
  - The main flow runs at module top level; put it in a `main()` so a test can import
    the module, and keep `process.exit` out of `run`.
  - `format.sh` rewrites but nothing verifies (`--check`), and the Makefile `format`
    target passes `-it` to a batch run.
  - No tests.

## Cross-links

- `javascript-coding-standard.md` — the Deno gate, the `make type-check` target, the npm
  supply-chain rules and the locals-and-helpers section this guide defers to.
- `rust-coding-standard.md` — the model for the annotation rule over inference.
- `csharp-coding-standard.md`, `swift-coding-standard.md`, `python-coding-standard.md`,
  `haskell-coding-standard.md` — siblings.
- `code-style-conventions.md` — total dispatch, names and nesting, externally-defined
  names.
- `recursive-design.md` — map/filter/fold as named recursion schemes.
- `doctests-by-default.md` — the inline-test default and its exceptions.
- `shell-and-gate-scripts.md` — the accumulate-every-status gate shape.

## Sources

- Deno — TypeScript support (strict by default, `noImplicitOverride`, `deno run` does
  not check): https://docs.deno.com/runtime/fundamentals/typescript/
- Deno — `deno.json` reference (`fmt` options and defaults, `lint.rules`
  tags/include/exclude): https://docs.deno.com/runtime/reference/deno_json/
- Deno — `deno fmt`: https://docs.deno.com/runtime/reference/cli/fmt/ ; `deno test`:
  https://docs.deno.com/runtime/reference/cli/test/ ; documentation tests:
  https://docs.deno.com/runtime/test/doc_tests/
- Deno lint rules: https://docs.deno.com/lint/ and
  https://docs.deno.com/lint/rules/no-inferrable-types/
- dprint TypeScript plugin options (`arguments.preferHanging`, `linePerArgument`):
  https://dprint.dev/plugins/typescript/config/
- typescript-eslint `typedef` (deprecated): https://typescript-eslint.io/rules/typedef/
  ; `switch-exhaustiveness-check`:
  https://typescript-eslint.io/rules/switch-exhaustiveness-check/ ; `no-shadow`:
  https://typescript-eslint.io/rules/no-shadow/
- Node.js — running TypeScript natively (type stripping, `erasableSyntaxOnly`):
  https://nodejs.org/en/learn/typescript/run-natively and
  https://nodejs.org/en/blog/release/v22.18.0/
- Google TypeScript Style Guide: https://google.github.io/styleguide/tsguide.html
