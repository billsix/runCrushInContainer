#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# Build Crush from source at a pinned tag and install it to /usr/local/bin/crush.
# Invoked by the client Dockerfile at IMAGE-BUILD time (self-contained image: the
# compiled binary is baked into a layer, no runtime fetch), and runnable on a bare
# host too (needs go + git, plus network for the non-vendored path). The final
# `crush --version` fails if the install didn't produce a working binary.
#
# WHY build from source (not `go install …@tag`): local patches must be applied to
# the source tree — including to VENDORED DEPENDENCY source under vendor/ — and the
# module proxy is read-only, so a patched tag can't come from it. Both build modes
# therefore converge on one flow: obtain a `go mod vendor`-ed checkout of the tag,
# apply the flag-selected patches, and build offline from vendor/.
#
# Two ways to obtain that checkout, under CRUSH_VENDORED (one cohesive build — the
# script owns the branch; the flag picks the METHOD, not an optional package group):
#   - CRUSH_VENDORED=0 (default, ONLINE): clone the tag and run `go mod vendor`
#     (fetches the deps from the network).
#   - CRUSH_VENDORED=1 (OFFLINE/airgap): copy the pre-vendored, UNPATCHED checkout
#     from /vendor/crush (a read-only `podman build --volume` mount added by
#     `make image CRUSH_VENDORED=1`; produce it first, ONLINE, with `make vendor`
#     → entrypoint/vendor/vendor-crush.sh). No network at all.
#
# THE PATCH SYSTEM (decided 2026-08-29; see tasks/reference/dependency-network-audit.md
# for what each decision is and why, and client/patches/*.patch for the diffs):
# every patch below is its own decision with its own PATCH_OUT_<X> flag, applied
# IDENTICALLY in both build modes. The DEFAULT of each flag encodes the audit's
# disposition: 1 = patched out by default (unsolicited phone-home and out-of-design
# cloud providers), 0 = kept by default (useful user-initiated online features).
# Flip any flag at `make image PATCH_OUT_<X>=…` — the vendored tree is complete and
# unpatched, so every combination builds, offline included. Patches use zero-context
# hunks where several touch the same file, hence `git apply --unidiff-zero`.
#
# The local-model link (fantasy openai/openaicompat -> openai-go -> 127.0.0.1:8080)
# is untouched by every patch — it is the essential core of this setup.
#
# Env (passed explicitly by the Dockerfile RUN so a child process reliably sees them):
#   CRUSH_TAG        required — the tag to build (e.g. v1.0.0)
#   CRUSH_VENDORED   0/1, default 0 — offline pre-vendored tree vs online clone+vendor
#   GO_VERSION       the go.dev release installed when the distro Go is older than the
#   GO_SHA256        `go` line of Crush's go.mod, and its tarball's SHA-256 (client/Makefile)
#   PATCHES_DIR      default /patches (the Dockerfile COPYs client/patches/ there);
#                    for a bare-host run point it at client/patches
#   CRUSH_AT_IMPORT               0/1, default 0 — local @-import FEATURE patch (adds
#                                 recursive `@path` splicing to context files)
#   CRUSH_SHELL_HISTORY           0/1, default 0 — shell-history FEATURE patch: Up recalls
#                                 the prompt just sent, history spans sessions, same-second
#                                 entries keep their order, and ctrl+r reverse-searches
#                                 (see tasks/reference/crush-prompt-history.md)
#   CRUSH_REFUSE_GIT_PUSH        0/1, DEFAULT 1 — applies crush-refuse-git-push.patch: the
#                                 bash and terminal tools refuse `git push` in every
#                                 permission mode, since the maintainer pushes from the host
#   CRUSH_LSP_ASYNC              0/1, DEFAULT 1 (a mandatory BUGFIX, not an optional feature) —
#                                 applies crush-lsp-async.patch: wraps powernap's handler in
#                                 jsonrpc2.AsyncHandler so a server that gates on a server->client
#                                 callback can't deadlock powernap's single reader goroutine.
#                                 Default ON (client/Makefile `CRUSH_LSP_ASYNC ?= 1`, Dockerfile ARG 1)
#                                 because it is a correctness fix; `make image CRUSH_LSP_ASYNC=0`
#                                 builds without it. The companion router fix (route on req.Notif,
#                                 not id==0, so ty's id-0 workspace/configuration gets an answer)
#                                 is upstream from powernap v0.1.7; the verify step below checks
#                                 it is still there. Re-verify both on every CRUSH_TAG bump. See
#                                 tasks/archive/2026/09/13/lsp-python-server-not-registering.md.
#   CRUSH_CONTEXT_DEBUG          0/1, default 0 — DEBUG-only instrumentation patch (a FEATURE
#                                 flag, not a bugfix): logs a per-source token/byte breakdown of
#                                 the assembled system prompt (each context file @-expanded, the
#                                 skills XML, git status, and the total) at Info level to
#                                 <data-dir>/logs/crush.log. Turn ON to attribute first-turn
#                                 context bloat on a large repo, then read the CTXDBG lines from
#                                 the log. Keep the patch in patches/ but leave this OFF in
#                                 shipped images. See tasks/archive/2026/09/14/investigate-context-bloat-geometricalgebra.md
#                                 and tasks/reference/crush-context-assembly.md.
#   PATCH_OUT_UPDATE_CHECK        0/1, default 1 — no startup api.github.com release check
#   PATCH_OUT_TELEMETRY           0/1, default 1 — PostHog/data.charm.land unreachable at
#                                 build level (on top of the env/config opt-outs)
#   PATCH_OUT_UPDATE_PROVIDERS_CMD 0/1, default 1 — remove `crush update-providers`
#                                 (the one ungated catwalk.charm.land path)
#   PATCH_OUT_WEB_TOOLS           0/1, default 0 (KEPT) — strip web_search/web_fetch/
#                                 agentic_fetch/fetch/download when 1
#   PATCH_OUT_SOURCEGRAPH         0/1, default 0 (KEPT) — strip the sourcegraph.com tool
#   PATCH_OUT_GOOGLE_PROVIDER     0/1, default 1 — Google/Vertex providers gone; genai +
#                                 cloud.google.com/* + grpc + OTel un-compiled
#   PATCH_OUT_BEDROCK_AWS         0/1, default 1 — Bedrock gone; all aws-sdk-go-v2 +
#                                 smithy-go un-compiled (incl. the IMDS probe)
#   PATCH_OUT_AZURE               0/1, default 1 — Azure provider gone; azcore un-compiled
#   PATCH_OUT_OPENROUTER          0/1, default 1 — openrouter.ai provider errors out
#   PATCH_OUT_VERCEL              0/1, default 1 — Vercel AI-gateway provider errors out
#   PATCH_OUT_HYPER               0/1, default 1 — hyper.charm.land (proxy/OAuth/catalog/
#                                 credits/x-crush-id) egress guarded out
#   PATCH_OUT_COPILOT             0/1, default 1 — GitHub Copilot device-flow OAuth and
#                                 token exchange guarded out
#   PATCH_OUT_CHATGPT_OAUTH       0/1, default 1 — ChatGPT-subscription sign-in (auth.openai.com,
#                                 chatgpt.com) guarded out; API-key OpenAI providers untouched
#   PATCH_OUT_GROK_OAUTH          0/1, default 1 — Grok/xAI sign-in (auth.x.ai, accounts.x.ai,
#                                 api.x.ai model list) guarded out
#   PATCH_OUT_PLUGIN_OAUTH        0/1, default 1 — plugin-declared OAuth issuers and usage/quota
#                                 URLs guarded out; plugins still load
#   PATCH_OUT_PLUGIN_INSTALL      0/1, default 1 — `crush plugin install|update` downloads from
#                                 api.github.com guarded out; hand-copied plugins still load
#
# Fail-fast + trace: this is a linear build, any failed step must abort; -x traces into
# the build log.
set -eux

