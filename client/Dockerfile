# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
# The base image. Fedora 45 by default; `make image BASE=registry.access.redhat.com/ubi9/ubi`
# builds the same client on RHEL 9 UBI (or any EL9 base: RHEL 9, CentOS Stream 9). The two
# package layers below pick their install script from /etc/os-release; everything after them
# is base-independent. tasks/reference/architecture.md, "EL9 base".
ARG BASE=registry.fedoraproject.org/fedora:45
FROM ${BASE}

RUN --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    echo "keepcache=True" >> /etc/dnf/dnf.conf && \
    dnf upgrade -y

# Base packages — installed first: what's needed to build Crush from source, run it against
# the local model, run `make vendor`, and host a runtime egress check (golang, git, ripgrep,
# strace, tcpdump …). The full toolchain (01-install-base.sh) is layered on top below; both
# always run, so the client is always the full dev image. See entrypoint/00-install-minimal.sh.
#
# Each install or build script is bind-mounted into the one RUN that executes it: the
# script's content is part of that layer's cache key, and no copy of it stays in the
# image. One mount per script, with no relabel option. See
# github.com/billsix/runClaudeInContainer tasks/reference/build-time-bind-mounts-for-install-scripts.md.
RUN --mount=type=bind,source=entrypoint/00-install-minimal.sh,target=/usr/local/bin/00-install-minimal.sh \
    --mount=type=bind,source=entrypoint/01-install-base-el9.sh,target=/usr/local/bin/01-install-base-el9.sh \
    --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    if grep -q '^PLATFORM_ID="platform:el9"' /etc/os-release; then \
        /usr/local/bin/01-install-base-el9.sh /usr/local/bin/00-install-minimal.sh; \
    else \
        /usr/local/bin/00-install-minimal.sh; \
    fi

# The full runClaudeInContainer toolchain (~460 packages) — same host-runnable install
# script, copied verbatim from the sibling repo. ALWAYS installed (a superset of the base
# above), so the client is always the batteries-included dev image with the language servers
# the crushrc declares. Formerly gated behind FULL_TOOLCHAIN (auto-minimal when nested), which
# silently produced a language-server-less image on `make shell NESTED_PODMAN=1`; the gate was
# removed 2026-09-12 — see tasks/reference/nested-podman-vs-image-content.md.
#
# On an EL9 base, 01-install-base-el9.sh installs the same list: whatever of it the base's
# repositories and EPEL 9 provide.
RUN --mount=type=bind,source=entrypoint/01-install-base.sh,target=/usr/local/bin/01-install-base.sh \
    --mount=type=bind,source=entrypoint/01-install-base-el9.sh,target=/usr/local/bin/01-install-base-el9.sh \
    --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    if grep -q '^PLATFORM_ID="platform:el9"' /etc/os-release; then \
        /usr/local/bin/01-install-base-el9.sh /usr/local/bin/01-install-base.sh; \
    else \
        /usr/local/bin/01-install-base.sh; \
    fi

# shfmt was a dnf package under Fedora 44 but was dropped in Fedora 45; install it from
# its upstream release binary (own layer, own host-runnable script).
RUN --mount=type=bind,source=entrypoint/01b-install-binary-tools.sh,target=/usr/local/bin/01b-install-binary-tools.sh \
    /usr/local/bin/01b-install-binary-tools.sh

# Lean 4 (theorem prover) via elan. install-lean.sh installs OFFLINE from the vendored
# /vendor/elan when CRUSH_VENDORED=1 (airgap; the elan volume is mounted by the Makefile
# when `make vendor` produced it), else ONLINE via the official curl installer. The
# Versions are pinned (ELAN_VERSION, LEAN_TOOLCHAIN; client/Makefile). This sits right after
# the toolchain layers, before the Crush build and its many ARGs, so a CRUSH_TAG bump or a
# patch-flag flip does not re-download Lean.
ARG ELAN_VERSION=v4.2.4
ARG LEAN_TOOLCHAIN=leanprover/lean4:v4.35.0
RUN --mount=type=bind,source=entrypoint/install-lean.sh,target=/usr/local/bin/install-lean.sh \
    ELAN_VERSION="$ELAN_VERSION" LEAN_TOOLCHAIN="$LEAN_TOOLCHAIN" /usr/local/bin/install-lean.sh
