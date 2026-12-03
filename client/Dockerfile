# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
FROM registry.fedoraproject.org/fedora:45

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
    --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    /usr/local/bin/00-install-minimal.sh

# The full runClaudeInContainer toolchain (~460 packages) — same host-runnable install
# script, copied verbatim from the sibling repo. ALWAYS installed (a superset of the base
# above), so the client is always the batteries-included dev image with the language servers
# the crushrc declares. Formerly gated behind FULL_TOOLCHAIN (auto-minimal when nested), which
# silently produced a language-server-less image on `make shell NESTED_PODMAN=1`; the gate was
# removed 2026-09-12 — see tasks/reference/nested-podman-vs-image-content.md.
RUN --mount=type=bind,source=entrypoint/01-install-base.sh,target=/usr/local/bin/01-install-base.sh \
    --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    /usr/local/bin/01-install-base.sh

# shfmt and procs were dnf packages under Fedora 44 but were dropped in Fedora 45;
# install them from upstream release binaries (own layer, own host-runnable script).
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
# its own pinned venv: tasks/reference/soft-line-length.md.
RUN --mount=type=bind,source=entrypoint/install-mdformat.sh,target=/usr/local/bin/install-mdformat.sh \
    --mount=type=bind,source=entrypoint/mdformat-requirements.txt,target=/usr/local/bin/mdformat-requirements.txt \
    /usr/local/bin/install-mdformat.sh

# --- RHEL 9 variant (UBI 9 / CentOS Stream 9 base): the Python language server from a /venv ---
# Kept COMMENTED OUT on purpose: this image is Fedora, where `ty` comes from dnf (01-install-base.sh)
# like every other language server the crushrc declares. RHEL 9 packages NO Python LSP at all — no
# ty, python3-lsp-server, pyright or jedi-language-server in AppStream/BaseOS or EPEL 9 (checked
# against CentOS Stream 9 + EPEL 9, 2026-09-10) — so on that base the dnf-only rule hits its one
# exception: a venv, geometricalgebra-style. `ty` is a prebuilt Rust binary shipped as a py3-none
# manylinux wheel; `make vendor` downloads it into ./vendor/wheels (TY_VERSION in the Makefile, the
# one pinned server) and `make image CRUSH_VENDORED=1` mounts that dir at /vendor/wheels, so the
# install is OFFLINE. Proven 2026-09-10 in a throwaway quay.io/centos/centos:stream9 with
# `--network=none`: python3.11 (AppStream; BaseOS 3.9 is too old for ty) + the ty 0.0.80 wheel
# answered `initialize` with the same capability set as Fedora's dnf ty
# (tasks/adhoc/verify-language-servers-on-rhel9/check_rhel9_ty.sh). The crushrc line
# (`lsp add python --command ty --args server …`) is unchanged; PATH makes /venv/bin/ty resolve.
# To use on RHEL 9: swap FROM to a RHEL 9 base, replace the Fedora package lists (01-install-base.sh
# does NOT apply as-is — rust-analyzer and clangd exist on RHEL 9, gopls is EPEL's
# golang-x-tools-gopls, the bash/glsl servers don't exist there), and uncomment these three:
# RUN dnf install -y python3.11 python3.11-pip && dnf clean all
# RUN python3.11 -m venv --system-site-packages /venv && \
#     /venv/bin/pip install --no-index --find-links /vendor/wheels ty
# ENV PATH=/venv/bin:$PATH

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
ARG CRUSH_TAG=v0.89.0
ARG CRUSH_AT_IMPORT=0
ARG CRUSH_SHELL_HISTORY=0
# DEBUG-only: 1 applies crush-context-debug.patch (per-source system-prompt token
# breakdown logged to <data-dir>/logs/crush.log). Default 0; keep it 0 in shipped
# images. See tasks/archive/2026/09/14/investigate-context-bloat-geometricalgebra.md.
ARG CRUSH_CONTEXT_DEBUG=0
# The powernap LSP bugfix patches; default 1 even for a bare `podman build` (they are fixes).
ARG CRUSH_LSP_ASYNC=1
ARG CRUSH_VENDORED=0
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
# Host ~/.tmux.conf / ~/.gitconfig / ~/.gnupg are mounted conditionally by the Makefile.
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
