# llama-server on the 36 GB Mac: KV-cache sizing, the memory budget, and what the flags do

**Reference document.** How much memory a model's context costs under llama.cpp, how to
work it out from the GGUF header before serving, how the 36 GB Mac Studio's memory
divides up, and what the `llama-server` flags this repo uses (or deliberately does not
use) do. It is the background for the serving columns in `server/Makefile`
(`MODEL_CTX_<m>`, `MODEL_ARGS_<m>`, `MODEL_DRAFT_<m>`, `DRAFT`). Written 2026-12-08 by
`tasks/glimmer-full-context-sampling-and-drafter.md`.

> **Pinned to llama.cpp `v1.1.0`** (commit `171527522610996f5f0acf12334e185156ca8f44`,
> 2026-11-26), the `LLAMACPP_TAG` in `server/Makefile` when this was written. Source is
> cited by function or struct name, never by line. **Re-sync check:** if
> `grep '^LLAMACPP_TAG' server/Makefile` no longer says `v1.1.0`, re-verify §3 against
> the new tag before trusting it: in its `common/arg.cpp`, grep each flag named there,
> and re-read the functions §1 and §3 name.

## 1. Sizing a model's KV cache from its header

The KV cache holds one key and one value vector per KV head, per layer, per token of
context ("cell"). At the default f16 cache type, one cell of one layer costs

```
2 bytes × head_count_kv × (key_length + value_length)
```

A **full-attention** layer keeps `ctx` cells. A **sliding-window** layer keeps only the
last `sliding_window` tokens, and llama.cpp sizes its cache at
`pad256(min(ctx, sliding_window + n_ubatch))` cells for one slot (the `size_swa`
computation in `llama_kv_cache_iswa`'s constructor, `src/llama-kv-cache-iswa.cpp`;
`n_ubatch` defaults to 512). So a model that mixes the two pays for the context only in
its full layers.

The inputs are GGUF metadata keys under the model's architecture prefix:
`<arch>.block_count`, `<arch>.attention.head_count_kv`, `<arch>.attention.key_length`,
`<arch>.attention.value_length`, `<arch>.attention.sliding_window` and
`<arch>.attention.sliding_window_pattern` (one boolean per layer, true = windowed).
**`server/tools/gguf_header.py` prints them and does the arithmetic:**

```
python3 tools/gguf_header.py models/<file>.gguf --ctx 65536 131072     # [ANY], in server/
```

It reads only the header, so a model not yet downloaded can be sized from its first 16
MiB:
`curl -sSL -r 0-16777215 -o head.gguf https://huggingface.co/<repo>/resolve/main/<file>`,
then pass `head.gguf`. Limits: it assumes `--parallel 1` and an f16 cache, and it skips
a model whose `head_count_kv` is a per-layer array (Gemma 4 is one). A model with a
window but no pattern key is counted as all-full (an upper bound), because llama.cpp
then applies an architecture-specific default pattern.

### Muse Glimmer 30B (the worked example)

Header: 52 layers, `head_count_kv = 2`, key and value length 128,
`sliding_window = 2048`, pattern three windowed layers then one full layer, so **13 full
\+ 39 windowed**. One cell of one layer is 2 × 2 × 256 = 1 KiB.

| `-c` | 13 full layers | 39 windowed layers (2,560 cells) | KV total |
| -: | -: | -: | -: |
| 65,536 | 0.87 GB | 0.10 GB | 0.97 GB |
| 131,072 | 1.74 GB | 0.10 GB | 1.85 GB |

Doubling the context costs 0.87 GB. Without the window (`--swa-full`, §3) all 52 layers
would hold 131,072 cells: about 7 GB.

Glimmer's DFlash drafter (`dflash-Muse-Glimmer-30B-Q4_K_M.gguf`, architecture `dflash`)
has 5 layers, 8 KV heads of 128, all windowed at 2048: about 0.05 GB of KV at any
context. Its header also carries `dflash.block_size = 16`.

### Muse Glimmer 1.5 30B (`MODEL=glimmer15`)

The header has the first Glimmer's shape: architecture `muse-glimmer`, 52 layers, 13
full and 39 windowed at 2048, `head_count_kv = 2`, key and value length 128. So the
table above holds for it unchanged: 0.97 GB of KV at 65,536 and 1.85 GB at 131,072. Its
`context_length` is 1,048,576, where the KV cache would be 14.06 GB; 262,144 costs 3.59
GB. The weights file is 15.69 GB, so the text-only estimate at 131,072 is about 18.5 GB,
1.1 GB under the first Glimmer's. Its DFlash-2 drafter
(`dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf`, 1.88 GB) has the first drafter's KV shape
(5 layers, 8 KV heads, all windowed: about 0.05 GB) and `block_size = 16`, so
`DRAFT_N_MAX = 15` suits it too. The full budget and what is not measured:
`tasks/reference/muse-glimmer-1-5.md`.

