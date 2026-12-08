# Serve Muse Glimmer at its full 131,072 context, with Meta's sampling flags and an opt-in DFlash drafter

**Status:** proposed — needs go-ahead (both open questions decided 2026-12-08)

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-08 (William Emerison Six <billsix@gmail.com>)

**Source:** a research pass on 2026-12-08 that checked the maintainer's pasted
`llama-server` command against llama.cpp v1.1.0's source and the Glimmer GGUF headers

## BLUF

Glimmer's KV cache is small because 39 of its 52 layers use a 2048-token sliding window,
so the full trained context of 131,072 costs about 1.85 GB of KV, against about 0.97 GB
at today's 65,536. The whole server should fit in about 20 GB on the 36 GB Mac Studio.
This task raises Glimmer's context to 131,072 on both sides (server `CTX` and the
crushrc `--context-window`), adds Meta's recommended sampling flags, adds an opt-in
DFlash speculative-decoding drafter, and corrects the docs that say 64k may exceed the
Metal wired limit. Done means: the changes are made, a new reference doc
(`tasks/reference/llama-server-memory-and-flags.md`) records the KV-sizing method and
llama-server's flag behaviour at the pinned tag, one `[MAC]` serve run records the real
KV size, wired limit and drafter speed-up, and the docs carry the measured numbers.

## Context

### Read first

- `server/Makefile`: the model table (`MODEL_*_<m>` rows), the `CTX`/`NGL`/`NP` knob
  comments and the `serve` recipe, which passes only
  `-m … --alias … --host … --port … -ngl $(NGL) -c $(CTX) --parallel $(NP)`.
- `client/entrypoint/crushrc`: the `try_model` lines and the no-tunnel fallback
  `model add muse-glimmer/muse-glimmer … --context-window 65536`. All six models
  register 65536.
- `CLAUDE.md` ("Conventions for changing this repo"): server `CTX` and the crushrc
  `--context-window` must stay in sync.
- `tasks/reference/architecture.md` (the quant ladder and the `--parallel 1` / `CTX`
  bullets), `tasks/reference/new-hardware-bringup.md` (the RAM-budget section and which
  log lines to read), `tasks/reference/glimmer-models-and-airgap-quant-selection.md`.
- Meta's model card: `https://huggingface.co/meta-models/Muse-Glimmer-30B-GGUF` (README
  sections "`llama-server`", "`-c` is split across slots", "Reasoning cannot be switched
  off", and the DFlash table).

### Findings the plan rests on (2026-12-08)

All were read from llama.cpp tag `v1.1.0` (`LLAMACPP_TAG`, commit `1715275`, from
`https://github.com/ggml-org/llama.cpp`), from the Glimmer GGUF in `server/models/`, and
from the drafter GGUF's header (a ranged download).

