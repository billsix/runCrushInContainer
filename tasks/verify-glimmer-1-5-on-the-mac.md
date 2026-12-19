# Verify Muse Glimmer 1.5 on the Mac: serve, smoke, measure, try it in Crush

**Status:** blocked — human-gated; only the maintainer can run the Metal server and the
Crush check. Created 2026-12-19 at the archive of
`tasks/archive/2026/12/19/investigate-and-add-muse-glimmer-1-5.md`.

**Priority:** 4

**Difficulty:** 2

**Blocked on:** the maintainer running the `[MAC]` and `[CONTAINER]` steps below on the
Mac Studio and the Linux host.

**Recheck:** `[MAC]` `cd server && make probe MODEL=glimmer15` → JSON with
`"id":"muse-glimmer-1-5"` means the Mac side is done. `[CONTAINER]` Crush's model dialog
(ctrl+l) listing "Muse Glimmer 1.5 30B" means the client side is done. Both true =
cleared.

## BLUF

The `glimmer15` row (Meta's Muse Glimmer 1.5, port 8087, US) was added, its two files
were pinned, and it was smoke-tested on CPU in the sandbox at the existing llama.cpp
pin, v1.1.1. Done here means the Results section holds the Mac's numbers and
`tasks/reference/muse-glimmer-1-5.md` is corrected with them. Not yet known:

- whether `make serve MODEL=glimmer15` fits the 36 GB machine's GPU working set at
  131072 (estimated at about 18.5 GB);
- how fast it runs on Metal, with and without the DFlash-2 drafter;
- whether Crush works with it, and whether the crushrc's new `try_model` line loads;
- whether a larger window is worth serving.

## Context

- What the model is, its licence and usage policy, the memory estimate and the sandbox
  measurements: `tasks/reference/muse-glimmer-1-5.md`.
- What was done and decided:
  `tasks/archive/2026/12/19/investigate-and-add-muse-glimmer-1-5.md`.
- The llama.cpp pin did not move, so step 1 of `tasks/verify-qwen4-on-the-mac.md` (build
  v1.1.1 for Metal) is the same build this task needs. Do it once.

## Steps

1. `[MAC]` `cd server && make llama`, unless the v1.1.1 Metal build already exists.
2. `[MAC]` `make pull`. The default `US` set now includes `glimmer15`: 15.7 GB for the
   text model and 1.9 GB for its drafter. The pull verifies them against
   `models.CHECKSUMS`, which already pins both.
3. `[MAC]` `make serve MODEL=glimmer15`. Record the Metal lines: the
   `recommendedMaxWorkingSetSize`, the model buffer, the KV buffer and the compute
   buffer sizes.
4. `[MAC]` In another terminal, `make smoke MODEL=glimmer15` must reply `OK`. The target
   asks for 256 tokens, because this model reasons before it answers; check that
   `make smoke` still replies `OK` for the model you normally serve.
5. `[CONTAINER]` Open a session with the tunnel forwarding 8087 (the launchers do this
   now). Pick "Muse Glimmer 1.5 30B" with ctrl+l and give it one task that uses tools.
   This is also the first run of the edited crushrc in a built image.
6. `[MAC]` `make serve MODEL=glimmer15 DRAFT=1`, the same task again, and compare the
   tokens/s. In the sandbox's CPU run the drafter loaded and 26% of drafted tokens were
   accepted; that says nothing about Metal speed.
7. Optional: `make serve MODEL=glimmer15 CTX=262144` (estimated at about 20.3 GB). If it
   fits and a cold prompt of that size is tolerable, raise `MODEL_CTX_glimmer15` and the
   crushrc `--context-window` together.
8. Optional: lower the reasoning effort for one session
   (`--chat-template-kwargs '{"reasoning_effort":"high"}'` appended to
   `MODEL_ARGS_glimmer15`; the default is xhigh) and compare the time per turn.

## Open questions

Left for the maintainer by the agent, 2026-12-19; none blocks the steps above.

1. Answered (William Emerison Six <billsix@gmail.com>, 2026-12-19): `glimmer15` is the
   default model now (`MODEL ?=` in `server/Makefile`, and the crushrc's pin when no
   port answers), before the Mac run. It goes back to `glimmer` only if the run on the
   36 GB Mac Studio shows it does not work well. `FULL=1 ./vendor.sh` still fetches the
   first Glimmer's quants and full weights; it passes `MODEL=glimmer`.
2. Should the first Glimmer's row be removed once 1.5 is verified, as
   `tasks/decide-granite-keep-or-remove.md` asks for Granite?
3. Should the server load the vision projector for 1.5? It needs a llama.cpp pre-release
   (b13468 or later) today, and no model here is served with a projector.

## Results

(fill in)