CRUSH_TAG="${CRUSH_TAG:?set CRUSH_TAG (e.g. v1.0.0)}"
CRUSH_VENDORED="${CRUSH_VENDORED:-0}"
PATCHES_DIR="${PATCHES_DIR:-/patches}"

CRUSH_AT_IMPORT="${CRUSH_AT_IMPORT:-0}"
CRUSH_SHELL_HISTORY="${CRUSH_SHELL_HISTORY:-0}"
CRUSH_LSP_ASYNC="${CRUSH_LSP_ASYNC:-1}"         # mandatory bugfix, default ON (see the env note above)
CRUSH_CONTEXT_DEBUG="${CRUSH_CONTEXT_DEBUG:-0}" # DEBUG-only context breakdown logging, default OFF
PATCH_OUT_UPDATE_CHECK="${PATCH_OUT_UPDATE_CHECK:-1}"
PATCH_OUT_TELEMETRY="${PATCH_OUT_TELEMETRY:-1}"
PATCH_OUT_UPDATE_PROVIDERS_CMD="${PATCH_OUT_UPDATE_PROVIDERS_CMD:-1}"
PATCH_OUT_WEB_TOOLS="${PATCH_OUT_WEB_TOOLS:-0}"
PATCH_OUT_SOURCEGRAPH="${PATCH_OUT_SOURCEGRAPH:-0}"
PATCH_OUT_GOOGLE_PROVIDER="${PATCH_OUT_GOOGLE_PROVIDER:-1}"
PATCH_OUT_BEDROCK_AWS="${PATCH_OUT_BEDROCK_AWS:-1}"
PATCH_OUT_AZURE="${PATCH_OUT_AZURE:-1}"
PATCH_OUT_OPENROUTER="${PATCH_OUT_OPENROUTER:-1}"
PATCH_OUT_VERCEL="${PATCH_OUT_VERCEL:-1}"
PATCH_OUT_HYPER="${PATCH_OUT_HYPER:-1}"
PATCH_OUT_COPILOT="${PATCH_OUT_COPILOT:-1}"
PATCH_OUT_CHATGPT_OAUTH="${PATCH_OUT_CHATGPT_OAUTH:-1}"
PATCH_OUT_GROK_OAUTH="${PATCH_OUT_GROK_OAUTH:-1}"
PATCH_OUT_PLUGIN_OAUTH="${PATCH_OUT_PLUGIN_OAUTH:-1}"
PATCH_OUT_PLUGIN_INSTALL="${PATCH_OUT_PLUGIN_INSTALL:-1}"

