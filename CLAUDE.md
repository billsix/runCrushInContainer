# runCrushInContainer — project notes

**Status: working.** Both `server/` and `client/` are built and in use — the local model
serves on the Mac and Crush in the client container talks to it over the SSH tunnel,
loads the ported conventions, and follows them. Remaining work is tracked in `tasks/`.

**What this repo is for.** Like `github.com/billsix/runClaudeInContainer`, this is a
**tool for running a coding assistant in a disposable container to develop your *other*
codebases** — here the assistant is **Crush** (Charm's terminal agent,
`github.com/charmbracelet/crush`) driving a **local coding LLM** (Meta's **Muse Glimmer
30B**, or Google's **Gemma 4 26B-A4B** — both Apache-2.0,
`make serve MODEL=glimmer|gemma|granite|devstral|qwen|inkling|qwen4|glimmer15`, gated by
`MODEL_COUNTRIES`) served on the Mac. Its job is two-fold: **run the agent** (in a
throwaway container, pointed at the project mounted at `/work`), and **deliver to the
agent the conventions** that teach it how your projects are structured and built. It is
fork-friendly (model, quant, pinned tool versions are Makefile variables); the
template/fork rationale and why it is *not* a template for the codebases you build with
it are in `tasks/reference/architecture.md` ("What this is").

## Two parts, two machines

- **`server/` — macOS, native (NOT containerized).** llama.cpp built for Apple Silicon
  (Metal), serving one model at a time over an OpenAI-compatible HTTP endpoint bound to
  **loopback only** (`127.0.0.1`), each on its own **fixed** port. **As of 2026-12-19
  there are EIGHT OSI (Apache-2.0) models** — glimmer `8080`, gemma `8081`, granite
  `8082` (US), devstral `8083` (FR), qwen `8084` (CN), inkling `8085` (US), qwen4 `8086`
  (CN), glimmer15 `8087` (US; Muse Glimmer 1.5, `tasks/reference/muse-glimmer-1-5.md`) —
  gated by the **`MODEL_COUNTRIES`** country allowlist (default `US`), pinned with
  multi-hash checksums, and autodiscovered by the client. Full design:
  `tasks/reference/model-registry-country-gate-and-checksums.md`.
  (`make serve MODEL=<m>`; ports are deliberately not knobs.)
- **`client/` — Linux, containerized.** A Podman image = the full runClaudeInContainer
  toolchain (~460 packages) plus **Crush built from source at a pinned tag**. It reaches
  the Mac through an **SSH port-forward** (`ssh -L`, run on the Linux host), with
  `podman run --network=host` so `127.0.0.1:8080`–`8087` in the container are the
  forwarded ports (one tunnel forwards all eight). Opt-in `make shell LOCALHOST_ONLY=1`
  instead runs `--network=none` + a unix-socket/`socat` bridge so the container reaches
  **only** the model (no other egress); default stays `--network=host`. **The
  one-command way in is `client/runCrushNoInternet.sh` / `runCrushWithInternet.sh`**
  (image → per-run `mktemp -d` → blocking ssh forward → `make shell` → trap cleanup;
  verified on the real machines 2026-09-22). Both modes, the launcher lifecycle and its
  gotchas: `tasks/reference/client-network-modes-and-launchers.md`; the regression gate
  is `tools/check_launchers.sh`.

The pins (llama.cpp `LLAMACPP_TAG` `v1.1.1`; floors `b10353` for Glimmer, PR #28335 for
Gemma 4, `b12611` for Inkling 2 Mini, `b12973` for Qwen 4; Crush `v1.0.0`; the MLX serve
alternative), the quant ladder, and the serve tuning are in
`tasks/reference/architecture.md`. See `README.md` for the user-facing overview and the
SSH recipe.

## Labels: which machine a command runs on

Three environments are in play; label instructions so it's unambiguous:

- **`[MAC]`** — the Mac Studio running `server/` natively (Homebrew, Xcode CLT,
  `make serve`).
- **`[LINUX HOST]`** — the Linux box running the client container and the SSH tunnel.
- **`[CONTAINER]`** — the Podman sandbox launched by `client/make shell` (or by a
  `client/runCrush*.sh` launcher, which wraps it), where Crush runs.

## Conventions for changing this repo

- **Configured by environment variables, shown as commands to copy.** Everything a user
  can change is a Makefile variable that the environment or the command line can set.
  The top of each run script (`client/runCrushNoInternet.sh`,
  `client/runCrushWithInternet.sh`) and `server/exampleServe.sh` list the typical
  combinations as complete commands, commented out, each with a line saying when to use
  it. A change that adds, renames or drops a variable updates that list in the same
  change (William Emerison Six <billsix@gmail.com>, 2026-12-23).
