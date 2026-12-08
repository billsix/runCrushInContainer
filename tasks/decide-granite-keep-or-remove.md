# Decide whether to remove IBM Granite from the model table, now that it cannot serve Crush

**Status:** proposed — needs the maintainer's decision (Open questions)

**Priority:** 4

**Difficulty:** 2

**Created:** 2026-12-08 (William Emerison Six <billsix@gmail.com>)

**Source:** the header finding recorded 2026-12-08 in
`tasks/verify-granite-context-window.md` ("Header finding, 2026-12-08")

## BLUF

IBM Granite 34B Code Instruct (`MODEL=granite`, port 8082) has a learned
position-embedding table of exactly 8,192 positions, and Crush's preloaded context alone
is 30,015 tokens, so Granite cannot answer a Crush request correctly at any context
size. This task decides what to do with it: remove it, keep it for use outside Crush, or
replace it. Done means the decision is recorded here and carried out, and
`tasks/verify-granite-context-window.md` is closed out to match.

## Context

- **The evidence** (read first): `tasks/verify-granite-context-window.md`, section
  "Header finding, 2026-12-08". In short: `general.architecture = starcoder`,
  `starcoder.context_length = 8192`, no RoPE keys, `position_embd.weight` 6144 × 8192;
  llama.cpp `v1.1.0` looks each token's position up in that table
  (`src/models/starcoder.cpp`), so positions from 8,192 on index past its end. Reproduce
  with `python3 tools/gguf_header.py models/granite-34b-code-instruct.Q4_K_M.gguf` in
  `server/` (the tool and the KV method:
  `tasks/reference/llama-server-memory-and-flags.md`). The 30,015 figure is from
  `python3 tools/measure_context.py` (2026-12-08). What a Mac run actually shows
  (garbage output or an error) is not verified; the structural limit does not depend on
  it.
- **Why Granite is in the table:** `server/Makefile`'s model comment calls it "the US
  coder that makes the MODEL_COUNTRIES=US default useful beyond the two general models".
  With `MODEL_COUNTRIES=US` (the default), `make pull` downloads it (21.4 GB) and the
  client offers it whenever port 8082 answers.
- **Where Granite appears** (`git grep -n -i 'granite\|8082'`, excluding archives,
  reviews and `server/llama.cpp`, 2026-12-08): `server/Makefile` (the row, the model
  comment, the `MODEL_COUNTRIES` examples), `server/models.CHECKSUMS`,
  `client/entrypoint/crushrc` (`try_model 8082 …`), `client/entrypoint/shell.sh` and
  `client/runCrush-common.sh` (port lists 8080–8085 and their comments), `vendor.sh`,
  `README.md` (14 lines), `CLAUDE.md` (the "SIX models" paragraph and the `MODEL=`
  list), `tasks/reference/architecture.md`,
  `tasks/reference/model-registry-country-gate-and-checksums.md`,
  `tasks/reference/client-network-modes-and-launchers.md`,
  `tasks/reference/new-hardware-bringup.md`.
- **Ports are fixed per model, not knobs** (`CLAUDE.md`). Removing Granite leaves 8082
  unused; the port lists in `shell.sh` and `runCrush-common.sh` can keep forwarding it
  (an unserved forward is harmless) or drop it. Keeping 8082 reserved avoids renumbering
  devstral, qwen and inkling, whose ports the client and tunnels already use.
- `tools/check_launchers.sh` exercises the launchers' port handling; run it after any
  port-list change.

## Open questions

1. **What happens to Granite?** The options:

   - (a) **Remove it**: delete the row, its checksum line, the crushrc `try_model` line
     and every doc mention; leave port 8082 reserved and unused. The `US` default then
     serves Glimmer, Gemma 4 and Inkling 2 Mini.
   - (b) **Keep it for use outside Crush**: keep the server row (so
     `make serve MODEL=granite` still works for short prompts), but drop it from the
     crushrc so Crush never offers it, and stop `make pull` downloading it by default.
   - (c) **Replace it** with another US-origin, Apache-2.0 coding model that has a long
     context: needs its own survey (a separate task) before anything changes here.

   Recommendation: (a). The repo exists to run Crush, Granite cannot serve Crush, and
   the default pull spends 21.4 GB on it. (c) can follow as its own survey if a third US
   coder is wanted.

## Plan (for option (a); revise if another option is chosen)

1. `server/Makefile`: delete the `granite` row and its comment, remove it from `MODELS`,
   update the header and `MODEL_COUNTRIES` comments (`US` → glimmer, gemma, inkling;
   "SIX" → five). Delete its line from `server/models.CHECKSUMS`.
2. `client/entrypoint/crushrc`: delete the `try_model 8082 …` line. Decide whether
   `client/entrypoint/shell.sh` and `client/runCrush-common.sh` keep 8082 in their port
   lists (reserved, harmless) and update their comments either way.
3. Docs: `README.md`, `CLAUDE.md`, `vendor.sh`'s comment, and the four reference docs
   listed in Context.
4. Gates: `make -n` renders of `pull`/`serve`, `tools/check_launchers.sh`, the format
   gate's steps (`client/entrypoint/format.sh`).
5. Close `tasks/verify-granite-context-window.md`: rewrite it as a done-record (its
   question is answered by the header finding and this decision) and archive it.
6. The maintainer deletes `server/models/granite-34b-code-instruct.Q4_K_M.gguf` on the
   Mac and the airgap box if wanted (21.4 GB); the gitignored model directories are not
   touched from here.
