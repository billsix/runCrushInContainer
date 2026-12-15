# Bump Crush v0.89.0 → v1.0.0, port the patches, audit the new egress, build on UBI 9

**Status:** proposed — the maintainer decided to bump to the newest release (William
Emerison Six <billsix@gmail.com>, 2026-12-15); research done, Open questions below block
implementation

**Priority:** 3

**Difficulty:** 6

**Started:** 2026-08-22 (as the v0.90.0 bump); re-scoped 2026-12-15

## BLUF

Move `CRUSH_TAG` from v0.89.0 to **v1.0.0** (released 2026-12-10, the newest stable
release on 2026-12-15), regenerate the patches that no longer apply, add patches for the
network features added since v0.89.0, and make the client build on a RHEL 9 UBI base as
well as Fedora 45. Done means: `make image` builds v1.0.0 with every patch flag at its
default on both bases, the patch-combination sweep passes, the dependency network audit
is re-done for v1.0.0, and the version-pinned reference docs are re-verified.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-15):** "I have
  decided to version bump to the newest version. I do want to be able to run on rhel 9
  ubi, and if that means that as part of the Dockerfile build, that it has to build a
  newer version of the golang runtime etc, so be it. … I'd like for my patches to be
  updated to the newest version, and also tell me if there's new network enabled stuff
  that needs to be patched out like the others."
- **Where the pin lives:** `client/Makefile` `CRUSH_TAG ?= v0.89.0` and
  `client/Dockerfile` `ARG CRUSH_TAG=v0.89.0`. The build is
  `client/entrypoint/03-build-crush.sh` (clone or vendored copy, `go mod vendor`, then
  `git apply --unidiff-zero` of each flag-selected patch in a fixed order, then an
  offline `go build -mod=vendor`).
- **The egress decisions D1–D12** and their patches:
  `tasks/reference/dependency-network-audit.md` (audited at v0.89.0; it says to re-audit
  on any `CRUSH_TAG` bump). Their combinations are proven by
  `tools/sweep_egress_patch_combos.sh`; module triage is
  `tools/triage_dependency_egress.py`.
- **The previous gate:** this task was blocked on
  `tasks/verify-vendored-airgap-rebuild.md` (the offline rebuild verified on the airgap
  box) and on the airgap box's Go. Whether that gate still holds is Open question 1.
- **RHEL 9 notes so far:** the commented-out RHEL 9 block in `client/Dockerfile` (the
  `ty` wheel in a python3.11 `/venv`) and `tasks/verify-language-servers-on-rhel9.md`.
- **Scratch reproduction** (not committed): a bare clone of
  `https://github.com/charmbracelet/crush`, worktrees at v0.89.0 and v1.0.0, each
  `go mod vendor`ed, then `git apply --check --unidiff-zero` per patch. Repeat it the
  same way; nothing depends on the scratch copy.

## Findings (2026-12-15)

### The release

- Stable releases since the pin: v0.90.0 through v0.105.0 (15 minor releases), then
  **v1.0.0 on 2026-12-10**. A `nightly` prerelease also exists; it is not a candidate.
- `git diff --stat v0.89.0 v1.0.0`: 1,294 files changed. Vendored modules went from 213
  to 202 (16 added, 27 removed).
- **Go floor:** v1.0.0's `go.mod` says `go 1.27.4` (v0.89.0: 1.26.5). Fedora 45 ships
  golang 1.27.5. The newest Go releases on go.dev on 2026-12-15 are 1.27.5 and 1.26.12.
- **Our crushrc still loads.** v1.0.0 built unpatched; `crush models` with the baked
  `client/entrypoint/crushrc` printed the same list as v0.89.0 and exited 0, in both.
  The release notes say v0.99.0's Catwalk v3 migrates old provider `type`s
  automatically.

### RHEL 9 UBI: Go is not a blocker today

