# Haskell coding standard (shared, cross-project)

**Reference document** — shared cross-project Haskell coding standard, the sibling of
`python-coding-standard.md`, `rust-coding-standard.md`, `c-coding-standard.md` and
`cpp-coding-standard.md`. Read on demand (NOT auto-loaded), **before writing or
reviewing Haskell**, including a throwaway `tasks/adhoc/` program or a `tools/` tool.
Update in place. A project's `CLAUDE.md`/`README.md` points here and keeps its own
repo-specific invariants and worked examples in its own additions doc. Portable rules
only. (Written 2026-11-11 — William Emerison Six <billsix@gmail.com> — from what typing
every binding of a 7,600-line GHC program taught: the Haskell engine port of
github.com/billsix/spimulator, `port/haskell/`, the worked example cited below.)

> **Shared across both sandboxes — three byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/haskell-coding-standard.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/haskell-coding-standard.md`. Copies in runCrushInContainer
> (github.com/billsix/runCrushInContainer): its
> `tasks/reference/haskell-coding-standard.md`, and the baked crush-client set
> `client/entrypoint/dotfiles/.config/crush/reference/haskell-coding-standard.md` —
> delivered to a Crush session at
> `~/.config/crush/reference/haskell-coding-standard.md`. Edit the canonical, then
> re-copy it over the other two.

Written for both humans and AI agents: each rule is a statement and a one-line reason.
**The standard is split in two:**

- **(a) What the toolchain enforces mechanically:** GHC's warnings under
  `-Wall -Werror`, plus `hlint` and `ormolu` where a project adopts them. Don't
  hand-review these.
- **(b) The judgment calls those tools cannot check.**

## (a) Enforced by the toolchain — treat a clean `-Wall -Werror` build as authority

- **Build with `-Wall -Werror`**, under GHC's default language (GHC2021 since GHC 9.2).
  Plain `ghc` uses it, but a `.cabal` file's `default-language` overrides it for
  everything that reads the file: cabal, the language server and `ormolu`. So set
  `default-language: GHC2021` there too. Under `Haskell2010` every do-bind signature
  (below) is an "Illegal type signature", because `ScopedTypeVariables` is not in it.
  `-Wall` already gives:
  - a signature on every top-level binding (`-Wmissing-signatures`);
  - unused imports, bindings and matches;
  - incomplete patterns (`-Wincomplete-patterns`, `-Wincomplete-uni-patterns`) and name
    shadowing;
  - the partial-function warning on `head`/`tail` (`-Wx-partial`, GHC 9.8+).
- **`hlint`** (Fedora `hlint`; both sandboxes install it) flags simplifications and
  idioms. Its suggestions are advice, not a gate, unless a project wires `hlint` into
  its gate; then a suppression needs a reason at the site (`{- HLINT ignore "..." -}`).
- **`ormolu`** (Fedora `ormolu`; both sandboxes install it) formats. Adopt it per
  project. Running it over an existing code base is a whole-tree reformat, so make it
  its own commit, like any formatter sweep. Where a project runs it, layout is its call.
  It takes the language from the `.cabal` file, but only for files under its
  `hs-source-dirs`. Under GHC2021 it writes `import X qualified as Y`
  (`ImportQualifiedPost`), so changing a project's `default-language` means a reformat
  commit of every qualified import. Files outside `hs-source-dirs` (a `tools/` program)
  keep `import qualified X as Y`.
- **`doctest`** (Fedora `ghc-doctest-devel`, which holds the executable; `ghc-doctest`
  alone is only its library; both sandboxes install it) runs the examples in Haddock
  comments. Where a project has examples it is a gate, not advice: an example that no
  longer matches the code is a false statement in the documentation. The rules for
  writing them are in (b), "Runnable examples".
- GHC does **not** check local bindings for signatures. `-Wmissing-local-signatures`
  covers only polymorphic ones, and nothing checks do-binds. The rule in (b) needs a
  project checker (below).

## (b) Judgment calls

### Type annotations — annotate every binding

Write the type of **every** named binding, not just the top-level signatures GHC
requires. This is the house rule the Python standard states for Python ("annotate every
binding", William Emerison Six <billsix@gmail.com>, 2026-09-28): the reader should never
have to infer a name's type. Haskell can write a type on almost every binding; GHC2021
includes `ScopedTypeVariables`, so no pragma is needed. Use this form for each kind:

| Binding | Form |
| -- | -- |
| top-level (GHC enforces) | `parse :: String -> Either Error Ast` above it |
| do-bind | `s :: Spim <- newSpim` |
| do-bind, tuple pattern | `(lo, hi) :: (Int, Int) <- getBounds arr`: one signature for the whole pattern |
| do-bind, other patterns | parenthesize: `(Just x :: Maybe Int) <- lookupThing` |
| `let` / `where`, function or value | a signature line above: `closeListing :: IO ()` |
| `let` / `where`, tuple pattern | one signature line per variable, above the binding |

**Exempt by default.** In these cases the type is fixed by something right next to the
binding, so leave it inferred. This is the analog of the Python standard's exemption for
loop and unpack targets. Write the type only where it actually helps a reader. A
project's checker does not ask for these.

- Lambda parameters. The function the lambda is passed to fixes their type.
- Variables bound by a `case` alternative. The constructor fixes their type.
- Variables bound by a function's argument patterns. The function's own signature types
  them.
- Pattern-guard binds, `| Just x <- lookup k m`. The guarded expression fixes the type.
- List-comprehension generators. The list fixes the type.

**Getting the types right:**

- **An outer type variable needs an explicit `forall`.** A local signature that names
  the enclosing function's type variable (`e` in
  `bsearchBy :: (e -> Ordering) -> Array Int e -> Maybe e`) refers to it only when the
  enclosing signature binds it: `bsearchBy :: forall e. ...`. Without the `forall`, the
  local `e` is a fresh variable and GHC reports a rigid-type-variable mismatch.
- **Give a local the concrete type it is used at.** Write a polymorphic signature, with
  all its constraints, only when the binding really is used at several types.
  - GHC generalizes local functions, so a helper used only at `Int` infers as
    `Integral a => a -> a`. `go :: Int -> Int` says what the code does.
  - A local in a do block over an `IOUArray` is in `IO`, not "some `f`".
- **Write a polymorphic signature with all its constraints.** GHC's error ("add (Num a)
  to the context of the type signature for `apply`") names a missing one. Drop the
  redundant ones: `Integral a` already implies `Eq a` and `Num a`.
- **A pattern signature can bind a fresh type variable, silently.** `n :: a <- act`
  compiles with no `a` in scope and means "some type". It says nothing, so write the
  concrete type (`n :: CInt <- act`).
- **Use the module's own vocabulary.** Write `String`, not `[Char]`. Use the project's
  type synonyms where the code uses them (`InstRef`, not `IORef Instruction`). Use the
  qualifier the module imports with (`B.ByteString` under
  `import qualified Data.ByteString.Char8 as B`).
  - Types copied from tools (`.hie` files, ghci, GHC errors) expand synonyms and drop
    qualifiers, so rewrite them before pasting.
  - Expect new imports: a written type can name a type the module never mentioned
    (`Word64`, `IORef`, `CSize`).
- **Split a one-line `let` with several bindings** (`let a = 1; b = 2`) into one binding
  per line, each with its signature, because a signature cannot go between `;`-separated
  bindings on one line.
- **Generated code follows the rule too.** The generator emits the signatures; never
  hand-edit a generated module to add them.

**Enforce it with a checker.** GHC writes each module's identifiers, their binding
kinds, source spans and types to `.hie` files with `-fwrite-ide-info`. A small GHC API
program can read those and list each binding of the required kinds that lacks a type.

- Worked example: github.com/billsix/spimulator `port/haskell/tools/BindingTypes.hs`,
  run by `port/haskell/tests/check-annotations.sh`.
- Type-check with `-fno-code -fwrite-ide-info` into a separate output directory. It is
  quick and never races a concurrent build.
- **Do not trust a `.hie` type as a source signature for a polymorphic binding.** It
  omits class constraints, and it can print two distinct type variables with the same
  name. Use it for monomorphic types; for polymorphic ones, read the code or take GHC's
  own error advice.

### Totality

- **No partial functions where a total one exists.** Use pattern matching,
  `listToMaybe`, `Data.List.NonEmpty` or `maybe`/`either` instead of `head`, `tail`,
  `!!`, `fromJust`, `read`. `-Wx-partial` catches only some of these.
- **Every `case` has a deliberate last branch.** `-Wincomplete-patterns` makes a missing
  constructor an error. Where a wildcard is the default, write it with a comment saying
  why it is safe. A guard chain ends in `otherwise`. This is the Haskell form of "prefer
  total dispatch" (`~/.claude/CLAUDE.md`).
- **Mutually exclusive conditions are one guard chain** (`| a = …`, `| b = …`,
  `| otherwise = …`), not nested `if`s: the reader sees one decision. This mirrors the
  Python standard's `if`/`elif`/`else` rule.

### Data, names and modules

- **Options and states are algebraic data types, not strings or `Int` codes.** Derive
  what the code needs (`Eq`, `Show`, `Enum`, `Bounded`) and `case` on the constructors.
  A mistyped string is a run-time bug; a mistyped constructor does not compile.
- **Naming:** `camelCase` for values and functions, `CapWords` for types and
  constructors. Use `is`/`has` for predicates, and descriptive names except in tight
  scopes (`x`, `xs`, `acc`, `i`). **A name dictated from outside wins**: an FFI binding,
  or a constructor that mirrors another language's identifier so two sources can be read
  side by side (`TOK_ADD_OPCODE`). Say why where the type is defined.
- **Imports are explicit or qualified:** `import Data.Word (Word32)`, or
  `import qualified Data.Map.Strict as Map`. A reader can then find where every name
  comes from, and `-Wall` keeps the lists honest.
- **Strict where state accumulates:** use `Data.Map.Strict`, `foldl'`, and strict fields
  (`!`) on long-lived records and loop state. Lazy accumulation leaks space without any
  warning.
