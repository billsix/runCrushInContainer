# Swift: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/swift-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout, 100 columns | (a) Enforced by the toolchain | ENFORCED | swift format lint --strict |
| Wrapped call: one argument per line | Wrapped calls | ENFORCED | swift-format lineBreakBeforeEachArgument |
| let, var and stored property have a type | Type annotations | ENFORCED | SwiftLint explicit_type_interface, where the project adopts SwiftLint |
| No force unwrap | Optionals | ENFORCED | swift-format NeverForceUnwrap |
| No try! | Optionals | ENFORCED | swift-format NeverUseForceTry; SwiftLint force_try |
| No force cast | Optionals | ENFORCED | SwiftLint force_cast, on by default where SwiftLint is adopted |
| No implicitly unwrapped optional | Optionals | ENFORCED | swift-format NeverUseImplicitlyUnwrappedOptionals |
| let unless reassigned | Locals and helpers | ENFORCED | Compiler warning with -warnings-as-errors |
| Switch is exhaustive | Total dispatch | ENFORCED | Compiler |
| Imported enum uses @unknown default | Total dispatch | ENFORCED | Compiler warning in Swift 6 mode, for non-frozen enums |
| Each bound case variable has its own let | Total dispatch | ENFORCED | swift-format UseLetInEveryBoundCaseVariable |
| No case holding only fallthrough | Total dispatch | ENFORCED | swift-format NoCasesWithOnlyFallthrough |
| for-in, not forEach | Map, filter, fold | ENFORCED | swift-format ReplaceForEachWithForLoop |
| Casing, no k prefix | Naming | ENFORCED | swift-format AlwaysUseLowerCamelCase, TypeNamesShouldBeCapitalized (the k prefix itself is not checked) |
| Identifiers are ASCII | Naming | ENFORCED | swift-format IdentifiersMustBeASCII |
| Names are 3 to 40 characters | Naming | ENFORCED | SwiftLint identifier_name, where adopted |
| Public declaration has a /// comment | Comments and documentation | ENFORCED | swift-format AllPublicDeclarationsHaveDocumentation, UseTripleSlashForDocumentationComments |
| Doc comment lists parameters, returns, throws in form | Comments and documentation | ENFORCED | swift-format ValidateDocumentationComments |
| No block comments | Comments and documentation | ENFORCED | swift-format NoBlockComments |
| No always-true cast in a typed catch | Error handling | ENFORCED | Compiler warning with -warnings-as-errors |
| Shadowing is deliberate | Locals and helpers | LINTER | SwiftLint variable_shadowing, opt-in. The standard says no first-party lint exists, which stays true |
| Early exit with guard | Optionals | LINTER | swift-format UseEarlyExits, off by default |
| Doc comment starts with a one-sentence summary | Comments and documentation | LINTER | swift-format BeginDocumentationCommentWithOneLineSummary, off by default |
| Trailing comma on a stacked collection | Wrapped calls | LINTER | SwiftLint trailing_comma with mandatory_comma (collections only) |
| Specific form before filter or reduce | Map, filter, fold | LINTER | SwiftLint first_where, contains_over_filter_count, reduce_into, flatmap_over_map_reduce |
| if let and guard let carry a type, no shorthand | Type annotations | WRITABLE | Optional binding with no type. SwiftLint shorthand_optional_binding must stay off. Few false reports |
| for variable and tuple binding have a type | Type annotations | WRITABLE | for-in or tuple pattern with no type. False reports: the _ name |
| Closure longer than one line names and types its parameters | Type annotations | WRITABLE | Multi-line closure using $0 or untyped names. False reports: result builders |
| Annotation at the binding, not as T at the end | Type annotations | WRITABLE | Initializer ending in as T. Few false reports |
| Allowed ! or try! has a reason | Optionals | WRITABLE | Suppression line with no text after the rule name. Few false reports |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Helper with one caller is nested in it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, protocol requirements |
| Switch on the project's own enum has no default | Total dispatch | WRITABLE | Needs types to know the enum's module. False reports: from the syntax tree alone, open subjects |
| Decision on one value is a switch, not an if chain | Total dispatch | WRITABLE | Chain comparing one name with constants. False reports: ranges |
| Default on an open type raises, falls back or is commented | Total dispatch | WRITABLE | default holding only break and no comment. Few false reports |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| Argument list built in one expression | Map, filter, fold | WRITABLE | var array with appends under if let. False reports: long conditional bodies |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Helper never calls exit | Error handling | WRITABLE | exit call outside the entry point. Few false reports |
| One test file per source file, thin @main target | Tests | WRITABLE | Compare file names; thin needs reading. False reports: helpers |
| Trailing comma after the last argument of a stacked call | Wrapped calls | WRITABLE | Multi-line argument list with no final comma. False reports: toolchains before 6.1, trailing closures |
| API reads as a phrase; Bool as an assertion; verb and noun twins | Naming | JUDGMENT | Needs English grammar and meaning |
| throws for many causes, Optional for one | Error handling | JUDGMENT | Needs the meaning of the failure |
| fatalError and precondition only for programmer error | Error handling | JUDGMENT | SwiftLint fatal_error_message checks only that a message exists |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
