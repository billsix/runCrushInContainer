# Muse Glimmer 1.5: what it is, its licence, and whether it fits the 36 GB Mac

**Reference document.** What Meta's Muse Glimmer 1.5 is, what its licence and usage
policy say, which llama.cpp it needs, and how much memory it takes on the 36 GB Mac
Studio this project serves from. Every fact sits beside the page it was read from; all
pages were read on 2026-12-19 by the agent, one day after the release, and nothing here
comes from memory of the model. Written by
`tasks/archive/2026/12/19/investigate-and-add-muse-glimmer-1-5.md`. The row that serves
it is `glimmer15` in `server/Makefile`; the registry rules are in
`tasks/reference/model-registry-country-gate-and-checksums.md`.

Short names for the sources:

- **GGUF card**: https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF (the
  `README.md` at repo revision `916bf4e6737f6e99751310a7d4c569f21da516aa`, last modified
  2026-12-18T21:19:48Z).
- **Base card**: https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B (revision
  `4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa`). Its `README.md` differs from the GGUF
  card only in the front matter and the "This repository" line.
- **Getting started**:
  https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/GETTING_STARTED.md
- **HF API**:
  `https://huggingface.co/api/models/meta-models/Muse-Glimmer-1.5-30B-GGUF?blobs=true`
  (file names, sizes, LFS SHA-256s, tags).
- **GGUF header**: the first 32 MiB of each GGUF, read with
  `server/tools/gguf_header.py`.
- **Meta docs**: https://dev.meta.ai/docs/muse-glimmer (read through a page summarizer,
  not as raw text).

## The model