- **Haddock every top-level binding and type:** `-- |` above it, and `-- ^` after a
  constructor or field. Describe what it does now; history goes in the commit message. A
  type's only constructor is described by the type's comment.

### Runnable examples — a `>>>` in a comment is run by `doctest`

A unit test is an example in the Haddock comment of the function it tests, unless one of
the reasons in `~/.claude/reference/doctests-by-default.md` keeps it a plain test.

```haskell
-- | The word at an address, most significant byte first.
--
-- >>> writeWord memory 0x10010000 7
-- >>> readWord memory 0x10010000
-- 7
readWord :: Memory -> Word32 -> IO Int32
```

The same module's setup chunk, with a helper of several lines:

```haskell
-- $setup
-- >>> import Numeric (showHex)
-- >>> :{
-- let hex :: Word32 -> String
--     hex word = showHex word ""
-- :}
--
-- >>> memory :: Memory <- newMemory
```

- **The tool is `doctest`** (github.com/sol/doctest), from the distribution's package.
  It loads the modules in GHCi and types each example in, so it needs no Cabal package,
  an example calls private functions, and what an action prints is part of the expected
  output. `doctest-parallel` and `cabal-docspec` need a Cabal package and see exported
  names only. The comparison, with sources: github.com/billsix/spimulator
  `tasks/reference/haskell-doctests.md`.