GO_VERSION="${GO_VERSION:-}"
GO_SHA256="${GO_SHA256:-}"
# Never let the go command fetch a newer toolchain on its own: the build either has the Go
# it needs or installs the pinned tarball below.
export GOTOOLCHAIN=local
LDFLAGS="-X github.com/charmbracelet/crush/internal/version.Version=${CRUSH_TAG}"

# --- obtain the source at /tmp/crush ------------------------------------------------
if [ "$CRUSH_VENDORED" = "1" ]; then
    # /vendor/crush is a read-only build volume — copy it out to a writable dir first.
    cp -r /vendor/crush /tmp/crush
else
    git clone --depth 1 --branch "$CRUSH_TAG" https://github.com/charmbracelet/crush /tmp/crush
fi

# --- a Go at least as new as go.mod's `go` line -----------------------------------
# The distro Go when it is new enough (Fedora's always is; UBI 9's go-toolset usually is),
# else the pinned go.dev tarball, checked by SHA-256: from /vendor/go when CRUSH_VENDORED=1
# (`make vendor` fetches it), else downloaded. It goes to /usr/local/go and stays in the image.
go_floor="$(sed -n 's/^go \([0-9.]*\)$/\1/p' /tmp/crush/go.mod)"
go_have="$(go env GOVERSION 2>/dev/null | sed 's/^go//' || true)"
if [ -z "$go_have" ] || [ "$(printf '%s\n%s\n' "$go_floor" "$go_have" | sort -V | head -1)" != "$go_floor" ]; then
    go_tarball="go${GO_VERSION:?set GO_VERSION: the distro Go ($go_have) is older than go.mod ($go_floor)}.linux-amd64.tar.gz"
    if [ "$CRUSH_VENDORED" = "1" ]; then
        cp "/vendor/go/$go_tarball" "/tmp/$go_tarball"
    else
        curl -fsSL -o "/tmp/$go_tarball" "https://go.dev/dl/$go_tarball"
    fi
    echo "${GO_SHA256:?}  /tmp/$go_tarball" | sha256sum -c -
    rm -rf /usr/local/go
    tar -C /usr/local -xzf "/tmp/$go_tarball"
    rm -f "/tmp/$go_tarball"
    export PATH="/usr/local/go/bin:$PATH"
fi
go version

# --- vendor the Go modules (online mode; the vendored tree already has them) ---------
if [ "$CRUSH_VENDORED" != "1" ]; then
    (cd /tmp/crush && go mod vendor)
fi