- `registry.access.redhat.com/ubi9/ubi:latest` is RHEL 9.9. Its UBI repositories, with
  no subscription, carry `golang` and `go-toolset` **1.27.4** (exactly v1.0.0's floor),
  `git` 2.52.1 and `python3.11` 3.11.13.

- **Proven:** in that image, `dnf install golang git`, then
  `GOTOOLCHAIN=local GOPROXY=off go build -mod=vendor` of the vendored v1.0.0 tree
  succeeded with `go1.27.4 (Red Hat 1.27.4-1.el9_9)`.

- **When a future Crush needs a Go newer than UBI's,** there are two ways to provide it,
  both offline once vendored:

  - (a) Vendor the official `go<ver>.linux-amd64.tar.gz` from go.dev and check its
    SHA-256 against `https://go.dev/dl/?mode=json`. No compile step.
  - (b) Build Go from source with UBI's Go as the bootstrap. Go 1.N needs a bootstrap of
    at least 1.(N−2), so UBI's 1.27 can build up to 1.29.

  (a) is simpler; (b) is the choice if only distro-built binaries are allowed.
  `GOTOOLCHAIN=auto` is not an option: it downloads at build time, which the airgap
  forbids.

- **The rest of the image does not port as-is.** `01-install-base.sh` is a Fedora list
  of about 460 packages, and many of them are not in UBI 9 (whose repositories are a
  subset of RHEL 9).

  - EPEL 9 fills part of the gap; `tasks/verify-language-servers-on-rhel9.md` lists the
    language servers that are missing.
  - What "run on RHEL 9 UBI" should cover is Open question 2.

### The patches on v1.0.0

Checked with `git apply --check --unidiff-zero` against the `go mod vendor`ed v1.0.0
tree. All 17 apply cleanly on v0.89.0, so the method is sound.

| patch | on v1.0.0 | what changed |
| -- | -- | -- |
| `crush-no-update-check.patch` | applies | — |
| `no-telemetry.patch` | applies | PostHog is still `data.charm.land`, posthog-go now v1.42.0 |
| `no-update-providers-cmd.patch` | applies | — |
| `no-openrouter.patch` | applies | — |
| `crush-context-debug.patch` | applies | — |
| `crush-lsp-async.patch` | applies | the `AsyncHandler` wrap is not upstream; keep it |
| `crush-lsp-router-notif.patch` | **drop** | fixed upstream: powernap v0.1.7 routes on `req.Notif` ("jsonrpc2's zero ID is 0, so only Notif marks a notification"). The build script's `CRUSH_LSP_ROUTER_VERIFY` grep will still pass, since it greps for that line. |
| `crush-at-import.patch` | regenerate | context drift in `internal/agent/prompt/prompt.go` (applies with fuzz) |
| `no-copilot.patch` | regenerate | drift (applies with fuzz) |
| `no-google-provider.patch` | regenerate | drift; genai, `cloud.google.com/go/auth` and grpc are still vendored. Its default may change: the maintainer wants to reach Gemini 4 Carbon (`tasks/reduce-context-reprocessing-and-google-apis.md`) |
| `no-hyper.patch` | regenerate | drift across 7 files (applies with fuzz) |
| `no-sourcegraph.patch` | regenerate | drift (applies with fuzz) |
| `no-vercel.patch` | regenerate | drift (applies with fuzz) |
| `no-web-tools.patch` | regenerate | drift (applies with fuzz) |
| `crush-shell-history.patch` | **rewrite** | 1 hunk fails outright; `internal/db` messages SQL changed |
| `no-azure.patch` | **rewrite** | 2 of 3 hunks fail; Fantasy's Azure provider dropped the Azure SDK (`azcore` and `sdk/internal` are no longer vendored) and now goes through Charm's `openai-go` fork, so the patch only needs the `New()` guard |
| `no-bedrock-aws.patch` | **rewrite** | 1 of 3 hunks fails; Fantasy now has its own `providers/bedrock` package as well as `anthropic/bedrock.go`; 15 `aws-sdk-go-v2`/smithy modules are vendored (v0.89.0: 10) |

"Applies with fuzz" means `patch --dry-run -F3` placed every hunk. It is a sign of
drift, not proof of correctness. These patches use zero-context hunks, so regenerate
each from a real edit of the v1.0.0 tree. Do not ship fuzzed output.

### New network features since v0.89.0

Found by diffing hardcoded hosts and request-making files in Crush's own code, diffing
`vendor/modules.txt`, running `tools/triage_dependency_egress.py` on both trees, and
reading the release notes from v0.90.0 to v1.0.0.

**Outbound and new; candidates for new `PATCH_OUT_<X>` decisions:**

- **ChatGPT-subscription sign-in:** `internal/oauth/openai/` reaches `auth.openai.com`
  and `chatgpt.com`. It is an OpenAI provider used through a ChatGPT login, the same
  class as Copilot (D12).
- **Grok/xAI sign-in:** `internal/oauth/grok/` and `internal/login/login.go` reach
  `auth.x.ai`, `accounts.x.ai` and `api.x.ai` (device flow and model list).
- **Generic OAuth from plugins** (v0.105.0): `internal/oauth/generic/` runs PKCE and
  device flows against any issuer a plugin declares, and `internal/usage/usage.go`
  fetches quota from any URL a plugin declares. Both need a plugin to be installed.
- **Plugin install and update from GitHub** (v0.105.0): `crush plugin install|update`
  uses `internal/plugins/github.go` (`api.github.com`). It is user-initiated, like
  `crush update-providers` (D8). Plugins are unsigned Bash that runs at every start
  (from `~/.config/crush/plugins/` or `.crush/plugins/`).
- **MCP channels** (v0.102.0): MCP servers can push events into a session. These are
  only reachable through an `mcp add`, which the crushrc does not do.

**Changed, still covered:**

- **The provider catalog** moved to `internal/config/catwalk.go` and `syncer.go`, with
  an on-disk cache and revalidation. `initSyncers` returns before creating either syncer
  (Catwalk or Hyper) when `DisableDefaultProviders` is set, which the crushrc's
  `option default-providers false` does. `defaultCatwalkURL` is still
  `https://catwalk.charm.land` (and `CATWALK_URL` overrides it).
- **The update check** (`internal/update/update.go`, `api.github.com`): still there, and
  its patch still applies.

**New modules:**

- **Network-capable:**
  - `charm.land/catwalk/v3` replaces `charm.land/catwalk`; its only host is `localhost`.
  - `github.com/charmbracelet/openai-go` replaces `github.com/openai/openai-go/v3`. The
    local-model link (openaicompat → this fork → 127.0.0.1) now goes through it.
  - `github.com/coder/websocket` is used only by that fork's
    `responses/responses_websocket.go`. It is linked into the binary, but neither
    Fantasy nor Crush calls the websocket transport.
- **No network:** `charm.land/cvt`, `tone`, `turtle/*` and `x/nerdfont`, plus
  `conpty`/`xpty`/`creack/pty`, `go-brrr`, `go-sqlite3-wasm/v6`, `otel/log` and
  `go.yaml.in/yaml/v3`.

**Local-only, but relevant to "never mount a signing key or push credential":**

- **Integrated pinentry** (v0.100.0): `internal/pinentry/`, a hidden `__pinentry-gpg`
  command used as git's gpg program, and the `pinentry_integrated` option (default
  true).
