# Java coding standard (shared, cross-project)

**Reference document** — shared cross-project Java coding standard, the sibling of
`rust-coding-standard.md`, `cpp-coding-standard.md`, `python-coding-standard.md`,
`scala-coding-standard.md` and `kotlin-coding-standard.md`. Read on demand (NOT
auto-loaded), before writing or reviewing Java. Update in place. A project's
`CLAUDE.md`/`README.md` points here and keeps its own repo-specific invariants in its
own additions doc. Portable rules only: this doc names no one project's files. (Written
2026-12-16 — William Emerison Six <billsix@gmail.com> — deduced from the house guides
and the Java example in github.com/billsix/billsEmacsConfigs `java/`, plus the Google
Java Style Guide, google-java-format, Error Prone, the OpenJDK local-variable type
inference style guide and the JUnit docs; sources at the end. Where a rule is drawn from
the Google guide, that guide is the citation. Tool behaviour marked "tested" was run
with OpenJDK 25.0.5 and google-java-format 1.24.0 and 2.0.0 on 2026-12-16.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/java-coding-standard.md` (github.com/billsix/runClaudeInContainer),
> mounted in a Claude Code session at `~/.claude/reference/java-coding-standard.md`.
> Copies in runCrushInContainer (github.com/billsix/runCrushInContainer): its
> `tasks/reference/java-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/java-coding-standard.md` —
> delivered to a Crush session at `~/.config/crush/reference/java-coding-standard.md`.
> Edit the canonical, then re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two** — (a) what **google-java-format, `javac` and Error
Prone enforce**; if the format check passes and the build is clean under
`-Xlint:all -Werror` with Error Prone, these are done, so don't hand-review them; and
(b) the **judgment calls no tool checks**. Modern Java (21+) gives the compiler
exhaustive `switch` over sealed types and enums, so total dispatch moves into tier (a)
where a project targets it.

## (a) Enforced by the toolchain — treat a green format/build as authority

- **google-java-format owns layout** (Google style: 2-space indent, 100 columns). It has
  no configuration by design; don't argue about layout. `make format` runs
  `java -jar google-java-format-<v>-all-deps.jar --replace <files>`; the gate runs
  `--dry-run --set-exit-if-changed <files>`, which lists the files that would change and
  exits 1. Feed it every `.java` file, new ones too
  (`git ls-files -z -co --exclude-standard '*.java' | xargs -0 java -jar … `).
- **Run a google-java-format that supports the JDK it runs on.** 1.24.0 crashes on JDK
  25 (`NoSuchMethodError` in `com.sun.tools.javac.util.Log`, tested); 2.0.0 runs on 25
  and 27. Neither 1.37 nor 2.0 leaves a picocli `@Option(...)` with several elements on
  one line: it stacks the elements, so code that was never run through the formatter
  changes on the first run. 2.0.0 replaced the layout engine and adds a `--cleanup` pass
  (on by default: redundant semicolons, `@Foo()` → `@Foo`, parentheses around a single
  untyped lambda parameter), so upgrading reformats more code than usual: land it as its
  own commit listed in `.git-blame-ignore-revs` (`code-style-conventions.md`).
- **`javac -Xlint:all -Werror`**: every lint category on, and a warning fails the build.
  In Maven, `maven-compiler-plugin` `<compilerArgs>` carries `-Xlint:all` and `-Werror`.
  Disable a category only with the reason beside it (`-Xlint:all,-serial` for a project
  that never serializes). Suppress one site with `@SuppressWarnings("<category>")` and a
  comment.
- **Error Prone** is the bug-pattern catalog. It must run on JDK 21 or newer. In Maven:
  `error_prone_core` in `<annotationProcessorPaths>`, the compiler arguments
  `-XDcompilePolicy=simple`, `--should-stop=ifError=FLOW` and `-Xplugin:ErrorProne`, and
  the `--add-exports`/`--add-opens` lines for `jdk.compiler` in `.mvn/jvm.config` (the
  installation page lists them). Under `-Werror` its on-by-default warnings fail the
  build; those that back this guide: `MissingCasesInEnumSwitch`, `UnusedVariable`,
  `UnusedMethod`, `EmptyCatch`, `HidingField`, `StatementSwitchToExpressionSwitch`,
  `PatternMatchingInstanceof`. Raise an experimental check with
  `-Xplugin:ErrorProne -Xep:<Name>:ERROR`; leave `Varifier` (which suggests `var`) off,
  since it contradicts the annotation rule below. Suppress at the site with
  `@SuppressWarnings("<CheckName>")` and the reason.
- **Install the LTS JDK by name.** On Fedora 45, `java-latest-openjdk-devel` is JDK 27
  (27.0.1), not an LTS; install `java-25-openjdk-devel`, and `maven-openjdk25` so Maven
  runs on the same JDK.
- **With only `error_prone_core` in `<annotationProcessorPaths>`**, `-Xlint:all -Werror`
  raises no `processing` warning; a project that adds a real annotation processor may
  have to exclude that category, with the reason beside it.
- **Pin the language level** (`<maven.compiler.release>`) to an LTS: 21 or 25. Pattern
  matching for `switch` (JEP 441) needs 21; on 17 the exhaustiveness checks below cover
  only `switch` expressions over enums.

## (b) Judgment calls — prose, because no tool checks them

### Type annotations — every local is declared with its type; no `var`

**House rule, deliberately stronger than the OpenJDK guidance.** Since Java 10 `var`
infers a local's type, and the OpenJDK style guide for it accepts `var` where the
initializer makes the type obvious; the Google guide does not address it. The maintainer
overrides that, as in Rust: every binding carries its type so the reviewer reads it at
the binding instead of inferring it (the rule in `rust-coding-standard.md` and
`python-coding-standard.md`, "annotate every binding"). Java can write a type on almost
every binding:

- **Locals use the declared type, never `var`**:
  `List<String> args = new ArrayList<>();`, `Path out = Path.of(name);`. The diamond
  `<>` stays; the type is on the left.
- **Enhanced `for`, `try`-with-resources, `catch` and pattern variables** carry their
  type: `for (Move m : moves)`, `try (BufferedReader r = …)`,
  `if (shape instanceof Circle c)`, and in a record pattern
  `case Point(int x, int y) ->` rather than `case Point(var x, var y) ->`.
- **Lambda parameters: annotate where the type is not visible at a glance**, and then
  all of them, since Java requires all or none: `(String name, Integer count) -> …`.
  Leave a trivial one bare (`x -> x * 2`). A method reference (`String::length`) has no
  parameters to annotate.
- **Where Java requires `var`, use it and say why**: a local holding an anonymous class
  whose added members are used, or an intersection type, has no name to write. These are
  rare; a comment at the site names the reason.
- **Generic types are fully parameterized** (`Map<String, List<Move>>`); `-Xlint:all`
  already rejects a raw type (`rawtypes`).
- **No tool checks this beyond rejecting `var`**: a project may ban `var` with a
  Checkstyle or grep gate; otherwise it is a review rule.

**Scope** (same as every house standard): in a repo the maintainer controls, sweeping a
file to bring it to this rule is welcome; in someone else's repo, apply it to the code
you add and leave the rest of the file alone.

### Locals and helpers — inline what is used once, declare at the point of use

The Java wording of "Names: inline what is used once" in `code-style-conventions.md`;
the reasons are the Python doc's.

1. **A local bound once and used once is inlined**, with a comment above the expression
   naming it. Keep the binding when its value takes several lines, when it is read
   before a later statement changes what it reads, or when its name carries what the
   expression does not (a test's expected value, a step of a method being taught).

2. **Two uses do not automatically earn a name.** "This, or a fallback" is
   `Objects.requireNonNullElse(x, d)`, `Optional.orElse`/`orElseGet` or
   `map.getOrDefault(k, d)`; a cheap expression is repeated.

3. **Declare at the point of use** (Google 4.8.2.2), one variable per declaration
   (4.8.2.1). Compute a value with a conditional or `switch` expression rather than
   declaring it and assigning it in branches.

4. **Java has no local methods**, so a helper with one caller cannot nest. Use, in
   order:

   - **a `private static` method placed directly above its caller** (the rule C uses for
     a `static` helper, `c-coding-standard.md`); an instance method only when it needs
     `this`;
   - **a lambda bound to a typed functional-interface local**
     (`Function<String, Path> resolve = …`) only when it captures the caller's locals,
     as C++ uses a lambda; a lambda cannot call itself, so a recursive helper is a
     method;
   - **a local `record`** (Java 16+) for a group of working values used only in one
     method.

   A helper stays a regular member when a test calls it, when it is public, or when
   several methods use it. Don't extract a helper that only reshapes control flow.

5. **Shadowing does not arise between locals**: Java rejects a local or lambda parameter
   that reuses an enclosing local's name ("variable … is already defined", tested). A
   `private static` helper's parameters reuse the caller's names freely, with no
   shadowing, as in C. A local that hides a field is legal; avoid it outside
   constructors and setters (Checkstyle's `HiddenField` flags it where adopted; Error
   Prone's `HidingField` covers a field that hides a superclass field).

6. **Don't name a class after a `java.lang` type** (`String`, `Record`, `Process`): an
   unqualified use then means the wrong class. No default check catches it.

### Total dispatch — let the compiler check, and write the default it cannot

- **A `switch` over a sealed interface or an enum is a `switch` expression (`->` form)
  that lists every case and has no `default`.** The compiler rejects a missing case
  ("the switch expression does not cover all possible input values", tested), and a
  `default` would hide the next added case from that check (`code-style-conventions.md`,
  "Prefer total dispatch"). A `switch` statement with patterns must be exhaustive too.
- **Any other `switch` has a `default`** (Google 4.8.4.3), which throws, returns a
  documented fallback, or is a commented no-op. Use the `->` form; an old-style group
  that falls through carries a `// fall through` comment (4.8.4.2).