# --- apply the flag-selected patches (identical for both modes) -------------------
# apply_patch <flag-value> <patch-file>: applies when the flag is 1. --unidiff-zero
# permits the zero-context hunks used where several patches edit the same file.
apply_patch() {
    if [ "$1" = "1" ]; then
        git -C /tmp/crush apply --unidiff-zero "$PATCHES_DIR/$2"
    fi
}
apply_patch "$CRUSH_AT_IMPORT" "crush-at-import.patch"
apply_patch "$CRUSH_SHELL_HISTORY" "crush-shell-history.patch"
apply_patch "$CRUSH_LSP_ASYNC" "crush-lsp-async.patch"
apply_patch "${CRUSH_REFUSE_GIT_PUSH:-1}" "crush-refuse-git-push.patch"
apply_patch "$CRUSH_CONTEXT_DEBUG" "crush-context-debug.patch"
apply_patch "$PATCH_OUT_UPDATE_CHECK" "crush-no-update-check.patch"
apply_patch "$PATCH_OUT_TELEMETRY" "no-telemetry.patch"
apply_patch "$PATCH_OUT_UPDATE_PROVIDERS_CMD" "no-update-providers-cmd.patch"
apply_patch "$PATCH_OUT_WEB_TOOLS" "no-web-tools.patch"
apply_patch "$PATCH_OUT_SOURCEGRAPH" "no-sourcegraph.patch"
apply_patch "$PATCH_OUT_GOOGLE_PROVIDER" "no-google-provider.patch"
apply_patch "$PATCH_OUT_BEDROCK_AWS" "no-bedrock-aws.patch"
apply_patch "$PATCH_OUT_AZURE" "no-azure.patch"
apply_patch "$PATCH_OUT_OPENROUTER" "no-openrouter.patch"
apply_patch "$PATCH_OUT_VERCEL" "no-vercel.patch"
apply_patch "$PATCH_OUT_HYPER" "no-hyper.patch"
apply_patch "$PATCH_OUT_COPILOT" "no-copilot.patch"
apply_patch "$PATCH_OUT_CHATGPT_OAUTH" "no-chatgpt-oauth.patch"
apply_patch "$PATCH_OUT_GROK_OAUTH" "no-grok-oauth.patch"
apply_patch "$PATCH_OUT_PLUGIN_OAUTH" "no-plugin-oauth.patch"
apply_patch "$PATCH_OUT_PLUGIN_INSTALL" "no-plugin-install.patch"

# --- self-verify the async LSP bugfix actually landed --------------------------
# A cached/mis-applied patch would silently reintroduce the powernap deadlock (ty's
# documentSymbol times out). This assertion runs inside the (uncached-when-patches-change)
# build layer, so a SUCCESSFUL build proves the wrap is in the tree; it also prints a
# grep-able marker for the build log. See tasks/archive/2026/09/13/lsp-python-server-not-registering.md.
_CONN=/tmp/crush/vendor/github.com/charmbracelet/x/powernap/pkg/transport/connection.go
_ROUTER=/tmp/crush/vendor/github.com/charmbracelet/x/powernap/pkg/transport/router.go
if [ "$CRUSH_LSP_ASYNC" = "1" ]; then
    if grep -q "AsyncHandler(jsonrpc2.HandlerWithError" "$_CONN"; then
        echo "CRUSH_LSP_ASYNC_VERIFY: PRESENT — AsyncHandler wrap is in the build tree"
    else
        echo "CRUSH_LSP_ASYNC_VERIFY: MISSING — crush-lsp-async.patch did not apply"
        exit 1
    fi
fi
# The router notification-routing fix is what stops ty timing out (an id-0 request misrouted
# as a notification -> null workspace/configuration -> gated documentSymbol). Upstream
# powernap carries it from v0.1.7; a CRUSH_TAG that vendors an older powernap fails here.
if grep -q "if req.Notif {" "$_ROUTER"; then
    echo "CRUSH_LSP_ROUTER_VERIFY: PRESENT — upstream req.Notif routing fix is in the build tree"
else
    echo "CRUSH_LSP_ROUTER_VERIFY: MISSING — vendored powernap predates the req.Notif routing fix"
    exit 1
fi

# --- build offline from vendor/ (both modes; the online mode already fetched) -----
(cd /tmp/crush && GOPROXY=off go build -mod=vendor -ldflags "$LDFLAGS" \
    -o "${GOBIN:-/usr/local/bin}/crush" .)

rm -rf /tmp/crush
crush --version
