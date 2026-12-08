# Haskell standard: records built by field name (mirror)

**Done:** 2026-12-08. This mirrors github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/08/haskell-standard-records-by-field-name.md`, the last step of
the spimulator RecordWildCards work that William Emerison Six <billsix@gmail.com> asked
for.

## Outcome

- **Both copies of the standard re-copied.** The new canonical
  `haskell-coding-standard.md` was copied byte-identically over this repo's two copies:
  `tasks/reference/` and the baked client set
  `client/entrypoint/dotfiles/.config/crush/reference/`. The new content:
  - the "Records — build by field name; never `{..}` in a pattern" section;
  - the tier-(a) notes on a `.cabal` `default-language` overriding GHC2021;
  - `ormolu`'s postpositive qualified imports.
- **The client's `CLAUDE.md` names the records rule** in its Haskell summary line.

The rationale and the evidence (GHC probes, the spimulator Haskell port conversion) are
in the runClaudeInContainer record above, and in github.com/billsix/spimulator
`tasks/archive/2026/12/08/haskell-port-record-construction-syntax.md`.

A Crush session sees the new standard after the client image is rebuilt
(`[HOST] make -C client image`), because the reference set is baked into it.