- **Model options as an `enum`, or a `sealed interface` with `record` implementations,
  not strings or `int` constants**, so the compiler can check the dispatch.
- An `if`/`else if` chain over the same value ends in `else`; prefer a `switch` once it
  has three or more branches.

### map, filter, fold — streams over hand loops

Reach for the most specific operation (`recursive-design.md`): `Stream.map`, `filter`,
`flatMap`, `mapMulti`, then the named terminal operations `toList()` (Java 16+), `sum`,
`count`, `anyMatch`, `allMatch`, `findFirst`, `Collectors.joining`/`groupingBy`, and
only then `reduce` or a hand-written `Collector`. An enhanced `for` loop is right for
side effects; don't use `forEach` to fill a collection a `collect` would build. Keep a
chain short, and give an intermediate result a typed local when the chain gets long.
Build a list from fixed and optional parts with `Stream.of(…)` and `Optional.stream()`,
or a loop, not repeated `add` calls in `if`s.

### Format strings — inline a template used once

Write a format template used once inline, as the receiver of `formatted` or the first
argument of `String.format`; a constant holding it trips Error Prone's
`InlineFormatString` under `-Werror`.

### Naming — the Google Java Style Guide

- Packages all lowercase, no underscores; classes `UpperCamelCase` nouns; methods
  `lowerCamelCase` verbs; constants (`static final`, deeply immutable)
  `UPPER_SNAKE_CASE`; locals and parameters `lowerCamelCase`, even when `final`; type
  variables a capital letter, optionally with a digit (`T2`), or a class-style name
  ending in `T` (Google 5.2).