- **ssh askpass:** `internal/sshaskpass/`. Both talk over a unix socket. No keys enter
  the container, so they have nothing to unlock, but the defaults could be set off in
  the crushrc.
- **Interactive terminal** (v1.0.0): the agent can run TUIs and hand the keyboard to the
  user "for … typing a password", for example in `gh auth login`.
- **Client/server mode** (experimental, off by default):
  `option experimental client-server`; the default host is a `unix://` socket.

**Behaviour changes that need a decision, not a patch:**

- **Turtle coreutils by default** (v1.0.0): the agent's shell commands, `!` commands and
  hooks use Crush's built-in Go `cp`, `mv`, `rm`, `grep`, `sed` and others instead of
  GNU coreutils. `option coreutils` switches it off. Turtle imports no networking code.
- **Compaction trims old tool output** (v1.0.0): it rewrites earlier messages. That
  breaks llama-server's prompt-prefix cache, so it belongs with
  `tasks/reduce-context-reprocessing-and-google-apis.md`.
- **Cache warming:** `option cache-warming`, off by default. It sends background
  requests to keep a provider's prompt cache warm. Leave it off for llama-server.

## Plan

1. Pin v1.0.0 in `client/Makefile` and `client/Dockerfile`, and change the `CRUSH_TAG`
   examples in `03-build-crush.sh`'s comments.
2. Remove `crush-lsp-router-notif.patch`, its `apply_patch` line and its
   `CRUSH_LSP_ROUTER_VERIFY` check. Keep the async patch and its check.