- **Pin versions/knobs in Makefile variables, never hardcode inline.** Server:
  `LLAMACPP_TAG`, the model table (`MODELS`, per-row `MODEL_REPO_<m>` / `MODEL_FILE_<m>`
  / `MODEL_ALIAS_<m>` / `MODEL_PORT_<m>`, and the serving columns `MODEL_CTX_<m>` /
  `MODEL_ARGS_<m>` / `MODEL_DRAFT_<m>`; `MODEL=` selects a row), `CTX` (defaults to the
  row's `MODEL_CTX_<m>`), `NGL`, `NP`, `DRAFT`. **`PORT` is NOT a knob** — it is
  `override`-fixed per row. Client: `CRUSH_TAG`, `CRUSH_AT_IMPORT`, `CRUSH_VENDORED`,
  `VENDOR_TOOLS`, `BASE` (Fedora 45, or an EL9 image), `GO_VERSION`,
  `GEMINI_API_KEY_FILE` (mounted read-only in with-internet mode only). Three cross-file
  couplings to keep in sync: server `MODEL_ALIAS_<m>` ↔ the crushrc's pinned model IDs,
  server `MODEL_PORT_<m>` ↔ the crushrc `--base-url` ports (+ tunnel lines in
  `README.md` and `client/entrypoint/shell.sh`), and server `MODEL_CTX_<m>` ↔ that
  model's crushrc `--context-window`. Rationale + the quant/serve lore:
  `tasks/reference/architecture.md`.
- **The client is always the full toolchain; `NESTED_PODMAN` is run-time only.**
  `make image` (on the host) builds the full ~460-package image with all the language
  servers the crushrc declares — there is no `FULL_TOOLCHAIN` flag. `NESTED_PODMAN` is
  purely a run-time launch capability, decoupled from image content, and deliberately
  not baked (`ENV NESTED_PODMAN=1`). Why they must be decoupled (and the
  LSP-broke-when-nested history): `tasks/reference/nested-podman-vs-image-content.md`.
- **The server binds loopback only.** Never bind llama-server to `0.0.0.0` / the LAN;
  the only ingress is the SSH tunnel.
- **The client image reuses runClaudeInContainer's full toolchain**
  (`01-install-base.sh`, sorted, maximal — don't prune) and bakes Crush-from-source
  (patched when `CRUSH_AT_IMPORT=1`), the `crushrc`, and dotfiles. The Makefile
  conditionally mounts host `~/.tmux.conf` / `~/.vimrc` / `~/.gitconfig`.
- **Never mount a push credential or a signing key.** No ssh-agent socket, SSH key,
  `~/.ssh` or `~/.gnupg` enters the client container; the maintainer pushes from the
  host and agents commit unsigned. `NO_PUSH_CREDENTIALS`/`NO_SIGNING_KEYS`
  (`client/Makefile`) and the checks at the top of `client/entrypoint/shell.sh` enforce
  it; keep both when changing the mounts (`tasks/reference/container-file-layout.md`,
  "What is never mounted"). The launchers' tunnel `ssh` runs on the host and needs no
  change.
- **The crushrc is executed Bash; treat edits as code, and each `lsp add` flag takes ONE
  value.** A broken crushrc means Crush refuses to start. Use
  `--filetypes a --filetypes b`, never `--filetypes a b`. The cheap pre-`make image`
  gate (build the vendored tree + run `crush models`):
  `tasks/reference/crush-capabilities.md` (Config system) and
  `tasks/reference/crush-lsp-integration.md` §4.
- **Model preselection is probe-based.** The crushrc `curl`s `127.0.0.1:8080`–`8087` at
  load, registers a provider for each port that answers, and preselects the first (Crush
  never health-checks a pinned provider). A `ctrl+l` switch outranks it for the life of
  that container. Mechanism: `tasks/reference/crush-capabilities.md` § "Which model is
  active at startup".
- **Language servers: dnf only, declared explicitly in the crushrc.** Six `lsp add`s
  (python `ty`, go, c, rust, sh, glsl — all dnf, `01-install-base.sh`) so
  auto-detection's gates never decide; no npm/gem/opam/pip servers (the airgap rebuild
  has only a dnf mirror). The one exception is an EL9 base
  (`make image BASE=…ubi9/ubi`): `client/entrypoint/01-install-base-el9.sh` installs the
  pinned `ty` wheel into a python3.11 `/venv`. Capability table + the RHEL 9 variant:
  `tasks/reference/crush-lsp-integration.md` §4 and § RHEL 9.
- **Verify model/tool identifiers before hardcoding them.** GGUF filenames, the HF repo
  path, and good llama.cpp / Crush tags drift; confirm against Hugging Face and the
  upstream release pages at implementation time.
- **Entrypoint scripts must stay executable (mode 755).** The Dockerfile invokes
  `01-install-base.sh` and `02-install-vendor-tools.sh` **directly**, and `vendor.sh`
  runs as `./vendor.sh`, so a dropped `+x` breaks `make image` / `make vendor`. After
  editing any `entrypoint/*.sh` or `vendor.sh`, confirm `git ls-files -s` still shows
  `100755` (a content rewrite resets it to 644 — this bit us 2026-08-25).

## What's ported / in use

The full runClaudeInContainer working-method machinery is ported and in use
(task/reference-doc systems, always-loaded conventions + personal overlay, a
host-mounted diversion stack loaded every session, 14 slash commands, `make shell-exec`,
nested podman, twenty-one local Crush patches, no-telemetry/no-phone-home). The full
inventory with per-item detail, and what was deliberately NOT ported, is in
`tasks/reference/architecture.md` § "Conventions machinery — ported" / "Ported machinery
inventory". The egress patch/flag system and the Go-dependency network audit are in
`tasks/reference/architecture.md` and `tasks/reference/dependency-network-audit.md`.

`tasks/reference/` also carries **mirrored copies of runClaude's SHARED, VENDORED tool
scripts** (not just docs) — `check_local_annotations.py` (the Python
annotate-every-binding gate), `c_dispatch_check.py` (the C dispatch-rules checker,
`c-coding-standard.md` "Dispatch"), `c_designated_init_check.py` (the C
positional-struct-initializer checker) and `update_dep_common.sh` (the source-dep
re-vendor helper; pattern in `tasks/reference/vendoring-third-party-source-deps.md`) —
each with a `SHARED, VENDORED TOOL` banner, copied into downstream projects' `tools/`.
The **canonical** lives in `runClaudeInContainer tasks/reference/`; these are kept
byte-identical (edit the canonical there, re-copy here).
`tools/check_helm_file_at_point.{sh,el}` (an ERT check that a vendored `.emacs.d`'s
`C-x C-f` prefills a repo-root-relative doc path;
`bash tools/check_helm_file_at_point.sh <.emacs.d>`) is likewise a byte-identical mirror
of runClaudeInContainer's `tools/` copy. So is `tools/check_lsp_inlay_hints.{sh,el}`
(checks, in a project's container, that a vendored config shows LSP inlay hints). So is
`tools/check_lexical_binding_cookie.sh` (checks that every tracked `.emacs.d/*.el`
outside `elpa/` has the line-1 `lexical-binding` cookie Emacs 31 wants;
`tasks/reference/emacs-lisp-coding-standard.md`). `survey_names_and_scope.py` (leads for
the naming and scope rules in Rust, C++, C, Haskell, bash and JavaScript) is a shared
tool run in place, mirrored the same way. `source_coverage.py` (which entries of a
project's `tasks/sources/<key>.toml` outline of an external book its pages tag and its
tasks cite; `tasks/reference/external-source-outlines.md`) is another. `ci_local.py`
(runs the `make` lines of a project's CI files for its local-only `make ci-local`
target) is a shared, vendored tool mirrored the same way, and so is
`check_sphinx_regions.py` (a Sphinx book includes code by named regions;
`tasks/reference/sphinx-book-conventions.md`). `tools/measure_context.py` prints how
much of each registered model's context window the preseeded context (conventions,
overlay, project `CLAUDE.md`, template, tools) uses, with no build or network; see
`tasks/reference/crush-context-assembly.md`. `tools/watch_prefix_reuse.py` polls
llama-server's `/slots` during a session and prints how much of each prompt was reused
from the cache; see `tasks/reference/llama-server-memory-and-flags.md`.

## Reference docs

- `tasks/reference/architecture.md` — how the two halves fit, the pins, the quant
  ladder, serve tuning, the crushrc/`llamacpp` config, dotfiles/host-config mounts, the
  `@`-import patch, the offline/airgap source-vendoring workflow, the SELinux lesson,
  and the ported-machinery inventory. Read this first.
- `tasks/reference/crush-capabilities.md` — verified map of Crush `v1.0.0`'s features
  (context-file autoload, no native `@`-import, custom commands, hooks, provider/model
  selection + catalog suppression, context-window/compaction, crushrc-as-Bash + the edit
  gate).
- `tasks/reference/crush-lsp-integration.md` — what Crush asks a language server for,
  the four start gates, "no LSP client handles file", and the registry rows for every
  toolchain the image ships (§4
  - RHEL 9 venv variant).
- `tasks/reference/nested-podman-vs-image-content.md` — why `NESTED_PODMAN` (run-time)
  and image content are decoupled, and the LSP-broke-when-nested post-mortem.
- `tasks/reference/nested-podman-design.md` — nested-podman design/flags for the client
  (inner runs use the PODMAN_RUN_FLAGS convention + `--network=host`), and the storage
  driver: native kernel overlay on a real-filesystem store, so nested layer commits run
  at host speed. The inner store is a disk dir by default; `NESTED_PODMAN_STORE=tmpfs`
  (sized by `NESTED_PODMAN_TMPFS_SIZE`, default 8g) puts it in RAM instead.
- `tasks/reference/image-build-and-storage-pipeline.md` — the two podman levels (host
  `make image` building `crushcontainer` vs nested podman inside the sandbox), where
  every image layer is written, and how to reclaim disk.
- github.com/billsix/runClaudeInContainer
  `tasks/reference/build-time-bind-mounts-for-install-scripts.md` (not copied here) —
  why `client/Dockerfile` bind-mounts each install and build script into its `RUN`
  instead of `COPY`ing it: cache behaviour, the SELinux and Docker results, which files
  stay `COPY`. What happened in this repo:
  `tasks/archive/2026/11/27/install-scripts-bind-mount-at-build-instead-of-copy.md`.
- `tasks/reference/container-file-layout.md` — the baked-vs-mounted map of the client
  container (every `COPY`, every `SHELL_RUN_FLAGS` mount, final runtime paths, the
  repo↔baked reference-doc mapping and **the cite-by-baked-path rule**). Printable via
  `make -C client manifest`. Consult before citing a container path.
- `tasks/reference/client-network-modes-and-launchers.md` — the two client network modes
  (`--network=host` vs `--network=none` + unix-socket forward + socat) side by side, the
  one-shot launchers' lifecycle and why each design choice, the gotchas (ctrl-C goes to
  the container, async children ignore SIGINT, `:Z`), and the verification status.