| Fact | Value | Source |
| -- | -- | -- |
| Author | Meta Superintelligence Labs | GGUF card |
| Released | "December 2026" on the card; the repositories were last modified 2026-12-18 | GGUF card, HF API |
| Size | about 29.6B parameters, vision encoder included; dense, not MoE | GGUF card |
| Layers | 52, in a repeating pattern of three local (sliding window 2048) and one global | GGUF card, GGUF header |
| Attention heads | 32 query, 2 key-value, head dimension 128 | GGUF card, GGUF header |
| Context | "1M+" on the card; `muse-glimmer.context_length = 1048576` in the header | GGUF card, GGUF header |
| Input, output | text, image and video in; text out; no audio | GGUF card |
| Vision encoder | about 1.8B parameters, ViT-G/14, at most 4,096 visual tokens per image | GGUF card |
| Knowledge cutoff | 2026-02-28 | GGUF card |
| Sampling | temperature 1.0, top_p 0.95, top_k 64 (also in the header's `general.sampling.*`) | GGUF card, GGUF header |
| Reasoning effort | `reasoning_effort` request parameter, or `chat_template_kwargs`: low, medium, high or xhigh; the default is xhigh | GGUF card |

The card describes 1.5 as "built on the Muse Glimmer 1.0 architecture", the same size as
the first Muse Glimmer (the `glimmer` row), with longer context, shorter reasoning
traces and better agentic and coding results. The card's benchmark table is Meta's own;
no independent measurement was found on 2026-12-19.

**The GGUF header agrees with the card, and is the same architecture as the first
Glimmer's.** `general.architecture` is `muse-glimmer` in both. Against the header of
`Muse-Glimmer-30B-KQuant-17GB-Q4_K_M.gguf`, the 1.5 header changes `context_length`
(131072 to 1048576), `tokenizer.ggml.pre` (`llama4` to `inkling2`), the chat template
(9,992 to 17,034 characters) and `general.file_type` (15 to 14), and adds
`rope.freq_base_swa`, `rope.dimension_count`, `vocab_size` and the `general.sampling.*`
keys. Layer count, KV heads, key and value length, window and window pattern are
unchanged, so the KV cache costs the same per token.

## The files

Meta publishes eight repositories for 1.5 (Getting started): BF16, NVFP4, packed INT4,
each with a drafter ("assistant") repository beside it, ExecuTorch, and the GGUF
repository. The GGUF repository is the one Getting started recommends for llama.cpp and
for Apple Silicon. It holds one text quant, and it is not gated (HF API):

| File | Bytes | SHA-256 (Hugging Face LFS) |
| -- | -: | -- |
| `Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` | 15,686,273,440 | `ded20b3bb3e98b9872a53e6e4c59b4b2e4c77d793c9559ac5c534d415addeb91` |
| `dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` | 1,883,980,192 | `f60ab6dee1087d830cea161e8b9aa0190fe4e1dd857a78caa892aa2664f461d2` |
| `mmproj-Muse-Glimmer-1.5-30B-INT4.gguf` | 1,664,293,760 | `7b7ccaf0d05732d42c6c41add16616086cffdf426c7c55b9460db82429da2827` |

- **The text model** is not an ordinary post-training quant. Meta trained 4-bit weights
  by quantization-aware distillation from the BF16 model (the "INT4" scheme: asymmetric
  4-bit weights in groups of 256), and the GGUF stores those exact codes in llama.cpp's
  `Q4_K` format "losslessly" (Getting started). The card puts INT4's average accuracy
  loss against full precision at 2.0%. Getting started warns against re-quantizing from
  dequantized weights, which "degrades perplexity by ~3%"; so a third-party quant of 1.5
  is not a substitute for this file.
- **The drafter** is DFlash-2: about 2.8B parameters, 5 layers, `dflash.block_size = 16`
  (GGUF card, GGUF header). Its header has four keys the first drafter lacks
  (`conv_kernel_size`, `conv_group_size`, `selector_rank`, `selector_top_k`); llama.cpp
  `v1.1.1` already reads them (`LLM_KV_DFLASH_*` in `src/llama-arch.cpp`).
- **The vision projector** (`mmproj`) has
  `clip.vision.projector_type = muse-glimmer-1.5` (GGUF header). This project does not
  load a projector for any model, so the `glimmer15` row neither pulls nor pins it. Its
  hash is in the table above for whoever adds vision.

Getting started gives the sizes as "17.4 GB + 1.9 GB" for the GGUF repository; that is
the text model plus the projector (15.69 + 1.66 GB), and the drafter.

## Licence and usage policy

- **The weights licence is Apache-2.0, unmodified.** The `LICENSE` file in the GGUF
  repository and in the base repository is byte-identical to
  https://www.apache.org/licenses/LICENSE-2.0.txt (all three have SHA-256
  `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`). The card says
  "All artifacts are released under Apache 2.0" and lists the 4-bit weights, the drafter
  and the perception encoder; Hugging Face's metadata says `license:apache-2.0`; Meta
  docs say "Muse Glimmer weights are released under the Apache License 2.0."
- **A separate usage policy sits beside the licence.** `USAGE_POLICY.md` (5,238 bytes,
  the same file in both repositories) is titled "Muse Glimmer Usage Policy". It says the
  model "is not intended for individuals under the age of 18" and lists prohibited uses:
  1. violating the law or others' rights (illegal content, harassment, unlawful
     discrimination, unlicensed professional practice, unlawful handling of personal
     data, infringement, creating malware, circumventing safety measures);
  2. activities that risk death or bodily harm, among them military, warfare, nuclear
     and espionage uses, ITAR-controlled work, weapons, illegal drugs, and the operation
     of critical infrastructure, transportation technologies or heavy machinery;
  3. deceiving others (fraud, disinformation, defamation, spam, impersonation,
     presenting outputs as human-made, fake engagement);
  4. failing to disclose known dangers of an AI system to its end users;
  5. interacting with third-party tools designed to produce unlawful content.
- **How the two relate.** The licence text carries no use restriction and does not
  mention the policy. The card's "Considerations and Limitations" says the model "must
  not be used ... in any other way that is prohibited by the Apache 2.0 License terms or
  the Muse Glimmer 1.5 Usage Policy". So the restriction lives in a document beside the
  licence, as Inkling 2 Mini's Model Acceptable Use Policy does. The first Muse
  Glimmer's GGUF repository (the `glimmer` row) also holds a `USAGE_POLICY.md` (HF API
  for `meta-models/Muse-Glimmer-30B-GGUF`); its text was not compared.