ENV PATH="/root/.elan/bin:${PATH}"

# mdformat, the Markdown formatter `make format` runs (entrypoint/format-markdown.sh), in
# its own pinned venv: tasks/reference/soft-line-length.md. Its pins need Python 3.10 or
# newer; an EL9 base's python3 is 3.9 (and dnf runs under it, so it stays the system python3),
# so there the shared script sees python3.11 first on PATH as python3 for this one step.
RUN --mount=type=bind,source=entrypoint/install-mdformat.sh,target=/usr/local/bin/install-mdformat.sh \
    --mount=type=bind,source=entrypoint/mdformat-requirements.txt,target=/usr/local/bin/mdformat-requirements.txt \
    if grep -q '^PLATFORM_ID="platform:el9"' /etc/os-release; then \
        dnf install -y python3.11 && mkdir -p /tmp/python311 && \
        ln -sf /usr/bin/python3.11 /tmp/python311/python3 && \
        PATH="/tmp/python311:$PATH" /usr/local/bin/install-mdformat.sh && rm -rf /tmp/python311; \
    else \
        /usr/local/bin/install-mdformat.sh; \
    fi


# EL9 bases package no Python language server, so on one the crushrc's `ty` comes from the
# pinned wheel (TY_VERSION) in a python3.11 /venv: offline from /vendor/wheels when
# CRUSH_VENDORED=1 (`make vendor` downloads it), else from PyPI. A no-op on Fedora, whose ty
# is a dnf package. Declared here, after the toolchain layers, so flipping CRUSH_VENDORED
# does not reinstall them. tasks/reference/crush-lsp-integration.md, "RHEL 9".
ARG CRUSH_VENDORED=0
ARG TY_VERSION=0.0.80
RUN --mount=type=bind,source=entrypoint/01-install-base-el9.sh,target=/usr/local/bin/01-install-base-el9.sh \
    if grep -q '^PLATFORM_ID="platform:el9"' /etc/os-release; then \
        CRUSH_VENDORED="$CRUSH_VENDORED" TY_VERSION="$TY_VERSION" \
            /usr/local/bin/01-install-base-el9.sh ty; \
    fi
# /venv/bin holds ty on an EL9 base; on Fedora the directory does not exist and PATH skips it.
ENV PATH="/venv/bin:${PATH}"

# Silence podman's RHEL subscription-secrets mount. containers-common ships
# /usr/share/containers/mounts.conf = "/usr/share/rhel/secrets:/run/secrets", which podman tries to
# inject into EVERY container it runs. That path is empty on Fedora and the mount fails under the
# nested/label-disabled setup, so every INNER `podman run` prints a harmless "Failed to mount
# subscriptions" WARN and skips it. Emptying the file removes the noise (we do no subscription builds).
# Guarded: the file only exists when containers-common is present (pulled by the toolchain).
RUN if [ -e /usr/share/containers/mounts.conf ]; then : > /usr/share/containers/mounts.conf; fi