- `tasks/reference/gemma-4-alongside-glimmer.md` — Google's open-weights models against
  the OSI-licence bar (Gemma 4 is Apache-2.0), the family table, and the
  two-models/two-fixed-ports design.
- `tasks/reference/llama-server-memory-and-flags.md` — sizing a model's KV cache from
  its GGUF header (`server/tools/gguf_header.py`), the 36 GB Mac's memory budget, and
  what each llama-server flag does at the pinned `LLAMACPP_TAG` (why no `--cache-reuse`,
  the DFlash draft length).
- `tasks/reference/new-hardware-bringup.md` — the first hour on a new box
  (`make probe`/`make smoke`, then quant → `NGL` → `CTX` → `NP`).
- `tasks/reference/crush-prompt-history.md` — how Crush's prompt history works at
  `v1.0.0` and what `crush-shell-history.patch` changes.
- `tasks/reference/muse-glimmer-1-5.md` — Muse Glimmer 1.5 (the `glimmer15` row): the
  model, its Apache-2.0 licence and separate usage policy, what llama.cpp supports, the
  36 GB memory estimate and the sandbox CPU measurements, each beside its source.
- `tasks/reference/glimmer-models-and-airgap-quant-selection.md` — survey of Muse
  Glimmer + the quant landscape, for deciding which GGUF to vendor to an airgap box.