- **Against this project's bar.** The registry's rule tests the weights licence, not a
  usage policy beside it (the maintainer's 2026-12-02 ruling for Inkling 2 Mini, in
  `tasks/reference/model-registry-country-gate-and-checksums.md`). By that rule 1.5
  qualifies. The policy still binds whoever uses the model; a fork serving work in one
  of the listed fields should read it.
- **Country:** US. Meta Platforms is headquartered in Menlo Park, California, the same
  entry as the `glimmer` row.

## llama.cpp support

- **Text, with or without the drafter: the pinned `v1.1.1` has what the header asks
  for.** The architecture `muse-glimmer` has been supported since b10353, the
  pre-tokenizer `inkling2` is in `src/llama-vocab.cpp` at `v1.1.1`, and so are the
  `rope.freq_base_swa` key and the DFlash-2 keys. A CPU run in the sandbox loaded both
  files and generated with them ("Measured in the sandbox" below).
- **Vision and video need a newer build than any release.** The `muse-glimmer-1.5`
  projector type was added by https://github.com/ggml-org/llama.cpp/pull/35153, merged
  2026-12-18T21:20:24Z. It changes only `tools/mtmd/`, the converter and `gguf-py`. The
  newest non-pre-release, `v1.2.0`, is from 2026-12-16 and predates it; the first build
  after the merge is the pre-release `b13468` (2026-12-18T22:00:33Z). Two video-frame
  reports were open on 2026-12-19 (issue #35168, pull request #35170).
- **A 4-bit KV cache for the global layers is not merged.**
  https://github.com/ggml-org/llama.cpp/pull/35154 (`--cache-type-k-swa` /
  `--cache-type-v-swa`, so the 13 global layers can use `q4_1` while the windowed layers
  stay f16) was open on 2026-12-19. Until it merges, llama.cpp serves 1.5 with the f16
  cache sized below. Both cards carry a notice that native support in upstream engines
  is still arriving and say not to "expect optimal speed until the upstream changes have
  landed".
- **Meta's command** (Getting started) is
  `llama-server -m … --mmproj … --image-max-tokens 4096 --model-draft … --spec-type draft-dflash --spec-draft-n-max 15 -ngld 999 -ngl 999 -fa on`.
  The `glimmer15` row passes the same drafter flags under `DRAFT=1` and leaves out the
  projector.
