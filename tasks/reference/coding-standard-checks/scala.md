# Scala: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/scala-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout, 100 columns | (a) Enforced by the toolchain | ENFORCED | scalafmt with maxColumn = 100, scala-cli fmt --check |
| Wrapped call: one per line, trailing comma | Wrapped calls | ENFORCED | scalafmt rewrite.trailingCommas.style = multiple |
| Match on a closed type covers every case | Total dispatch | ENFORCED | E029 with -Werror |
| No unchecked type test in a pattern | Type annotations | ENFORCED | E092 with -Werror |
| No unused import, local, private or parameter | (a) Enforced by the toolchain | ENFORCED | -Wunused:all |
| Discarded result is ascribed Unit | Discarding a result | ENFORCED | -Wnonunit-statement |
| Private field or type parameter does not shadow | (a) Enforced by the toolchain | ENFORCED | -Wshadow:all |
| Never null | Error handling | LINTER | scalafix DisableSyntax.noNulls; WartRemover Null |
| No var with while where a method fits | Map, filter, fold | LINTER | scalafix DisableSyntax.noVars; WartRemover Var, While (blanket bans) |
| Public def states its result type | Type annotations | LINTER | scalafix ExplicitResultTypes; WartRemover PublicInference (public members only) |
| Tail recursion or a named scheme | Map, filter, fold | LINTER | WartRemover Recursion reports non-tail recursion |
| val and var have a type | Type annotations | WRITABLE | val or var definition with no type node. False reports: enum cases, given values |
| Private and local def states its result type | Type annotations | WRITABLE | def with no result type. Few false reports |
| Destructuring val is typed as a whole | Type annotations | WRITABLE | Tuple pattern val with no outer type or with typed parts. Few false reports |
| Annotation at the binding, not a type argument | Type annotations | WRITABLE | Untyped val with type arguments in the call. Few false reports |
| No wildcard type argument | Type annotations | WRITABLE | Wildcard in a written type. False reports: Java interop |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, private members used by others |
| Closed match has no case \_ | Total dispatch | WRITABLE | Needs types (SemanticDB) to know the subject is sealed. False reports: from the syntax tree alone, every open match |
| Open match ends in case \_ | Total dispatch | WRITABLE | Match on literals with no wildcard. Few false reports |
| Match made only of guards is an if | Total dispatch | WRITABLE | Every case is a wildcard with a guard. Few false reports |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| foldLeft only when no named reduction fits | Map, filter, fold | WRITABLE | foldLeft with +, \*, &&, \|\|. False reports: custom combines |
| Recursion that could grow the stack has @tailrec | Map, filter, fold | WRITABLE | Self call in tail position without the annotation. False reports: small bounded depth |
| UpperCamelCase types, lowerCamelCase members | Naming | WRITABLE | Regular expression on names. False reports: extractors, Java overrides |
| Constant is UpperCamelCase in an object | Naming | WRITABLE | Object val with a literal value or UPPER_SNAKE name. False reports: configuration values |
| No get or set prefix, no symbolic names | Naming | WRITABLE | Prefix and character test. False reports: Java overrides, DSLs |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Resources use scala.util.Using | Error handling | WRITABLE | Constructor of a known Closeable outside Using. False reports: resources handed to the caller |
| Scaladoc on every public member | Comments and documentation | WRITABLE | Public definition with no doc comment. False reports: overrides, case class fields |
| using directives at the top of the file | Comments and documentation | WRITABLE | Position of //> using lines. Few false reports |
| Suite is <name>.test.scala beside its file | Tests | WRITABLE | Compare file names. False reports: sbt and Mill layouts |
| Cases are one table test, not copies | Tests | WRITABLE | Tests equal apart from literals. False reports: tests that differ in intent |
| format: off only for alignment or generated code | (a) Enforced by the toolchain | WRITABLE | List each marker without a comment. False reports: generated files |
| Lambda parameter typed where the type is not visible | Type annotations | JUDGMENT | Visible depends on the reader |
| Absence is Option, failure is Either or Try, bug is an exception | Error handling | JUDGMENT | Needs the meaning of the failure |
| Java value that may be null is wrapped in Option | Error handling | JUDGMENT | Which calls return null is not in the tree |
| Shadow only for the same kind of value | Locals and helpers | JUDGMENT | Needs meaning; no compiler warning exists |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