- **An example is `>>>` and, under it, exactly what GHCi prints:** the `show` of a
  value, and whatever the action wrote to standard output or standard error. Write
  `<BLANKLINE>` for an empty output line, and `...` for text that varies (alone on a
  line it matches any number of lines). An exception is written as GHCi prints it:
  `*** Exception: ...`.
- **A binding in an example has its type**, as in code:
  `>>> cell :: IORef Int <- newIORef 7`, `>>> let mask = 0xff :: Word32`. A total
  constructor pattern can be bound the same way; a partial one (`Just x <- ...`) is not
  written, in an example or anywhere else.
- **Examples in one comment run in order and share their bindings.** Each comment starts
  again from the module's scope, so no example depends on another comment's.
- **What several comments need goes in the module's `-- $setup` chunk**, after the
  imports: the imports only examples use, a fresh piece of state, a helper. `doctest`
  runs it before each comment's examples, and Haddock does not print it.
- **Several lines go between `:{` and `:}`**, and a blank comment line (`--`) follows
  the block and its output. Without that line the next `>>>` lines are read as the
  block's output.
- **An example gets the module's names, not its `LANGUAGE` pragmas.** It sees every
  top-level name of its module, exported or not, and the module's imports. An extension
  an example needs is turned on in `$setup` with `:seti`
  (`>>> :seti -XRecordWildCards`); a name from elsewhere is imported there, and must
  come from a module that the loaded ones import.
- **Do not write as an example** anything whose output changes from run to run or
  machine to machine (the clock, the environment, a path, an address the allocator
  chose, a number that comes from a generated table: name the constructor instead, or
  match it with `...`), anything that reads standard input (it is the pipe `doctest`
  drives GHCi with), and anything that writes a file into the source tree. An item left
  without an example for such a reason is still tested by something else; say by what in
  the project's docs.
- **A property (`prop>`) needs QuickCheck** in the image. Add it when a project has
  properties worth stating, not for one.
- **Running it on a plain-`ghc` project:** `doctest -isrc src/*.hs`, from the directory
  that holds `src/`, with `HOME` set. It takes GHC's options; it does not need the
  project built and writes nothing into the tree.
