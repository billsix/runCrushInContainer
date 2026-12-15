# Measure prefix reuse on the real machines, and pilot Gemini 4 Carbon

**Status:** blocked

**Priority:** 6

**Difficulty:** 4

**Started:** 2026-12-15

**Blocked on:** the maintainer's machines: a llama-server on the Mac serving a model,
the client on the Linux host, and (for the Carbon half) a paid-tier Gemini API key in a
host file.

**Recheck:** `[MAC]` `make serve MODEL=glimmer`, then on the Linux host
`python3 tools/watch_prefix_reuse.py` prints `watching 8080`. Cleared when it does.

## BLUF

The tools for both halves are in place; what is left needs the maintainer's machines.
Measure how much of each prompt llama-server reuses during a tool-using Crush session,
fix whatever breaks the prefix, and run one tool-using session against Gemini 4 Carbon
through Google's OpenAI-compatible endpoint. Done = the reuse numbers and the Carbon
result are recorded in the reference docs named below.

## Context

Follow-on from
`tasks/archive/2026/12/15/reduce-context-reprocessing-and-google-apis.md`, which holds
the research, the decisions (William Emerison Six <billsix@gmail.com>, 2026-12-15) and
what was built:

- `tools/watch_prefix_reuse.py` polls each model port's `/slots` and prints, per
  request, the prompt size, the reused prefix and the tokens evaluated, then a summary
  on Ctrl-C. Mechanism: `tasks/reference/llama-server-memory-and-flags.md`, "Prefix
  reuse in an agent session".
- `client/entrypoint/crushrc` registers `gemini-carbon/gemini-4-carbon`
  (OpenAI-compatible endpoint, 1M context window) only when `/run/gemini/api-key`
  exists. `client/Makefile` mounts the host's `GEMINI_API_KEY_FILE` (default
  `~/.config/runcrush/gemini-api-key`) there read-only, in with-internet mode only.
  Checked in the sandbox: with a key file `crush models` lists Carbon, without one it
  does not, and the key appears in no file Crush writes. No request has gone to Google.

## Steps

1. **[MAC]** `make serve MODEL=glimmer`. **[LINUX HOST]** start the tunnel and
   `python3 tools/watch_prefix_reuse.py` in a second terminal, then run a Crush session
   with about a dozen tool calls (read, edit, run a test). Ctrl-C the watcher. Repeat
   with `MODEL=gemma`.
2. For each request after the first with a low reused share, find what changed in the
   earlier context (the `crush-context-debug.patch` build, `CRUSH_CONTEXT_DEBUG=1`, logs
   the system prompt). Candidates: crushrc options such as tool-result pruning, a
   per-turn system prompt change, reasoning stripping, a sub-agent sharing the slot.
   Change one thing, re-measure.
3. Record the numbers and fixes in `tasks/reference/llama-server-memory-and-flags.md`
   (replace "No session has been measured yet") and
   `tasks/reference/crush-context-assembly.md`.
4. **Carbon:** put the key in `~/.config/runcrush/gemini-api-key` (mode 600), start
   `client/runCrushWithInternet.sh`, pick Gemini 4 Carbon with `ctrl+l`, and run a
   tool-using session. Check tool calls work across turns, and in Google AI Studio's
   usage that later requests show cached tokens.
5. If tool calls break through the OpenAI-compatible endpoint: split
   `no-google-provider.patch` so the Gemini API comes back while Vertex and its GCE
   metadata probe stay patched out (decision 2 of the archived task), re-run
   `tools/sweep_egress_patch_combos.sh`, and update
   `tasks/reference/dependency-network-audit.md`.

## Open questions

None.