### Qwen 4 35B-A3B (`MODEL=qwen4`)

`server/tools/gguf_header.py` misreads this architecture (`qwen4exp`). It counts all 41
blocks as full-attention layers and prints 5.50 GB at `-c 65536`. The header says
otherwise. `attention.recurrent_layers` marks 30 blocks as Gated DeltaNet, which keep a
fixed-size state rather than a per-token cache. The 11 attention blocks carry
`attention.compress_ratios = 4`, and block 40 is the MTP layer, unused unless
speculative decoding is on. Atomic Chat's guide gives the measured total, KV cache plus
compute buffer: about 1.45 GB at 32K, 4.03 GB at 128K and 31.2 GB at 1M (about 25 KiB a
token). Its weights split the same way: 23.57 GB has to sit in GPU memory. The other 12
GB of the 35.87 GB download is shard 2's n-gram table, which llama.cpp pages from disk.
So at `-c 65536`, roughly 23.6 + 2.5 GB is the GPU estimate. That fits the 24–27 GB
working set on the 36 GB Mac without the sysctl, though narrowly. It has not been
measured on the Mac (`tasks/archive/2026/12/09/add-qwen4-35b-model.md`). The CPU run in
the sandbox loaded the model in 111 s and peaked at 29 GiB resident. That figure is not
a GPU number, because the CPU backend pages in every tensor it touches.

## 2. The memory budget on the 36 GB Mac Studio

Everything shares one unified pool: weights, KV cache, compute buffers, macOS and
anything else running. The GPU may use only up to macOS's working-set limit, which
llama.cpp prints at startup as `recommendedMaxWorkingSetSize` (in the Metal device
lines). It is raised with `sudo sysctl iogpu.wired_limit_mb=<MB>` (not persistent across
reboots).

Glimmer Q4_K_M at `-c 131072`, estimated:

| Part | GB | Source |
| -- | -: | -- |
| weights | 16.8 | file size |
| KV cache | 1.85 | §1 |
| compute buffers | ~1 | estimate, not measured |
| **text-only total** | **~19.6** |  |
| + DFlash drafter (`DRAFT=1`) | +1.65 | file size + its KV |
| + vision projector (`--mmproj`, not used) | +1.4 | file size |

The default working-set limit on a 36 GB machine is believed to be 24–27 GB, so the
text-only and drafter configurations should fit without the sysctl. **Not yet measured
on the Mac**: the compute buffers, the working-set limit and the real totals.
`tasks/glimmer-full-context-sampling-and-drafter.md` holds the measurement checklist.
When it is done, the measured numbers replace this table's estimates.

Two more costs come out of the same 36 GB as ordinary (not GPU) memory:

- **The prompt cache** (`--cache-ram`, default 8192 MiB): saved slot states the server
  can restore for a later request.
