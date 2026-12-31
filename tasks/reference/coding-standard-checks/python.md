# Python: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/python-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| PEP 8 layout, imports sorted, Pyflakes errors | (a) ruff | ENFORCED | ruff E, F, I |
| X \| Y unions, imports not deprecated | (a) ruff | ENFORCED | ruff UP007, UP035. X \| None (UP045) and builtin generics (UP006) are not selected |
| No mutable or call defaults, no unused loop variable | (a) ruff | ENFORCED | ruff B006, B008, B007 |
| Absolute imports, no stray print, no weak random, no shell=True | (a) ruff | ENFORCED | ruff TID252, T201, S311, S602 |
| Casing of names, exceptions end in Error | (a) ruff | ENFORCED | ruff N family, N818 for the suffix |
| is None, isinstance, no bare except | (a) ruff, Idioms | ENFORCED | ruff E711, E712, E721, E722 |
| A file excluded from ruff is excluded from ty too, and the reverse | Excluding a file | WRITABLE | Compare the two lists in pyproject.toml; false reports: a deliberate half exclusion |
| No per-line ignore for a notebook's bare expression | Notebook cells | WRITABLE | Text scan for noqa: B018 or reportUnusedExpression after code; no false reports |
| That rule is not turned off at the top level of the config | Notebook cells | WRITABLE | Read pyrightconfig.json and pyproject.toml; no false reports |
| Line length never shapes the code | Line length | JUDGMENT | Intent |
| Wrapped bracket ends in a trailing comma | Wrapped call | TOOL | add_trailing_commas.py; it edits rather than reports, only brackets with two items on one line, no check mode. ruff COM812 exists but conflicts with the formatter |
| No name shadows a builtin, a parameter or a loop variable | Shadowing | ENFORCED | ruff A001, A002, A005, PLR1704, PLW2901, F402 |
| A noqa names its rule and is still needed | Shadowing, external names | LINTER | ruff PGH004 and RUF100; the written reason needs a text scan |
| Verbs for functions, nouns for values, descriptive names | Naming grammar | JUDGMENT | Meaning |
| Predicates start with is\_, has\_ or should\_ | Naming grammar | WRITABLE | AST: returns bool, name lacks the prefix; false reports: overrides, success flags, can\_ and verbs |
| No type suffix in names (name_list, x_dict) | Naming grammar | WRITABLE | AST name pattern \_list, \_dict, _to_; few false reports |
| A local holding a class is named cls | Naming grammar | WRITABLE | AST: name = type(x) or annotation type[...]; false reports: two classes in one scope |
| Do not use the result of a mutating method | Expressions | ENFORCED | With the binding annotated, ty rejects None for the type; an unannotated r = xs.sort() passed ty, mypy and ruff (tested) |
| A function either does or computes, not both | Expressions | WRITABLE | AST: writes self or a parameter and returns a value; false reports: pop, caches, builders |
| Fold with sum, math.prod, any, all, min, max | Reduce with sum | WRITABLE | AST: loop whose only statement is x += e or x \*= e; ruff SIM110 covers any and all, PLR1730 min and max. False reports: numpy in-place, no identity |
| reduce accumulator is named acc | Reduce with sum | WRITABLE | AST: first parameter of the function given to functools.reduce; no false reports with operator functions skipped |
| Comprehension over an append loop or map with lambda | Idioms | LINTER | ruff PERF401, PERF402, C417, C416 |
| EAFP over LBYL | Idioms | JUDGMENT | Race and cost matter |
| Truthiness for emptiness | Idioms | WRITABLE | AST: len(x) == 0 or > 0 in a test; ruff PLC1802 only sees a bare len(x), PLC1901 (preview) only strings. False reports: numpy arrays |
| enumerate or zip, not range(len(x)) | Idioms | WRITABLE | AST: For or comprehension over range(len()); no ruff rule (SIM113 needs a hand counter, pylint C0200 is not in ruff). False reports: index arithmetic, in-place writes |
| itertools.pairwise | Idioms | LINTER | ruff RUF007 sees only zip(xs, xs[1:]); a carried previous needs an AST rule |
| f-strings | Idioms | LINTER | ruff UP031, UP032 |
| with for resources | Idioms | LINTER | ruff SIM115 (files and a few others) |
| dict.get and setdefault | Idioms | LINTER | ruff SIM401; RUF and PLR have no defaultdict rule |
| Iterable unpacking | Idioms | WRITABLE | AST: x[0] and x[1:] of the same name; ruff RUF005 covers list building only; false reports: numpy |
| pathlib over os.path | Idioms | LINTER | ruff PTH family; path strings passed to C APIs are the noise |
| Keyword arguments at call sites for meaning | Idioms | WRITABLE | AST: two or more bare literals passed by position; ruff FBT003 covers booleans; false reports: math calls |
| Flat over nested | Idioms | LINTER | ruff PLR1702 (preview), SIM102; threshold is a prompt only |
| Consistent returns | Idioms | LINTER | ruff RET502, RET503; RET503 also fires after a never-returning call it cannot see |
| Annotate every parameter and return | Annotations | LINTER | ruff ANN001, ANN002, ANN003, ANN201, ANN202, ANN204 |
| Annotate every local | Annotations | TOOL | check_local_annotations.py; exempts unpack, loop and with targets as the rule does |
| Annotate every module-level binding | Annotations | TOOL | check_local_annotations.py --include-module; off by default |
| Annotate the bindings in doctests | Annotations | WRITABLE | doctest.DocTestParser plus ast on each example; false reports: names declared on their own line above, unpacks |
| Different loops do not reuse a name at different types | Annotations | LINTER | mypy reports the second loop as an assignment error (tested); ty accepts it (tested) |
| Read-only container parameter is Mapping or Sequence | Annotations | WRITABLE | AST: list or dict parameter never mutated in the body; false reports: passed on to a list-taking function |
| Never a bare generic | Parameterize generics | LINTER | mypy --disallow-any-generics (type-arg, tested); pyright reportMissingTypeArgument (from memory). ty and ruff do not report it (tested). Checks annotations only, so isinstance is not a false report |
| Inline a local used once | Inline | WRITABLE | AST: one store, one load, one-line value; many false reports: named test data, saved values, side effects. ruff RET504 covers assign then return |
| No alias for a value that has a canonical name | Inline | JUDGMENT | Meaning; name = Other.attr is a lead |
| Collapse get then fallback | Inline | WRITABLE | AST: getattr or get with None, then x if x is not None else y; almost no false reports |
| Declare at the point of use | Inline | WRITABLE | AST: statements between store and first load over a threshold; false reports: values saved early on purpose |
| One-caller helper is nested | Extraction | TOOL | nest_one_caller.py --dry-run lists them; gap: functions only, no methods, and no failing exit for a gate |
| Extract only for duplication or a named phase | Extraction | JUDGMENT | Meaning |
| Nested function reads only names bound above it | Extraction | WRITABLE | symtable plus line numbers: free name whose binding is later in the parent; false reports: names rebound later. ruff B023 covers loop variables only |
| Shadow on purpose and verify | Extraction | JUDGMENT | Listing shadowed names is easy (pylint W0621); intent is meaning |
| No work at import; main guard | Main guard | WRITABLE | AST: module-level call, loop or with outside the guard; false reports: notebooks, one-shot scripts, registration calls, logging setup |
| __all__ after the docstring, before the imports | __all__ placement | WRITABLE | AST: position of the __all__ assignment against the first import; no false reports, fix is mechanical |
| No orphan word on a comment line | Comments | WRITABLE | tokenize: last line of a comment block has one word; false reports: list items, code samples |
| Comments say why, at the point they apply | Comments | JUDGMENT | Meaning |
| An externally defined name wins | External names | JUDGMENT | Overrides are visible, other dictated names are not |
| Protected terse math names stay | Protected names | JUDGMENT | Needs the list in the project's doc |
| Every match has case \_ | Match | WRITABLE | AST: no irrefutable last case; mypy exhaustive-match reports only unhandled values (tested). False reports: a fully listed enum that the checker proves |
| Every if / elif chain ends in else | Match, Exclusive branches | WRITABLE | AST walk of orelse, the Python twin of c_dispatch_check.py no-else; false reports: chains whose fall-through does nothing on purpose |
| An all-guard match is an if chain | Exclusive branches | WRITABLE | AST: every case is a wildcard with a guard; no false reports |
| Options are enums, not strings | Enums | WRITABLE | AST: parameter compared with string literals, or annotated Literal of strings; false reports: parsed text, library-dictated values |
| A run of exiting guards is one chain | Exclusive branches | WRITABLE | AST: two or more consecutive ifs with no else whose bodies leave; false reports: independent validation checks, more of them than in C |
| RET505 and RET506 stay off | Exclusive branches | ENFORCED | A setting; holds by config |
| Ternary for a two-value choice | Conditionals A | LINTER | ruff SIM108 (assignment only); the return form needs an AST rule |
| Merge identical branches | Conditionals B | LINTER | ruff SIM114 |
| match on structure, literal discriminants, named branch bodies | Conditionals C to E | JUDGMENT | Meaning |
| Modern spellings: X \| None, list[int], PEP 695, StrEnum | Modern Python | LINTER | ruff UP006, UP045, UP046, UP047, UP040, UP042 |
| @override on overriding methods | Modern Python | LINTER | mypy --enable-error-code explicit-override (tested); no ruff rule found |
| Enum values are auto() unless a reason is written | Modern Python | WRITABLE | AST: Enum members numbered 0, 1, 2 with no comment; false reports: reason written elsewhere |
| No logic on an auto() value | Modern Python | WRITABLE | AST: .value on a member of an auto enum; needs the type of the object |
| Parametrize instead of copying a test | Tests | WRITABLE | AST: sibling tests equal after constants are blanked; false reports: worked examples kept apart on purpose |
| No loop over variants inside a test | Tests | WRITABLE | AST: For containing an assert in a test function; false reports: property checks over many samples |
| parametrize has ids | Tests | WRITABLE | AST: decorator call without ids=; false reports: values whose default ids read well |
| Expected value is not recomputed by the same algorithm | Tests | JUDGMENT | Meaning |
| Docstring on every public symbol | Docstrings | LINTER | ruff D101, D102, D103 |
| Google style with Args, Returns, Raises | Docstrings | LINTER | ruff D417 for Args (convention = google); DOC201 and DOC501 for Returns and Raises are preview |
| Example section present | Docstrings | WRITABLE | AST plus docstring parse for Example:; false reports: symbols the book does not render |
| Doctest over pytest by default | Docstrings | JUDGMENT | Meaning |
| Dependencies are pinned exactly | Pin dependencies | WRITABLE | Parse requirements and pyproject for a missing ==; false reports: library ranges |
| pip install in the image uses --force-reinstall and -c constraints.txt | Pin dependencies | WRITABLE | Scan Dockerfile and scripts; false reports: the editable install, commented early installs |