- **On a Cabal project:** `cabal build`, then `cabal repl --with-compiler=doctest`,
  which gives `doctest` the package's own flags, extensions and dependencies.
- **The gate** is a script that runs that command and passes its exit status on (1 when
  an example fails), wired into the project's test target. Generated modules get their
  examples from their generator, which computes the expected values from its data.
- Worked example: github.com/billsix/spimulator `port/haskell/`, 1,166 examples in 23
  modules of a plain-`ghc` program, run by `port/haskell/tests/check-examples.sh`.

### Records — build by field name; never `{..}` in a pattern

A constructor applied to positional arguments (`Options env True False False False`)
makes the reader count to find a field, and swapping two fields of the same type still
compiles. Build a record by field name. Choose the form by how its fields are produced
(William Emerison Six <billsix@gmail.com>, 2026-12-08):

| Fields | Form |
| -- | -- |
| pure values | record syntax: `Options {loadHandler = True, dumpAll = False}`; no extension |
| results of IO actions (`IORef`s, arrays) | one do-bind per field, named and typed like it, then `pure Spim {..}` (`RecordWildCards`) |
| some of each | explicit fields beside the wildcard: `Label {labelIdentifier = n, labelName = name, ..}` |

- **Construction is checked.** Under `-Werror`, a field left out of record syntax, or a
  field `{..}` finds no same-named local for, is a `-Wmissing-fields` error. A top-level
  or imported binding does not fill a `{..}` field. So a forgotten or misspelled do-bind
  is a compile error, not an `undefined` field.
- **The do-binds carry the field types.** Annotate every binding (above) then puts each
  field's type on the line that creates it. That is what a `Spim <$> … <*> …` chain
  hides. Build inside a nested `do`, `repl :: Repl <- do { …; pure Repl {..} }`, so the
  field-named binds stay out of the rest of the function.
- **Enable `RecordWildCards` per module**, with a pragma in the modules that use it.
  GHC2021 does not include it. It does include `NamedFieldPuns` (`Opts {verbose}`),
  which lists each field by name.
- **Rule 1 of "Locals and helpers" (below) still holds.** A do-bind that feeds `{..}` is
  a monadic bind, so it stays. Don't give a pure value a `let` just so `{..}` can pick
  it up. Write `field = expr` in the construction: the field name is the name rule 1's
  comment would have given it.
- **Never `{..}` in a pattern; read fields with their accessors** (`upTop segment`). A
  wildcard pattern binds every field of the record:
  - Any local or `where` helper named like one fails `-Wname-shadowing`, even a field
    the function does not use.
  - A wildcard whose fields go unused fails `-Wunused-record-wildcards`.
  - A reader can't see where a name comes from.
- **Shadowing a field selector is silent** once `NamedFieldPuns` or `RecordWildCards` is
  on, which the do-bind form relies on. Inside the nested `do` the selector is out of
  reach. Calling it there is a type error, not a wrong value.
- **Exempt:** a generated table whose rows are one constructor each (an opcode table)
  stays positional, written by its generator. Named fields would multiply every row's
  width with no gain in readability.
- **What the tools report:** `-Wmissing-fields` and the two wildcard warnings above.
  Nothing reports a positional construction, so this is a review rule. A `.hie`-based
  annotation checker (below) sees the do-binds that feed `{..}` like any other.

Worked example: github.com/billsix/spimulator
`tasks/archive/2026/12/08/haskell-port-record-construction-syntax.md` (76-field `Spim`,
`Repl`, `Label` and the pure records of the Haskell port).

### Locals and helpers — inline what is used once; a one-caller helper goes in `where`

