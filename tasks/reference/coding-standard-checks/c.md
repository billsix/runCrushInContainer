# C: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/c-coding-standard.md` on 2026-12-23. What
the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Layout is clang-format's, one argument per line when wrapped | (a) clang-format | ENFORCED | clang-format with the fleet .clang-format; check with --dry-run -Werror |
| Numeric tables are fenced with clang-format off, reason in a separate comment above | (a) clang-format | WRITABLE | Scan for an off marker with no comment on the line above; false reports: a reason written further up |
| A vendored directory has a .clang-format with DisableFormat: true | (a) clang-format | WRITABLE | File check over a listed set of vendored paths; the list must be kept by hand |
| Bug patterns: narrowing, sizeof misuse, integer division, widening casts, signed char misuse | (a) clang-tidy | ENFORCED | clang-tidy bugprone-\*, on in the standard |
| Leave readability-else-after-return off | (a) clang-tidy | ENFORCED | A setting, not a code rule; holds by config |
| Build warning-clean at the listed warning flags | (a) warnings | ENFORCED | -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Wshadow -Wvla -Wswitch-enum -Wwrite-strings -Wcast-align -Wformat=2 (add -Werror to make it fail) |
| The -std is pinned | (a) warnings | WRITABLE | Check compile_commands.json for -std= on every entry; no real false reports |
| Fix a warning at its source, no -Wno- flag | (a) warnings | WRITABLE | Scan build files for -Wno-; false reports: vendored targets |
| A suppression names its check and gives a reason on the line | (a) suppressions | WRITABLE | Text scan for NOLINT without (check) and trailing text; false reports: reason on the line above |
| Declare at first use, not in a block at the top of the function | Scope and initialization | WRITABLE | Clang AST: DeclStmt without initializer in the function's first statements whose first reference is later; false reports: out-parameters, setjmp locals, use across phases |
| Narrowest scope for a variable | Scope and initialization | ENFORCED | cppcheck variableScope (style is on); catches only variables used in one inner block |
| Loop counter is declared in the for initializer | Scope and initialization | WRITABLE | AST: ForStmt init is an assignment to a local not read after the loop; false reports: counter read after the loop |
| Infinite loop is while (true), not for (;;) | Scope and initialization | WRITABLE | AST: ForStmt with no init, condition or increment; almost no false reports (vendored code only) |
| Initialize at the declaration | Scope and initialization | LINTER | clang-tidy cppcoreguidelines-init-variables; works on C (tested). Reads of uninitialized values are already caught by clang-analyzer-core |
| One declaration per line | Scope and initialization | ENFORCED | clang-tidy readability-isolate-declaration |
| Pointee const on a pointer that is only read | Scope and initialization | ENFORCED | clang-tidy readability-non-const-parameter; cppcheck constParameterPointer and constVariablePointer |
| Top-level const on a local never changed or repointed | Scope and initialization | WRITABLE | misc-const-correctness gave nothing on C (tested); AST: local with no assignment, ++ or & after its initializer; false reports: setjmp locals |
| File-scope table of pointers has both consts | Scope and initialization | WRITABLE | AST: file-scope array whose element type is a non-const pointer; cppcoreguidelines-avoid-non-const-global-variables also hits these with all other globals; false reports: tables filled at run time |
| No top-level const on a parameter in a prototype | Scope and initialization | ENFORCED | clang-tidy readability-avoid-const-params-in-decls (readability family) |
| A phase with its own locals gets a bare block with a comment | Scope and initialization | JUDGMENT | Needs to know what a phase is |
| Inline a local used once | Locals and helpers 1 | WRITABLE | AST: one initializer, one reference, one-line value; false reports are many: saved values, checked results, meaningful names, side effects |
| Two uses do not automatically earn a name | Locals and helpers 2 | JUDGMENT | Needs a view on cost and readability |
| A one-caller helper is static and sits directly above its caller | Locals and helpers 4 | WRITABLE | AST call graph per file; survey_names_and_scope.py gives textual leads only; false reports: callbacks, dispatch handlers, tests |
| No GCC nested functions | Locals and helpers 4 | ENFORCED | -Wpedantic warns; clang rejects |
| No helper that only reshapes control flow | Locals and helpers 4 | JUDGMENT | Needs meaning |
| Do not shadow | Locals and helpers 5 | ENFORCED | -Wshadow |
| Fixed-width types where the width matters | Types | JUDGMENT | Whether width matters is meaning; google-runtime-int (LINTER candidate) reports every short, long and long long |
| size_t for sizes, counts and indices | Types | WRITABLE | AST: signed variable compared with or assigned from sizeof or strlen; -Wsign-conversion already catches most mixing |
| bool, not int flags or #define TRUE | Types | WRITABLE | AST: int function returning only 0 or 1, macro named TRUE or FALSE; false reports: status returns, ABI types |
| No signed overflow or unsigned size underflow | Types | WRITABLE | UBSan signed-integer-overflow at run time (on where the gate runs it); static: size subtraction without a prior comparison, noisy |
| No plain char as a small integer | Types | WRITABLE | AST: arithmetic or integer initializer on plain char; bugprone-signed-char-misuse covers part; false reports: character arithmetic |
| A function returning owned memory says who frees it | Memory | WRITABLE | AST: returns a malloc-derived pointer and its comment has no free or owner word; false reports: wrappers |
| Allocator is \[[nodiscard]\] | Memory | WRITABLE | AST: returns malloc-derived pointer, no attribute (modernize-use-nodiscard is C++ only) |
| Check return values that can fail | Memory | ENFORCED | clang-tidy cert-err33-c; reports snprintf used as a statement too |
| Free once, no use after free | Memory | ENFORCED | clang-analyzer-unix.Malloc and AddressSanitizer |
| Set the pointer to null after free | Memory | WRITABLE | AST: free(p) with no assignment to p next; false reports: p at the end of its scope |
| realloc into a temporary | Memory | ENFORCED | clang-tidy bugprone-suspicious-realloc-usage; cppcheck memleakOnRealloc |
| restrict only where no-alias is real | Memory | JUDGMENT | Needs every caller |
| Flexible array member for header plus payload | Memory | JUDGMENT | Design choice |
| cleanup attribute only where gcc and clang suffice, with a tolerant function | Memory | JUDGMENT | Project portability choice |
| Pass the length beside every array | Arrays | WRITABLE | AST: pointer parameter that is indexed, no integer parameter; false reports: strings, sentinel arrays |
| Use [static N] for a required minimum length | Arrays | WRITABLE | AST: parameter written T a[N] without static; false reports: old headers, size as documentation |
| No stack VLAs | Arrays | ENFORCED | -Wvla |
| No strncpy, strncat, strcpy, strcat, sprintf | Strings | WRITABLE | Name check on CallExpr. clang-analyzer security.insecureAPI.strcpy covers strcpy and strcat; insecureAPI.DeprecatedOrUnsafeBufferHandling also flags snprintf and memcpy, which the standard wants. False reports: fixed-width fields, teaching code |
| Check snprintf for truncation | Strings | ENFORCED | clang-tidy cert-err33-c for the ignored result; the >= size test itself is not checked |
| One name for a buffer's size and its bound | Strings | WRITABLE | AST: snprintf, fgets or memcpy bound is a literal while the destination is a declared array; few false reports. readability-magic-numbers is the noisy version |
| No Annex K \_s functions | Strings | WRITABLE | Name check on calls; false reports: a project's own \_s names |
| No gets | Strings | ENFORCED | Not declared since C11, so C23 will not compile; cppcheck getsCalled |
| One error strategy per project | Error handling | JUDGMENT | Needs the project's stated choice |
| goto cleanup is fine, freeing in reverse order | Error handling | JUDGMENT | Order needs meaning; leaks are clang-analyzer-unix.Malloc |
| Library code does not call exit or abort | Error handling | WRITABLE | AST: exit call outside main or a listed fatal function; false reports: programs with a die function |
| One value with three or more outcomes is a switch | Dispatch | TOOL | c_dispatch_check.py switch-chain; gap: headers and code cut by #if |
| Every switch has a default | Dispatch | TOOL | c_dispatch_check.py no-default; same gaps. gcc and clang -Wswitch-default is an off-the-shelf alternative |
| A fatal default says why it is never reached; a benign one has a comment | Dispatch | WRITABLE | Look for a comment inside the default; can check presence, not content |
| Exhaustive enum switch lists every member | Dispatch | ENFORCED | -Wswitch-enum; no check when the subject is an int |
| Find all values that reach a switch before a fatal default | Dispatch | JUDGMENT | Needs data flow through the whole program |
| A run of exiting ifs is one chain | Dispatch | TOOL | c_dispatch_check.py guard-run; independent guards need a marker comment |
| Every if / else if chain ends in else | Dispatch | TOOL | c_dispatch_check.py no-else; gap: chains in macros of unparsed branches |
| A case that declares a variable has braces | Dispatch | WRITABLE | AST: DeclStmt directly under CaseStmt; almost no false reports |
| Deliberate fall-through is marked | Dispatch | ENFORCED | -Wimplicit-fallthrough |
| Designated initializers for structs | Structs and preprocessor | TOOL | c_designated_init_check.py; gap: code cut by #if |
| Zero-initialize with {} instead of memset | Structs and preprocessor | WRITABLE | AST: memset(&x, 0, sizeof x) after the declaration of x; false reports: re-zeroing in a loop, padding that must be zero |
| Constant is an enum or const, not a macro | Structs and preprocessor | LINTER | clang-tidy modernize-macro-to-enum; works on C (tested), integer constants only |
| static inline function instead of a function-like macro | Structs and preprocessor | WRITABLE | Preprocessor callback listing function-like macros; cppcoreguidelines-macro-usage gave nothing on C (tested); false reports: stringizing, type-generic macros |
| Parenthesize macro parameters and body | Structs and preprocessor | ENFORCED | clang-tidy bugprone-macro-parentheses; missed x\*x in a test, so coverage is partial |
| Macro does not use an argument twice | Structs and preprocessor | WRITABLE | Count parameter tokens in the body; false reports: sizeof and typeof uses (bugprone-macro-repeated-side-effects catches some call sites) |
| #ifdef inside the function body, not around twin functions | Structs and preprocessor | WRITABLE | Token scan: same function name defined in both arms of one conditional; few false reports, signatures that differ |
| \_Generic for type-generic interfaces | Structs and preprocessor | JUDGMENT | Design choice |
| static_assert for compile-time facts | Structs and preprocessor | ENFORCED | clang-tidy misc-static-assert (misc family) |
| nullptr, not NULL or 0 | C23 | LINTER | clang-tidy modernize-use-nullptr; works at -std=c23 (tested) |
| \[[...]\] attributes, not __attribute__ | C23 | WRITABLE | Token scan; false reports: attributes with no standard or gnu:: spelling in place |
| auto only when the type is obvious | C23 | WRITABLE | AST: auto with a call initializer; false reports: names that show the type |
| constexpr and \_BitInt where they fit | C23 | JUDGMENT | Judgment on fit |
| No type punning through a pointer cast | Undefined behavior | ENFORCED | -Wstrict-aliasing in -Wall at -O2, and cppcheck invalidPointerCast; partial |
| Respect alignment | Undefined behavior | ENFORCED | -Wcast-align (on x86 use =strict to see more) and UBSan |
| No other common undefined behavior | Undefined behavior | ENFORCED | UBSan, AddressSanitizer, clang-analyzer |
| Header is self-contained and includes what it uses | Headers | ENFORCED | clang-tidy misc-include-cleaner; compiling each header alone is an easy extra step |
| Header has an include guard | Headers | LINTER | clang-tidy llvm-header-guard (wants LLVM-style names); a two-line text scan is simpler |
| Internal functions and data are static | Headers | ENFORCED | clang-tidy misc-use-internal-linkage; -Wmissing-prototypes finds the functions too |
| Avoid mutable globals | Headers | LINTER | clang-tidy cppcoreguidelines-avoid-non-const-global-variables; works on C (tested), noisy in old code |
| A .c file does one job | Headers | JUDGMENT | Meaning |
| snake_case names, UPPER_SNAKE macros | Naming | LINTER | clang-tidy readability-identifier-naming with CheckOptions; needs per-project options |
| Public names carry a module prefix | Naming | WRITABLE | AST: non-static function without a listed prefix; list per project |
| An externally defined name wins | Naming | JUDGMENT | Needs to know the outside party |
| Comments say why, in the present tense | Naming and comments | JUDGMENT | A scan for previously, used to, no longer gives leads only |
| No data race | Concurrency | ENFORCED | ThreadSanitizer where the gate runs it; not in the C flag list, so confirm per project |
| volatile is not used for threading | Concurrency | WRITABLE | AST: volatile object in a file that includes pthread.h or threads.h; false reports: signal handlers |
