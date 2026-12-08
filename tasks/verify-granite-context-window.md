# Check that Granite works with the 64k context it is served and registered with

**Status:** proposed — needs go-ahead (a hands-on check on the Mac)

**Priority:** 6

**Difficulty:** 2

**Created:** 2026-11-15 (William Emerison Six <billsix@gmail.com>)

**Source:** tasks/review/2026/11/15/repo-review.md §2.5

## BLUF

IBM Granite 34B Code Instruct is an 8k-context model, but the server runs it with
`MODEL_CTX_granite := 65536` and the crushrc registers it with a 64k context window. The
maintainer chose to keep 64k for now (2026-11-15). This task checks whether that works
in practice. Done means a recorded result: Granite either holds up past 8k tokens, or
its context is set to 8k on both sides.

## Context

- `server/Makefile` describes Granite as "(8k ctx)" in the model-table comment, and its
  row sets `MODEL_CTX_granite := 65536` (each model has its own default context since
  2026-12-08, `tasks/glimmer-full-context-sampling-and-drafter.md`), so
  `make serve MODEL=granite` passes `-c 65536`.
- `client/entrypoint/crushrc` registers it as
  `try_model 8082 granite-code "IBM Granite 34B Code" 65536`, so Crush's compaction
  assumes 64k.
- If the model degrades past its trained 8k context, long Crush sessions would get worse
  answers before compaction kicks in. If it holds up (RoPE scaling, or the GGUF carries
  a longer context), 64k is fine.
- `CLAUDE.md` asks to keep the server `MODEL_CTX_<m>` and that model's crushrc
  `--context-window` in sync. That coupling holds today (both 64k), so a change here
  must change both.

### Header finding, 2026-12-08 (answers plan step 1 without the Mac)

`python3 tools/gguf_header.py models/granite-34b-code-instruct.Q4_K_M.gguf` (in
`server/`) shows `general.architecture = starcoder`, `starcoder.context_length = 8192`
and no RoPE keys. The file's `position_embd.weight` tensor is 6144 × 8192: the model
uses learned absolute position embeddings, one row per position, and has no row for
position 8192 or later. llama.cpp `v1.1.0` builds a starcoder graph by looking each
token's position up in that table (`ggml_get_rows(model.pos_embd, inp_pos)` in
`src/models/starcoder.cpp`), so tokens past 8,191 index beyond its end. No RoPE scaling
can extend this. Crush's preseeded context alone is 32,548 tokens
(`tools/measure_context.py`, 2026-12-08), so Granite cannot serve even the first Crush
request correctly at any `-c`; an 8k window would not fit Crush's own prompt either.
What a run on the Mac would show (garbage output or an error) is not verified. This
points at removing Granite from the table or keeping it for non-Crush use, rather than
at choosing a context size; that decision is the maintainer's, tracked in
`tasks/decide-granite-keep-or-remove.md`.

## Plan

1. `[MAC]` `make serve MODEL=granite` and read the llama-server log lines that report
   the model's trained context (`n_ctx_train`) and any RoPE/context warning
   (`tasks/reference/new-hardware-bringup.md` names the log lines).
2. `[CONTAINER]` Run a Crush session against Granite that goes well past 8k tokens (for
   example, ask about a large file, then follow up), and judge whether answers stay
   coherent.
3. Record the result here. If 64k does not hold up, give Granite its own context (a
   per-model `MODEL_CTX_granite` in `server/Makefile` and 8192 in the crushrc line),
   keeping the two in sync.