- `tasks/reference/dependency-network-audit.md` — the vendored-Go-dep audit (202 modules
  at v1.0.0) and the sixteen `PATCH_OUT_<X>` egress decisions.
- `tasks/reference/hosted-gemini-carbon.md` — Google's Gemini 4 Carbon (caching, the
  Interactions API), how the client reaches it with a mounted key, and why re-sending
  the context costs only what breaks the cached prefix.

A subset of docs is also **baked into the image** at `~/.config/crush/reference/`
(agent-readable on-demand) — the delivered conventions, the shared coding standards
(`python-`, `cpp-`, and `c-coding-standard.md`) and the C/C++ method docs among them.
**The authoritative baked-vs-repo list is the mapping table in
`tasks/reference/container-file-layout.md`** (don't re-enumerate it here — it drifts).
**Cite a baked doc by its `~/.config/crush/reference/…` path, never
`tasks/reference/…`** (the latter is a repo path absent inside the container); a baked
doc copied from `tasks/reference/` must keep both copies in sync.

## Reviews

Latest deep review: `tasks/review/2026/11/15/repo-review.md` (first review; §0 maps the
same-day runClaudeInContainer review's follow-ups onto this repo). Records are frozen;
act on them through tasks.

## Tasks

Scan `tasks/` (top-level, not `tasks/archive/`) at session start for the current,
prioritized list — easy wins first (lowest priority-number, then lowest
difficulty-number). Blocked tasks carry `Blocked on:`/`Recheck:` and are excluded from
that ranking; `/recheck-blocked` tests whether a gate cleared. Completed work lives in
`tasks/archive/<YYYY>/<MM>/<DD>/` and in git history.
