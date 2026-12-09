# Verify Qwen 4 35B-A3B on the Mac: build v1.1.1 for Metal, serve, smoke, measure

**Status:** blocked — human-gated; only the maintainer can run the Metal build and the
Crush check. Created 2026-12-09 at the archive of
`tasks/archive/2026/12/09/add-qwen4-35b-model.md`.

**Priority:** 4

**Difficulty:** 2

**Blocked on:** the maintainer running the `[MAC]` and `[CONTAINER]` steps below on the
Mac Studio and the Linux host.

**Recheck:** `[MAC]` `cd server && make probe MODEL=qwen4` → JSON with
`"id":"qwen4-35b"` means the Mac side is done. `[CONTAINER]` Crush's model dialog
(ctrl+l) listing "Qwen 4 35B-A3B" means the client side is done. Both true = cleared.

## BLUF

The `qwen4` row and the llama.cpp v1.1.1 pin were added and smoke-tested on CPU in the
sandbox. Four things are not yet known:

- whether v1.1.1 builds for Metal on the Mac;
- whether `make serve MODEL=qwen4` fits the 36 GB machine's GPU working set at 64K;
- how fast it runs;
- whether Crush works with it.

Run the steps, record the numbers here, and correct
`tasks/reference/llama-server-memory-and-flags.md` ("Qwen 4 35B-A3B") with them.

## Steps

1. `[MAC]` `cd server && make llama`. This moves the checkout to v1.1.1 and rebuilds;
   `rm -rf llama.cpp/build` first if the configure step fails.
2. `[MAC]` `make pull MODEL_COUNTRIES=CN` (about 36 GB for the two Qwen 4 shards). The
   pull verifies them against `models.CHECKSUMS`, which already pins both.
3. `[MAC]` `make serve MODEL=qwen4 MODEL_COUNTRIES=CN`. Record the Metal lines: the
   `recommendedMaxWorkingSetSize`, the model buffer, the KV buffer and the compute
   buffer sizes.
4. `[MAC]` In another terminal, `make smoke MODEL=qwen4` must reply `OK`.
5. `[CONTAINER]` Open a session with the tunnel forwarding 8086 (the launchers do this
   now). Pick "Qwen 4 35B-A3B" with ctrl+l and give it one task that uses tools.
6. Optional: `make serve MODEL=qwen4 MODEL_COUNTRIES=CN CTX=131072`. If it fits, raise
   `MODEL_CTX_qwen4` and the crushrc `--context-window` together.
7. Optional: measure MTP. Add `--spec-type draft-mtp --spec-draft-n-max 1` (the Atomic
   Chat guide's flags, about 1.5 GB more) to `MODEL_ARGS_qwen4` for one run, and compare
   the tokens/s.
8. Check that Glimmer, Gemma and Inkling still serve on v1.1.1: `make serve MODEL=<m>`,
   then `make smoke MODEL=<m>`.

## Results

(fill in)
