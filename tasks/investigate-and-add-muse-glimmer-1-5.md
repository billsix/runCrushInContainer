# Investigate Muse Glimmer 1.5, and add it as a served US model if it fits a 36 GB Mac

**Status:** in progress (overnight batch, authorized to commit unsigned on the branch
`glimmer-1-5-and-haskell-doctests`; William Emerison Six <billsix@gmail.com>,
2026-12-19)

**Priority:** 3

**Difficulty:** 5

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

## BLUF

Find out online what Meta's Muse Glimmer 1.5 is and whether it can run on the 36 GB Mac
Studio this project serves from, and record what is learned with its sources. If it can:
add it to the US models with pinned checksums, on its own port, on the server and the
client. Done = a reference doc holds the findings and sources; and, if the model fits,
`server/Makefile` has its row, `server/models.CHECKSUMS` its hashes, the client probes
its port, the docs name it, and a smoke test in the sandbox got an answer from it. If it
does not fit, the reference doc says why and nothing else changes.

## The request (2026-12-19, the maintainer's words)

> also, for runCrushInContainer, make a task to investigate online muse glimmer 1.5,
> look online to see if it could run on a 36 GB mac studio. record what you learn with
> sources. If it can be, I want that model to be added to the US models, with the
> checksums, and a port added to use that model on the server and client.

## Context

- Read first: `CLAUDE.md`, `tasks/reference/model-registry-and-country-gating.md`,
  `tasks/reference/llama-server-memory-and-flags.md` (how a model's memory on the 36 GB
  Mac is estimated), `tasks/reference/glimmer-models-and-airgap-quant-selection.md` (the
  survey of the first Glimmer and its quants), and
  `tasks/archive/2026/12/09/add-qwen4-35b-model.md`, the record of the last model added:
  it lists every file a new model touches, on the server, the client and in the docs.
- Today the server has seven models on fixed ports 8080 to 8086. `glimmer` (Muse Glimmer
  30B, Q4_K_M, about 16.8 GB, 128k context) is the default, on 8080, and US.
- llama.cpp is pinned by `LLAMACPP_TAG` in `server/Makefile` (v1.1.1 today). A new model
  can need a newer pin, and a pin change has to keep the other models serving.
- The server is native macOS and has no `shell-exec`; a smoke test in the sandbox builds
  llama.cpp for CPU, as the Qwen 4 and Inkling tasks did. What only the Mac can show
  (the Metal build, GPU memory, speed) becomes a `verify-...-on-the-mac` task.
- A first search (2026-12-19) found the model on Hugging Face as
  `meta-models/Muse-Glimmer-1.5-30B` with a GGUF repo
  `meta-models/Muse-Glimmer-1.5-30B-GGUF`. Nothing from that search is verified yet.

## Plan

1. Research: Meta's own pages and the two Hugging Face repos (model card, file list with
   sizes and hashes, LICENSE, usage policy), llama.cpp's support for it (which release),
   and what others report about running it on Apple Silicon. Write
   `tasks/reference/muse-glimmer-1-5.md` with each fact next to its source.
2. Decide whether it fits: weights plus context plus the multimodal projector, against
   the Mac's GPU working set, by the method of
   `tasks/reference/llama-server-memory-and-flags.md`.
3. If it fits: the server row, the pull, the pinned checksums, the client's probe and
   port lists, the docs, as in the Qwen 4 record.
4. Smoke test in the sandbox on CPU: a plain request and a tool call.
5. A `verify-...-on-the-mac` task for what the sandbox cannot show.

## Open questions

1. Does 1.5 replace the `glimmer` row, or is it a new row beside it?
2. Which quant?
3. Which context size does it serve by default?
4. Is the licence still one this project accepts for a US model?
5. If llama.cpp's pin has to move, may this task move it?
6. Does 1.5 become the default model?
