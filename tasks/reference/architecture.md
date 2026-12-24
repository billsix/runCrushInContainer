# runCrushInContainer — architecture & operations

**Reference document** — how the two halves fit together, the pins, and the gotchas
learned during bring-up. Not a task; update in place. Last updated 2026-09-10.

## What this is

A local coding LLM (one at a time, on fixed ports) served on a Mac, driven by **Crush**
(Charm's terminal agent, `github.com/charmbracelet/crush`) from a disposable Linux
container — a tool for developing your codebases with a private local assistant, and a
fork-friendly sibling of `github.com/billsix/runClaudeInContainer` (swap the model/agent
via Makefile vars). Two machines, one SSH tunnel:

```
[MAC]  llama.cpp (Metal) → llama-server for ONE model on its fixed port 127.0.0.1:8080–8087, OpenAI /v1
          ▲  ssh -N -L 8080:127.0.0.1:8080 … -L 8087:127.0.0.1:8087 you@mac   (run ON the Linux host)
[LINUX HOST]  localhost:8080–8087
[CONTAINER]  crush → http://127.0.0.1:808x for each port that answers  (podman run --network=host)
```

**Not a template for the codebases you build with it.** It *is* a template for the
assistant-runner itself (model, quant, and pinned tool versions are Makefile variables a
fork can swap); the codebases you build *with* it follow the container-per-project
conventions the agent is taught, which live in the personal overlay
(`ai-coding-conventions.personal.md`), not in this repo. This repo happens to follow
those same conventions for its own `client/` image, but that's incidental to its
purpose.

## Server (`server/`, macOS-native — NOT containerized)

- **llama.cpp pinned** via `LLAMACPP_TAG` (`server/Makefile`). Muse Glimmer support
  landed in release **`b10353`** (2026-08-10) — that's the Glimmer floor; Gemma 4 needs
  the conversion fix (PR #26882, 2026-08-12) and the vision handling (PR #28335,
  2026-09-04). Decision: pin the newest *known-good* tag ≥ those, chosen when building
  on the Mac (a tag isn't "known-good" until it builds+serves there). **Bumped `b10353`
  → `b10883`** (2026-09-09 release) on 2026-09-10 for Gemma 4 (maintainer's decision,
  `tasks/reference/gemma-4-alongside-glimmer.md` §6); its first Mac build+`smoke` for
  both models is the pending verification. **Bumped `b10883` → `v1.1.0`** (2026-11-26,
  the first semver release; llama.cpp's bNNNN builds are now pre-releases) on 2026-12-02
  for Inkling 2 Mini, whose `inkling2_loop` architecture needs b12611 or later
  (`tasks/archive/2026/12/02/add-inkling-2-mini-model.md`); it built and served Inkling
  on CPU in the sandbox, and its Mac Metal build is pending. **Bumped `v1.1.0` →
  `v1.1.1`** (2026-12-04, the newest non-pre-release) on 2026-12-09 for Qwen 4 35B-A3B,
  whose `model: qwen4` support (#33626) first shipped in b12969; Atomic Chat's guide
  asks for b12973 or newer (`tasks/archive/2026/12/09/add-qwen4-35b-model.md`). Muse
  Glimmer 1.5 (added 2026-12-19) did not move the pin: `v1.1.1` serves its text model
  and drafter, and its vision projector, which needs b13468 or later, is not loaded
  (`tasks/reference/muse-glimmer-1-5.md`). Build is `cmake -DGGML_METAL=ON` — Metal.
  `make llama` moves an existing checkout to `LLAMACPP_TAG` (local checkout, else
  fetch+checkout; prints the tag) — before 2026-09-10 a tag bump was silently ignored by
  a pre-existing clone. A stale `build/CMakeCache.txt` can fail the configure step (a
  cpp-httplib `OpenSSL::SSL` error on the Mac, 2026-09-10);
  `rm -rf server/llama.cpp/build` is the fix.
- **A country-gated model SET, one `MODEL=` switch, fixed ports (2026-09-10; expanded to
  5 models + `MODEL_COUNTRIES` on 2026-09-20 — full design in
  `model-registry-country-gate-and-checksums.md`).** The Makefile carries a per-model
  table (`MODELS`; per row `MODEL_REPO_<m>`, `MODEL_FILE_<m>`, `MODEL_ALIAS_<m>`,
  `MODEL_PORT_<m>`, `MODEL_COUNTRY_<m>`). `MODEL=<m>` selects the row for
  `serve`/`probe`/`smoke`/`check-repo`; `pull`/`vendor` walk the **country-allowed**
  rows (`MODEL_COUNTRIES`, default `US`). The port is `override`-fixed per row — **each
  model on its own fixed port (8080–8087), not configurable** — and the client crushrc
  now **autodiscovers** the live ports (rather than hardcoding two); the maintainer
  wanted "one way to run a server, different models on different fixed ports,
  non-configurable" so nothing downstream ever has to be told which model is where. An
  unknown `MODEL=` is a `$(error …)` naming the two valid values. One model at a time on
  a 36 GB Mac (~31 GB of weights for both). Research + trade-offs:
  `tasks/reference/gemma-4-alongside-glimmer.md`.
- **Gemma 4 row.** Repo `google/gemma-4-26B-A4B-it-qat-q4_0-gguf`, file
  `gemma-4-26B_q4_0-it.gguf` (~14.4 GB, Google's official QAT Q4_0), alias `gemma-4`.
  The 26B-A4B MoE (3.8B active) over the 31B dense: faster per token and leaves room
  next to Glimmer. The repo's `gemma-4-26B-it-mmproj.gguf` (vision) is not needed for a
  coding agent (`make pull MODEL=gemma MODEL_FILES="*mmproj*"` adds it). Apache-2.0 —
  Gemma 1–3 are NOT, never substitute a gemma-3 repo. Filenames verified via the HF API
  2026-09-10. MLX (`serve-mlx`) is Glimmer-only; the target refuses `MODEL=gemma`.
- **Glimmer row + quant.** Repo `meta-models/Muse-Glimmer-30B-GGUF`. Default **Q4_K_M**
  (~16.8 GB) — the file `Muse-Glimmer-30B-KQuant-17GB-Q4_K_M.gguf`. Quant ladder for a
  36 GB unified-memory Mac (weights + KV-cache + OS share one pool; the GPU working-set
  limit is believed to be ~24–27 GB by default, `sudo sysctl iogpu.wired_limit_mb=`
  raises it; budget in `tasks/reference/llama-server-memory-and-flags.md` §2):
  - **Q4_K_M ~16.8 GB** — default; big context headroom, fast.
  - Q5_K_M ~20–21 GB — better quality, still comfortable.
  - Q4_K_XL (dynamic) ~19.65 GB — higher-quality 4-bit, present in the repo, still fits.
  - Q6_K ~24–25 GB — near-lossless, tight; smaller context, may need a higher wired
    limit.
  - Q8_0 ~31–32 GB — too tight on 36 GB once KV-cache+OS are added. Skip. Repo extras:
    `mmproj-*` (1.4 GB vision encoder — skip for coding), `dflash-*` (1.63 GB DFlash
    drafter for speculative decoding — the row's `MODEL_DRAFT_glimmer`, used by
    `make serve DRAFT=1`).
- **Serving tuning** (`make serve`, defaults set 2026-08-19):
  - **`--parallel 1`** — one KV-cache slot for the single Crush client. Multiple slots
    split the cache; with 2 slots and a 16k context each slot is ~8k cells, too small to
    restore a cached prompt → llama-server logs `failed to restore kv cache` and
    reprocesses the prompt every turn (non-fatal, just slow). One slot gives the whole
    context to the one client.
  - **`CTX` defaults to the row's `MODEL_CTX_<m>`**: 131072 (the trained maximum) for
    Glimmer since 2026-12-08, 65536 for the other models. 64k is the floor: the
    always-loaded conventions + Crush's own ~18k-token system prompt overflowed a 32k
    window (raised 32768 → 65536 on 2026-08-21). Glimmer's KV cache is only ~1.85 GB at
    131072 because 39 of its 52 layers use a 2048-token sliding window. KEEP IN SYNC
    with each model's crushrc `--context-window`. Lower via `make serve CTX=65536`.
    Sizing: `tasks/reference/llama-server-memory-and-flags.md`.
  - **`MODEL_ARGS_<m>`** — per-model extra arguments. Glimmer's are Meta's sampling
    (`--temp 1.0 --top-p 0.95 --top-k 64`) and `--jinja`. `--cache-reuse` is
    deliberately absent: llama.cpp disables it for a sliding-window cache.
  - **`DRAFT=1`** — speculative decoding with the row's `MODEL_DRAFT_<m>` (Glimmer's
    DFlash drafter, `--spec-draft-n-max 15`). Opt-in until a Mac run measures the
    speed-up at temperature 1.0 (William Emerison Six <billsix@gmail.com>, 2026-12-08).
  - `-ngl 999` offloads all layers to Metal. **Confirm Metal engaged** from the serve
    log: healthy is ~20 t/s generation / ~170 t/s prompt eval (GPU-class; CPU would be
    ~1–3 t/s).
- **Bind loopback only** (`HOST=127.0.0.1`). The sole ingress is the SSH tunnel; never
  `0.0.0.0`.
- **Alternative backend:** MLX (`make serve-mlx`, `RadixArk/Muse-Glimmer-q4-MLX`) is
  often faster on Apple Silicon — documented, not default.
- **Download path is portable** (`make venv` + `make pull`, plain python3 +
  `huggingface_hub`), verified on Linux; only the Metal build/serve need the Mac. `pull`
  fetches both rows' GGUFs; `MODEL_FILES` (empty by default) adds extra `--include`
  patterns from the *selected* row's repo (`"*.gguf"` = every Glimmer quant, the
  `vendor.sh FULL=1` preset).

## Client (`client/`, Linux container)

- **File layout — what the Dockerfile bakes vs what the Makefile mounts over it, and the
  final container paths — is mapped in `tasks/reference/container-file-layout.md`**
  (printable via `make -C client manifest`; in the container,
  `~/.config/crush/reference/container-file-layout.md`). Consult it before citing a
  container path.
- **One image, always the full toolchain (2026-09-12):** `make image` (on the host)
  builds the full ~460-package image with all the language servers the crushrc declares.
  There is no `FULL_TOOLCHAIN` flag — image content is fixed, and `NESTED_PODMAN` is
  purely run-time launch capability, decoupled from the build. The full image is large
  (~22 GB), so build it on the host, not nested. (Until 2026-09-12 `FULL_TOOLCHAIN`
  auto-defaulted to a ~1.65 GB minimal, language-server-less image when nested — that
  silently broke LSP on `make shell NESTED_PODMAN=1`, so it was removed; rationale and
  history: `tasks/reference/nested-podman-vs-image-content.md`, superseding
  `tasks/archive/2026/09/10/minimal-client-image.md`.)
- Full runClaudeInContainer toolchain (`entrypoint/01-install-base.sh`, verbatim copy) +
  **Crush built from source at image-build time**, pinned `CRUSH_TAG` (default
  **`v1.0.0`**, bumped from v0.89.0 on 2026-12-15:
  `tasks/archive/2026/12/15/bump-crush-to-v1.0.0.md`; `github.com/charmbracelet/crush`).
  The build is `entrypoint/03-build-crush.sh`: a clone (or the pre-vendored tree) + a Go
  check + `go mod vendor` + flag-guarded patches + offline `go build -mod=vendor` — see
  "The egress patch/flag system" below; plain `go install …@tag` is not used.
- **EL9 base (2026-12-15):** `make image BASE=registry.access.redhat.com/ubi9/ubi`
  builds the same client on RHEL 9 UBI (any EL9 base: RHEL 9, CentOS Stream 9). The two
  package layers pick their script from `/etc/os-release`: on EL9,
  `entrypoint/01-install-base-el9.sh` reads the Fedora scripts' package lists, adds EPEL
  9, and installs with dnf `strict=0`, so it gets whatever of the list the base's
  repositories provide and prints the rest. UBI's repositories are a subset of RHEL's,
  so plain UBI misses more (emacs and tmux among them) than a subscribed RHEL 9 or
  CentOS Stream 9 base. The Python language server comes from the pinned `ty` wheel in a
  python3.11 `/venv` (`crush-lsp-integration.md` § RHEL 9), and the mdformat layer runs
  under python3.11, since EL9's python3 is 3.9. **Go:** `03-build-crush.sh` builds with
  the base's Go when it is at least the `go` line of Crush's `go.mod` (UBI 9.9's
  go-toolset 1.27.4 meets v1.0.0's 1.27.4), else installs the pinned go.dev tarball
  (`GO_VERSION` / `GO_SHA256` in `client/Makefile`, SHA-256 checked; offline from
  `/vendor/go`, which `make vendor` fills via `entrypoint/vendor/vendor-go.sh`).
  `GOTOOLCHAIN=local` keeps the go command from fetching a toolchain by itself.
- **Editors (2026-09-10):** `vim-enhanced` + `vim-default-editor` (so
  `$EDITOR`/`git commit` open vim) with plugins as Fedora rpms — fugitive, commentary,
  nerdtree, ale, gitgutter (`vim-airline`/`-surround` are not packaged; rpm-only by
  decision) — driven by the baked `entrypoint/dotfiles/.vimrc`, shadowed by the host's
  `~/.vimrc` when `make shell` finds one (`VIMRC_MOUNT`). No clipboard build (`"+y` is
  unavailable). Neovim present, unconfigured. Record:
  `tasks/archive/2026/09/10/vim-user-toolkit-in-base-image.md`.
- **Language servers (2026-09-10): dnf-installed, declared explicitly in the crushrc.**
  Six `lsp add` lines — python (`ty server`), go (`gopls`), c (`clangd`), rust
  (`rust-analyzer`), sh (`bash-language-server start`), glsl (`glsl_analyzer`) — every
  binary from dnf via `01-install-base.sh` (added `nodejs-bash-language-server`,
  `glsl-analyzer`). Explicit config bypasses Crush's four auto-start gates, which is
  what produced "no LSP client handles file" for Python. Rule: **dnf only** (the airgap
  mirror is dnf); toolchains Fedora ships no server for get none. Capability table + the
  RHEL 9 venv variant: `crush-lsp-integration.md` §4 and § RHEL 9.
- **Crush config is `crushrc`, NOT `crush.json`** (`client/entrypoint/crushrc`; global
  path `~/.config/crush/crushrc`). `crush.json` is deprecated. At load the crushrc
  **probes all eight model ports with `curl`** (8080 muse-glimmer, 8081 gemma-4, 8082
  granite-code, 8083 devstral, 8084 qwen3-coder, 8085 inkling-2-mini, 8086 qwen4-35b,
  8087 muse-glimmer-1-5), registers a **`llamacpp`**-type provider for each port that
  answers, and **preselects the first live one** in the `large`/`small` slots; if none
  answers (tunnel not up yet) it pins Muse Glimmer on 8080 so Crush never falls into
  onboarding. Crush never probes a pinned provider itself (mechanism and precedence in
  `crush-capabilities.md` § "Provider & model selection"). The other live models are one
  `ctrl+l` away. **`base_url` is the bare root** (`http://127.0.0.1:8080`, no `/v1`) —
  Crush appends `/v1/models` itself (`internal/discover/llamacpp.go`). A trailing `/v1`
  would double-path.
- **Provider config: `disable_default_providers` + explicit pinned model (2026-08-20).**
  The crushrc sets `option default-providers false` (so Crush offers ONLY these
  providers, never its built-in ~15-20-model Catwalk catalog) and pins each model
  explicitly with `model add muse-glimmer/muse-glimmer` / `model add gemma-4/gemma-4`
  (`--context-window`, each model's `MODEL_CTX_<m>`) + `model large|small` selections,
  rather than relying on runtime auto-discovery. **Why the change from the original
  auto-discovery design:** auto-discovery hits `/v1/models` with a 3s timeout at
  startup; if the tunnel/server isn't up, Crush deletes the provider and falls back to
  its onboarding catalog (the "15-20 models" symptom). An explicit model has no such
  dependency and works offline/airgapped. The server pins a matching stable ID via
  `--alias $(MODEL_ALIAS)` (`server/Makefile`, per model row), so `/v1/models` reports
  `muse-glimmer` / `gemma-4` instead of the raw GGUF path. Full rationale + the
  `crush models` before/after (1532 → 1):
  `tasks/archive/2026/08/20/suppress-embedded-provider-catalog.md`.
- **Permissions: never prompt; refuse `git push` (2026-12-16).** The container is the
  boundary: no internet or full internet, chosen at launch, and the maintainer accepts
  that anything mounted may be read or uploaded. So the crushrc starts Crush in
  **`yolo`** (`option default-mode yolo`), which never prompts and refuses the
  dangerous-command list, and empties that list with `permissions unblock`. The one
  refusal left is **`git push`**, added by `client/patches/crush-refuse-git-push.patch`
  (`CRUSH_REFUSE_GIT_PUSH ?= 1`): the bash and terminal tools refuse it in every mode,
  past wrappers (`env`, `nice`) and git's global options (`-C`, `-c`), and the shell
  refuses it at exec time when it turns up indirectly. Behind that,
  `client/entrypoint/shell.sh` sets
  `url.git-push-is-refused-in-this-container:.pushInsteadOf` through `GIT_CONFIG_*`, so
  a push Crush cannot see (inside `bash -c`) goes to a URL that cannot connect; a remote
  with an explicit `pushurl` escapes that guard, and the missing push credentials are
  the hard stop. Crush's built-in argument rules (`dnf install`, `go install`,
  `pip install --user`, `npm install -g`, …) are code, so `yolo` still refuses them;
  `crush -yy` (sysadmin) lifts them for one session. The allow list
  (`view edit multiedit write ls glob grep`) stays for a `--normal` session. `crush run`
  ignores `default_mode`; pass `-y`. Why v1.0.0 prompted more than v0.89.0:
  `crush-capabilities.md` ("Permissions"). Record:
  `tasks/archive/2026/12/16/crush-v1-permission-prompts-and-git-push.md`; the 2026-08-22
  file-tools-only policy it replaced:
  `tasks/archive/2026/08/22/auto-allow-local-file-tools.md`.
- **`--network=host`** (Linux-only) so `127.0.0.1:8080` in the container is the host's
  SSH-forwarded port. Opt-in **`LOCALHOST_ONLY=1`** (`make shell LOCALHOST_ONLY=1`)
  instead runs `--network=none` + a `socat` unix-socket bridge, so the container reaches
  ONLY the model — no other egress (default off). Impl:
  `tasks/archive/2026/09/20/localhost-only-network-mode.md`. The one-shot launchers
  `client/runCrushNoInternet.sh` / `runCrushWithInternet.sh` wrap either mode end-to-end
  (image → per-run `mktemp -d` → blocking ssh forward → `make shell` → trap cleanup):
  `tasks/reference/client-network-modes-and-launchers.md`.
- **SELinux: runs UNCONFINED** (`SELINUX_OPT ?= --security-opt label=disable`,
  `client/Makefile`). Without it, on an enforcing host the confined container can't
  access bind-mounted host dirs and — the case that bit us — **can't follow symlinks
  that jump out to a host path** like `/mnt/sda1` (`permission denied`), even with `:z`
  on the mount. This matches how runClaudeInContainer runs under `NESTED_PODMAN=1`. The
  `/work` mount carries no `:Z` (would be redundant and would relabel the user's
  project).
- **Nested podman (2026-08-21):** `make shell NESTED_PODMAN=1` runs podman inside the
  client so Crush can build/run a project's own containers nested (opt-in, default off).
  Flag set (`/dev/fuse`, `unmask=ALL`, `cap-add=sys_admin,mknod,net_admin`, an
  on-disk-dir inner store `/var/lib/containers` by default — RAM tmpfs opt-in via
  `NESTED_PODMAN_STORE=tmpfs`) + baked `storage.conf` (native kernel overlay) and
  `containers.conf` drop-ins. Every inner run needs `--cgroups=disabled`; the client
  itself is often nested, so project builds inside it are three-deep (run the client on
  the host for a clean level). Full detail: `tasks/reference/nested-podman-design.md`.
- **Dotfiles + host config (2026-08-20):** the Dockerfile bakes
  `client/entrypoint/dotfiles/.extrabashrc` (prompt, `ls` alias, `GPG_TTY`) via
  `COPY … /root/` + a `~/.bashrc` source line, and the Makefile conditionally mounts
  host `~/.tmux.conf` / `~/.gitconfig` / `~/.vimrc`, never `~/.gnupg`
  (runClaudeInContainer's `readlink -f` + existence-test idiom, `:Z`). See
  `tasks/archive/2026/08/20/dotfiles-and-host-config-mounts.md`.
- **`@`-import patch (2026-08-20):** the client builds a locally-patched Crush that
  recursively splices `@path` references inside context files (a feature stock Crush
  lacks). Gated on `CRUSH_AT_IMPORT` (Dockerfile ARG default `0`, Makefile default `1`):
  when `1`, the build also `git apply`s `client/patches/crush-at-import.patch`.
  **Live-verified end-to-end 2026-08-21** (a real `@secret.md` spliced into a
  `CLAUDE.md`, model returned the import-only secret). The one-shot verification harness
  (a `CLAUDE.md` with `@secret.md` + a `crush run`) lives in git history (commit
  `0f9548f`, which squashed the earlier `5d2515f`), recoverable if needed. Record:
  `tasks/archive/2026/08/21/patch-crush-for-at-imports.md`; mechanism:
  `crush-capabilities.md`.
- **No telemetry / no phone-home (2026-08-27):** Crush (v0.89.0 when audited) makes two
  unsolicited outbound calls; both are disabled in the client image. Record:
  `tasks/disable-crush-telemetry.md`.
  - **PostHog usage telemetry → `https://data.charm.land`** (`internal/event/event.go`)
    — disabled via the Dockerfile `ENV CRUSH_DISABLE_METRICS=1 DO_NOT_TRACK=1` (Crush's
    built-in opt-out, gated in `shouldEnableMetrics`; no source patch needed), plus
    `option metrics false` in the baked `crushrc` for visibility. (Prompts/responses
    were never sent — usage metadata only — but it's off regardless.)
  - **GitHub update check → `api.github.com/.../releases/latest`** (unconditional
    `go app.checkForUpdates(ctx)` in `internal/app/app.go`) — no built-in off switch, so
    disabled by `client/patches/crush-no-update-check.patch`, now behind
    `PATCH_OUT_UPDATE_CHECK ?= 1` (see the patch/flag system below). **Consequence:**
    because a patch needs a source tree, EVERY build clones (or copies the vendored
    checkout) + builds from source — the old plain `go install …@tag` path is gone.
  - Already silent, no action: `catwalk.charm.land` (provider catalog — the catwalk
    fetch is skipped when `option default-providers false` is set, source-verified
    `provider.go:175,186-188`; the one ungated path, `crush update-providers`, is
    removed by `PATCH_OUT_UPDATE_PROVIDERS_CMD ?= 1`) and `hyper.charm.land` (guarded
    out by `PATCH_OUT_HYPER ?= 1`).
- **The egress patch/flag system (2026-08-29):** the dependency network audit
  (`tasks/reference/dependency-network-audit.md`, decisions D1–D16) produced sixteen
  `PATCH_OUT_<X>` patches (D13–D16, the ChatGPT, Grok and plugin sign-in, quota and
  install paths, came with v1.0.0). With the two feature patches (`CRUSH_AT_IMPORT`,
  `CRUSH_SHELL_HISTORY`), the powernap LSP bugfix patch `crush-lsp-async.patch`
  (`CRUSH_LSP_ASYNC ?= 1`; `tasks/reference/crush-lsp-integration.md`; its companion
  router fix is upstream from powernap v0.1.7 and checked at build time) and the
  debug-only `crush-context-debug.patch` (`CRUSH_CONTEXT_DEBUG ?= 0`;
  `tasks/reference/crush-context-assembly.md`), `client/patches/` holds **twenty
  build-time patches**, each behind a defaulted flag. Defaults encode the audit's
  disposition: phone-home (telemetry, update check), the ungated catwalk command, and
  the out-of-design cloud providers and sign-ins (Google/Vertex, Bedrock/AWS, Azure,
  OpenRouter, Vercel, Hyper, Copilot, ChatGPT, Grok, plugin OAuth and plugin install)
  are **patched out by default**; the web tools and sourcegraph are **kept by default**.
  `entrypoint/03-build-crush.sh` applies the flag-selected patches identically in BOTH
  build modes (online clone+`go mod vendor`, or the pre-vendored tree), then builds
  `GOPROXY=off go build -mod=vendor`; vendor-dep patches are possible because both modes
  build from a `vendor/` tree. `vendor-crush.sh` applies **no patches** — the vendored
  tree is complete and unpatched so any flag combination builds offline. With default
  flags the v1.0.0 binary drops from 158.1 MB (179 modules) to 138.6 MB (146 modules),
  the Google and AWS SDK families un-compiled. Patch-authoring invariant: patches
  sharing files use zero-context hunks (`git apply --unidiff-zero`) and **never
  bare-delete a line another patch's hunks sit next to — deleted import lines are
  replaced by unique marker comments** so every hunk is anchored in both directions (a
  bare-deletion's reverse is an unanchored insertion; that mis-ordered re-added imports
  until fixed, 2026-08-29). Verified by `tools/sweep_egress_patch_combos.sh` (a shim for
  the `.py`): 50 flag combinations over all 21 patches applied, reversed,
  byte-identical, the interacting-group combinations compiled, and the patches' Go tests
  run on the shipped (default) combination, skipping upstream tests of a feature a
  default patch removes (`PATCH_TEST_SKIP`). It refuses to run if its patch list and
  `client/patches/` differ, or if `client/vendor/crush` is not its own git repo.
  Re-verify all patches on each `CRUSH_TAG` bump; `tools/regen_crush_patch.sh` re-ports
  one patch onto a new tag (apply the old patch with fuzz, fix the tree by hand, emit a
  clean patch with the chosen context).

## Offline / airgap rebuild — vendoring (2026-08-22)

The system can be **rebuilt on an airgapped box** by vendoring the three
internet-sourced artifacts; the base OS + toolchain (Fedora image, ~430 dnf packages
incl. `golang`) are the airgapped system's own and are **not** vendored. Implemented:
`tasks/archive/2026/08/22/vendor-build-sources-for-airgap-rebuild.md`; real-machine
airgap verification is tracked in `tasks/verify-vendored-airgap-rebuild.md`.

**The airgap deployment target is hardware-independent — the whole "Server" section
above (Mac Studio, Metal, `-DGGML_METAL=ON`, SSH tunnel) is the MAINTAINER'S DEV SETUP,
not a requirement of the airgap side.** The airgap box may well be **NVIDIA/Linux**.
This works with no vendoring changes because llama.cpp is vendored as **source** (build
it there for the local backend, e.g. `cmake -DGGML_CUDA=ON`), the GGUF is
backend-agnostic, and Crush is hardware-agnostic. Building/running the *server* on the
airgap box is the operator's concern (their hardware, their CUDA toolkit — the airgap
system's own, like dnf); vendoring only guarantees the sources are present and
offline-buildable. `server/`'s `make llama`/`serve` (Metal) are dev-box only; don't
treat them as the airgap path.

- **One-command path:** `./vendor.sh` (repo root) vendors BOTH sides **inside the client
  image**, so the online host needs only **podman + make** (the image ships
  go/git/python3 + a baked `hf`). It runs `make -C client vendor` (image + Crush) then
  `podman run … <image> make vendor` against a bind-mounted `server/` (llama.cpp +
  GGUF). Reads `CONTAINER_NAME` from `client/Makefile`. The base OS/dnf are still the
  airgap system's own; only the three internet-sourced artifacts are vendored.
  - **Model scope:** `./vendor.sh` = one GGUF per model (Glimmer Q4_K_M + Gemma 4 Q4_0,
    default); **`FULL=1 ./vendor.sh`** = those + all Glimmer quant GGUFs + Glimmer's
    full-precision weights. `vendor.sh` forwards `MODEL_FILES`/`FULL_MODEL_FILES`/
    `FULL_MODEL_REPO` (set explicitly, or preset by `FULL=1`) to the server
    `make vendor` → `pull` (see the multi-quant record:
    `tasks/archive/2026/08/22/vendor-multiple-glimmer-quants.md`).
- **Client (Crush):** `make vendor` (ONLINE) runs
  `client/entrypoint/vendor/vendor-crush.sh` inside the built image — full clone of
  Crush @ `CRUSH_TAG` + `go mod vendor`, **no patches** (the tree is the complete
  unpatched source of truth; all patches apply at build time, flag-guarded — see the
  patch/flag system above) — landing the checkout at `client/vendor/crush` (host). Then,
  on the airgap box, `make image CRUSH_VENDORED=1` bind-mounts it
  (`podman build --volume …:/vendor/crush:ro`), applies the flag-selected patches, and
  builds `GOPROXY=off go build -mod=vendor` — no network, any flag combination.
  `client/vendor/` is gitignored and kept out of the online build context by
  `client/.dockerignore` (the offline build mounts it instead).
- **`hf` is vendoring-only, flag-gated:** the `hf` CLI (for the GGUF download) is
  installed by `client/entrypoint/02-install-vendor-tools.sh` (which prefers the
  `python3-huggingface-hub` dnf package and falls back to `pip install huggingface_hub`
  on distros whose repos lack it — Fedora has it, RHEL9 doesn't) only when the image is
  built with `VENDOR_TOOLS=1` (Dockerfile `ARG VENDOR_TOOLS=0`; `vendor.sh` sets it). A
  normal/airgap `make image` leaves it off, so the **airgap dnf mirror never needs
  `python3-huggingface-hub`** — the airgap rebuild uses the vendored GGUF and never
  downloads. `server/Makefile`'s `pull` prefers the system `hf` (in-image) and falls
  back to a venv for standalone macOS.
- **Server (llama.cpp + GGUF):** `make vendor` (ONLINE) full-clones llama.cpp @
  `LLAMACPP_TAG` into `server/llama.cpp` and `make pull`s both GGUFs into
  `server/models`.
- **A fourth vendored artifact, RHEL-only (2026-09-10):** `make -C client vendor` also
  `pip download`s the `ty` wheel (`TY_VERSION`) into `client/vendor/wheels/`, and
  `make image CRUSH_VENDORED=1` mounts it at `/vendor/wheels` when present. Only the
  commented-out RHEL 9 block in `client/Dockerfile` consumes it (RHEL 9 packages no
  Python LSP); a Fedora build ignores it. `make llama` now full-clones (dropped
  `--depth 1`) and reuses an existing checkout, so on the airgap Mac it builds the
  vendored tree in place; `make serve MODEL=glimmer|gemma` reads the vendored GGUF.
- **Transport:** the repo directory itself is the unit — after `make vendor` on both
  sides, zip/tar the repo (its gitignored `client/vendor/`, `server/llama.cpp`,
  `server/models` ride along) and move it.
- **Verified:** the `go mod vendor` + `GOPROXY=off go build -mod=vendor` mechanism
  (Crush builds with no network). **Pending:** a full offline *image* rebuild on a real
  airgapped box.

## Connecting

- **Simplest:** from the project dir, `client/runCrushNoInternet.sh you@mac ""` (or
  `runCrushWithInternet.sh`) — it opens the forward, blocks until it is up, runs the
  container, and tears the tunnel down on exit. The bullets below are the manual
  equivalent.
- On the **Linux host**: `ssh -N -L 8080:127.0.0.1:8080 -L 8081:127.0.0.1:8081 you@mac`
  — both model ports in one command, so switching models never touches the tunnel.
  **`-N` makes it look hung — that's correct** (foreground tunnel, no prompt); use
  another terminal, or `-fN` to background.
- **Pre-flight** (second terminal, host): `curl -s http://127.0.0.1:808{0,1}/v1/models`
  → JSON means wired end-to-end for that model. The forward is *lazy* (connects to the
  Mac only when used), so forwarding the port of a model you aren't serving is harmless.
- Order: server up → tunnel up → *then* `crush`. The models are pinned in crushrc, so
  Crush starts either way; a provider whose server is down just fails when you pick it.

## Nested-build gotcha (build the client on the host, not nested)

The client image is the full toolchain (**~22.3 GB**) and is meant to be built on the
host. Building it in the **opt-in RAM tmpfs** nested store fails at the *layer commit*
(not install) with `no space left on device` — commit peak (base+diff+temp) exceeds the
final size. A 32 GB store overflowed; `mount -o remount,size=50g /var/lib/containers`
(or a bigger `NESTED_PODMAN_TMPFS_SIZE`) worked around it — and this failure is exactly
what motivated the on-disk-dir store now being the default (no RAM ceiling; see
runClaudeInContainer `tasks/archive/2026/09/27/dir-backed-nested-podman-storage.md`),
but the intended path is a real disk-backed host build, which has no such ceiling.
(There is no longer a minimal variant to sidestep this nested — see "One image, always
the full toolchain" above and `tasks/reference/nested-podman-vs-image-content.md`.) See
runClaudeInContainer's `tasks/reference/nested-podman-design.md` and its
`dir-backed-nested-podman-storage.md`.

## Verification status (updated 2026-12-15)

Verified: client image builds + `crush v0.89.0` runs + `crushrc` parses; at v1.0.0
(2026-12-15, in the dev sandbox) the image builds on Fedora 45 and on RHEL 9 UBI, and
`crush models` loads the crushrc on both (the model answering at v1.0.0 is not yet
verified on the real machines); HF download plumbing; server serving on Metal (~21 t/s);
the `@`-import patch splices live; the provider-suppression fix (`crush models` → only
the local model — two since 2026-09-10 — airgapped-verified); nested podman (an inner
container ran); and the **ported conventions load and steer the model** (a `crush run`
answered from the conventions). Not formally exercised: a full multi-step *tool-using*
Crush edit driving the agent loop end-to-end — spot-check when convenient. **Pending on
the Mac (2026-09-10):** the Gemma 4 row — `make llama` at the bumped `b10883`, then
`make serve MODEL=gemma` + `make smoke MODEL=gemma` (and a Glimmer re-`smoke` at the new
tag); off the Mac, `make -n` for every target/MODEL, `make check-repo MODEL=gemma`, and
the Gemma 4 `pull` were exercised (work record
`tasks/archive/2026/09/10/add-gemma-4-alongside-glimmer.md`; the Mac run is
`tasks/verify-gemma-4-on-the-mac.md`).

**2026-09-22 (real machines, maintainer):** the one-shot launchers work end-to-end —
under `runCrushNoInternet.sh` no egress left the container, under
`runCrushWithInternet.sh` it did (the basis of the "enforced by construction, no
standing runtime egress check" decision,
`tasks/archive/2026/09/22/decide-egress-verification.md`); and the five-port crushrc
**autodiscovery preselected Gemma** when Gemma was served — after one failed run on the
same day in which Crush fell back to Glimmer (cause undetermined: a stale-crushrc image
or llama-server still loading; a rebuilt image found Gemma). Follow-on to make that
fallback visible before it bites: `tasks/model-probe-visibility.md`. In-sandbox the same
day: `tools/check_launchers.sh` 40/40, and the HEAD crushrc through a vendored Crush
against a stub on 8081 registered only `gemma-4` and dialed 8081.

## Conventions machinery — ported (2026-08-21)

The task/stack/personal-overlay conventions machinery from runClaudeInContainer **is now
ported** (a lean, always-loaded `CLAUDE.md` at `~/.config/crush/CLAUDE.md` via a
`global-context-path` in `crushrc`, plus the diversion stack, personal overlay, slash
commands, and nested podman) — see `tasks/port-runclaude-conventions-systems.md`. No
auth plumbing is needed (the endpoint is a local, keyless llama-server behind SSH).

### Ported machinery inventory (detail, moved from the root `CLAUDE.md` 2026-09-13)

The full working-method machinery is **ported and in use** (Phases 0–4, 2026-08-21 —
`tasks/port-runclaude-conventions-systems.md`):

- **task-doc + reference-doc systems** (`tasks/`, `tasks/archive/<YYYY>/<MM>/<DD>/`,
  `tasks/reference/`);
- **cross-project conventions** — a lean, always-loaded `CLAUDE.md` baked at
  `~/.config/crush/CLAUDE.md` and registered as a `global-context-path` in `crushrc`
  (the stack and the personal overlay pulled in via the `@`-import patch; the reference
  docs are mounted from `tasks/reference/` and read on demand);
- **diversion stack** — the host's `~/.config/crush/stack.md` (the client's own, not
  runClaudeInContainer's), seeded if absent, mounted at the same container path and
  `@`-imported by the baked `CLAUDE.md`, so it survives the `--rm` container and is in
  context every session (decided 2026-12-11, reversing the 2026-09-03 in-session-only
  design; `tasks/archive/2026/12/11/port-host-persisted-diversion-stack.md`);
- **personal-overlay layering** — the everyday per-user customization path: the baked
  always-loaded `CLAUDE.md` (`~/.config/crush/CLAUDE.md`) `@`-imports
  `~/.config/crush/ai-coding-conventions.personal.md` (blank tracked default), over
  which `make shell` mounts the host's `~/.ai-coding-conventions.personal.md`
  (auto-`touch`ed if absent). **Filling in that one host file is how a user adds their
  own identity / project→URL mapping / mount layout / instructions** without editing
  anything tracked; the agent loads it every session and the tracked conventions stay
  maintainer-agnostic. Example to copy:
  `client/entrypoint/dotfiles/.config/crush/ai-coding-conventions.personal.example.md`;
  see `FORKING.md`;
- **14 slash commands** (`/new-task`, `/new-reference`, `/new-reference-set`,
  `/archive-task`, `/recheck-blocked`, `/stack` and `/stack-*`, `/audit-repo`,
  `/findings-to-tasks`, `/review-status`, `/source-coverage`, `/spell-out-names` — in
  Crush's `/` dialog under the **User** tab). Each is a port of runClaudeInContainer's,
  not a byte mirror: no YAML frontmatter, `$UPPERCASE` argument tokens instead of
  `$ARGUMENTS`, `~/.config/crush` paths;
- **nested-podman** (`make shell NESTED_PODMAN=1`; inner runs: `--network=host` needed
  at this depth, and the cgroups flag auto-applies via the PODMAN_RUN_FLAGS convention —
  see `tasks/reference/nested-podman-design.md`);
- **`make shell-exec`** (`client/Makefile`) — the batch twin of `make shell`:
  `make shell-exec SCRIPT=<path under the mounted PROJECT at /work> | CMD='...'` runs a
  script/command in the same container env and exits (no TTY) — for ad-hoc/CI use.
  `shell` + `shell-exec` share one `SHELL_RUN_FLAGS` variable so they can't drift;
  `client/entrypoint/shell.sh` ends `set -e … exec bash "$@"`. Cross-project fan-out +
  design: github.com/billsix/runClaudeInContainer
  `tasks/archive/2026/08/29/add-shell-exec-target.md` and
  `tasks/archive/2026/08/29/fan-out-shell-exec-to-projects.md`. The general template
  contract for this lives in the personal overlay (`ai-coding-conventions.personal.md`),
  not here.
- **twenty-one local Crush patches** (`client/patches/`), each behind a defaulted build
  flag — the two FEATURE patches (`crush-at-import.patch` / `CRUSH_AT_IMPORT ?= 1`, and
  `crush-shell-history.patch` / `CRUSH_SHELL_HISTORY ?= 1`, see
  `tasks/reference/crush-prompt-history.md`), the LSP bugfix patch
  (`CRUSH_LSP_ASYNC ?= 1`), the `git push` refusal (`CRUSH_REFUSE_GIT_PUSH ?= 1`), the
  debug-only `crush-context-debug.patch` (`CRUSH_CONTEXT_DEBUG ?= 0`), and sixteen
  `PATCH_OUT_<X>` egress patches. Full detail: "The egress patch/flag system" above and
  `tasks/reference/dependency-network-audit.md` §5.
- **no telemetry / no phone-home** — see "No telemetry / no phone-home" above; the audit
  of the vendored Go deps is DONE (213 at v0.89.0, 2026-08-29; the 202 at v1.0.0
  re-audited 2026-12-15, `tasks/reference/dependency-network-audit.md`; triage scanner
  `tools/triage_dependency_egress.py` + patch sweep
  `tools/sweep_egress_patch_combos.sh`, both re-run on every `CRUSH_TAG` bump). The
  invariant either way: **local/loopback to the model (`127.0.0.1:8080`) is essential —
  only external egress is ever a target.**

**Deliberately NOT ported:** auth plumbing (local keyless llama-server behind SSH —
nothing to sign into), interactive GUI/Wayland + gamepad passthrough (headless Xvfb
still works), and a dedicated `crush-config-layering.md` (optional — covered by
`architecture.md` + `crush-capabilities.md`). Fork guidance is in `FORKING.md`. (The
"Blocked tasks" convention and `/recheck-blocked` were ported 2026-11-15; a URL
`Recheck:` needs the with-internet launcher.)

**Copied from runClaudeInContainer because something here cites them** (in
`tasks/reference/`; 2026-11-15): `nested-run-and-gates.md`, `codegen-conventions.md`,
`minimal-nested-images.md`, `claude-config-layering.md`. The rest of runClaude's
reference docs that are not here (code-style/communication/git-workflow/task-doc/
reference-doc conventions, the diversion-stack doc, and others) are cited by nothing
here and stay unported; they are read from github.com/billsix/runClaudeInContainer when
needed.
