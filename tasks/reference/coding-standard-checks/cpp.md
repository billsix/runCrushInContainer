# C++: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/cpp-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Layout is clang-format's | (a) clang-format | ENFORCED | clang-format with the fleet .clang-format |
| Numeric tables are fenced, with the reason above the marker | (a) clang-format | WRITABLE | Scan off markers for a comment above; false reports: reason further up |
| nullptr, override, using, = default, emplace, range-for, make_unique, bool literals | (a) clang-tidy | ENFORCED | modernize-use-nullptr, -use-override, -use-using, -use-equals-default, -use-emplace, -loop-convert, -make-unique, -use-bool-literals |
| Pinned standard, warning-clean build | (a) warnings | ENFORCED | -Wall -Wextra -Wpedantic; the pin itself needs a scan of compile_commands.json |
| No -Wno- flag to silence a warning | (a) warnings | WRITABLE | Scan build files; false reports: vendored targets |
| Suppression names its check and gives a reason | (a) suppressions | WRITABLE | Text scan for bare NOLINT; false reports: reason on the line above |
| Spell the type when a primitive or domain type matters | auto | WRITABLE | AST: auto deduced to an arithmetic type from a call; false reports: names that show the type. modernize-use-auto pushes the other way |
| Qualify auto for pointers | auto | ENFORCED | readability-qualified-auto |
| auto from a call returning a reference copies | auto | WRITABLE | AST: plain auto initialized from a reference-returning call with a class type; performance-unnecessary-copy-initialization already covers const uses |
| Range-for over non-trivial elements takes const auto& | auto | ENFORCED | performance-for-range-copy; also gcc -Wrange-loop-construct in -Wall |
| Structured bindings over a map | auto | LINTER | modernize-use-structured-binding (exists; not tried on loops) |
| No auto on a proxy type | auto | WRITABLE | AST: deduced type is vector<bool>::reference or an expression template; proxies need a list |
| Initialize every variable | Initialize | ENFORCED | cppcoreguidelines-init-variables, -pro-type-member-init |
| Initialize with braces | Initialize | WRITABLE | AST: VarDecl init style is = or (); false reports: initializer_list containers, auto |
| const by default for locals | Initialize | LINTER | misc-const-correctness; the standard mentions it but not in the enabled list; it can insert const itself |
| No magic numbers | Initialize | LINTER | readability-magic-numbers; noisy without an ignore list |
| One name per declaration | Initialize | LINTER | readability-isolate-declaration |
| Declare at first use, smallest scope | Initialize | WRITABLE | AST: distance from declaration to first use; cppcheck variableScope covers one case; false reports: RAII objects |
| if with initializer for a lookup used in the branch | Initialize | WRITABLE | AST: iterator from find, tested, used only in the if; few false reports |
| Name length matches scope | Initialize | JUDGMENT | readability-identifier-length is only a floor |
| No top-level const on parameters in declarations | Initialize | LINTER | readability-avoid-const-params-in-decls |
| Pointee const on a read-only pointer parameter | Initialize | LINTER | readability-non-const-parameter; misc-const-correctness with WarnPointersAsPointers |
| Inline a local used once | Locals and helpers 1 | WRITABLE | AST reference count of 1; many false reports: RAII, views into it, saved values, meaningful names |
| Two uses do not automatically earn a name | Locals and helpers 2 | JUDGMENT | Cost and readability |
| One-caller helper sits above its caller, in an anonymous or detail namespace | Locals and helpers 4 | WRITABLE | AST call graph; survey_names_and_scope.py gives textual leads; false reports: callbacks, TEST_CASE callers |
| A non-capturing named lambda should be a function | Locals and helpers 4 | WRITABLE | AST: named lambda with an empty capture and one caller; false reports: short comparators |
| Do not shadow | Locals and helpers 5 | LINTER | -Wshadow; the C++ list names it in prose but does not put it in the flags |
| No naked new or delete | Ownership | LINTER | cppcoreguidelines-owning-memory; noisy where legacy APIs return owned pointers |
| No malloc or free | Ownership | ENFORCED | cppcoreguidelines-no-malloc |
| Prefer a scoped object to a heap one | Ownership | WRITABLE | AST: unique_ptr local never moved, reset or returned, non-polymorphic type; false reports: large objects |
| unique_ptr never moved should be a value or a reference | Ownership | WRITABLE | Same AST query on parameters and members; false reports: optional members |
| shared_ptr only for shared ownership | Ownership | JUDGMENT | Needs the lifetime design; listing every shared_ptr is easy |
| A raw pointer never owns | Ownership | JUDGMENT | owning-memory finds deletes; intent is meaning |
| Never return a pointer to a local | Ownership | ENFORCED | clang-analyzer-core.StackAddressEscape and default -Wreturn-local-addr |
| No dangling view, no use after move, no std::move of const | Ownership | ENFORCED | bugprone-dangling-handle, bugprone-use-after-move, performance-move-const-arg |
| Never return std::move(local) | Ownership | ENFORCED | -Wpessimizing-move in -Wall |
| Plain member instead of a smart pointer member | Smart pointers | JUDGMENT | Leads: unique_ptr member set once in the constructor |
| unique_ptr\<T[]> only for C buffers; unique_ptr with a deleter for C handles | Smart pointers | WRITABLE | AST: member of type FILE\* or a listed handle type; list per project |
| No const unique_ptr& parameter | Smart pointers | WRITABLE | AST: ParmVarDecl type; almost no false reports |
| shared_ptr parameter only when a share is kept | Smart pointers | WRITABLE | AST: shared_ptr parameter never copied or moved in the body; performance-unnecessary-value-param covers by-value copies |
| Ownership transfer goes through the type, not a raw adopting pointer | Smart pointers | WRITABLE | AST: raw pointer parameter put into a unique_ptr; false reports: C API wrappers |
| release() has a comment | Smart pointers | WRITABLE | AST: call to release with no comment on or above the line; few false reports |
| No auto_ptr | Smart pointers | ENFORCED | Removed in C++17, so it does not compile (modernize-replace-auto-ptr converts) |
| Pimpl destructor is defined in the .cpp | Smart pointers | ENFORCED | Compile error otherwise |
| Every stored raw pointer has a comment naming its owner | Stored borrows | WRITABLE | AST: raw pointer member without a comment; checks presence, not truth |
| Deferred destruction or handles when a target can die first | Stored borrows | JUDGMENT | Lifetime design |
| No class named \*Manager | Stored borrows | WRITABLE | AST name check; false reports: existing public names |
| Compose, do not inherit from, a container | Stored borrows | WRITABLE | AST: base class in std container list or a listed container base |
| Do not hand out the owning container | Stored borrows | WRITABLE | AST: method returning a reference to vector\<unique_ptr>; few false reports |
| No pointer into a vector<T> that can grow | Stored borrows | WRITABLE | AST: address of an element stored in a member; false reports: fixed-size vectors |
| In parameters: value when cheap, const& otherwise | Parameters | ENFORCED | performance-unnecessary-value-param for the costly case |
| Do not pass a small trivial type by const& | Parameters | WRITABLE | AST: const& to a trivially copyable type of 16 bytes or less; false reports: templates, callbacks |
| Sink parameter by value then move | Parameters | LINTER | modernize-pass-by-value (constructors only) |
| Forward a forwarding reference | Parameters | LINTER | cppcoreguidelines-missing-std-forward; bugprone-move-forwarding-reference for the std::move mistake |
| Return values, not output parameters | Parameters | WRITABLE | AST: non-const reference or pointer parameter written before it is read; false reports: in-out, callbacks |
| string_view, not const std::string& | Parameters | ENFORCED | modernize-use-string-view is listed, but it changes return types and not parameters, so parameters are uncovered |
| span, not const vector&, and string_view parameters | Parameters | WRITABLE | AST: const vector& or const string& parameter; false reports: callee needs a container or a terminated string |
| Unused parameter is unnamed | Parameters | LINTER | misc-unused-parameters; -Wunused-parameter in -Wextra already warns |
| Default arguments over overloads | Parameters | JUDGMENT | Same-operation test is meaning |
| Function does one thing, about 40 lines | Parameters | LINTER | readability-function-size with LineThreshold 40; a prompt to look, not a defect |
| struct for aggregates, class once an invariant exists | Classes | WRITABLE | AST: class with all public data, or struct with private data; false reports: small helpers |
| Data members are private | Classes | LINTER | misc-non-private-member-variables-in-classes with IgnoreClassesWithAllMemberVariablesBeingPublic |
| In-class member initializers | Classes | LINTER | modernize-use-default-member-init; cppcoreguidelines-prefer-member-initializer |
| explicit on single-argument constructors | Classes | LINTER | google-explicit-constructor |
| Rule of zero or five | Classes | ENFORCED | cppcoreguidelines-special-member-functions |
| Virtual destructor on a polymorphic base, no slicing | Classes | ENFORCED | cppcoreguidelines-virtual-class-destructor, -slicing |
| override on every overrider, no extra virtual | Classes | ENFORCED | modernize-use-override |
| Composition over inheritance, inheritance is is-a | Classes | JUDGMENT | Meaning |
| No protected data members | Classes | LINTER | misc-non-private-member-variables-in-classes with IgnorePublicMemberVariables |
| Do not hide a base virtual by accident | Classes | ENFORCED | -Woverloaded-virtual, on through -Wall in gcc and clang (tested); each finding is a per-method decision |
| Virtual dispatch or variant instead of a type tag | Classes | WRITABLE | AST: several switches on the same enum member; false reports: parsers, protocols |
| No overloaded &&, \|\| or comma | Classes | WRITABLE | AST: FunctionDecl operator kind; no false reports (fuchsia-overloaded-operator bans all) |
| enum class, not enum | Enums and casts | LINTER | cppcoreguidelines-use-enum-class (tested); C headers shared with C++ are false reports |
| Underlying type or values only when needed | Enums and casts | WRITABLE | AST lists explicit ones; reason is meaning. performance-enum-size pushes the other way |
| Switch over enum class lists all members | Enums and casts | ENFORCED | -Wswitch in -Wall |
| No default in an enum class switch unless documented | Enums and casts | LINTER | clang -Wcovered-switch-default (tested): reports a default when all members are listed; a documented default needs a suppression |
| No C-style cast | Enums and casts | ENFORCED | cppcoreguidelines-pro-type-cstyle-cast is partial; google-readability-casting and -Wold-style-cast catch the rest |
| No functional cast on builtins | Enums and casts | LINTER | google-readability-casting (tested: it reported int(2.5)) |
| reinterpret_cast has a comment, const_cast almost never | Enums and casts | WRITABLE | AST plus comment on or above; cppcoreguidelines-pro-type-reinterpret-cast and -const-cast ban them outright |
| No narrowing | Enums and casts | ENFORCED | bugprone-narrowing-conversions |
| No mixed signed and unsigned | Enums and casts | LINTER | -Wsign-conversion; modernize-use-integer-sign-comparison for std::cmp_less. -Wsign-compare is on through -Wall |
| sizeof(x) over sizeof(T), ++i over i++ | Enums and casts | LINTER | cppcheck postfixOperator for class types only; sizeof(T) needs an AST query |
| One error strategy per project | Errors | JUDGMENT | Needs the stated choice |
| Throw by value, catch by const& | Errors | LINTER | misc-throw-by-value-catch-by-reference |
| Nothing escapes a destructor or noexcept function | Errors | ENFORCED | bugprone-exception-escape |
| Move operations are noexcept | Errors | LINTER | performance-noexcept-move-constructor |
| No sentinel return values | Errors | WRITABLE | AST: function returns -1 or an empty string on one path; false reports: C boundary, real values |
| Error codes only at a C or OS boundary | Errors | WRITABLE | AST: std::error_code or errno outside listed files |
| assert is for programming errors, not input | Errors | JUDGMENT | Meaning |
| Do not std::move a forwarding reference | Move and forward | LINTER | bugprone-move-forwarding-reference |
| Do not overload on a forwarding reference | Move and forward | LINTER | bugprone-forwarding-reference-overload (constructors only) |
| emplace_back for constructor arguments | Move and forward | ENFORCED | modernize-use-emplace |
| Spell the capture list, no [=] or [&] | Lambdas | WRITABLE | AST: LambdaExpr capture default; false reports: [&] used and finished locally. cppcoreguidelines-misleading-capture-default-by-value covers only [=] with this |
| Init-capture to move into a closure | Lambdas | JUDGMENT | Technique, not a violation |
| Lambda, not std::bind | Lambdas | LINTER | modernize-avoid-bind |
| std::function only where type erasure is needed | Lambdas | WRITABLE | AST: std::function local never reassigned; false reports: recursive lambdas |
| const member functions | const and noexcept | LINTER | readability-make-member-function-const |
| constexpr where possible | const and noexcept | WRITABLE | AST: const with a constant initializer; false reports: types with no constexpr constructor |
| No #define for constants or functions | const and noexcept | LINTER | cppcoreguidelines-macro-usage, modernize-macro-to-enum |
| #ifdef inside the function body | const and noexcept | WRITABLE | Same definition name in both arms; false reports: differing signatures |
| noexcept on swap, move and leaf functions | const and noexcept | LINTER | cppcoreguidelines-noexcept-swap, -noexcept-move-operations, -noexcept-destructor; leaf functions are uncovered |
| std::format or std::print over printf | Modern C++ | LINTER | modernize-use-std-print, modernize-use-std-format; false reports: translated format strings |
| ranges algorithms over hand loops | Modern C++ | LINTER | modernize-use-ranges (iterator pairs), readability-use-anyofallof |
| \[[nodiscard]\] where the return is the point | Modern C++ | LINTER | modernize-use-nodiscard; marks every const getter, noisy |
| chrono, filesystem, jthread, span over the older forms | Modern C++ | WRITABLE | AST type name list (std::thread, boost::filesystem, integer milliseconds by name); few false reports for the first two |
| Concepts over SFINAE | Modern C++ | LINTER | modernize-use-constraints |
| No rand, endl, C arrays, varargs, goto | Modern C++ | LINTER | cert-msc50-cpp, performance-avoid-endl, cppcoreguidelines-pro-type-vararg, cppcoreguidelines-avoid-goto (C arrays are already on) |
| std::list and volatile are not defaults | Modern C++ | WRITABLE | AST type check; false reports: memory-mapped I/O, measured lists |
| No virtual call in a constructor or destructor | Meyers items | LINTER | clang-analyzer-optin.cplusplus.VirtualCall |
| Initializer list in declaration order | Meyers items | ENFORCED | -Wreorder in -Wall |
| operator= returns \*this and handles self-assignment | Meyers items | LINTER | misc-unconventional-assign-operator, bugprone-unhandled-self-assignment |
| Copy all parts, base included | Meyers items | LINTER | bugprone-copy-constructor-init; members left out of a hand-written copy are uncovered |
| new[] pairs with delete[] | Meyers items | ENFORCED | clang-analyzer (MismatchedDeallocator) and AddressSanitizer |
| Do not return handles to internals | Meyers items | WRITABLE | AST: public method returns a non-const reference or pointer to a private member; false reports: containers, borrows by design |
| Do not redefine a default argument on a virtual | Meyers items | LINTER | google-default-arguments bans defaults on virtuals |
| Do not redefine a non-virtual function | Meyers items | LINTER | bugprone-derived-method-shadowing-base-method |
| Multiple inheritance is rare | Meyers items | LINTER | fuchsia-multiple-inheritance |
| Easy to use correctly, non-member functions, strong guarantee | Meyers items | JUDGMENT | Design |
| Header has a guard and compiles alone | Headers | WRITABLE | Compile each header by itself; text scan for the guard |
| Include what you use | Headers | LINTER | misc-include-cleaner |
| No using namespace in a header | Headers | LINTER | google-global-names-in-headers; google-build-using-namespace for all files |
| No external definitions in a header | Headers | LINTER | misc-definitions-in-headers |
| Anonymous namespace, not static, for file-local functions | Headers | LINTER | misc-use-anonymous-namespace; misc-use-internal-linkage for the ones with neither |
| Casing per project | Naming | LINTER | readability-identifier-naming with CheckOptions |
| Verbs for functions, nouns for values, no abbreviations | Naming | JUDGMENT | Meaning; a word list gives leads |
| Predicates read as questions | Naming | WRITABLE | AST: function returning bool without is, has, should or can; false reports: success flags, overrides |
| Loop variable is not a singularized container name or obj | Naming | WRITABLE | AST: range-for variable equals container minus s; needs a word list and conflicts with natural names |
| An externally defined name wins | Naming | JUDGMENT | Needs the outside party |
| Public headers have doc comments with @param and @return | Comments | WRITABLE | Clang comment AST; clang -Wdocumentation checks the ones that exist |
| Commented-out code is deleted | Comments | WRITABLE | Try to parse comment text as statements; false reports: examples |
| Comments say why, present tense, no orphan word | Comments | JUDGMENT | Orphan-word lines are scannable; the rest is meaning |
| Unit test is a doctest beside the code unless a listed reason applies | Tests | JUDGMENT | Meaning |
| No bare mutex lock() | Concurrency | WRITABLE | AST: member call lock on std::mutex; modernize-use-scoped-lock covers lock_guard to scoped_lock; almost no false reports |
| No data race | Concurrency | ENFORCED | ThreadSanitizer when the gate runs it |
