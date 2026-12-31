# Nushell: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/nushell-coding-standard.md` on
2026-12-23. What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section | Class | How |
| -- | -- | -- | -- |
| Value matches its annotation, flags and variables exist | (a) Enforced by the toolchain | ENFORCED | nu-check --debug |
| Pipeline matches the declared signature | (a) Enforced by the toolchain | ENFORCED | nu-check --debug |
| No deprecated command | (a) Enforced by the toolchain | LINTER | Parser warns but nu-check does not fail; nu-lint nu_deprecated, filter_to_where |
| Command parameter and flag has a type | Type annotations | LINTER | nu-lint add_type_hints_arguments |
| Command states its input and output | Type annotations | LINTER | nu-lint missing_output_type, missing_in_type |
| mut only when reassigned | Locals and helpers | LINTER | nu-lint unnecessary_mut |
| Helper with one caller | Locals and helpers | LINTER | nu-lint single_call_command (single-line commands only; it suggests inlining, not nesting) |
| If chain on one value is a match | Total dispatch | LINTER | nu-lint if_else_chain_to_match |
| Accumulating loop is a map or filter | Map, filter, fold | LINTER | nu-lint unnecessary_accumulate, for_filter_to_where |
| where, not each with if | Map, filter, fold | LINTER | nu-lint each_if_to_where |
| for when the body only has effects | Map, filter, fold | LINTER | nu-lint each_nothing_to_for_loop |
| Argument list is spread to the command | Map, filter, fold | LINTER | nu-lint spread_list_to_external |
| Commands are kebab-case | Naming | LINTER | nu-lint kebab_case_commands |
| Variables are snake_case | Naming | LINTER | nu-lint snake_case_variables |
| At most two positional parameters | Naming | LINTER | nu-lint max_positional_params |
| Spaces around the pipe, no trailing space, no list commas | Layout | LINTER | nu-lint pipe_spacing, no_trailing_spaces, omit_list_commas |
| Wide pipeline, list or record is stacked | Layout | LINTER | nu-lint reflow_wide_pipelines, reflow_wide_lists, wrap_wide_records |
| Raise with error make, with msg and label | Error handling | LINTER | nu-lint error_make_for_non_fatal, add_label_to_error |
| Only main calls exit | Error handling | LINTER | nu-lint exit_only_in_main |
| Exported command has a help comment | Comments and documentation | LINTER | nu-lint add_doc_comment_exported_fn, main_named_args_docs |
| Fallback uses default | Locals and helpers | LINTER | nu-lint if_null_to_default |
| let, mut and const have a type | Type annotations | WRITABLE | Declaration node with no type. nu-lint has no rule for it. False reports: closures |
| Collection type is parameterized | Type annotations | WRITABLE | Bare list, record or table in a type node. False reports: element type unknown on purpose |
| Local used once is inlined | Locals and helpers | WRITABLE | Count reads of each local in its scope, report exactly one. False reports: multi-line values, effects that must happen at that point, values read before a mutation, test names. nu-lint assign_then_return covers only a value returned at once |
| Declare at the point of use, smallest scope | Locals and helpers | WRITABLE | Compare the declaration with its first use: report when every use is inside one nested block or other statements come between. False reports: snapshots taken before a mutation, values shared by a loop |
| Do not define a command named like a builtin | Shadowing a built-in | WRITABLE | Compare def names with scope commands output. False reports: a deliberate def --wrapped |
| match has a _ arm | Total dispatch | WRITABLE | Match block with no wildcard arm. Few false reports |
| Else-if chain ends in else | Total dispatch | WRITABLE | Walk each else-if chain, report no final else. False reports: a chain of effects with a deliberate no-op |
| reduce closure takes item then acc | Map, filter, fold | WRITABLE | Name of the second closure parameter after reduce. Few false reports |
| Argument list is one pipeline | Map, filter, fold | WRITABLE | mut list with appends in ifs. False reports: long conditional bodies |
| Environment variables are SCREAMING_SNAKE_CASE | Naming | WRITABLE | Assignments to $env fields. False reports: Nushell's own config fields |
| Flag has a long and a short form | Naming | WRITABLE | Flag node with no short part. False reports: letters already taken |
| Names are spelled out in full words | Naming | WRITABLE | Split each declared name into words, report short ones and ones missing from a word list. False reports: domain terms, loop indexes, names fixed outside |
| Wrapped call sits in parentheses, one argument per line | Layout | WRITABLE | Compare argument line numbers. False reports: pipelines inside arguments |
| Empty catch has a comment | Error handling | WRITABLE | Empty catch block without a comment. Few false reports |
| Describe every command, also private ones | Comments and documentation | WRITABLE | def with no comment above. False reports: tiny nested helpers |
| Run-directly file starts with the shebang | Comments and documentation | WRITABLE | Executable bit or def main without line 1 shebang. Few false reports |
| Exported command has @example with --result | Tests | WRITABLE | export def with no such attribute. False reports: commands with effects |
| Flags are validated at the top of main | Total dispatch | JUDGMENT | Which checks count as validation |
| Same name is reused only for the same kind of value | Locals and helpers | JUDGMENT | Needs meaning |
| Two uses do not automatically earn a name; use the language's fallback form | Locals and helpers | JUDGMENT | Whether the name helps is a reading question; the fallback shapes alone could be matched |
| Do not extract a helper that only reshapes control flow | Locals and helpers | JUDGMENT | Needs the purpose of the helper |
| A name fixed outside the code is matched exactly | Naming | JUDGMENT | The source of the name is not in the syntax tree |
| One error strategy per project, stated in its CLAUDE.md | Error handling | JUDGMENT | Project-wide decision; mixed styles in one API need reading |
| Comments describe the present, not the history | Comments and documentation | JUDGMENT | A word list (previously, used to, port of) gives leads only |