- **Other runtimes.** Meta's own engine is `muse-inference`
  (https://github.com/meta-models/muse-inference, Apache-2.0), which needs "macOS 26.2
  or newer on Apple silicon"; its page gives no memory requirement. No MLX build from
  Meta exists; Getting started tells converters to start from the packed INT4
  repository. `make serve-mlx` therefore stays Glimmer-1.0-only.

## Does it fit the 36 GB Mac?

Yes, by the method of `tasks/reference/llama-server-memory-and-flags.md`. The estimate
is smaller than the first Glimmer's, because the file is 1.07 GB smaller and the KV
cache is the same.

KV cache from the header (52 layers, 13 full and 39 windowed, 1 KiB per cell per layer,
f16, one slot):

| `-c` | 13 full layers | 39 windowed layers | KV total |
| -: | -: | -: | -: |
| 65,536 | 0.87 GB | 0.10 GB | 0.97 GB |
| 131,072 | 1.74 GB | 0.10 GB | 1.85 GB |
| 262,144 | 3.49 GB | 0.10 GB | 3.59 GB |
| 1,048,576 | 13.96 GB | 0.10 GB | 14.06 GB |

The budget at the row's default, `-c 131072`:

| Part | GB | Source |
| -- | -: | -- |
| weights | 15.69 | file size |
| KV cache | 1.85 | the table above |
| compute buffers | ~1 | estimate, not measured |
| **text-only total** | **~18.5** |  |
| + DFlash-2 drafter (`DRAFT=1`) | +1.93 | file size + 0.05 GB of KV |
| + vision projector (not loaded) | +1.66 | file size |

- The default GPU working-set limit on a 36 GB machine is believed to be 24 to 27 GB
  (`tasks/reference/llama-server-memory-and-flags.md` §2; not yet measured on this Mac).
  About 18.5 GB, or 20.5 GB with the drafter, is under it.
- Meta's card says the 4-bit weights are "optimized for inference on 24/32 GB consumer
  hardware", which agrees.
- `-c 262144` is estimated at about 20.3 GB and would also fit; it is an opt-in
  (`make serve MODEL=glimmer15 CTX=262144`, with the crushrc's `--context-window`
  changed to match).
- The full 1,048,576 does not fit in the default working set: about 30.8 GB. It would
  need the `iogpu.wired_limit_mb` sysctl and would leave macOS about 5 GB.
- Time limits the window before memory does: at the 170 tokens/s of prompt processing
  recorded for the first Glimmer on this Mac, a cold 131,072-token prompt takes about 13
  minutes and a cold 1M-token prompt about 100.
- No report of anyone running 1.5 on Apple Silicon was found on 2026-12-19, one day
  after release; the web searches returned only pages about the first Glimmer.

## Measured in the sandbox

A CPU run on 2026-12-19, on Linux x86-64 (16 cores, 30 GB of RAM), not on the Mac: the
server is native macOS and has no project container. llama.cpp `v1.1.1` (commit
`1579b02`) was built for CPU and started through
`make serve MODEL=glimmer15 CTX=8192 NGL=0` with `SERVER_BIN` pointing at the CPU build.

- **Checksums.** `make pull` fetched the text model and the drafter;
  `make checksums-refresh` pinned them, and both SHA-256s equal the Hugging Face LFS
  hashes in the table above.
- **Load.** The text model loaded in 53 s and answered `/v1/models` as
  `muse-glimmer-1-5`. Resident memory peaked at 26.0 GiB (15.1 GiB anonymous, 8.7 GiB
  file-backed) at `-c 8192`. That is not a GPU figure: the CPU backend keeps its own
  copy of what it touches.
- **Plain request.** "Reply with exactly the word: OK" returned `OK`
  (`finish_reason: stop`), at 17 to 20 tokens/s of prompt processing and 3.8 tokens/s of
  generation. The prompt was 159 tokens: the chat template adds its own preamble.
- **Reasoning uses output tokens.** With the default effort (xhigh) the same request
  took 83 output tokens, nearly all of them reasoning, so a `max_tokens` of 16 ended
  with `finish_reason: length` and empty content. `make smoke` asks for 256.
- **Tool call.** A request with one `bash` tool and
  `chat_template_kwargs: {"reasoning_effort": "low"}` returned
  `finish_reason: tool_calls` with `{"command":"ls -la /tmp"}`.
- **Drafter.** With `DRAFT=1` the server detected the drafter as `draft-dflash`, loaded
  it as `draft-dflash2` (`block_size=16`, `n_max=15`) and printed the expected
  `failed to measure the memory of the extra model` warning. A 109-token answer had 86
  tokens accepted from 330 drafted (acceptance 0.26, mean accepted run 4.9) and ran at
  4.9 tokens/s against 3.8 without the drafter. CPU numbers say nothing about the
  speed-up on Metal.

## The alias has no dot

The row's alias, and so the crushrc's provider and model id, is `muse-glimmer-1-5`, not
`muse-glimmer-1.5`. Crush addresses a provider's settings by a dotted key path built
from the id (`fmt.Sprintf("providers.%s.api_key", provider)` in `internal/cmd/logout.go`
at `v1.0.0`), so a dot inside the id would split the path.

## Not verified

- Anything on the Mac: the Metal build, GPU memory, speed, the drafter's speed-up
  (`tasks/verify-glimmer-1-5-on-the-mac.md`).
- Meta's benchmark numbers.
- Image and video input (not served here, and it needs a pre-release llama.cpp).
- The Meta docs page was read through a summarizer; its two quoted sentences were not
  checked against the page's raw text.
