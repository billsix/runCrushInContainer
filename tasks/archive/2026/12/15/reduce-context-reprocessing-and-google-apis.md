# Stop re-processing the whole context on every tool call; connect to Gemini 4 Carbon

**Done:** 2026-12-15. The measurement and the Carbon pilot need the maintainer's
machines and moved to `tasks/measure-prefix-reuse-and-pilot-carbon.md` (blocked).

## The request

William Emerison Six <billsix@gmail.com>, 2026-12-15: "see about google apis, and see
what they've done with carbon etc. last I knew, every tool call took the full context
and processed it again, which caused a huge waste of tokens. I'd like to not have that
happen if I don't need to, so if we need to move off of the openai api, so be it." And:
"we aren't self hosting the google stuff like carbon, but I'd like to be able to connect
to it if I can."

## What was found

The research is harvested into `tasks/reference/hosted-gemini-carbon.md` (Carbon, Gemini
caching, the Interactions API, the two ways Crush can reach it) and
`tasks/reference/llama-server-memory-and-flags.md`, "Prefix reuse in an agent session".
In short:

- Every request carries the whole conversation, with any provider; no server here keeps
  the conversation for Crush (llama-server rejects `previous_response_id`), so moving
  off the OpenAI-style API would not help locally.
- The cost is prompt processing, and llama-server and Gemini both reuse the longest
  cached prefix. A tool call is cheap unless something rewrote earlier context, so the
  fix is to measure and remove whatever breaks the prefix.
- Candidate breakers: v1.0.0's compaction trimming old tool output, per-turn content in
  the system prompt, reasoning dropped from history, a windowed cache restoring only
  from checkpoints, other slots or sub-agents, model switches.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-15; every recommendation taken)

1. Try Google's OpenAI-compatible endpoint first; fall back to Fantasy's native Gemini
   provider only if tool calls break.
2. If the native provider is needed, split `no-google-provider.patch`: the Gemini API
   comes back, Vertex and its GCE metadata probe stay patched out.
3. The Gemini API key is a host file mounted read-only, only in with-internet mode, and
   never baked into the image.
4. Measure the local cache-hit rate before changing the local setup.

## What was built

- `tools/watch_prefix_reuse.py` polls each model port's `/slots` endpoint and prints,
  per finished request, the prompt size, the reused prefix (`n_prompt_tokens_cache`),
  the tokens evaluated and the reused share, with a per-port summary on Ctrl-C. Crush
  v1.0.0 passes the response's `cached_tokens` only to its telemetry event, which the
  image disables, and llama-server's INFO log prints only the evaluated count, so the
  slot state is where the number can be read. Checked against a fake `/slots` server;
  `ruff format` and `ruff check --select ALL` (docstring-style and copyright rules
  aside) are clean.
- `client/entrypoint/crushrc` registers `gemini-carbon/gemini-4-carbon` (type
  `completions`, Google's OpenAI-compatible base URL, 1M context window) only when
  `/run/gemini/api-key` is readable. The key is resolved by Crush's `$(cat …)` at
  request time. Local models stay preselected. Catwalk v3 names the type `completions`;
  `openai-compat` still loads as a legacy alias.
- `client/Makefile` `GEMINI_API_KEY_FILE ?= ~/.config/runcrush/gemini-api-key` is
  mounted read-only at `/run/gemini/api-key` when the file exists and
  `LOCALHOST_ONLY=0`; `make -n` showed the mount with a key file, none without one, and
  none with `LOCALHOST_ONLY=1`.
- With the v1.0.0 default-patch binary and the baked crushrc, `crush models` listed
  Carbon with a key file present and not without one, and the key text appeared in no
  file under Crush's config or data directories.
- Documented in `README.md` (a note under the launchers), `CLAUDE.md` (the knob, the
  tool and the reference doc) and both copies of
  `tasks/reference/container-file-layout.md` (the mount row).

## Not done here

No request has gone to Google, and no local session has been measured; both need the
maintainer's machines and a paid-tier key. Plan steps 1–5 of the original task (measure,
fix breakers one at a time, record, Carbon pilot, the patch split only if needed) are
the follow-on `tasks/measure-prefix-reuse-and-pilot-carbon.md`. Interactions API support
was not started; it is only worth a task if the measurements call for it, and belongs
upstream in github.com/charmbracelet/fantasy.