The Haskell wording of the five naming and scope rules in `python-coding-standard.md`
("Inline a value used once, and name it in a comment instead of a binding" and "What
earns an extraction"); the language-agnostic summary is `code-style-conventions.md`
("Names: inline what is used once, declare at the point of use, nest and shadow"). The
reasons are the Python doc's; this section says what each rule means in Haskell and
where Haskell differs, which is mainly rule 5. (William Emerison Six
<billsix@gmail.com>, 2026-11-25.)

**1. A `let` or `where` binding used once is inlined**, with a comment above the
expression that names it. This takes precedence over "annotate every binding": don't
keep a single-use binding to give its value a signature; where the type helps the
reader, annotate the expression (`(fromIntegral n :: Word32)`). A pure binding can
always be inlined without changing the result, so the reasons to keep one are about
cost, effects and meaning:

- **Its value takes several lines.** Inlined, a multi-line expression sits inside
  another expression (a three-line conditional among a call's arguments), which is
  harder to read than the name was. Rule 1 is for a value that fits on one source line.
- **It is shared.** A binding outside a lambda or a local function, used once inside it,
  is computed once for all the calls; inlined into the body it is computed on every
  call.
- **It is forced on purpose.** `let !total = …` evaluates at that line; without the
  binding the evaluation moves to wherever the value is demanded, and an accumulation
  can leak.
- **It is a monadic bind.** `x <- action` is a call made for its effect, at that point
  in the sequence. It stays a statement, except where the pipeline form reads plainly
  (`mapM_ putStrLn =<< readLines path`).
- **Several guards read it.** A `where` binding used by more than one guard of an
  equation has more than one use, even though each run reads it once.
- **The name carries information the expression does not:** a test's input, expected
  value or case table; a table of rows; a step of the algorithm that teaching code
  exists to show.

**2. Two uses do not automatically earn a name.** "This value, or a fallback" is
`fromMaybe`, `maybe`, `either` or `Map.findWithDefault`; "use it if present" is a `case`
that binds the name only in the branch that needs it. Repeating an expression costs
nothing in correctness, since it is pure; keep the name when the expression is long or
expensive.

**3. Bind in the smallest scope.** A value one branch needs is a `let` in that branch
(or in that `do` block, on the line before its use), not a `where` over the whole
equation. A `where` is for what several guards share and for helper functions. A
top-level constant stays at the top level when it is costly to build: there it is
evaluated once for the program, and inside a function's `where` it can be rebuilt on
every call.

**4. A helper with one caller goes in that caller's `where`**, not at the top level.

- **Let it read the caller's arguments.** A `where` helper sees them, so drop the
  parameters that were only passed through; this is the worker idiom (`go`), and what
  remains of the signature shows what changes from call to call. It carries its own
  signature like any binding, with `forall` on the caller when the helper's type names
  the caller's type variables (above).
- **It stays at the top level** when it is exported, when a test module imports it, when
  another top-level function also calls it, or when it is the handler for one
  constructor of a dispatch (one function per opcode or command, each called once from
  the `case`): each of those names a phase, and a `where` holding all of them would bury
  the dispatch.
- **Do neither** when the helper would exist only to reshape control flow: a guard
  chain, a `case` or `maybe`/`either` usually removes the need.

**5. Do not shadow.** `-Wall` includes `-Wname-shadowing`, and the build is `-Werror`,
so a `where` helper's parameter cannot repeat a name the caller binds. Rule 5 in Python
hides the caller's binding to show it is out of play; in Haskell, show it by not passing
the value at all (rule 4), and where the helper takes a different value of the same kind
(the rest of a list, the next state), give it a name that says so (`rest`, `next`), not
the caller's name with a prime.

**What the tools report:** `-Wall` gives unused local bindings and name shadowing, and
`hlint` suggests some inlinings (a redundant `let`, an eta reduction). Nothing reports a
single-use binding or a one-caller top-level function, so rules 1 to 4 are review rules.

### Structure

- **Name a recursion scheme rather than hand-writing it.** Use `map`, `filter`, a fold
  (`foldl'` for a strict left fold), `traverse`, `mapM_`, `forM_`. Recurse by hand only
  when none fits, and then follow the data's shape
  (`~/.claude/reference/recursive-design.md`).
- **A `where` helper earns its name** by being used more than once, or by naming a phase
  of the function. That is the same test as the shared "what earns pulling code into its
  own function" rule. A `where` binding used once that only renames an expression is
  inlined, with a comment. The full rules are in "Locals and helpers" above.
- **IO at the edges:** keep pure logic in pure functions and the `IO` in a thin layer
  that calls them. It is easier to test and to read.

## Cross-links

- `~/.claude/reference/python-coding-standard.md`: the annotate-every-binding rule this
  one mirrors, and its exemption for targets that cannot be annotated.
- `~/.claude/reference/recursive-design.md`: recursion schemes.
- `~/.claude/reference/doctests-by-default.md`: when a test is an example in a comment
  and when it stays a plain test; its `## Haskell` section has the wiring.
- github.com/billsix/spimulator `tasks/reference/haskell-doctests.md`: the doctest tools
  compared, with sources, and what was measured of `doctest`.
- github.com/billsix/spimulator
  `tasks/archive/2026/11/11/haskell-port-annotate-every-binding.md`: the typing work
  this doc's rules come from, and the checker.
- github.com/billsix/spimulator
  `tasks/archive/2026/12/08/haskell-port-record-construction-syntax.md`: the records
  rules, with the GHC probes behind them.
