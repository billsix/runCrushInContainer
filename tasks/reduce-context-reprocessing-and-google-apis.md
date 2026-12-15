# Stop re-processing the whole context on every tool call; connect to Gemini 4 Carbon

**Status:** proposed — research done; needs the maintainer's decisions (Open questions)
and a measurement on the real machines

**Priority:** 5

**Difficulty:** 5

**Started:** 2026-12-15

**Depends on:** `tasks/bump-crush-to-v1.0.0.md` (every finding below is about Crush
v1.0.0; do this after the bump)

## BLUF

The maintainer wants two things: to stop paying for the whole conversation again on
every tool call, and to connect Crush to Google's hosted Gemini 4 Carbon (not to host
it). The research shows the cost is in prompt processing, not in what is sent:

- **The local models:** llama-server already reuses the longest matching prefix of the
  previous prompt. Re-processing happens only when something rewrites earlier context,
  so measure first, then fix whatever breaks the prefix.
- **Carbon:** Gemini 4 caches repeated prefixes implicitly. Crush can reach it through
  its native Gemini provider, which the default build patches out, or through Google's
  OpenAI-compatible endpoint.

No server here keeps the conversation for Crush (llama.cpp rejects
`previous_response_id`), so moving off the OpenAI-style API buys nothing locally. Done
means the cache-hit rate is measured and the prefix breakers are fixed, and Crush
answers from Carbon in with-internet mode.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-15):** "see about
  google apis, and see what they've done with carbon etc. last I knew, every tool call
  took the full context and processed it again, which caused a huge waste of tokens.
  I'd like to not have that happen if I don't need to, so if we need to move off of the
  openai api, so be it." And: "we aren't self hosting the google stuff like carbon, but
  I'd like to be able to connect to it if I can."
- **The local link:** the crushrc registers each llama-server port as a `llamacpp`
  provider, which Crush serves through Fantasy's `openaicompat` provider (Chat
  Completions) → `github.com/charmbracelet/openai-go` → 127.0.0.1:808x.
- **What the repo already knows about llama-server's cache:**
  `tasks/reference/llama-server-memory-and-flags.md` §3 covers `--cache-prompt`
  (prefix reuse, on by default), `--cache-reuse`, `--swa-full`, `--ctx-checkpoints`
  and `NP=1`.
- **What goes into the prompt:** `tasks/reference/crush-context-assembly.md` (system
  prompt pieces, including git status, and what `tools/measure_context.py` counts).
- **Google is patched out by default:** decision D5 in
  `tasks/reference/dependency-network-audit.md` (`PATCH_OUT_GOOGLE_PROVIDER ?= 1`,
  `client/patches/no-google-provider.patch`) removes Fantasy's Gemini and Vertex
  providers and the genai, `cloud.google.com/*` and grpc modules.
- **The two network modes:** `tasks/reference/client-network-modes-and-launchers.md`.
  Only with-internet mode (`client/runCrushWithInternet.sh`, `--network=host`) can reach
  Google; no-internet mode is `--network=none`.

## Findings (2026-12-15)

### Where the "full context every tool call" cost comes from

- **Every chat API is stateless in Crush.** Each turn, including each tool result,
  Crush sends the whole conversation: system prompt, tool schemas, history. That holds
  for v0.89.0 and v1.0.0. Fantasy's OpenAI Responses provider supports
  `previous_response_id` (server-side chaining), but nothing in Crush's `internal/`
  sets it.
- **Sending is cheap; prompt processing is the cost.** Over loopback, resending is
  bytes. The expensive part is the server running prefill over tokens it has not seen.
  - llama-server keeps the slot's KV cache and, with `--cache-prompt` (default on),
    prefills only the tokens after the longest common prefix with the last request.
    When the prefix matches, a tool call costs only the new tokens.
  - When something earlier in the prompt changes, everything after the change is
    processed again. That is the waste the maintainer remembers.
