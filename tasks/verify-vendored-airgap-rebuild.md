# Verify the vendored offline rebuild on a real airgapped system

**Status:** blocked — real-machine verification, cannot be done in the dev sandbox (22
GB image; no airgapped box here). Split out 2026-08-22 from the now-implemented
vendoring work (`tasks/archive/2026/08/22/vendor-build-sources-for-airgap-rebuild.md`).

**Priority:** 3

**Difficulty:** 3

**Started:** 2026-08-22

**Blocked on:** the maintainer running the vendored rebuild on a real airgapped box.

**Recheck:** the maintainer runs the Steps below on the airgap box; cleared =
`cd client && make image CRUSH_VENDORED=1` succeeds with no network, `crush --version`
reports the pinned tag, and `server/llama.cpp` builds offline.

**Sandbox result at Crush v1.0.0 (2026-12-15):** `make vendor` filled `client/vendor/`
(Crush at v1.0.0, the ty wheel, elan/Lean, and Go 1.27.5 with its pinned SHA-256).
`03-build-crush.sh` with `CRUSH_VENDORED=1` and the default patches then built Crush
under `podman run --network=none` in the UBI 9 image. That covers the Crush step only;
the image's dnf layers need the airgap box's mirror, so the Steps below still need the
real box.

## BLUF

Prove on a real airgapped box that the vendored sources suffice: the client image
rebuilds with no network from `client/vendor/`, and the vendored `server/llama.cpp` +
GGUF are present and build offline. "Done" = the "Done when" bullets below hold, or any
network reach is captured as a vendoring gap.
`tasks/archive/2026/12/15/bump-crush-to-v1.0.0.md` no longer waits on this; this
verification is run once, on the v1.0.0 pin (the maintainer's decision, William Emerison
Six <billsix@gmail.com>, 2026-12-15).

## Context

Read first: `tasks/archive/2026/08/22/vendor-build-sources-for-airgap-rebuild.md` (the
implementation) and "Offline / airgap rebuild — vendoring" in
`tasks/reference/architecture.md`. The online default-flag build was verified
2026-08-29; only the offline path is new.

Confirm the **vendoring is complete and offline-buildable** on a real airgapped box: the
client image rebuilds with no network, and the vendored server sources (llama.cpp +
GGUF) are present and buildable for the box's own hardware. Scope note: **the airgap box
needn't be a Mac** (may be NVIDIA/Linux), and building/running the *server* there is the
operator's own concern — this task verifies what the vendoring *provides*, not a
specific serve setup. The core mechanism (`go mod vendor` +
`GOPROXY=off go build -mod=vendor`) is already proven in isolation; this is the
full-system, real-hardware proof.

**Update (2026-08-29): the patch model changed under this task — verify the NEW flow.**
The vendored tree is now COMPLETE and UNPATCHED (`vendor-crush.sh` applies no patches;
the earlier stale-tree drift, where the on-disk tree predated
`crush-no-update-check.patch`, is resolved — the tree was regenerated pristine). ALL
thirteen patches apply at build time in `entrypoint/03-build-crush.sh`, each behind a
`PATCH_OUT_<X>` / `CRUSH_AT_IMPORT` flag (see
`tasks/reference/dependency-network-audit.md` §5 and
`tasks/archive/2026/08/29/implement-egress-patch-flags.md`). So the offline rebuild this
task verifies now also exercises the flag-guarded patch application. (The ONLINE
default-flag build + smoke test was already verified on the real machine 2026-08-29 —
`tasks/archive/2026/08/29/implement-egress-patch-flags.md`; this task's remaining
novelty is the OFFLINE/vendored path with no network.)

## Steps

1. **[ONLINE] Vendor.** From the repo root: `./vendor.sh` — runs the vendoring **inside
   the client image**, so the host needs only **podman + make**. Populates
   `client/vendor/crush`, `server/llama.cpp` (full history), `server/models/` GGUF.
   (Per-side equivalents: `make -C client vendor`, `make -C server vendor`.)
2. **Transport.** Plain `tar`/`zip` the whole repo (its gitignored `client/vendor/`,
   `server/llama.cpp`, `server/models` ride along — NOT `git archive`); move it to the
   airgapped box.
3. **[AIRGAP] Client rebuild, no network.** `cd client && make image CRUSH_VENDORED=1`.
   Ideally with the network physically cut, to prove no `git`/`go` fetch happens.
   Confirm the build succeeds and `crush --version` reports the pinned tag.
   - **SELinux gotcha:** if the `--volume …:/vendor/crush:ro` build mount is denied on
     an enforcing host, switch `CRUSH_VENDOR_FLAGS` in `client/Makefile` to `:ro,z`.
4. **[AIRGAP] Server sources present + buildable (operator's own build).** Confirm
   `server/llama.cpp` is a full checkout and `server/models/<gguf>` is present, and that
   llama.cpp builds offline for the local backend (e.g.
   `cmake -S server/llama.cpp -B build -DGGML_CUDA=ON && cmake --build build`). The
   exact backend/build/run is yours — this step only checks the vendored sources suffice
   with no network.

## Done when

- The client image builds on the airgapped box from `client/vendor/` with no network,
  `crush` runs.
- The vendored `server/llama.cpp` builds offline for the box's backend and the vendored
  GGUF is present.
- If any step reaches for the network, capture what and where — that's a vendoring gap
  to fix (feed it back into the archived vendoring task's approach).

## Cross-links

- `tasks/archive/2026/08/22/vendor-build-sources-for-airgap-rebuild.md` — the
  implementation this verifies.
- `tasks/reference/architecture.md` — "Offline / airgap rebuild — vendoring".
- `tasks/archive/2026/12/15/bump-crush-to-v1.0.0.md` — the bump to v1.0.0 (Go 1.27.4
  floor), done 2026-12-15; this verification is owed once on that pin.