- One top-level class per file; overloads stay together (3.4.2.1); `@Override` always
  (6.1); static members are qualified with the class name (6.3).
- A name dictated from outside (a framework's field or method, an annotation-bound
  option, a serialized field) is matched exactly (`code-style-conventions.md`).

### Wrapped calls stack one argument per line — the formatter does it

google-java-format puts a call's arguments on the same line if they fit, otherwise on
one continuation line, otherwise one per line (tested); it does not bin-pack them over
several lines, except a run of short literals or simple names. That is the house rule
already. Java has no trailing comma in an argument list, so there is nothing to write by
hand, and a hand-stacked call that fits is joined back onto one line.

### Error handling — one strategy per project, stated in its `CLAUDE.md`

- **Absence is `Optional<T>` as a return type**; not for fields or parameters, where a
  nullable value is documented (or annotated with JSpecify `@Nullable`).
- **A recoverable failure is a checked exception or a sealed result type**; a bug or
  broken invariant is an unchecked exception (`IllegalArgumentException`,
  `IllegalStateException`, `Objects.requireNonNull`). Pick one for the project and state
  it in its `CLAUDE.md`; an application that exits on the first error may let exceptions
  reach `main` and catch them once there.
- **Declare the exceptions a method throws, not `throws Exception`.** An override may
  declare fewer than the interface it implements, so `Callable.call()` can be
  `call() throws IOException, InterruptedException`. In a picocli application the
  exceptions reach `main` through `CommandLine.setExecutionExceptionHandler`, which
  prints the message once and returns the exit code.
