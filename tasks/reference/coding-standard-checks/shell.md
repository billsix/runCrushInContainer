# Shell: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/shell-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Layout, four spaces, options in .editorconfig | (a) shfmt | ENFORCED | shfmt -d; gap: ksh93-only syntax |
| format.sh passes no printer flags | (a) shfmt | WRITABLE | Scan for shfmt -i, -ci, -bn, -sr; no false reports |
| Script passes ShellCheck at style severity | (a) ShellCheck | ENFORCED | shellcheck with the repo .shellcheckrc; gap: zsh |
| .shellcheckrc and .editorconfig exist at the project root | (a) ShellCheck | WRITABLE | File check; no false reports |
| A shellcheck disable has a reason and is per line | (a) ShellCheck | WRITABLE | Text scan of disable= comments; no false reports |
| Script parses | (a) -n | ENFORCED | bash -n, ksh -n, zsh -n |
| Program starts with set -euo pipefail | Strict mode | WRITABLE | Text scan of the first commands; false reports: gate scripts, sourced files |
| -e is not silently off (function in a condition, substitution in arguments) | Strict mode | ENFORCED | ShellCheck SC2310 and SC2311 (check-set-e-suppressed), SC2312 (check-extra-masked-returns) |
| Declare and assign separately when failure matters | Strict mode | ENFORCED | ShellCheck SC2155 |
| inherit_errexit in bash | Strict mode | WRITABLE | Text scan beside set -e; no false reports. ShellCheck SC2311 hints at it |
| \[[ ]\] && cmd is not the last command | Strict mode | WRITABLE | shfmt --to-json AST: last statement of a function or file is an && list; almost no false reports |
| No set -e in a multi-step check script | Strict mode, gate scripts | WRITABLE | AST: set -e in a script named format, lint or check; needs the names listed |
| Every variable is declared before use | Type annotations | WRITABLE | shfmt --to-json AST: assignment with no declare, local, typeset or readonly; false reports: environment variables, sourced settings |
| Declared with the right attribute (-i, -a, -A, -r) | Type annotations | WRITABLE | AST: array or arithmetic value on a plain declaration; few false reports for arrays |
| -i only for computed or validated values | Type annotations | WRITABLE | AST: local -i set from $1 or read; false reports: validated just above |
| Constants are readonly | Type annotations, Program shape | WRITABLE | AST: upper-case name assigned once at top level without readonly; false reports: exported and overridable settings |
| Inline a variable used once | Names and scope 1 | WRITABLE | AST count; survey_names_and_scope.py gives leads for bash; many false reports: status saves, regexps, settings. SC2034 finds unused ones |
| Two uses do not automatically earn a name | Names and scope 2 | JUDGMENT | Meaning |
| Assign at the point of use | Names and scope 3 | WRITABLE | AST: local with no value at the top of a function; false reports: local then checked assignment |
| No function defined inside another | Names and scope 4 | WRITABLE | AST: function declaration under a function body; no false reports |
| One-caller function sits directly above its caller | Names and scope 4 | WRITABLE | Call graph by name; false reports: trap handlers, main's phases |
| Every function variable is local, loop variables too | Names and scope 5 | WRITABLE | AST: assignment, for, read or mapfile target in a function without local; no ShellCheck rule. False reports: globals set on purpose, caught by one marker comment |
| A function does not read its caller's locals | Names and scope 5 | WRITABLE | AST: name read in a function, declared local only elsewhere; few false reports. SC2154 sees names assigned nowhere |
| ksh function with typeset uses the function keyword | Locals and helpers | WRITABLE | AST: name() with typeset inside, ksh shebang; no false reports |
| zsh function that sets options starts with emulate -L zsh | Locals and helpers | WRITABLE | AST: setopt in a function without it; no false reports |
| More than one function means a main called last | Program shape | WRITABLE | AST: function count and last statement; false reports: sourced libraries |
| main is behind a source guard | Program shape | WRITABLE | AST: last statement is a bare main "$@"; no false reports in bash |
| Settings sit in one block at the top | Program shape | WRITABLE | Position of upper-case assignments; false reports: values computed later |
| Past 100 lines or with data logic, use Python | Program shape | WRITABLE | Line count, declare -A, embedded python3 or jq; a prompt, since long glue may stay shell |
| Every case has a \*) arm | Total dispatch | ENFORCED | ShellCheck SC2249 (add-default-case) |
| An if / elif chain ends in else | Total dispatch | WRITABLE | AST: IfClause with elif and no else; no ShellCheck rule (tested); false reports: chains that mean do nothing |
| Flag that takes a value checks $# first | Total dispatch | WRITABLE | AST: $2 read in a flag arm with no $# test; few false reports |
| Transform with a pipeline, not a read loop that pushes | Recursion schemes | JUDGMENT | while read with arr+= is a scannable lead; some loops run commands |
| Recursion or an accumulator means Python | Recursion schemes | JUDGMENT | Self-call is a lead |
| snake_case functions and locals, upper case for constants and exports | Naming | WRITABLE | AST name pattern; false reports: names dictated from outside |
| No function or variable named after a builtin or common command | Naming | WRITABLE | AST: name in compgen -b plus a command list; no ShellCheck rule. False reports: deliberate wrappers that use builtin |
| Errors go to stderr | Errors | WRITABLE | AST: echo just before exit 1 or return 1 with no >&2; almost no false reports. No ShellCheck rule (tested) |
| One error strategy per project | Errors | JUDGMENT | Meaning |
| PIPESTATUS is read immediately | Errors | WRITABLE | AST: statement before the read is not a pipeline; no false reports |
| Quote every expansion | Quoting and arrays | ENFORCED | ShellCheck SC2086, SC2046, SC2068; quote-safe-variables (SC2248) is an optional check for the rest |
| Command line is built in an array, not a string | Quoting and arrays | WRITABLE | AST: unquoted variable in command position that holds spaces; SC2086 and SC2089 catch most |
| No indexed arrays in a script for several shells | Quoting and arrays | WRITABLE | Which shells it serves is not in the file; needs a marker |
| \[[ ]\] over [ ] | Quoting and arrays | ENFORCED | ShellCheck SC2292 (require-double-brackets) |
| A non-obvious function has a header comment | Comments | WRITABLE | Comment presence above long functions; obviousness is meaning |
| Comments describe the present | Comments | JUDGMENT | Meaning |
| One @test per behavior | Tests | JUDGMENT | Meaning |
| Long command wraps one argument per line | Wrapped commands | JUDGMENT | Continuation line holding two flags is a scannable lead; flag and value pairs are normal |
| Gate script accumulates each step's status | Gate scripts: exit status | WRITABLE | AST: several simple commands, no \|\| status=1, no exit $status; needs the gate scripts listed; few false reports |
| Loop in a gate accumulates per iteration | Gate scripts: exit status | WRITABLE | AST: for body command without \|\| status=1; false reports: loops that only collect |
| find \| xargs loses find's status | Gate scripts: exit status | ENFORCED | ShellCheck SC2312 |
