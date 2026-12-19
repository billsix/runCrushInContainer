# Investigate Muse Glimmer 1.5, and add it as a served US model (port 8087)

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>) **Done:** 2026-12-19

The maintainer asked (2026-12-19):

> also, for runCrushInContainer, make a task to investigate online muse glimmer 1.5,
> look online to see if it could run on a 36 GB mac studio. record what you learn with
> sources. If it can be, I want that model to be added to the US models, with the
> checksums, and a port added to use that model on the server and client.

The agent did the work unattended on the branch `glimmer-1-5-and-haskell-doctests`,
under the maintainer's instruction to use discretion and commit unsigned. The model
qualifies and fits. The server has a `glimmer15` row on port 8087 and the client probes
it. The findings and their sources are in `tasks/reference/muse-glimmer-1-5.md`. The Mac
run is the open task `tasks/verify-glimmer-1-5-on-the-mac.md`.

## What was found

Every item has its source in `tasks/reference/muse-glimmer-1-5.md`.

- **The model** is `meta-models/Muse-Glimmer-1.5-30B`, from Meta Superintelligence Labs,
  on Hugging Face since 2026-12-18. It is dense, about 29.6B parameters, takes text,
  image and video, and is trained to a 1,048,576-token context. Its GGUF header has the
  first Glimmer's architecture (`muse-glimmer`, 52 layers, 13 global and 39 windowed at
  2048), so its KV cache costs the same per token.
- **The files.** Meta's own GGUF repository, `meta-models/Muse-Glimmer-1.5-30B-GGUF`,
  holds one text quant: `Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` (15.69 GB), Meta's
  quantization-aware-trained 4-bit weights stored as Q4_K. Beside it are a DFlash-2
  drafter (1.88 GB) and a vision projector (1.66 GB).
- **The licence** is Apache-2.0: the `LICENSE` file is byte-identical to the Apache
  Software Foundation's text. A separate `USAGE_POLICY.md` lists prohibited uses (among
  them military use and operating critical infrastructure) and says the model is not
  intended for people under 18.
