# OCaml: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/ocaml-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout | (a) Enforced by the toolchain | ENFORCED | ocamlformat, dune build @fmt |
| Definition parameters stack when wrapped | Wrapped calls | ENFORCED | ocamlformat break-fun-decl, break-fun-sig = fit-or-vertical |
| Match is exhaustive, no refutable let | Total dispatch | ENFORCED | Warning 8 |
| No wildcard over a variant | Total dispatch | ENFORCED | Warning 4 |
| Record pattern names its fields | (a) Enforced by the toolchain | ENFORCED | Warning 9 |
| No unused variable, value, open or field | (a) Enforced by the toolchain | ENFORCED | Warnings 26, 27, 32, 33, 69 |
| open does not hide a name in use | Locals and helpers | ENFORCED | Warnings 44, 45 |
| Every module has an interface file | Type annotations | ENFORCED | Warning 70 |
| Statement before ; is unit | (a) Enforced by the toolchain | ENFORCED | -strict-sequence |
| Never hide every exception with a wildcard | Error handling | LINTER | zanuda exc_error_swallowing (exact coverage unverified) |
| Hand-written recursion that is a map or fold | Recursion schemes | LINTER | zanuda manual_map, manual_fold |
| Types are snake_case | Naming | LINTER | zanuda camel_cased_types (types only) |
| Top-level let annotates parameters and result | Type annotations | WRITABLE | let_binding with an untyped parameter or no result type. False reports: point-free aliases, () patterns |
| Local let has a type | Type annotations | WRITABLE | Nested let_binding with no constraint. False reports: let () =, binding operators |
| Polymorphic binding uses 'a. or (type a) | Type annotations | WRITABLE | Needs the typed tree (.cmt): a written 'a that was unified. Few false reports |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, functions exported in the .mli |
| Chain on an open value ends in else or a written default | Total dispatch | WRITABLE | Walk each else-if chain, report no final else. False reports: a chain of effects with a deliberate no-op. Without else the type must be unit, so the risk is small |
| Default arm raises, returns a fallback or is commented | Total dispatch | WRITABLE | Wildcard arm that is () with no comment. False reports: comment above the match |
| No List.hd, List.tl, Option.get | Total dispatch | WRITABLE | Match those paths. False reports: after a length check |
| No loop that builds a value in a ref | Recursion schemes | WRITABLE | for or while that assigns an outer ref read afterwards. False reports: input loops |
| fold_left only when no named scheme fits | Recursion schemes | WRITABLE | fold_left body that is cons, &&, \|\|. False reports: custom combines |
| Accumulator is named acc and comes first | Recursion schemes | WRITABLE | Find the variable updated from itself in a loop or fold and check its name. False reports: accumulators named for what they hold, which most standards allow |
| Values and labels are snake_case | Naming | WRITABLE | Regular expression on binding names. False reports: C stub names |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| States are variants, not strings, ints or bools | Naming | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge; the bool half needs meaning |
| Top-level name does not hide a Stdlib value | Naming | WRITABLE | Compare names with the Stdlib value list. False reports: modules meant to be opened, compare and equal in functor arguments |
| Function ending \_opt returns option | Error handling | WRITABLE | Name suffix against the .mli type. Few false reports |
| Channels opened with with_open or protected | Error handling | WRITABLE | open_in or open_out with no Fun.protect around. False reports: channels handed to the caller |
| exit only from the entry point | Error handling | WRITABLE | exit call outside main.ml. Few false reports |
| Doc comment on each .mli value and type | Comments and documentation | WRITABLE | val or type item with no (\*\* \*). Few false reports |
| Warning suppressed at the site with a reason | (a) Enforced by the toolchain | WRITABLE | [@warning] with no comment. False reports: comment on the enclosing item |
| Comment only what the code does not say | Comments and documentation | JUDGMENT | Needs meaning |
| Use the module's own type names | Type annotations | JUDGMENT | Which alias fits needs meaning |
| Default test is an inline expect test | Tests | JUDGMENT | Whether an exception applies |
| Logic lives in a library, main.ml is thin | Tests | JUDGMENT | Thin needs a reading; a line count gives leads |
| Shadow only to give a value its next form | Locals and helpers | JUDGMENT | Needs meaning |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
