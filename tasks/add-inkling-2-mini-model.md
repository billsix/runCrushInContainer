# Add Inkling 2 Mini to the model registry

**Status:** ready — no open questions (the license check in step 1 can raise one)
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)

## BLUF

Add Thinking Machines Lab's **Inkling 2 Mini** (released 2026-11-20) as a sixth model, classified
**US** for the `MODEL_COUNTRIES` gate. Done means `server/Makefile` has an `inkling` row (HF repo,
GGUF file, alias, fixed port, `MODEL_COUNTRY_inkling = US`), `client/entrypoint/crushrc` and
`client/entrypoint/shell.sh` offer it, `server/models.CHECKSUMS` pins its file, the README and
`tasks/reference/model-registry-country-gate-and-checksums.md` list it, and the pinned llama.cpp can
load its architecture.

## Context

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): "add inkling 2 mini to the list of
  models, figure out where the country of origin is, and classify it correctly". Announcement:
  https://thinkingmachines.ai/news/inkling-2-mini/ (the sandbox's fetcher was refused by that domain;
  the facts below are from the Hugging Face cards).
- Facts (official card https://huggingface.co/thinkingmachines/Inkling-2-Mini, read 2026-12-02):
  26.4B parameters, 3.4B active (about 5.4B effective with its looped middle layers); sparse MoE,
  8 of 128 experts per token; a looped transformer (HF architecture `inkling2_loop`); text and image
  in, text out; context up to 1M tokens; **weights license Apache-2.0**, with a separate "Model
  Acceptable Use Policy" linked; organization "Thinking Machines Lab, Inc.".
- **Country: US.** Thinking Machines Lab is headquartered in San Francisco, California (founded 2025
  by Mira Murati). The card does not state a country; record the source used when the row is added.
- GGUF: `unsloth/Inkling-2-Mini-GGUF` (the official card points to it and to
  `ggml-org/Inkling-2-Mini-GGUF`). No plain `Q4_K_M`; the Unsloth Dynamic `UD-Q4_K_M` is 16.6 GB (the
  card's default tag; mean KLD 0.0108 against `UD-Q8_K_XL`), `UD-Q4_K_XL` 17.6 GB. Either fits the
  36 GB Mac one at a time, like the other five. Vision needs `mmproj-F16.gguf` (639 MB).
- The registry, the OSI-only policy and the country gate are described in
  `tasks/reference/model-registry-country-gate-and-checksums.md`. Ports are fixed and sequential:
  the next free port is `8085`, and the doc orders ports US first. Keep the port/alias tables in
  `server/Makefile`, `client/entrypoint/crushrc` and `client/entrypoint/shell.sh` in sync.
- **llama.cpp support:** the server pins llama.cpp `b10883` (2026-09-09), which predates this model.
  The Unsloth repo's commit "Support mainline llama.cpp" means mainline loads it now; find the first
  llama.cpp release that supports `inkling2_loop` and bump the pin to it or later.
- The card warns that the model is "less reliable than larger models at following detailed
  instructions and project conventions" in tool use, and can loop in long reasoning; record that in the
  README row's note.

## Plan

1. **License check (OSI policy).** Read the weights license and the Acceptable Use Policy. If the
   AUP is incorporated into the weights license as a use restriction (as with the DeepSeek and Llama
   licenses the policy excludes), stop and ask the maintainer; if the weights are plain Apache-2.0,
   continue.
2. Bump the llama.cpp pin to a release that supports the architecture; note the release in the
   README and the reference doc.
3. Add the `inkling` row (port 8085, `UD-Q4_K_M`), its crushrc provider and `shell.sh` entry.
4. Pin checksums (`make checksums-refresh` for the new file) if the download fits in the sandbox;
   otherwise record the pin as owed on the Mac.
5. Update README, the reference doc, `CLAUDE.md`'s model count.
6. Gates: the server and client image builds; a `make serve MODEL=inkling` smoke test if the model
   downloads.
