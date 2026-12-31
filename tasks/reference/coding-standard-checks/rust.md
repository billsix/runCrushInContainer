# Rust: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/rust-coding-standard.md` on 2026-12-23.
What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Layout is rustfmt's | (a) rustfmt | ENFORCED | cargo fmt --check; imports_granularity and format_macro_matchers are not offered by the installed stable rustfmt 1.11, so those two need nightly |
| rustfmt::skip only for alignment or generated code | (a) rustfmt | WRITABLE | syn: attribute without a comment above; content is meaning |
| Clippy default lints are errors | (a) clippy | ENFORCED | cargo clippy --all-targets -- -D warnings |
| exhaustive_enums is checked | (a) clippy | LINTER | clippy::exhaustive_enums is allow by default (tested), so the gate does not cover it though the standard lists it as covered |
| An allow has a reason and is narrow | (a) clippy | LINTER | clippy::allow_attributes_without_reason (restriction); crate-wide #![allow] needs a text scan |
| Casing of names | (a) compiler | ENFORCED | rustc non_snake_case, non_camel_case_types, non_upper_case_globals |
| Edition and rust-version are pinned | (a) compiler | WRITABLE | Read Cargo.toml; no false reports (clippy::cargo has no rule for it that I know of) |
| Every let has a type | Type annotations | WRITABLE | syn: Local with an identifier pattern and no type; false reports: closures and unnameable types. No lint does it (let_underscore_untyped is only let \_) |
| Closure parameters typed where not obvious | Type annotations | WRITABLE | syn lists untyped closure parameters; obviousness is meaning |
| Annotation on the binding, not turbofish | Type annotations | WRITABLE | syn: let without type whose value ends in a turbofish call; no false reports |
| A destructuring let is annotated | Type annotations | WRITABLE | syn: Local with a tuple pattern and no type; skip let else |
| No _ in a written type | Type annotations | WRITABLE | syn: Type::Infer inside a let type; false reports: unnameable parts |
| Inline a let used once | Locals and helpers 1 | WRITABLE | syn or dylint use count; many false reports: borrows, guards, clones for closures, named data. clippy::let_and_return (on) covers let then return |
| Two uses do not automatically earn a name | Locals and helpers 2 | JUDGMENT | Meaning; clippy::map_unwrap_or and needless match lints cover some fallbacks |
| Declare at the point of use | Locals and helpers 3 | WRITABLE | Statement distance to first use; false reports: values read early on purpose. clippy::needless_late_init covers the split form |
| One-caller helper is nested | Locals and helpers 4 | WRITABLE | syn call graph per module; survey_names_and_scope.py gives textual leads; false reports: callbacks, dispatch arms, tests, doctests |
| A nested fn sits before the statements | Locals and helpers 4 | LINTER | clippy::items_after_statements (pedantic) |
| Never reuse a name for an unrelated value | Locals and helpers 5 | LINTER | clippy::shadow_unrelated (allow by default) |
| Import types and use them unqualified | Imports | WRITABLE | syn: type path of two or more segments; false reports: io::Error, fmt::Result, macros. clippy::absolute_paths covers only long paths |
| Call free functions through their module | Imports | WRITABLE | syn: use of a lowercase item that is then called bare; false reports: macros, own-module functions |
| Import a trait locally | Imports | WRITABLE | Needs resolution of trait methods to see use count; noisy |
| No glob imports | Imports | LINTER | clippy::wildcard_imports and clippy::enum_glob_use (pedantic); super::\* in tests is already exempt |
| One module per use | Imports | LINTER | rustfmt imports_granularity = Module; the standard sets it, but stable rustfmt 1.11 does not offer it, so it needs nightly |
| No prelude module | Imports | WRITABLE | syn: mod or file named prelude; no false reports |
| Small crates, file named after its item | Modules | JUDGMENT | File name against main struct is a lead |
| A non-leaf module holds only mod and pub use | Modules | WRITABLE | syn: file with mod declarations and other items; false reports: small glue, mod tests |
| as\_, to\_ and into\_ match the self type | Naming | ENFORCED | clippy::wrong_self_convention |
| No get\_ prefix on getters | Naming | WRITABLE | syn: fn get_x(&self) with no other argument; false reports: trait methods, lookups |
| Fallible constructor is try_new | Naming | WRITABLE | syn: fn new returning Result or Option; few false reports |
| from_foo has a From or TryFrom impl | Naming | WRITABLE | syn: fn from_x(T) -> Self with no impl From; false reports: constructors with options |
| Extension trait ends in Ext | Naming | WRITABLE | syn: trait with one blanket or foreign impl; false reports: ordinary traits |
| Descriptive lifetime names | Naming | LINTER | clippy::single_char_lifetime_names (restriction); reports the allowed one-letter case too |
| Generic letters hint at the bound, no obscure abbreviations | Naming | JUDGMENT | Meaning |
| Document public items | Documentation | LINTER | rustc missing_docs (suggested for public libraries, not on by default) |
| Document panics and errors | Documentation | LINTER | clippy::missing_panics_doc, clippy::missing_errors_doc (pedantic) |
| Document invariants of an unsafe fn | Documentation | ENFORCED | clippy::missing_safety_doc (on by default, public items) |
| SAFETY comment on every unsafe block and impl | Documentation | LINTER | clippy::undocumented_unsafe_blocks (restriction); almost no false reports |
| Do not restate the code in comments | Documentation | JUDGMENT | Meaning |
| Derive what can be derived | Derives and traits | ENFORCED | clippy::derivable_impls (Default only); other hand-written impls need an AST comparison |
| Implement the standard trait, not an ad hoc method | Derives and traits | ENFORCED | clippy::should_implement_trait, clippy::inherent_to_string |
| Weaker bound unless the stronger is needed | Derives and traits | WRITABLE | Needs type information on use of the bound |
| Derive Clone, Debug, Default, Hash where natural | Derives and traits | WRITABLE | rustc missing_debug_implementations and missing_copy_implementations, clippy::new_without_default (on) cover parts; false reports: resource owners |
| non_exhaustive on public enums and structs across teams | Derives and traits | LINTER | clippy::exhaustive_enums, clippy::exhaustive_structs; team boundary is meaning |
| must_use where ignoring is a bug | Derives and traits | LINTER | clippy::must_use_candidate (pedantic, noisy) |
| const fn only if it stays const | Derives and traits | JUDGMENT | clippy::missing_const_for_fn pushes the other way |
| Do not call hidden items | Derives and traits | JUDGMENT | Needs the dependency's docs attributes |
| Generics over dyn in libraries | Generics | WRITABLE | syn: dyn in a public signature; false reports: heterogeneous collections |
| Borrowed parameter forms | Generics | ENFORCED | clippy::ptr_arg, clippy::borrowed_box |
| Option\<&T>, not &Option<T> | Generics | LINTER | clippy::ref_option (pedantic) |
| impl Into only when justified | Generics | WRITABLE | syn: impl Into parameter in a binary crate; few false reports |
| Trait only for generic use | Generics | JUDGMENT | A trait with one impl is a lead |
| if let for one variant | Matching | ENFORCED | clippy::single_match (on by default); single_match_else and manual_let_else are pedantic |
| Pattern match, not is_some then unwrap | Matching | ENFORCED | clippy::unnecessary_unwrap (on by default) |
| Exhaustive match | Matching | ENFORCED | Compiler error E0004 |
| List variants instead of a wildcard on non_exhaustive | Matching | LINTER | clippy::wildcard_enum_match_arm (restriction); non_exhaustive_omitted_patterns is unstable |
| expect with a reason, not unwrap | Matching | LINTER | clippy::unwrap_used (restriction); set allow-unwrap-in-tests in clippy.toml |
| No chain in a for header | Iterators | WRITABLE | syn: ForLoop expression with two or more method calls; false reports: iter().enumerate() |
| No long combinator chains | Iterators | WRITABLE | syn: method chain depth over a threshold; clippy::type_complexity is unrelated; false reports: builders |
| No for_each | Iterators | LINTER | clippy::needless_for_each (pedantic) |
| Borrow over clone | Ownership and errors | WRITABLE | clippy::redundant_clone (nursery) finds some; needs the borrow checker for the rest |
| Clone of an Rc is explicit | Ownership and errors | LINTER | clippy::clone_on_ref_ptr (restriction); the standard only says such clones are fine |
| Library returns an iterator, not a Vec | Ownership and errors | WRITABLE | syn: public fn returning Vec from collect; false reports: stored results |
| Option, Result or panic by kind of failure | Ownership and errors | JUDGMENT | Meaning; clippy::panic lists the panics |
| thiserror in libraries, anyhow in binaries, not both in an API | Ownership and errors | WRITABLE | Read Cargo.toml and public signatures; few false reports |
| Attach context to errors | Ownership and errors | JUDGMENT | A bare ? is a lead only |
| Avoid unsafe | Unsafe and macros | LINTER | rustc unsafe_code (allow by default) |
| Unsafe is isolated behind a safe abstraction and justified | Unsafe and macros | JUDGMENT | Meaning |
| Ordinary code before macro_rules before proc macros | Unsafe and macros | JUDGMENT | Meaning |
| No code before main | Unsafe and macros | WRITABLE | Look for the ctor crate or #[ctor]; no false reports |
| format! over a chain of + | Miscellaneous | LINTER | clippy::string_add (restriction) |
| Enum over a bool parameter | Miscellaneous | LINTER | clippy::fn_params_excessive_bools (pedantic, default over 3; set max-fn-params-bools) |
| Bare true or false argument has a name comment | Miscellaneous | WRITABLE | syn: bool literal argument without /\* name: \*/; false reports: setters with one argument |
| assert has a message | Miscellaneous | LINTER | clippy::missing_assert_message (restriction) |
| Newtype over alias | Miscellaneous | JUDGMENT | Meaning; type aliases to primitives are leads |
| Named fields over a tuple struct | Miscellaneous | WRITABLE | syn: tuple struct with two or more fields; false reports: small local pairs |
| is_empty beside len | Miscellaneous | ENFORCED | clippy::len_without_is_empty |
| No operator overload for a non-math purpose | Miscellaneous | JUDGMENT | clippy::suspicious_arithmetic_impl sees only odd bodies |
| Do not reach into a poisoned Mutex | Miscellaneous | WRITABLE | syn: into_inner on a lock error; few false reports |
| Doctest over #[test] by default | Cross-links | JUDGMENT | Meaning |