**Glimmer's KV cache.** The GGUF header: `block_count = 52`, `head_count_kv = 2`,
`key_length = value_length = 128`, `sliding_window = 2048`, and a sliding-window pattern
of three windowed layers then one full layer, so 13 full-attention layers and 39
windowed. llama.cpp sizes the windowed cache at `pad256(min(n_ctx, n_swa + n_ubatch))` =
2,560 cells (`src/llama-kv-cache-iswa.cpp`, the constructor's `size_swa`). One cell of
one layer is 2 × 2 × 128 × 2 bytes = 1 KiB at the default f16.

|  | 65,536 | 131,072 |
| -- | -- | -- |
| 13 full layers | 0.87 GB | 1.75 GB |
| 39 windowed layers | 0.10 GB | 0.10 GB |
| total KV | ~0.97 GB | ~1.85 GB |

**Estimated budget at 131,072:** 16.8 GB weights + 1.85 GB KV + about 1 GB compute
buffers (an estimate, not measured) ≈ 19.6 GB. Adding the drafter gives ≈ 21.3 GB, and
adding the vision projector as well gives ≈ 22.7 GB. macOS's default GPU working-set
limit on a 36 GB machine is believed to be 24–27 GB. That is unverified: llama.cpp
prints it at startup as `recommendedMaxWorkingSetSize`. The repo's claim that 64k "may
exceed Metal's default wired limit" was never measured
(`tasks/archive/2026/08/20/context-window-sizing.md` has no numbers).

**The pasted flags at v1.1.0:**

- `-np 1`: already the Makefile default. Keep it: v1.1.0's server default is `-1`
  (auto), and `-c` is divided across slots.
- `--cache-reuse 256`: **leave it out.** At startup the server disables it ("cache_reuse
  is not supported by this context") whenever the KV cache cannot shift
  (`tools/server/server-context.cpp`). A sliding-window cache can shift only with
  `--swa-full`, which would grow the KV cache to about 7 GB at 131K
  (`llama_kv_cache_iswa::get_can_shift`). It is also disabled whenever `--mmproj` is
  loaded. Prompt caching (`cache_prompt`, on by default) and context checkpoints (32 per
  slot by default) are what reuse Crush's growing prompt.
- `--jinja`: already the default (`use_jinja = true`). Meta's card says the template
  needs it, so passing it explicitly guards against a future default change.
- `--temp 1.0 --top-p 0.95 --top-k 64`: Meta's recommended sampling, missing today.
  These are Glimmer-specific, and llama-server applies them only to fields a request
  omits. Whether Crush sends its own temperature is unverified.
- `-ngl 99` is the same as our `NGL ?= 999` (both mean all layers). `-ngld 99` is the
  drafter's equivalent.
- The drafter (`--model-draft`, `--spec-type draft-dflash`, `--spec-draft-n-max 16`):
  v1.1.0 auto-detects `draft-dflash` from the draft file's
  `general.architecture = dflash` (`common/speculative.cpp`), so `--spec-type` is not
  needed. The drafter's header has `dflash.block_size = 16`, and DFlash drafts at most
  `block_size - 1` tokens per step, so `--spec-draft-n-max 16` would be clamped to 15
  with a warning. Its five layers are all windowed (2048), so its KV is about 50 MB; the
  file is 1.63 GB. Meta's measured speed-ups (1.5× M4 Max, 1.8× M5 Max) used ExecuTorch
  with greedy decoding, not llama.cpp at temperature 1.0, so expect less.
- The pasted filenames do not exist in Meta's repo. The real names are
  `dflash-Muse-Glimmer-30B-Q4_K_M.gguf` (1,631,208,128 bytes),
  `mmproj-Muse-Glimmer-30B-Q4_K_M.gguf` (1,400,328,928) and
  `Muse-Glimmer-30B-KQuant-Dynamic-Q4_K_XL.gguf` (19,653,960,832).

**Host-RAM costs to know about** (both come out of the same 36 GB): the server's saved
prompt cache is capped at `--cache-ram 8192` MiB by default, and each context checkpoint
holds the windowed layers' state, estimated at about 100 MB each, 32 per slot. Leave
both at their defaults unless the Mac swaps.

**Reasoning:** Glimmer's template always opens the thinking channel, and thinking uses
up context. The lever is `--chat-template-kwargs '{"reasoning_strength":"…"}'`
(low/medium/high/xhigh, default high). It is out of scope here (see "Not in scope").

### Related tasks

- `tasks/verify-granite-context-window.md`: the other model whose context does not match
  the shared `CTX`. The per-model context column (decision 1) gives Granite its own
  `MODEL_CTX_granite` to set.
- `tasks/verify-gemma-4-on-the-mac.md`: a Mac serve session; the measurement step here
  can share a sitting with it.

## Decisions

1. **Context is per model** (William Emerison Six <billsix@gmail.com>, 2026-12-08). Add
   a `MODEL_CTX_<m>` column to the model table: Glimmer 131072, the other five 65536.
   Default `CTX ?= $(MODEL_CTX_$(MODEL))`, so `make serve CTX=…` still overrides it.
   Change only Glimmer's crushrc lines (its `try_model` line and the no-tunnel fallback)
   to 131072. Why: `CTX` was one knob for all six models, and raising it for everyone
   would change each model's KV size without checking its trained context and KV layout.
   The rejected alternative was raising the shared default to 131072.
2. **The drafter is opt-in** (William Emerison Six <billsix@gmail.com>, 2026-12-08):
   `make serve DRAFT=1`, off by default. Why: Meta's speed-ups were measured with
   ExecuTorch and greedy decoding, not llama.cpp at temperature 1.0. Whether to make it
   the default is a later decision, after the step-7 measurement shows a real speed-up.
   The drafter file becomes a Glimmer extra that `pull`/`vendor` can fetch and
   `models.CHECKSUMS` pins.

## Plan

1. `server/Makefile`: add the `MODEL_CTX_<m>` column (decision 1); add a per-model
   extra-arguments column
   (`MODEL_ARGS_glimmer := --jinja --temp 1.0 --top-p 0.95 --top-k 64`, empty for the
   others) passed by `serve`; update the `CTX` comment to the computed KV numbers and
   drop the "may exceed the wired limit" warning.
2. `server/Makefile`: add `DRAFT ?= 0` and
   `MODEL_DRAFT_glimmer := dflash-Muse-Glimmer-30B-Q4_K_M.gguf`. With `DRAFT=1`, `serve`
   adds `-md $(MODEL_DIR)/$(MODEL_DRAFT) -ngld $(NGL) --spec-draft-n-max 15`, verifies
   the drafter's checksum like the main file, and refuses for a model with no drafter.
   Make `pull`/`vendor` fetch the drafter for an active model that has one (or document
   `MODEL_FILES=dflash-…`; decide while implementing, and record which).
3. `[ONLINE]` `make pull` the drafter, then `make checksums-refresh` and commit the new
   `models.CHECKSUMS` line.
4. `client/entrypoint/crushrc`: Glimmer's `try_model` line and the no-tunnel fallback go
   to 131072; update the comment that says the window matches 65536.
5. New reference doc `tasks/reference/llama-server-memory-and-flags.md`: what stays true
   after this task, which the Findings above hold in draft. It covers:
   - a banner pinning it to `LLAMACPP_TAG` (tag and commit), with a one-line re-sync
     check to run on a bump (grep `common/arg.cpp` for the flags it names);
   - how to size a model's KV cache from its GGUF header (layers, KV heads, head dims,
     sliding window and pattern, and llama.cpp's windowed-cache formula), worked through
     for Glimmer, and how to read the header without the full file (a ranged download);
   - the memory budget on the 36 GB Mac (weights, KV, compute buffers, drafter,
     projector, the GPU working-set limit, and the host-RAM prompt cache and
     checkpoints), with measured numbers from step 7 replacing the estimates;
   - flag behaviour at the pinned tag: `-np`/`-c` splitting, `--cache-reuse` against a
     sliding-window cache and `--mmproj`, `--swa-full`, `--jinja` default, sampling
     defaults applying only to omitted request fields, DFlash auto-detection and its
     `block_size - 1` clamp, `--fit`, `--cache-ram`, `--ctx-checkpoints`;
   - Glimmer's always-on reasoning and the `reasoning_strength` lever. Link it from
     `CLAUDE.md`'s "Reference docs" list and from
     `tasks/reference/new-hardware-bringup.md` and `tasks/reference/architecture.md`, in
     place of repeating the detail there. Decide while implementing whether it belongs
     in the image's baked set (`tasks/reference/container-file-layout.md`); the expected
     answer is no, since it is about the server and not about work inside the container.
6. Docs: `CLAUDE.md` (the `CTX` coupling text if a column is added),
   `tasks/reference/architecture.md` (the `CTX` bullet, the drafter as an option instead
   of a "future `run-fast`"), `tasks/reference/new-hardware-bringup.md` (the RAM budget:
   replace the 64k-at-the-edge rule of thumb with the computed table), `README.md` if it
   states the context.
7. `[MAC]` Measure: `make serve` (Glimmer), then `make serve DRAFT=1`. Record in this
   task the `llama_kv_cache … size =` lines, `recommendedMaxWorkingSetSize`, total
   memory in Activity Monitor, `n_ctx_slot`, the drafter's acceptance rate and tokens/s
   with and without it, and the prefill time of a long Crush prompt after a cache miss.
   Then put the measured numbers into the reference doc from step 5 and the docs from
   step 6.
8. Gate: the repo's CI `make` targets via `make ci-local` (`tools/check_launchers.sh`
   for the crushrc change).

## Not in scope

- `--cache-reuse` and `--swa-full` (see Findings).
- The vision projector (`--mmproj`): only for image input.
- The Q4_K_XL quant (19.7 GB; it would fit at 131K at about 22.5 GB, or about 24 GB with
  the drafter): a separate quant decision.
- `reasoning_strength`: a separate decision about answer quality against context use.
