# Serve Muse Glimmer at its full 131,072 context, with Meta's sampling flags and an opt-in DFlash drafter

**Status:** blocked — implemented and committed 2026-12-08 on branch
`glimmer-full-context-sampling-and-drafter`; what is left needs the Mac

**Blocked on:** a `[MAC]` session that serves Glimmer with the new defaults and records
the measurements in "Remaining" below (only the maintainer can run the Metal server)

**Recheck:**
`grep -c "NOT[ ]MEASURED" tasks/glimmer-full-context-sampling-and-drafter.md` — cleared
when it prints `0` (every measurement line below is filled in)

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-08 (William Emerison Six <billsix@gmail.com>)

**Source:** a research pass on 2026-12-08 that checked the maintainer's pasted
`llama-server` command against llama.cpp v1.1.0's source and the Glimmer GGUF headers

## BLUF

Glimmer now serves at its trained 131,072 context by default, with Meta's sampling
flags, and `make serve DRAFT=1` adds its DFlash speculative-decoding drafter; the
crushrc registers Glimmer at 131,072 to match. The other five models keep 65,536. The
memory budget (~20 GB of 36 GB) is computed from the GGUF header, not measured. Done
means one Mac session records the real KV size, GPU working-set limit, total memory and
drafter speed-up below, the reference doc's estimates are replaced by those numbers, and
the maintainer decides whether `DRAFT=1` becomes Glimmer's default.

## Context

- **What changed and why:** commit `d3b7517` on branch
  `glimmer-full-context-sampling-and-drafter` (message has the summary).
- **The durable knowledge** (KV sizing from the GGUF header, the 36 GB budget, what each
  llama-server flag does at `v1.1.0`, Glimmer's model-card specifics) is in
  `tasks/reference/llama-server-memory-and-flags.md`. Read it before the Mac session:
  its §2 table holds the estimates the measurements replace.
- **Where the knobs live:** `server/Makefile`'s model table (`MODEL_CTX_<m>`,
  `MODEL_ARGS_<m>`, `MODEL_DRAFT_<m>`) and the `CTX` / `DRAFT` / `DRAFT_N_MAX` block;
  `client/entrypoint/crushrc` (`try_model 8080 …` and the no-tunnel fallback, both
  131072).
- **The tool for sizing:** `server/tools/gguf_header.py` (see the reference doc §1).

## Decisions

1. **Context is per model** (William Emerison Six <billsix@gmail.com>, 2026-12-08). A
   `MODEL_CTX_<m>` column sets each model's default `-c`: Glimmer 131072, the other five
   65536; `CTX ?= $(MODEL_CTX)`, so `make serve CTX=…` still overrides it. Only
   Glimmer's crushrc lines changed. Why: `CTX` was one knob for all six models, and
   raising it for everyone would change each model's KV size without checking its
   trained context and KV layout. Rejected: raising the shared default to 131072.
2. **The drafter is opt-in** (William Emerison Six <billsix@gmail.com>, 2026-12-08):
   `make serve DRAFT=1`, off by default. Why: Meta's speed-ups were measured with
   ExecuTorch and greedy decoding, not llama.cpp at temperature 1.0. Whether to make it
   the default is decided after the measurement below.

## Judgment calls made while implementing (2026-12-08)

- **`pull` fetches every active row's drafter by default** (1.6 GB for Glimmer) rather
  than only through `MODEL_FILES=dflash-…`. Why: `make serve DRAFT=1` must work offline
  on the airgap box, and `vendor` runs `pull`; the checksum targets pin and verify
  drafters through `ACTIVE_FILES`. Serving stays opt-in.
- **`DRAFT_N_MAX ?= 15`.** llama.cpp's default draft length is 3
  (`common_params_speculative_draft`), which would waste most of each 16-position DFlash
  block; above 15 it is clamped with a warning.
- **`--spec-type` is not passed**: v1.1.0 detects `draft-dflash` from the drafter file.
- **`--cache-reuse` is not passed**: v1.1.0 disables it for a sliding-window cache
  (reference doc §3).
- **The drafter's checksum was pinned in the sandbox** (downloaded with `hf`, hashed
  with `server/tools/checksum.py write`, upserting one entry) instead of
  `make checksums-refresh`, which rehashes every active file (~85 GB) for the same
  result. Its SHA-256 matches Hugging Face's LFS id
  (`b2e808bf656086fe86bd0d0bd990f01d33e377537a07c02d45371517c8b264ef`).