- **Never ignore a caught exception** (Google 6.2; Error Prone `EmptyCatch`); if nothing
  is to be done, a comment says why. Release resources with try-with-resources.

### Comments and documentation

- Javadoc on every public or protected member that isn't self-explanatory or an override
  (Google 7.3), starting with a summary fragment (7.2), describing what the code does
  now (`code-style-conventions.md`).
- A multi-line string is a text block (`"""`), not a `+` chain.

### Tests — JUnit Jupiter

Java has no first-party doctest (decision 4 of the task that wrote these guides).
Javadoc's `{@snippet}` (Java 18+) displays code but does not run it. Use **JUnit
Jupiter** (JUnit 6, which requires Java 17):

- Tests live in `src/test/java`, in the package of the class they test, so they can
  reach package-private members; Maven Surefire runs them in `mvn test`. Wire that into
  `make test`.
- A table of cases is one `@ParameterizedTest` with `@CsvSource` or `@MethodSource`, not
  copied tests.
- Test names say the behaviour (`wrapsExpressionInStandaloneDocument`), and assertions
  use `assertEquals(expected, actual)` in that order.

## What the billsEmacsConfigs example does today

The example is github.com/billsix/billsEmacsConfigs
`java/src/main/java/texexptopng/Main.java`: Java 25 on `java-25-openjdk-devel`, Maven,
picocli 4.7.7, google-java-format 2.0.0 (pinned and checksummed by
`java/entrypoint/install-google-java-format.sh`), and Error Prone 2.54.0 under
`-Xlint:all -Werror` (its `jdk.compiler` exports in `java/.mvn/jvm.config`).

- **Conforms:** every local has a declared type and there is no `var`; the LaTeX
  document is a text block with `formatted`, inlined; `run` and `call` declare
  `IOException, InterruptedException`, and the execution-exception handler in `main`
  prints a failure once and exits 1; `make check` runs the formatter with
  `--dry-run --set-exit-if-changed`; Maven's downloads are in a committed image layer,
  so a later `mvn` in `make shell` works offline.
- **Still missing:** tests (JUnit Jupiter) and a `make test` target.

## Cross-links

- `rust-coding-standard.md` — the model for "annotate every binding" over the language's
  inference default.
- `scala-coding-standard.md`, `kotlin-coding-standard.md` — the other JVM guides.
- `c-coding-standard.md`, `cpp-coding-standard.md` — where a language without nested
  functions puts a one-caller helper (a `static` function above its caller; a lambda
  only to capture).
- `python-coding-standard.md` — the original "annotate every binding" and locals rules.
- `code-style-conventions.md` — the language-agnostic rules (names and scope, total
  dispatch, externally-defined names, comments describe the present).
- `recursive-design.md` — map, filter and fold as named recursion schemes.
- `doctests-by-default.md` — the doctest rule this guide replaces with JUnit, since Java
  has no doctest.

## Sources

- Google Java Style Guide — google.github.io/styleguide/javaguide.html (section numbers
  cited above).
- google-java-format — github.com/google/google-java-format (README, `--help`, the
  v2.0.0 release notes).
- Error Prone — errorprone.info/docs/installation (JDK 21+, Maven setup) and
  errorprone.info/bugpatterns (check names and default severities).
- OpenJDK, "Local Variable Type Inference: Style Guidelines" —
  openjdk.org/projects/amber/guides/lvti-style-guide.
- JEP 441, Pattern Matching for switch — openjdk.org/jeps/441; JEP 409, Sealed Classes —
  openjdk.org/jeps/409.
- JUnit 6 release notes — docs.junit.org/6.0.0/release-notes/ (Java 17 baseline).