- **llama.cpp cannot hold the conversation for the client.** At the pinned
  `LLAMACPP_TAG` v1.1.1, `/v1/responses` exists, but `tools/server/server-chat.cpp`
  throws "llama.cpp does not support 'previous_response_id'" when it is set. So the
  Responses API, or any other API shape, cannot avoid the resend locally; it would only
  change the wire format.
- **What can break the prefix**, each to be checked by measurement:
  - **v1.0.0's compaction trims old tool output** once the context fills, rewriting
    earlier messages. `option compaction prune-tool-results false` keeps them.
  - **Per-turn content in the system prompt**, such as git status, if Crush re-reads it
    each turn (`crush-context-assembly.md` counts 650 tokens for it).
  - **Reasoning dropped from history:** a chat template that removes earlier turns'
    thinking re-renders the prompt differently from what the slot cached. Glimmer
    always reasons (`llama-server-memory-and-flags.md` §4).
  - **Sliding-window and hybrid models:** without `--swa-full`, a windowed cache can
    restore only from a checkpoint (`--ctx-checkpoints`), so a mismatch far back costs
    more than on a plain cache.
  - **More than one slot,** or a second client, evicting the slot. The repo already pins
    `NP=1`.
  - **Model switches** (`ctrl+l`) and sub-agents: each has its own prompt and reaches
    the server as a different prefix.
- **How to measure it, without new code:**
  - llama-server returns `usage.prompt_tokens_details.cached_tokens` with every
    response (`tools/server/server-task.cpp`), and its log prints the prompt-processing
    counts per request.
  - Fantasy maps `cached_tokens` to `CacheReadTokens` in Crush's usage
    (`fantasy/providers/openai/language_model_hooks.go`).
  - Healthy: cached tokens close to the prompt size on every tool-call turn.

### Google's side: Gemini 4 Carbon, caching, the Interactions API

- **Gemini 4 Carbon** (`gemini-4-carbon`) is Google's model for agentic coding,
  available to developers from 2026-11-10.
  - Paid tier only, with a 1M-token context window.
  - Google says requests to `gemini-4-argon` route to Carbon from 2026-12-15.
  - Third-party guides quote $2/$10 per million input/output tokens until 2026-11-30,
    then $4/$20. Check Google's pricing page before relying on these numbers.
- **Caching on Gemini 4:**
  - Implicit caching is on by default: a request that repeats a recent prefix pays a
    discounted rate for the cached part. The sources disagree on the discount (75% or
    90%).
  - Explicit caching (`cachedContents`) is not supported from Gemini 4 Argon onward.
  - So on Carbon, as on llama-server, a stable prefix is what saves tokens. Crush's
    resend is then billed mostly at the cached rate, not at the full rate.
- **The Interactions API** keeps the conversation on Google's server:
  - The client passes `previous_interaction_id` and sends only the new turn.
  - Storage is on by default, with paid-tier retention of 55 days.
  - Sources disagree on whether it is GA or beta.

  Neither Fantasy nor Crush uses it: Fantasy's Gemini provider calls `GenerateContent`
  with the full history. Using it would mean new provider code in Fantasy, upstream or
  as a local patch.

### How Crush v1.0.0 can reach Carbon

- **(a) The native Gemini provider.** A provider with id `gemini` is built by
  `buildGoogleProvider` (`internal/agent/coordinator.go`) with Fantasy's `google`
  provider (genai SDK, base URL `https://generativelanguage.googleapis.com`).
  - It keeps Gemini's reasoning metadata between turns: `google.ReasoningMetadata` in
    `internal/message/content.go`.
  - It needs a build with `PATCH_OUT_GOOGLE_PROVIDER=0`, which puts genai, grpc and the
    `cloud.google.com` auth modules back into the binary. The Vertex path and its GCE
    metadata probe come back too, unless the patch is split.