- **`server/tools/gguf_header.py` is a new permanent tool**, not a one-off script: the
  reference doc's sizing method is one command with it, and it works on a 16 MiB ranged
  download. It skips models whose `head_count_kv` is per layer (Gemma 4).
- **`tools/measure_context.py` changed too**: it only read literal `--context-window N`,
  so after this change it would have dropped the 65536 the other models register via
  `try_model`. It now reads both; it reports the preseeded context as 32,548 tokens, 25%
  of 131,072 and 50% of 65,536 (with the real personal overlay; an empty
  `~/.ai-coding-conventions.personal.md` in the sandbox first hid it, giving 30,015, so
  the tool now skips an empty overlay file).

## Verification done in the sandbox (2026-12-08)

- `make -n serve` renders for `MODEL=glimmer` (`-c 131072` plus the sampling flags),
  `MODEL=gemma` (`-c 65536`, no extra flags), `DRAFT=1`
  (`-md … -ngld 999 --spec-draft-n-max 15`, and the drafter's checksum verified), and
  `DRAFT=1 CTX=65536`. `make serve MODEL=gemma DRAFT=1` refuses with "has no drafter".
  `make -n pull` adds the Glimmer drafter download; `make -n checksums-refresh` lists
  it.
- `server/tools/gguf_header.py`: doctests pass; on the Glimmer file it prints 0.97 GB at
  65536 and 1.85 GB at 131072; on a 16 MiB head of the drafter it prints 0.05 GB.
- `ruff check`, `ruff format --check` and `ty check` clean on the two Python files.
- The format gate's steps (`client/entrypoint/format.sh`: shfmt check on the client
  scripts, the pinned mdformat `--check` on every tracked Markdown file), run in the
  sandbox, not through `make -C client format`: that target needs the client image (the
  ~460-package toolchain), which was not built for a check whose two tools run the same
  here. Both clean. `bash -n` on the crushrc. `tools/check_launchers.sh`: ALL PASS.
- Not verified: the vendored-Crush `crush models` render of the crushrc (the change is
  one number in two existing lines), and anything that needs Metal.

## Remaining (needs the Mac)

`[MAC]`, in `server/`, on the branch (or after merge):

1. `make llama` if `llama.cpp` is not yet built at `v1.1.0` (the pin has not been built
   on the Mac yet; see `tasks/verify-gemma-4-on-the-mac.md` for the same session), then
   `make pull` to fetch the drafter (verified against `models.CHECKSUMS`).
2. `make serve`, then from another terminal `make probe` and `make smoke`. Record from
   the serve log:
   - `recommendedMaxWorkingSetSize`: NOT MEASURED
   - the `llama_kv_cache … size =` line(s) (expected ~1,664 MiB full + ~98 MiB
     windowed): NOT MEASURED
   - `n_ctx_slot` (expected 131072): NOT MEASURED
   - compute buffer sizes (the `compute buffer size` lines): NOT MEASURED
   - total memory in Activity Monitor during a long Crush turn: NOT MEASURED
3. A long Crush session against it: does it stay coherent past 65k tokens, and how long
   does a cache-miss prefill of a large prompt take (`prompt eval time`)? NOT MEASURED
4. `make serve DRAFT=1`: the drafter's acceptance rate and generation tokens/s with and
   without it, on the same prompt. NOT MEASURED
5. Put the measured numbers into `tasks/reference/llama-server-memory-and-flags.md` §2
   (replace the estimates and the "not yet measured" paragraph) and
   `tasks/reference/architecture.md` › "Verification status".
6. Maintainer decision: make `DRAFT=1` Glimmer's default or keep it opt-in, recorded
   under Decisions.
7. If 131072 does not fit or misbehaves: `make serve CTX=65536` works at once; set
   `MODEL_CTX_glimmer` and the two crushrc lines back to the size that works.

Then rewrite this task into a done-record and archive it.

## Not in scope

- The vision projector (`--mmproj`): only for image input.
- The Q4_K_XL quant (19.7 GB; it would fit at 131K at about 22.5 GB, or about 24 GB with
  the drafter): a separate quant decision.
- `reasoning_strength`: a separate decision about answer quality against context use.
