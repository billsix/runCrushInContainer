# Bump Crush v0.89.0 → v1.0.0, port the patches, audit the new egress, build on UBI 9

**Done:** 2026-12-15 (started 2026-08-22 as the v0.90.0 bump; re-scoped 2026-12-15).
What needs the maintainer's machines stays in three blocked tasks, listed at the end.

## The request

William Emerison Six <billsix@gmail.com>, 2026-12-15: "I have decided to version bump to
the newest version. I do want to be able to run on rhel 9 ubi, and if that means that as
part of the Dockerfile build, that it has to build a newer version of the golang runtime
etc, so be it. … I'd like for my patches to be updated to the newest version, and also
tell me if there's new network enabled stuff that needs to be patched out like the
others."

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-15; every recommendation taken)

1. The airgap check no longer gates the bump; run it once on the new pin.
2. "Run on RHEL 9 UBI" means the whole client image, chosen by a `BASE` build argument,
   with EPEL; the language servers RHEL lacks are accepted as missing there.
3. Four new patches, each defaulting to `1`: ChatGPT sign-in, Grok sign-in, generic
   plugin OAuth with the quota fetch, and `crush plugin install|update`. MCP channels
   get no patch.
4. A Go newer than the base's comes from a vendored official go.dev tarball, checked
   against its SHA-256.
5. The agent runs GNU coreutils, not Turtle.
6. The integrated pinentry and the ssh askpass are turned off.

## What was done

- **Pin:** `CRUSH_TAG` v1.0.0 (`4ffa23c99ecc5d125c5770605bbe2999f10dd9f0`, released
  2026-12-10) in `client/Makefile`, `client/Dockerfile` and the build-script examples.
  v1.0.0 needs Go 1.27.4 and vendors 202 modules (v0.89.0: 213).
- **Patches:** `crush-lsp-router-notif.patch` removed (fixed upstream in powernap
  v0.1.7). Seven drifted patches regenerated from real edits of the vendored v1.0.0
  tree; `no-azure`, `no-bedrock-aws` and `crush-shell-history` rewritten (Fantasy's
  Azure provider no longer uses the Azure SDK; Bedrock now has its own Fantasy package;
  the history dialog was ported to v1.0.0's `pickerRow`/`newPickerFrame` API). Four new
  patches: `no-chatgpt-oauth`, `no-grok-oauth`, `no-plugin-oauth`, `no-plugin-install`,
  each guarding the request-making functions with an error that names the flag. Twenty
  patches in all.
- **Audit:** `tasks/reference/dependency-network-audit.md` re-done for v1.0.0 (§3a,
  D13–D16, the flag index). `tools/sweep_egress_patch_combos.sh`: "49 combinations
  applied, reversed, and verified byte-identical", builds and patch tests included.
- **EL9 base:** `make image BASE=registry.access.redhat.com/ubi9/ubi`.
  `client/entrypoint/01-install-base-el9.sh` installs the Fedora scripts' package lists
  with EPEL 9 and dnf `strict=0`, and puts the pinned `ty` wheel into a python3.11
  `/venv`. `03-build-crush.sh` uses the base's Go when it meets the `go.mod` floor, else
  the pinned go.dev tarball (`GO_VERSION`/`GO_SHA256`, offline from `/vendor/go`, filled
  by the new `entrypoint/vendor/vendor-go.sh`). `GOTOOLCHAIN=local` throughout. The
  commented-out RHEL 9 Dockerfile block is gone.
- **crushrc:** `option coreutils system` and `option pinentry-integrated false`.
- **Docs re-pinned to v1.0.0:** `crush-capabilities.md`, `crush-prompt-history.md`,
  `crush-lsp-integration.md` (with measured UBI results), `crush-context-assembly.md`,
  `architecture.md` (new "EL9 base"), both copies of `container-file-layout.md`,
  `image-build-and-storage-pipeline.md`, `gemma-4-alongside-glimmer.md`, `CLAUDE.md`,
  `README.md`.

## Verification (in the dev sandbox, 2026-12-15)

- `make image` built on Fedora 45 (Go 1.27.5 from Fedora) and with the UBI 9 base (Go
  1.27.4 from UBI, exactly the floor). Both logs show the 17 default-on patches applied
  and "CRUSH_LSP_ROUTER_VERIFY: PRESENT". In each image `crush --version` printed
  `v1.0.0+dirty` and `crush models` loaded the crushrc.
- Fedora: all six declared language servers on `PATH`. UBI: `ty 0.0.80`, `gopls`,
  `clangd`; no `rust-analyzer`, `bash-language-server`, `glsl_analyzer`, emacs or tmux.
  Of 470 Fedora package names, 264 installed on UBI (the repoquery snapshot had said 295
  exist; `strict=0` also skips packages whose dependencies are missing).
  `tools/ty_lsp_probe.py` got documentSymbol answers from `ty server` in both images.
- The go.dev fallback, forced with a 1.27.5 floor in the UBI image: downloaded,
  "go1.27.5.linux-amd64.tar.gz: OK", `go version go1.27.5`. The version comparison also
  handles Fedora's `1.27.5-X:nodwarf5`.
- `make vendor` vendored v1.0.0, the ty wheel, elan/Lean and Go (SHA-256 matches the
  pin). `03-build-crush.sh` with `CRUSH_VENDORED=1` built Crush under `--network=none`
  in the UBI image.
- The default-patch binary's 146 modules include no Google or AWS SDK, and neither the
  Azure managed-identity nor the GCP metadata probe. Under `strace -e connect`, a
  `crush run` connected only to `127.0.0.1:8080`–`8086` and the display sockets.
- Both crushrc options are parsed (a bad value for either exits 1 with "expects …").
- The format gate passes, and a second run changes nothing.

## Judgment calls

- `CRUSH_LSP_ROUTER_VERIFY` stays, always on, as a check that the upstream router fix is
  still present, rather than removed with the patch.
- The ssh askpass has no switch in v1.0.0; the crushrc comment says so. No key enters
  the container, so it has nothing to unlock.
- The sweep skips upstream `TestOAuthGeneric*` tests (`PATCH_TEST_SKIP`): they fail by
  design when `no-plugin-oauth.patch` removes what they test.
- The history dialog's item ID became the item's index, fixing duplicate IDs for
  repeated prompts; a doc comment in `ui.go` that the old patch split was rejoined.
- The ty pin stays 0.0.80, the version proven on RHEL 9.
- `entrypoint/install-mdformat.sh` is byte-identical to runClaudeInContainer's and was
  not edited; on EL9 the Dockerfile runs it with python3.11 first on `PATH`.
- `BASE` installs with `strict=0` so a partial package list does not fail the build; the
  missing names are printed.

## Left for the real machines

- `tasks/verify-vendored-airgap-rebuild.md`: the full offline image build on the airgap
  box (decision 1).
- `tasks/verify-language-servers-on-rhel9.md`: Crush's `lsp_*` tools answering, driven
  by a model, on Fedora and RHEL 9.
- `tasks/disable-crush-telemetry.md`: the with-internet egress watch while the model
  answers.
- An `@path` import and the model answering at v1.0.0 were not checked: no model server
  runs in the sandbox.

## Ad-hoc scripts

`tasks/adhoc/bump-crush-to-v1.0.0/regen_patch.sh` became `tools/regen_crush_patch.sh`.
`add_egress_guards.py` (inserted the four new patches' guards) and
`discover_el9_packages.sh` with its `data/` snapshot (which Fedora package names UBI 9 and
EPEL 9 carry) were one-shot and were removed at archive; they are in commit `068bbb3`.
