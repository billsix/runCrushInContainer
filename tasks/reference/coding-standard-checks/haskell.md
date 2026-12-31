# Haskell: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/haskell-coding-standard.md` on
2026-12-23. What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Signature on every top-level binding | (a) warnings | ENFORCED | -Wmissing-signatures in -Wall, -Werror |
| No unused imports, bindings or matches | (a) warnings | ENFORCED | -Wunused-imports, -Wunused-binds, -Wunused-matches in -Wall |
| default-language is GHC2021 | (a) warnings | WRITABLE | Read the .cabal file; no false reports |
| An hlint ignore gives a reason | (a) hlint | WRITABLE | Text scan of HLINT ignore pragmas |
| Layout | (a) ormolu | ENFORCED | ormolu --mode check, where a project adopts it |
| Type on every do-bind | Type annotations | WRITABLE | .hie checker exists in spimulator (BindingTypes.hs), not in the shared folder; needs promotion. No GHC flag |
| Signature on every let and where binding | Type annotations | WRITABLE | Same .hie checker; -Wmissing-local-signatures covers polymorphic ones only |
| Explicit forall for an outer type variable | Type annotations | ENFORCED | Type error when it matters |
| A local has the concrete type it is used at | Type annotations | WRITABLE | .hie: polymorphic local with one instantiation; false reports: helpers kept general |
| No redundant constraints | Type annotations | LINTER | -Wredundant-constraints (not in -Wall) |
| Pattern signature does not bind a fresh type variable | Type annotations | WRITABLE | GHC AST: type variable in a pattern signature not in scope; almost no false reports |
| String, not [Char]; the module's own synonyms | Type annotations | WRITABLE | Parse signatures for [Char] and for expanded synonyms (needs a project list); hlint did not report [Char] (tested); no false reports for [Char] |
| One let binding per line | Type annotations | WRITABLE | Parse: several bindings on one line; no false reports |
| Generated code follows the rule too | Type annotations | WRITABLE | Run the same checker on generated modules |
| No head, tail, !!, fromJust, read | Totality | LINTER | hlint group partial (off by default; tested: head, fromJust and !! reported) or restricted functions in .hlint.yaml; -Wx-partial covers head and tail |
| Every case is complete | Totality | ENFORCED | -Wincomplete-patterns, -Wincomplete-uni-patterns |
| A wildcard default has a comment | Totality | WRITABLE | GHC AST: case with _ alternative and no comment; false reports: obvious defaults such as _ -> Nothing |
| A guard chain ends in otherwise | Totality | WRITABLE | GHC AST: last guard is not otherwise or True; incomplete guards already warn; false reports: fall-through to the next equation |
| Nested ifs are one guard chain | Totality | WRITABLE | AST: if in the else of an if; almost no false reports |
| Options are data types, not strings or Int codes | Data and names | WRITABLE | AST: case on string literals over a parameter; false reports: parsing input |
| Predicates are is or has | Data and names | WRITABLE | Signature ends in Bool, name lacks the prefix; false reports: operators, local helpers |
| Types and constructors are capitalized, values are not | Data and names | ENFORCED | The compiler; camelCase over snake_case is hlint Use camelCase |
| Descriptive names, external names win | Data and names | JUDGMENT | Meaning |
| Imports are explicit or qualified | Data and names | LINTER | -Wmissing-import-lists (not in -Wall; tested); also reports the project's own open imports |
| Data.Map.Strict | Data and names | LINTER | hlint modules restriction in .hlint.yaml |
| foldl', not foldl | Data and names | LINTER | hlint functions restriction (tested on foldl) |
| Strict fields on long-lived records | Data and names | WRITABLE | AST: field without ! in a listed record; false reports: fields that are lazy on purpose |
| Haddock on every top-level binding and type | Data and names | WRITABLE | haddock prints coverage per module and can name missing items; as a gate it needs a small script |
| An example is typed, and no partial pattern | Runnable examples | WRITABLE | Parse >>> lines: \<- or let without ::; few false reports |
| Examples match the code | Runnable examples | ENFORCED | doctest, in the test gate |
| An example does not depend on another comment | Runnable examples | WRITABLE | doctest fails on it unless run in the same group; already mostly caught |
| No example with changing output | Runnable examples | JUDGMENT | A failing run shows it later |
| Blank comment line after a :} block | Runnable examples | WRITABLE | Text scan; no false reports |
| Build a record by field name | Records | WRITABLE | GHC AST: constructor with named fields applied to positional arguments; false reports: generated tables, one-field newtypes |
| All fields are given | Records | ENFORCED | -Wmissing-fields (default warning) |
| IO-built record uses do-binds and {..}, not \<$> and \<\*> | Records | WRITABLE | AST: record constructor under \<$>; false reports: parsers |
| RecordWildCards is a per-module pragma | Records | WRITABLE | Read the .cabal default-extensions; no false reports |
| Never {..} in a pattern | Records | WRITABLE | AST: wildcard in a pattern; no false reports. -Wunused-record-wildcards and -Wname-shadowing catch only some |
| Inline a binding used once | Locals and helpers 1 | WRITABLE | .hie use count; many false reports: sharing, strictness, guards, named data. hlint covers a redundant let |
| Two uses do not automatically earn a name | Locals and helpers 2 | JUDGMENT | Meaning; hlint suggests fromMaybe and similar |
| Bind in the smallest scope | Locals and helpers 3 | WRITABLE | .hie: where binding used in one branch only; false reports: shared across guards |
| One-caller helper goes in where | Locals and helpers 4 | WRITABLE | .hie call graph; survey_names_and_scope.py gives textual leads; false reports: dispatch handlers, tests, exports |
| A where helper does not take an argument that never changes | Locals and helpers 4 | WRITABLE | AST: recursive call passes the same variable; few false reports |
| Do not shadow | Locals and helpers 5 | ENFORCED | -Wname-shadowing in -Wall |
| No primed copy of the caller's name | Locals and helpers 5 | WRITABLE | Name ends in ' and the base name is in scope; common idiom, so many reports |
| Use a named recursion scheme | Structure | ENFORCED | hlint (Use map, Use foldr, Use sum) as advice, a gate only where wired in |
| IO at the edges | Structure | JUDGMENT | Meaning; the share of IO functions is a lead |