- **Context checkpoints** (`--ctx-checkpoints`, default 32 per slot): snapshots of the
  windowed layers' state, so a sliding-window model can resume from a point in its
  prompt. Estimated at about 0.1 GB each for Glimmer (the windowed layers' cache size).

Lower `--cache-ram` only if the Mac swaps.

**Time, not memory, is the real price of a large window.**
`tasks/reference/architecture.md` records about 170 tokens/s of prompt processing for
Glimmer on this Mac. A prompt the cache cannot serve (a new session, or after Crush
compacts or edits earlier history) is processed from scratch: a 100,000-token prompt
takes about ten minutes at that rate. Turn-to-turn, prompt caching (§3) keeps this to
the new tokens only.

## 3. What the flags do at `v1.1.0`

- **`-c N` and `-np N` (`--parallel`)**: the server divides `-c` across its slots, so
  one request gets `-c / -np` (`n_ctx_slot` in the startup log). The server's default is
  `-np -1`, automatic, so this repo always passes `NP=1`: one client (Crush) gets the
  whole window.
- **`--cache-prompt`** (on by default): reuse the longest matching prefix of the slot's
  previous prompt. This is what makes Crush's growing conversation cheap turn to turn.
- **`--cache-reuse N`** (off by default): reuse matching chunks after the common prefix
  by shifting their KV entries. **It cannot work with a sliding-window cache.** The
  server turns it off at startup when the cache cannot shift ("cache_reuse is not
  supported by this context", in `tools/server/server-context.cpp`), and a windowed
  cache can shift only when it is full size (`llama_kv_cache_iswa::get_can_shift`). It
  is also turned off whenever `--mmproj` is loaded. Do not pass it for Glimmer.
- **`--swa-full`**: allocate the windowed layers at the full context. It makes
  `--cache-reuse` possible, but costs about 7 GB of KV for Glimmer at 131,072 instead of
  1.85. Not used.
- **`--ctx-checkpoints N`**: see §2. The default suits one client.
- **`-fa` (`--flash-attn`)**: default `auto`, which turns it on where the backend
  supports it (Metal does). Not passed.
- **`-ctk` / `-ctv`** (cache types): default f16. A q8_0 cache would halve the KV cost,
  but with Glimmer's KV at 1.85 GB there is nothing to win. Not passed.
- **`--fit`** (default on): adjust parameters the user did *not* set so the model fits
  in device memory. This repo always sets `-c` and `-ngl`, so it changes nothing. If
  `-c` were left out, the server would start from the trained context and shrink it to
  fit, but the crushrc's `--context-window` needs a fixed number.
- **`-ngl N`**: layers on the GPU. `99` and this repo's `999` both mean all of them.
- **`--jinja`**: on by default (`use_jinja` in `common_params`). Glimmer's row passes it
  anyway, because the model card calls it required.
- **`--temp`, `--top-p`, `--top-k`**: server-side sampling defaults. They apply only to
  the fields a request omits; a request that sends `temperature` wins. `make smoke`
  sends `temperature: 0` on purpose.
- **Speculative decoding** (`-md` / `--model-draft`, `-ngld`, `--spec-type`,
  `--spec-draft-n-max`):
  - `--spec-type` is optional with a DFlash drafter: the server reads the draft file's
    `general.architecture` and picks `draft-dflash` itself ("auto-detected speculative
    type" in the log; `common/speculative.cpp`).
  - DFlash proposes a block of `block_size` positions per step and yields at most
    `block_size - 1` drafted tokens, so `--spec-draft-n-max` above 15 is clamped, with a
    warning, for Glimmer's `block_size = 16`. The default `n_max` is 3
    (`common_params_speculative_draft`), which would waste most of each block, so this
    repo passes `DRAFT_N_MAX ?= 15`.
  - The model card's speed-ups (1.5× on an M4 Max, 1.8× on an M5 Max) were measured with
    ExecuTorch and greedy decoding. llama.cpp at temperature 1.0 accepts fewer drafted
    tokens, so expect less until measured. The card also says a startup warning
    `[spec] failed to measure draft model memory` is harmless.
- **`--mmproj`**: the vision encoder. Needed only for image input; it also turns off
  `--cache-reuse` and context shifting.

### Prefix reuse in an agent session (2026-12-15)

Crush resends the whole conversation on every request, tool calls included; no server
here keeps the conversation for it (the Responses API's `previous_response_id` is
rejected at `v1.1.1`, in `tools/server/server-chat.cpp`). What it costs is the prompt
processing, and `--cache-prompt` already limits that to the tokens after the longest
prefix the new prompt shares with the slot's previous one. So a request is cheap unless
something rewrote earlier context: a system prompt that changes between turns, pruned or
rewritten tool results, stripped reasoning that the chat template renders differently,
or a second session or sub-agent sharing the slot (`NP=1`).

To see which, run `tools/watch_prefix_reuse.py` on the Mac or the Linux host while a
session runs. It polls each model port's `/slots` endpoint (on unless `--no-slots`) and
prints, per finished request, the prompt size, `n_prompt_tokens_cache` (the reused
prefix) and the tokens evaluated. The startup INFO log shows only the evaluated count
("prompt eval time = … / N tokens"). Clients get the same number as
`usage.prompt_tokens_details.cached_tokens`, but Crush v1.0.0 passes it only to its
telemetry event, which the client image turns off. No session has been measured yet:
`tasks/measure-prefix-reuse-and-pilot-carbon.md`.

## 4. Glimmer specifics from the model card

From `https://huggingface.co/meta-models/Muse-Glimmer-30B-GGUF`:

- Sampling: temperature 1.0, top_p 0.95, top_k 64 (the row's `MODEL_ARGS_glimmer`).
- Reasoning cannot be switched off: the chat template always opens the thinking channel,
  and the reasoning tokens use up context. The lever is the template variable
  `reasoning_strength` (low / medium / high / xhigh, default high), set server-wide with
  `--chat-template-kwargs '{"reasoning_strength":"medium"}'` or per request in
  `chat_template_kwargs`. `--reasoning-budget N` caps thinking tokens. This repo leaves
  the default.
- Stop tokens are `<|end_of_text|>` and `<|eot|>`. `<|eom|>` ends a message, not the
  turn, and must not be a stop token.
- Repo files: two text quants (`KQuant-17GB-Q4_K_M` 16.8 GB, the default, and
  `KQuant-Dynamic-Q4_K_XL` 19.7 GB), `mmproj-Muse-Glimmer-30B-Q4_K_M.gguf` (1.4 GB) and
  `dflash-Muse-Glimmer-30B-Q4_K_M.gguf` (1.6 GB). The XL quant would fit at 131,072 at
  about 22.5 GB (about 24 GB with the drafter); choosing it is a quant decision
  (`tasks/reference/glimmer-models-and-airgap-quant-selection.md`).