- **llama.cpp.** The pinned `v1.1.1` already reads everything the text model's and the
  drafter's headers ask for. Vision needs pull request #35153, merged 2026-12-18, which
  only pre-release builds from `b13468` have; the newest non-pre-release is `v1.2.0`
  (2026-12-16). A 4-bit KV cache for the global layers (#35154) is not merged.
- **Fit.** Weights 15.69 GB, KV cache 1.85 GB at 131,072 and about 1 GB of compute
  buffers come to about 18.5 GB, under the 24 to 27 GB GPU working set believed to be
  the 36 GB Mac's default, and 1.1 GB less than the first Glimmer. Meta's card says the
  4-bit weights target "24/32 GB consumer hardware". The full 1M context would need
  about 30.8 GB and does not fit.
- **Nobody else's results.** One day after release, the web searches found no report of
  1.5 running on Apple Silicon and no independent benchmark.

## What was done

- `server/Makefile`: the `glimmer15` row (alias `muse-glimmer-1-5`, port 8087, US,
  `-c 131072`, Meta's sampling, the drafter as `MODEL_DRAFT_glimmer15`), the comments
  that count or list models, and `make smoke`'s `max_tokens` raised from 16 to 256.
- `server/models.CHECKSUMS`: the text model and the drafter pinned (MD5, SHA-256 and
  BLAKE2b). Both SHA-256s equal Hugging Face's LFS hashes.
- The client: `try_model 8087 muse-glimmer-1-5 "Muse Glimmer 1.5 30B" 131072` in the
  crushrc; 8087 in the port lists of `shell.sh` and `runCrush-common.sh`; the ranges and
  counts in `client/Makefile`, `00-install-minimal.sh` and both launchers;
  `tools/watch_prefix_reuse.py`'s default ports.
- The docs: `CLAUDE.md`, `README.md` (a model-table row, the licence note, the download
  sizes, the tunnel lines) and `FORKING.md`; the reference docs `architecture.md`,
  `model-registry-country-gate-and-checksums.md`, `llama-server-memory-and-flags.md` (a
  "Muse Glimmer 1.5 30B" sizing subsection), `client-network-modes-and-launchers.md`,
  `crush-capabilities.md`, `dependency-network-audit.md` and `new-hardware-bringup.md`;
  and one fact in the open task `tasks/decide-granite-keep-or-remove.md` (the port lists
  now end at 8087).
- One idempotent codemod, `add_port_8087_and_counts.py`, rewrote the port ranges, lists
  and counts in 17 files. It was run twice; the second run changed nothing. It was a
  one-shot script and was deleted when this task was archived. The prose about the new
  model was edited by hand.

## Decisions (the agent's, as authorized)

The task's six open questions were answered by the agent on 2026-12-19, under the
maintainer's instruction to use discretion while away.

1. **A new row beside `glimmer`, not a replacement**, on the next free port, 8087,
   country US. The maintainer said "added" and "a port added", and adding takes nothing
   away.
2. **The quant is Meta's `INT4-Q4_K`**, the only text quant Meta publishes. Meta warns
   that re-quantized copies lose about 3% in perplexity, so a third-party quant is not a
   substitute. The drafter is pulled and pinned and used only with `DRAFT=1`, as the
   first Glimmer's is. The vision projector is neither pulled nor pinned, because the
   server loads no projector for any model; its hash is in the reference doc.
3. **Context 131072**, the larger of the project's two usual sizes, at an estimated 18.5
   GB. 262,144 (about 20.3 GB) is an opt-in `CTX=262144`: a cold prompt of that size
   would take about 26 minutes at the 170 tokens/s recorded for the first Glimmer.
4. **The licence qualifies.** The weights licence is unmodified Apache-2.0 and the use
   restrictions are in a separate policy, which the maintainer's 2026-12-02 ruling for
   Inkling 2 Mini admits.
5. **The llama.cpp pin did not move.** It was allowed to, but `v1.1.1` loads the text
   model and the drafter, and no non-pre-release has the 1.5 vision support, so moving
   to `v1.2.0` would have bought nothing and left the other seven models unverified on a
   new pin.
6. **`glimmer` stays the default model** and the crushrc's fallback pin.

Four more, made during the work:

- **The alias is `muse-glimmer-1-5`, with no dot.** Crush builds dotted configuration
  key paths from the provider id (`providers.%s.api_key`, `internal/cmd/logout.go` at
  v1.0.0), so `muse-glimmer-1.5` would split the path.
- **`make smoke` asks for 256 tokens.** With 16, Glimmer 1.5 spent them all on reasoning
  and returned no content. The change applies to every model's smoke; a model that
  answers `OK` at once still stops there.
- **The pull was limited to the new row**: `make pull MODELS=glimmer15 MODEL=glimmer15`,
  and the same for `checksums-refresh`. The default `US` pull would also have fetched
  about 55 GB of models this task does not touch. The Makefile's own targets and code
  paths were used.
- **`tasks/disable-crush-telemetry.md` keeps "8080–8086"**: it reports what an strace
  run saw before this model existed.

## Verification

- `make -n` of `serve` (with and without `DRAFT=1`) for the seven existing models,
  against `master`'s Makefile: identical apart from `glimmer15` appearing in the country
  guard's list of active models. `pull`, `checksums-verify` and `checksums-refresh`
  under `MODEL_COUNTRIES=CN` and `FR`: identical. Under the default `US` they gain the
  new row's two files and nothing else. `make serve MODEL=glimmer15 MODEL_COUNTRIES=CN`
  is refused by the country guard.
- `make pull` downloaded both files through the Makefile; `make checksums-refresh`
  pinned them; `make checksums-verify` passed.
- `bash -n` passed on every edited shell file and on the crushrc, their `100755` modes
  were kept, and `tools/check_launchers.sh` reported ALL PASS. The client format gate
  (`client/entrypoint/format.sh`: shfmt and mdformat) ran in the sandbox without the
  client image and left nothing to change. `ruff check` passed on
  `tools/watch_prefix_reuse.py`.
- **CPU smoke test in the sandbox**, not on the Mac. The server is native macOS with no
  `shell-exec`, so this ran outside any project container, as the Qwen 4 and Inkling
  tests did. llama.cpp v1.1.1 was built for CPU and started through
  `make serve MODEL=glimmer15 CTX=8192 NGL=0`.
  - The model loaded in 53 s and listed itself as `muse-glimmer-1-5`.
  - `make smoke MODEL=glimmer15` returned `OK`, at about 20 tokens/s of prompt
    processing and 3.8 tokens/s of generation.
  - A request with a `bash` tool and `reasoning_effort: low` came back with
    `finish_reason: tool_calls` and `{"command":"ls -la /tmp"}`.
  - With `DRAFT=1` the drafter loaded as `draft-dflash2`; 86 of 330 drafted tokens were
    accepted and generation ran at 4.9 tokens/s.
  - Each server was stopped by its pid. The CPU checkout and build of llama.cpp
    (untracked, under `server/llama.cpp`) were deleted afterwards; the two GGUFs remain
    in the untracked `server/models/`.
- **Not verified, and owed on the Mac** (`tasks/verify-glimmer-1-5-on-the-mac.md`):
  - GPU memory at 131072, and speed on Metal with and without the drafter;
  - Crush driving the model, and the edited crushrc in a built image (the client image
    was not built; the crushrc change is one more `try_model` line, checked with
    `bash -n`);
  - `make smoke` at 256 tokens for the other seven models.
- **Not run:** `make image` for the client: another image build was running on the
  machine, and builds must not run in parallel. The repository has no CI files and no
  `ci-local` target.
- **Not verified at all:** image and video input, and Meta's benchmark numbers.

## Left for the maintainer

The three questions in `tasks/verify-glimmer-1-5-on-the-mac.md`: whether `glimmer15`
becomes the default model, whether the first Glimmer's row is then removed, and whether
the server should load the vision projector.
