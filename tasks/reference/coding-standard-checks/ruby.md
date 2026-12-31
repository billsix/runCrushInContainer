# Ruby: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/ruby-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout and line length | (a) Enforced by the toolchain | ENFORCED | RuboCop Layout cops, Layout/LineLength 120 |
| Wrapped call, array or hash: one per line, trailing comma | Wrapped calls | ENFORCED | Layout/FirstMethodArgumentLineBreak, Layout/Multiline*LineBreaks, Style/TrailingCommaIn* |
| case has an else | Total dispatch | ENFORCED | Style/MissingElse with EnforcedStyle: case |
| Empty else has a comment | Total dispatch | ENFORCED | Style/EmptyElse with AllowComments |
| Shadowed outer local is marked | Locals and helpers | ENFORCED | Lint/ShadowingOuterLocalVariable |
| No def inside a def | Locals and helpers | ENFORCED | Lint/NestedMethodDefinition |
| No for loop | Recursion schemes | ENFORCED | Style/For |
| each that pushes into an array is a map | Recursion schemes | ENFORCED | Style/MapIntoArray, on through NewCops: enable |
| Casing of methods, variables, constants, classes, files | Naming | ENFORCED | Naming/MethodName, VariableName, ConstantName, ClassAndModuleCamelCase, FileName |
| raise, not fail | Error handling | ENFORCED | Style/SignalException |
| Never rescue Exception | Error handling | ENFORCED | Lint/RescueException |
| rescue names its class | Error handling | ENFORCED | Style/RescueStandardError |
| frozen_string_literal comment | Program shape | ENFORCED | Style/FrozenStringLiteralComment |
| Class or module has a comment | Comments and documentation | ENFORCED | Style/Documentation |
| Values match their RBS types | Type annotations | ENFORCED | steep check |
| Every method has an RBS signature | Type annotations | ENFORCED | Steep Ruby::UndeclaredMethodDefinition, a warning by default (whether a warning fails the run is unverified) |
| Empty array or hash local is annotated | Type annotations | ENFORCED | Steep Ruby::UnannotatedEmptyCollection, a warning by default (same caveat) |
| Public method has a comment | Comments and documentation | LINTER | Style/DocumentationMethod, off by default |
| Else-if chain ends in else | Total dispatch | LINTER | Style/MissingElse with EnforcedStyle: both (also reports a plain if) |
| External program run with an argument list | Error handling | WRITABLE | system, exec, backtick or Open3 with an interpolated string. False reports: strings that need a shell |
| First assignment of a local has a #: type | Type annotations | WRITABLE | First assignment node with no #: comment on its line. False reports: multi-line values, multiple assignment |
| No bare Array, Hash or untyped in RBS | Type annotations | WRITABLE | Walk the .rbs tree. False reports: real dynamic edges |
| Instance variables and attributes typed in RBS | Type annotations | WRITABLE | Compare @names in the source with the .rbs. Steep reports unknown ones; its severity is unverified |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller sits directly above it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, framework hooks |
| each that adds to a counter is a sum or count | Recursion schemes | WRITABLE | each block with += on an outer local. False reports: blocks with other effects |
| reduce only when no named method fits | Recursion schemes | WRITABLE | reduce with +, max, && or a hash. False reports: custom combines |
| Predicate ends in ?, ! only with a safe twin | Naming | WRITABLE | ! method with no plain twin in the class. False reports: the twin is inherited |
| Local does not hide a method | Naming | WRITABLE | Local names against methods of the class. False reports: equivalent values, which the style allows |
| Method does not hide a Kernel one | Naming | WRITABLE | def names against the Kernel list. False reports: classes with an explicit receiver protocol |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| exit and abort only at the entry point | Error handling | WRITABLE | Calls outside main or the $PROGRAM_NAME guard. Few false reports |
| Script runs main under the $PROGRAM_NAME guard | Program shape | WRITABLE | Top-level call outside the guard. False reports: Rakefile, Gemfile, DSL files |
| Record is Data or Struct, not a symbol hash | Program shape | WRITABLE | Hash literal with fixed symbol keys passed between methods. False reports: keyword options, JSON |
| Suppression has a -- reason | (a) Enforced by the toolchain | WRITABLE | rubocop:disable without a reason. Few false reports |
| One minitest file per source file | Tests | WRITABLE | Compare file names. False reports: helpers |
| Test per behavior, table instead of copies | Tests | WRITABLE | Tests equal apart from literals; the behavior half needs meaning |
| Options are symbols checked once at the edge | Total dispatch | JUDGMENT | Where the edge lies needs meaning |
| Recursion only over bounded structures | Recursion schemes | JUDGMENT | Bounded needs meaning |
| No local added just to carry a type | Type annotations | JUDGMENT | Needs the intent |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