# Build Crush from source at a pinned tag, at IMAGE-BUILD time (self-contained image: the
# binary is baked into a layer, no runtime fetch). The build LOGIC — why from source, the
# patch system, the vendored-vs-clone modes, the -ldflags version stamp — lives in
# entrypoint/03-build-crush.sh (also runnable on a bare host). Here we only declare the
# flags and wire them in:
#   CRUSH_TAG        the tag to build (override: `make image CRUSH_TAG=vX.Y.Z`)
#   CRUSH_AT_IMPORT  1 = apply the @-import feature patch; 0 = build without it
#   CRUSH_VENDORED   1 = OFFLINE/airgap build. `make image CRUSH_VENDORED=1` adds
#                    `--volume ./vendor/crush:/vendor/crush:ro --build-arg CRUSH_VENDORED=1`
#                    so the script reads the pre-vendored checkout at /vendor/crush; produce
#                    it ONLINE first with `make vendor` (entrypoint/vendor/, baked in below).
#   PATCH_OUT_<X>    one flag per egress decision from the dependency network audit
#                    (tasks/reference/dependency-network-audit.md, D1-D12); each guards one
#                    patch in /patches, applied by the build script in BOTH modes. Defaults
#                    here mirror the Makefile's — they are SEMANTIC (encode the audit's
#                    disposition: 1 = phone-home/out-of-design patched out, 0 = useful
#                    online feature kept), deliberately unlike the usual lean-bare-build
#                    ARG=0 convention, so a bare `podman build` gets the audited posture.
ARG CRUSH_TAG=v1.0.0
# The Go installed only when the base's Go is older than Crush's go.mod (03-build-crush.sh).
ARG GO_VERSION=1.27.5
ARG GO_SHA256=174b28eaedab04ef98bf14ee72d24122d14f66fcde618c76028b61d9f88fff91
ARG CRUSH_AT_IMPORT=0
ARG CRUSH_SHELL_HISTORY=0
# DEBUG-only: 1 applies crush-context-debug.patch (per-source system-prompt token
# breakdown logged to <data-dir>/logs/crush.log). Default 0; keep it 0 in shipped
# images. See tasks/archive/2026/09/14/investigate-context-bloat-geometricalgebra.md.
ARG CRUSH_CONTEXT_DEBUG=0
# The powernap LSP bugfix patch; default 1 even for a bare `podman build` (it is a fix).
ARG CRUSH_LSP_ASYNC=1
ARG PATCH_OUT_UPDATE_CHECK=1
ARG PATCH_OUT_TELEMETRY=1
ARG PATCH_OUT_UPDATE_PROVIDERS_CMD=1
ARG PATCH_OUT_WEB_TOOLS=0
ARG PATCH_OUT_SOURCEGRAPH=0
ARG PATCH_OUT_GOOGLE_PROVIDER=1
ARG PATCH_OUT_BEDROCK_AWS=1
ARG PATCH_OUT_AZURE=1
ARG PATCH_OUT_OPENROUTER=1
ARG PATCH_OUT_VERCEL=1
ARG PATCH_OUT_HYPER=1
ARG PATCH_OUT_COPILOT=1
ARG PATCH_OUT_CHATGPT_OAUTH=1
ARG PATCH_OUT_GROK_OAUTH=1
ARG PATCH_OUT_PLUGIN_OAUTH=1
ARG PATCH_OUT_PLUGIN_INSTALL=1
# Disable Crush's PostHog usage telemetry (endpoint data.charm.land). Crush has a built-in
# opt-out (internal/cmd/root.go shouldEnableMetrics), so an env var is enough — no source patch.
# Both are set belt-and-suspenders: CRUSH_DISABLE_METRICS is Crush's own switch, DO_NOT_TRACK is
# the cross-tool https://donottrack.sh convention. Env is launch-independent (covers `crush`,
# `crush run`, `crush stats`) and survives a mounted-config override. The baked crushrc also sets
# `option metrics false` for visibility. See tasks/disable-crush-telemetry.md.
ENV CRUSH_DISABLE_METRICS=1 DO_NOT_TRACK=1
ENV GOBIN=/usr/local/bin GOFLAGS=-trimpath
COPY patches/ /patches/
COPY entrypoint/vendor/ /usr/local/bin/vendor/
RUN chmod +x /usr/local/bin/vendor/*.sh
# Build Crush from source (vendored or clone+vendor, then flag-guarded patches);
# see entrypoint/03-build-crush.sh. ARGs aren't inherited by a child process, so
# every flag is passed to the script explicitly.
RUN --mount=type=bind,source=entrypoint/03-build-crush.sh,target=/usr/local/bin/03-build-crush.sh \
    --mount=type=cache,target=/root/.cache/go-build \
    --mount=type=cache,target=/root/go/pkg/mod \
    CRUSH_TAG="$CRUSH_TAG" CRUSH_VENDORED="$CRUSH_VENDORED" CRUSH_AT_IMPORT="$CRUSH_AT_IMPORT" \
    GO_VERSION="$GO_VERSION" GO_SHA256="$GO_SHA256" \
    CRUSH_SHELL_HISTORY="$CRUSH_SHELL_HISTORY" \
    CRUSH_CONTEXT_DEBUG="$CRUSH_CONTEXT_DEBUG" \
    CRUSH_LSP_ASYNC="$CRUSH_LSP_ASYNC" \
    PATCH_OUT_UPDATE_CHECK="$PATCH_OUT_UPDATE_CHECK" \
    PATCH_OUT_TELEMETRY="$PATCH_OUT_TELEMETRY" \
    PATCH_OUT_UPDATE_PROVIDERS_CMD="$PATCH_OUT_UPDATE_PROVIDERS_CMD" \
    PATCH_OUT_WEB_TOOLS="$PATCH_OUT_WEB_TOOLS" \
    PATCH_OUT_SOURCEGRAPH="$PATCH_OUT_SOURCEGRAPH" \
    PATCH_OUT_GOOGLE_PROVIDER="$PATCH_OUT_GOOGLE_PROVIDER" \
    PATCH_OUT_BEDROCK_AWS="$PATCH_OUT_BEDROCK_AWS" \
    PATCH_OUT_AZURE="$PATCH_OUT_AZURE" \
    PATCH_OUT_OPENROUTER="$PATCH_OUT_OPENROUTER" \
    PATCH_OUT_VERCEL="$PATCH_OUT_VERCEL" \
    PATCH_OUT_HYPER="$PATCH_OUT_HYPER" \
    PATCH_OUT_COPILOT="$PATCH_OUT_COPILOT" \
    PATCH_OUT_CHATGPT_OAUTH="$PATCH_OUT_CHATGPT_OAUTH" \
    PATCH_OUT_GROK_OAUTH="$PATCH_OUT_GROK_OAUTH" \
    PATCH_OUT_PLUGIN_OAUTH="$PATCH_OUT_PLUGIN_OAUTH" \
    PATCH_OUT_PLUGIN_INSTALL="$PATCH_OUT_PLUGIN_INSTALL" \
    /usr/local/bin/03-build-crush.sh

# Vendoring-only tools (the `hf` CLI), gated behind VENDOR_TOOLS (default 0 — Makefile turns it
# ON only for `make vendor`). These are needed ONLY to run `make vendor` inside this image while
# ONLINE; the image itself and the OFFLINE airgap rebuild do not use them, so a normal/airgap
# build never installs them and the airgap dnf mirror never needs them. See
# tasks/archive/2026/08/22/vendor-via-client-image.md.
# After the Crush build, so `make vendor` (VENDOR_TOOLS=1) and a normal build share every
# layer above.
ARG VENDOR_TOOLS=0
RUN --mount=type=bind,source=entrypoint/02-install-vendor-tools.sh,target=/usr/local/bin/02-install-vendor-tools.sh \
    --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    if [ "$VENDOR_TOOLS" = "1" ]; then /usr/local/bin/02-install-vendor-tools.sh; fi



# Baked dotfiles (prompt, ls alias, GPG_TTY): /root/.extrabashrc, sourced from ~/.bashrc.
# Host ~/.tmux.conf / ~/.gitconfig / ~/.vimrc are mounted conditionally by the Makefile.
COPY entrypoint/dotfiles/ /root/
RUN echo "source ~/.extrabashrc" >> ~/.bashrc

# Store config for the nested podman (native kernel overlay, plus the read-only host image store at
# /var/lib/shared-images). podman loads ONE main storage.conf, the highest-precedence one that
# exists (~/.config, then /etc, then /usr/share), and then every storage.conf.d/ and
# storage.rootful.conf.d/ drop-in, sorted by file name, each overriding what came before.
# containers-common ships /usr/share/containers/storage.rootful.conf.d/00-vendor-rootful.conf,
# which sets additionalimagestores to /usr/lib/containers/storage, so a main file alone loses
# the host store. The same file is therefore also installed as a drop-in whose name sorts after
# the vendor's; the main file is the ~/.config copy the dotfiles COPY above brings in.
# Detail: tasks/reference/nested-podman-design.md ("Which storage config the nested podman reads").
COPY entrypoint/dotfiles/.config/containers/storage.conf \
     /etc/containers/storage.conf.d/50-crush-nested.conf
# buildah's temp dir on the store volume, so native overlay can mount build contexts; see
# the file's header.
COPY entrypoint/dotfiles/.config/containers/containers.conf \
     /etc/containers/containers.conf.d/50-crush-nested.conf

# Baked default Crush config: a local llama.cpp provider with the model pinned explicitly and
# the built-in catalog suppressed (see tasks/archive/2026/08/20/suppress-embedded-provider-catalog.md).
# crushrc is the modern config format (crush.json is deprecated); ~/.config/crush/crushrc is the
# global location.
COPY entrypoint/crushrc /root/.config/crush/crushrc

COPY entrypoint/shell.sh /shell.sh