3. Regenerate the seven drifted patches and rewrite the three broken ones from edits of
   a `go mod vendor`ed v1.0.0 tree. Keep the authoring rules: zero-context hunks where
   patches share a file, and a marker comment in place of every deleted line.
4. Add the new egress patches the maintainer chooses (Open question 3), each with its
   `PATCH_OUT_<X>` flag in the Makefile, the Dockerfile and `03-build-crush.sh`.
5. Run `tools/sweep_egress_patch_combos.sh` and the patches' Go tests. Run
   `tools/triage_dependency_egress.py` and re-do
   `tasks/reference/dependency-network-audit.md` §3–§6 for v1.0.0, with D13 onward for
   the new decisions.
6. Add the RHEL 9 UBI build as the maintainer scopes it (Open question 2), with a Go
   provisioning step that uses the distro's `golang` when it meets the `go.mod` floor
   and otherwise falls back to the vendored path the maintainer picks (Open question 4).
7. Re-vendor with `make vendor`, then `make image` on Fedora and on UBI 9. In
   `make shell`, check `crush --version`, an `@path` import, `lsp_symbols` on a Python
   file, and the model answering.
8. Re-verify the version-pinned docs against v1.0.0:
   `tasks/reference/crush-capabilities.md`, `tasks/reference/crush-prompt-history.md`,
   `tasks/reference/crush-lsp-integration.md`, `tasks/reference/architecture.md`,
   `tasks/reference/crush-context-assembly.md`, and the pins line in `CLAUDE.md`.
9. Re-run the runtime egress watch in `tasks/disable-crush-telemetry.md` on the new
   binary.

## Open questions

1. Does `tasks/verify-vendored-airgap-rebuild.md` still have to pass on v0.89.0 before
   this bump, as the 2026-08-22 decision said? Recommended: no. Re-vendor at v1.0.0 and
   run that verification once, on the new pin.
2. What does "run on RHEL 9 UBI" cover? (a) A second Containerfile, or a `BASE` build
   argument, that builds the whole client on UBI 9 with EPEL and accepts the language
   servers RHEL lacks; or (b) only Crush itself, built on UBI 9, with the Fedora image
   staying the full toolchain. Recommended: (a), behind a `BASE` argument, starting from
   the existing commented RHEL 9 block.
3. Which new network features get a `PATCH_OUT_<X>` patch defaulting to `1`? The
   candidates, each its own decision: ChatGPT sign-in, Grok sign-in, generic plugin
   OAuth and the quota fetch, and `crush plugin install|update`. Recommended: all four
   patched out by default, the same reasoning as D8 and D12. MCP channels need no patch.
4. When a future Crush needs a Go newer than UBI's: (a) vendor the official go.dev
   tarball and check its SHA-256, or (b) build Go from source with UBI's Go as the
   bootstrap? Recommended: (a).
5. Keep Turtle coreutils (v1.0.0's default), or set `option coreutils` in the crushrc so
   the agent runs the image's GNU tools? Recommended: GNU, so a command behaves the same
   for the agent as in `make shell`.
6. Set `pinentry_integrated false` and turn off the ssh askpass in the crushrc? No keys
   are mounted, so they cannot unlock anything. Recommended: yes, so a prompt never
   suggests otherwise.

## Sources

- Crush releases (v0.90.0 to v1.0.0 notes):
  https://api.github.com/repos/charmbracelet/crush/releases and
  https://github.com/charmbracelet/crush/releases/tag/v1.0.0
- Crush docs site: https://crush.charm.land
- Go downloads: https://go.dev/dl/?mode=json
- UBI 9 image: registry.access.redhat.com/ubi9/ubi (package versions from
  `dnf repoquery` inside it, 2026-12-15)

## Cross-links

- `tasks/reduce-context-reprocessing-and-google-apis.md` — the separate follow-up on
  context re-processing and Google's APIs.
- `tasks/archive/2026/08/21/patch-crush-for-at-imports.md` — the `@`-import patch
  ("re-verify on every CRUSH_TAG bump").
- `tasks/archive/2026/09/13/lsp-python-server-not-registering.md` — the two LSP patches.
- `tasks/crush-at-import-parity.md`, `tasks/disable-crush-telemetry.md`,
  `tasks/verify-language-servers-on-rhel9.md`.
