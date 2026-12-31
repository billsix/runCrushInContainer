# Java: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/java-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Layout and wrapped arguments | (a) Enforced by the toolchain | ENFORCED | google-java-format --dry-run --set-exit-if-changed |
| No raw generic type | Type annotations | ENFORCED | javac -Xlint:rawtypes with -Werror |
| Switch expression over sealed type or enum is exhaustive | Total dispatch | ENFORCED | Compiler; Error Prone MissingCasesInEnumSwitch for statements |
| Old-style statement switch becomes an arrow switch | Total dispatch | ENFORCED | Error Prone StatementSwitchToExpressionSwitch |
| Fall through carries a comment | Total dispatch | ENFORCED | javac -Xlint:fallthrough; Error Prone FallThrough |
| instanceof uses a pattern variable | Type annotations | ENFORCED | Error Prone PatternMatchingInstanceof |
| Local does not reuse an enclosing local's name | Locals and helpers | ENFORCED | Compiler |
| Field does not hide a superclass field | Locals and helpers | ENFORCED | Error Prone HidingField |
| No unused local or private method | (a) Enforced by the toolchain | ENFORCED | Error Prone UnusedVariable, UnusedMethod |
| Never ignore a caught exception | Error handling | ENFORCED | Error Prone EmptyCatch |
| Format template used once is inline | Format strings | ENFORCED | Error Prone InlineFormatString |
| @Override always | Naming | ENFORCED | Error Prone MissingOverride |
| Static member qualified with the class name | Naming | ENFORCED | Error Prone StaticQualifiedUsingExpression; javac -Xlint:static |
| Multi-line text is a text block | Comments and documentation | ENFORCED | Error Prone StringConcatToTextBlock, on by default |
| assertEquals(expected, actual) order | Tests | ENFORCED | Error Prone AssertEqualsArgumentOrderChecker, on by default |
| Javadoc starts with a summary fragment | Comments and documentation | ENFORCED | Error Prone MissingSummary, on by default |
| Local is declared with its type, no var | Type annotations | LINTER | PMD UseExplicitTypes (since 7.0), or Checkstyle MatchXpath. The standard says no such rule exists beyond Checkstyle or grep |
| Switch statement has default | Total dispatch | LINTER | Checkstyle MissingSwitchDefault; Error Prone MissingDefault (experimental); PMD NonExhaustiveSwitch |
| No default on a switch that covers a closed type | Total dispatch | LINTER | PMD ExhaustiveSwitchHasDefault |
| Declare at the point of use | Locals and helpers | LINTER | Checkstyle VariableDeclarationUsageDistance; PMD rule of the same name (7.25) |
| One variable per declaration | Locals and helpers | LINTER | Checkstyle MultipleVariableDeclarations |
| Local does not hide a field | Locals and helpers | LINTER | Checkstyle HiddenField |
| Google casing for packages, types, methods, constants, locals | Naming | LINTER | Checkstyle PackageName, TypeName, MethodName, ConstantName, LocalVariableName, ParameterName |
| One top-level class per file | Naming | LINTER | Checkstyle OneTopLevelClass |
| Overloads stay together | Naming | LINTER | Checkstyle OverloadMethodsDeclarationOrder |
| Never throws Exception | Error handling | LINTER | PMD SignatureDeclareThrowsException |
| Resources use try-with-resources | Error handling | LINTER | PMD CloseResource, UseTryWithResources |
| Javadoc on public and protected members | Comments and documentation | LINTER | Checkstyle MissingJavadocMethod, MissingJavadocType |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names. PMD VariableCanBeInlined covers only a value returned or thrown at once |
| Helper with one caller sits directly above it | Locals and helpers | WRITABLE | Count references to each private function in the project, report one caller. False reports: helpers a test calls, dispatch arms, callbacks, public members |
| Captureless lambda local should be a private static method | Locals and helpers | WRITABLE | Lambda bound to a local that reads no outer local. False reports: a lambda passed on more than once |
| Required var has a comment saying why | Type annotations | WRITABLE | var with no comment on or above the line. Few false reports |
| Record pattern components are typed, not var | Type annotations | WRITABLE | var inside a record pattern. Few false reports |
| Class is not named after a java.lang type | Locals and helpers | WRITABLE | Compare class names with the java.lang list. Few false reports |
| Else-if chain ends in else, three or more branches use switch | Total dispatch | WRITABLE | Walk each else-if chain, report no final else. False reports: a chain of effects with a deliberate no-op |
| Closed options are an enum or closed type, not strings | Total dispatch | WRITABLE | Report a value compared with two or more string literals in one switch or chain. False reports: text from outside being parsed once at the edge |
| forEach does not fill a collection | Map, filter, fold | WRITABLE | forEach lambda whose body is add or put. False reports: concurrent collections |
| List built in one expression, not repeated add in ifs | Map, filter, fold | WRITABLE | New list followed by conditional add calls. False reports: long conditional bodies |
| Most specific stream operation before reduce | Map, filter, fold | WRITABLE | reduce or collect with a known body. False reports: custom operators |
| Optional only as a return type | Error handling | WRITABLE | Optional in a field or parameter type. Few false reports |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Suppression has a reason | (a) Enforced by the toolchain | WRITABLE | @SuppressWarnings with no adjacent comment. False reports: reason in the Javadoc |
| Cases are one parameterized test, not copies | Tests | WRITABLE | Test methods with equal trees apart from literals. False reports: short tests that differ in intent |
| Tests sit in the package they test | Tests | WRITABLE | Compare package lines under src/main and src/test. False reports: integration tests |
| Lambda parameters typed where the type is not visible | Type annotations | JUDGMENT | Visible depends on the reader |
| Recoverable failure is checked, bug is unchecked | Error handling | JUDGMENT | Needs the meaning of the failure |
| Test name states the behavior | Tests | JUDGMENT | Needs meaning |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
