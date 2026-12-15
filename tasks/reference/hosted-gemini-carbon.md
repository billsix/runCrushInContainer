# Hosted Gemini 4 Carbon, and what re-sending the context costs

**Researched 2026-12-15** against Crush v1.0.0 (Fantasy v0.48.4) and llama.cpp
`LLAMACPP_TAG` v1.1.1. Google's model names, prices and API status change often: check
the sources below before relying on a number. Work record:
`tasks/archive/2026/12/15/reduce-context-reprocessing-and-google-apis.md`.

## What re-sending costs

Crush is stateless toward every provider: each request, tool results included, carries
the whole conversation (system prompt, tool schemas, history). Fantasy's OpenAI
Responses provider can chain with `previous_response_id`, but Crush never sets it, and
llama-server rejects it at v1.1.1 (`tools/server/server-chat.cpp`). Changing the API
shape therefore saves nothing locally.

The bytes are cheap; prompt processing is the cost. Both llama-server and Gemini reuse a
prompt's longest cached prefix, so a request is cheap when earlier context is unchanged.
What can break the prefix, and how to watch it locally, is in
`tasks/reference/llama-server-memory-and-flags.md`, "Prefix reuse in an agent session".

## Gemini 4 Carbon

- `gemini-4-carbon`, Google's model for agentic coding, available to developers from
  2026-11-10. Paid tier only; 1M-token context window. Requests to `gemini-4-argon`
  route to it from 2026-12-15.
- **Caching:** implicit caching is on by default, so a repeated prefix is billed at a
  discounted rate (sources say 75% or 90% off). Explicit caching (`cachedContents`) is
  not supported from Gemini 4 Argon onward.
- **The Interactions API** keeps the conversation on Google's side
  (`previous_interaction_id`; stored by default, 55 days on the paid tier). Neither
  Fantasy nor Crush uses it; supporting it would be new provider code in Fantasy.

## How this client reaches it

- **In use: Google's OpenAI-compatible endpoint,**
  `https://generativelanguage.googleapis.com/v1beta/openai/`, as a crushrc provider of
  type `completions` (`client/entrypoint/crushrc`, "Gemini 4 Carbon"). It runs through
  the same `openaicompat` code as the local models and needs no patch change. The
  crushrc registers it only when `/run/gemini/api-key` exists; `client/Makefile` mounts
  the host's `GEMINI_API_KEY_FILE` there read-only, in with-internet mode only. Crush
  reads the key through `$(cat …)` at request time, so it is in no config file.
- **Not verified yet:** whether this endpoint carries Gemini's thought signatures
  through multi-turn tool calls (`tasks/measure-prefix-reuse-and-pilot-carbon.md`).
- **The fallback: Fantasy's native Gemini provider** (`buildGoogleProvider` in
  `internal/agent/coordinator.go`, the genai SDK). It keeps Gemini's reasoning metadata
  between turns, but needs `PATCH_OUT_GOOGLE_PROVIDER=0`, which also brings back the
  Vertex path and its GCE metadata probe. The maintainer's decision (2026-12-15): if it
  is needed, split `no-google-provider.patch` so only the Gemini API returns.
- `MODEL_COUNTRIES` gates the models served on the Mac, not cloud providers.

## Sources

- Model page: https://aistudio.google.com/docs/models/gemini-4-carbon
- Launch post:
  https://blog.google/innovation-and-ai/technology/developers-tools/gemini-4-carbon-developers/
- Developer guide (Google Cloud):
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-4-carbon
- Pricing guide (third party): https://apidog.com/blog/gemini-4-carbon-api/
- Caching: https://ai.google.dev/gemini-api/docs/caching and
  https://developers.googleblog.com/en/gemini-2-5-models-now-support-implicit-caching/
- Interactions API: https://ai.google.dev/gemini-api/docs/interactions
- llama.cpp Responses API: https://github.com/ggml-org/llama.cpp/issues/19138