- **(b) Google's OpenAI-compatible endpoint.** A custom provider of type `completions`
  with base URL `https://generativelanguage.googleapis.com/v1beta/openai/` goes through
  the same `openaicompat` code as the local models. It needs no patch change.
  - Unverified for Carbon: whether that endpoint carries Gemini's thought signatures
    through multi-turn tool calls.
  - If it does not, tool use can fail or lose reasoning. The pilot answers it.
- **Either way:** it only works in with-internet mode. The API key needs a home that is
  not baked into the image (Open question 3). The model country gate
  (`MODEL_COUNTRIES`) governs the models served on the Mac, not cloud providers.

## Plan

1. **Measure locally (the maintainer's machines).** With v1.0.0 and the defaults, run
   a session with a dozen tool calls on Glimmer and on Gemma. Record `cached_tokens`
   against prompt tokens per request, from llama-server's log or the responses. Write a
   small `tools/` script if reading the log by hand is slow.
2. Fix each prefix breaker the measurement shows: crushrc options such as
   `prune-tool-results false`; a patch if the system prompt changes per turn; a
   llama-server flag or chat-template variable if reasoning stripping is the cause.
   Re-measure after each one change.
3. Record the results in `tasks/reference/llama-server-memory-and-flags.md` (a section
   on prefix reuse in agent sessions) and in `tasks/reference/crush-context-assembly.md`.
4. **Carbon pilot** on the route the maintainer picks (Open question 1): a crushrc
   `provider add` for Carbon, used only when an API key is present, then a tool-using
   session in with-internet mode. Check that tool calls keep working across turns and
   that the usage shows cache reads.
5. If (a) is chosen: change D5's default or split the patch (Open question 2), re-run
   the patch sweep, and update `tasks/reference/dependency-network-audit.md`.
6. Interactions API support: only if the maintainer wants it after the measurements. It
   would be a separate task, ideally upstream in github.com/charmbracelet/fantasy.

## Open questions

1. Reach Carbon through (a) Fantasy's native Gemini provider, which needs the Google
   SDKs back in the build, or (b) Google's OpenAI-compatible endpoint, which needs no
   patch change but is unverified for tool calls? Recommended: try (b) first in the
   pilot, and fall back to (a) if tool calls break.
2. If (a): turn `PATCH_OUT_GOOGLE_PROVIDER` off by default, or split it so the Gemini
   API comes back while Vertex and its GCE metadata probe stay patched out?
   Recommended: split.
3. Where does the Gemini API key live? (a) A host file mounted read-only at run time
   and read by the crushrc, or (b) an environment variable passed from the host by
   `runCrushWithInternet.sh`? It must never be baked into the image either way.
   Recommended: (a), mounted only in with-internet mode.
4. Should the measurement come first, before any change to the local setup?
   Recommended: yes; the cause of any reprocessing decides the fix.

## Sources

- Gemini 4 Carbon model page: https://aistudio.google.com/docs/models/gemini-4-carbon
- Google launch post:
  https://blog.google/innovation-and-ai/technology/developers-tools/gemini-4-carbon-developers/
- Gemini 4 Carbon developer guide (Google Cloud):
  https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-4-carbon
- Third-party pricing guide: https://apidog.com/blog/gemini-4-carbon-api/
- Gemini API context caching: https://ai.google.dev/gemini-api/docs/caching
- Implicit caching announcement:
  https://developers.googleblog.com/en/gemini-2-5-models-now-support-implicit-caching/
- Interactions API: https://ai.google.dev/gemini-api/docs/interactions and
  https://ai.google.dev/gemini-api/docs/migrate-to-interactions
- llama.cpp Responses API work: https://github.com/ggml-org/llama.cpp/issues/19138
  (the `previous_response_id` refusal is in `tools/server/server-chat.cpp` at tag
  v1.1.1)
- Crush v1.0.0 source: `internal/agent/coordinator.go`, `internal/config/load.go`,
  `charm.land/fantasy` v0.48.4 `providers/google` and `providers/openai`
