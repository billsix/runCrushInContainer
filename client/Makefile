# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
.DEFAULT_GOAL := help

# ============================================================================
#  runCrushInContainer — CLIENT side.  A barebones Podman sandbox (the full
#  runClaudeInContainer toolchain) with Crush built from source at image-build
#  time.  Runs on LINUX; reaches the Mac's llama-server over an SSH tunnel.
#
#    make image                    build the image (full toolchain + pinned Crush)
#    make shell                    run Crush in an ephemeral container (mounts CWD)
#    make shell PROJECT=/path/app  mount a specific project at /work instead of CWD
#
#  The conventions machinery (baked CLAUDE.md + reference docs, slash commands, personal
#  overlay mount, host-mounted diversion stack) is ported and baked — see ../CLAUDE.md "What's
#  in use". No auth plumbing, on purpose: the endpoint is a local, keyless llama-server
#  behind SSH.
# ============================================================================

CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
CONTAINER_NAME = crushcontainer

# Latest stable Crush release (decision 2026-08-18). Override: make image CRUSH_TAG=vX.Y.Z
CRUSH_TAG ?= v1.0.0

# The base image. `make image BASE=registry.access.redhat.com/ubi9/ubi` builds the client on RHEL 9
# UBI (any EL9 base works: RHEL 9, CentOS Stream 9); the package layers install whatever of the
# list the base's repositories and EPEL 9 provide. tasks/reference/architecture.md, "EL9 base".
BASE ?= registry.fedoraproject.org/fedora:45

# The Go installed when the base's own Go is older than the `go` line of Crush's go.mod (Fedora's
# never is; UBI 9's go-toolset can lag a Crush release). From go.dev, checked by SHA-256; `make
# vendor` also fetches it into $(VENDOR_DIR)/go for the airgap rebuild. Bump both together, from
# https://go.dev/dl/?mode=json (the linux-amd64 archive's sha256).
GO_VERSION ?= 1.27.5
GO_SHA256  ?= 174b28eaedab04ef98bf14ee72d24122d14f66fcde618c76028b61d9f88fff91

# FULL_TOOLCHAIN was removed 2026-09-12: the client is ALWAYS the full ~460-package toolchain
# (built on the host), and NESTED_PODMAN is purely run-time launch capability — the two are no
# longer coupled. The old auto-minimal-when-nested default silently produced a language-server-less
# image whenever `make shell NESTED_PODMAN=1` was typed. Rationale/history:
# tasks/reference/nested-podman-vs-image-content.md.

# The ONE language-server pin: `ty` as a wheel, for an EL9 base only. Fedora gets `ty` from dnf
# (01-install-base.sh, unpinned like every other tool); EL9 packages no Python LSP at all, so on an
# EL9 BASE the Dockerfile installs this wheel into /venv — from PyPI, or with `--no-index` from
# $(VENDOR_DIR)/wheels under CRUSH_VENDORED=1 (`make vendor` downloads it). It is pinned because
# there is no dnf package to defer to. Bump deliberately: tasks/reference/crush-lsp-integration.md
# § RHEL 9.
TY_VERSION ?= 0.0.80

# Apply the local `@`-import patch to Crush at build time (client/patches/, see
# tasks/archive/2026/08/21/patch-crush-for-at-imports.md): makes a `@path` on its own line in a context file
# (CLAUDE.md/AGENTS.md/CRUSH.md) recursively splice that file's contents in. Default ON here;
# `make image CRUSH_AT_IMPORT=0` builds without the feature (the egress patches below still
# apply per their own flags). Re-verify the patch on every CRUSH_TAG bump (see the task doc).
CRUSH_AT_IMPORT ?= 1

# Apply the shell-history patch (client/patches/crush-shell-history.patch, see
# tasks/reference/crush-prompt-history.md): makes prompt history behave like a shell's —
# Up recalls the prompt you just sent, history spans sessions instead of resetting with
# each one, same-second entries stop shuffling, and ctrl+r opens a reverse search (only
# while no attachment is pending; with attachments, ctrl+r stays the delete prefix).
# Default ON here; `make image CRUSH_SHELL_HISTORY=0` builds stock behavior.
# Re-verify the patch on every CRUSH_TAG bump (see the task docs).
CRUSH_SHELL_HISTORY ?= 1
# Refuse `git push` in every permission mode (client/patches/crush-refuse-git-push.patch):
# the maintainer pushes from the host. `make image CRUSH_REFUSE_GIT_PUSH=0` builds without it.
CRUSH_REFUSE_GIT_PUSH ?= 1

# DEBUG-only diagnostic patch (client/patches/crush-context-debug.patch): logs a per-source
# token/byte breakdown of the assembled system prompt (each context file @-expanded, skills
# XML, git status, total) to <data-dir>/logs/crush.log. Default OFF — turn ON to diagnose
# first-turn context bloat: `make image CRUSH_CONTEXT_DEBUG=1`, run, then read the CTXDBG lines
# from the mounted project's .crush/logs/crush.log. Keep the patch; leave this 0 in shipped
# images. See ../tasks/archive/2026/09/14/investigate-context-bloat-geometricalgebra.md and
# ../tasks/reference/crush-context-assembly.md.
CRUSH_CONTEXT_DEBUG ?= 0
# The powernap LSP bugfix patch (crush-lsp-async.patch): a server that gates on a server->client
# callback cannot deadlock powernap's single reader. Default ON; `make image CRUSH_LSP_ASYNC=0`
# builds without it (to re-test on a CRUSH_TAG bump). The companion router fix that stops
# lsp_symbols timing out on ty is upstream from powernap v0.1.7. See
# ../tasks/reference/crush-lsp-integration.md.
CRUSH_LSP_ASYNC ?= 1
# Lean 4 pins (install-lean.sh / vendor-lean.sh): the elan installer's git tag and the default
# toolchain. Bump both together; the image layer re-runs only when they change.
ELAN_VERSION ?= v4.2.4
LEAN_TOOLCHAIN ?= leanprover/lean4:v4.35.0

# ---- Egress patch flags: one per decision, defaults encode the audit's disposition ----
# From the dependency network audit (../tasks/reference/dependency-network-audit.md, D1-D12).
# Each PATCH_OUT_<X> guards one patch in client/patches/, applied at BUILD time by
# entrypoint/03-build-crush.sh identically in both build modes (online clone and
# CRUSH_VENDORED=1) — the vendored tree stays complete and unpatched, so every flag
# combination builds, offline included.
#   1 = patched OUT by default  (unsolicited phone-home + out-of-design cloud providers)
#   0 = KEPT by default         (useful user-initiated online features)
# Flip any single decision, e.g.:
#   make image PATCH_OUT_WEB_TOOLS=1        # hardened build: no web tools
#   make image PATCH_OUT_GOOGLE_PROVIDER=0  # restore the Gemini/Vertex providers
PATCH_OUT_UPDATE_CHECK         ?= 1
PATCH_OUT_TELEMETRY            ?= 1
PATCH_OUT_UPDATE_PROVIDERS_CMD ?= 1
PATCH_OUT_WEB_TOOLS            ?= 0
PATCH_OUT_SOURCEGRAPH          ?= 0
PATCH_OUT_GOOGLE_PROVIDER      ?= 1
PATCH_OUT_BEDROCK_AWS          ?= 1
PATCH_OUT_AZURE                ?= 1
PATCH_OUT_OPENROUTER           ?= 1
PATCH_OUT_VERCEL               ?= 1
PATCH_OUT_HYPER                ?= 1
PATCH_OUT_COPILOT              ?= 1
PATCH_OUT_CHATGPT_OAUTH              ?= 1
PATCH_OUT_GROK_OAUTH                 ?= 1
PATCH_OUT_PLUGIN_OAUTH               ?= 1
PATCH_OUT_PLUGIN_INSTALL             ?= 1
PATCH_FLAGS = \
	--build-arg PATCH_OUT_UPDATE_CHECK=$(PATCH_OUT_UPDATE_CHECK) \
	--build-arg PATCH_OUT_TELEMETRY=$(PATCH_OUT_TELEMETRY) \
	--build-arg PATCH_OUT_UPDATE_PROVIDERS_CMD=$(PATCH_OUT_UPDATE_PROVIDERS_CMD) \
	--build-arg PATCH_OUT_WEB_TOOLS=$(PATCH_OUT_WEB_TOOLS) \
	--build-arg PATCH_OUT_SOURCEGRAPH=$(PATCH_OUT_SOURCEGRAPH) \
	--build-arg PATCH_OUT_GOOGLE_PROVIDER=$(PATCH_OUT_GOOGLE_PROVIDER) \
	--build-arg PATCH_OUT_BEDROCK_AWS=$(PATCH_OUT_BEDROCK_AWS) \
	--build-arg PATCH_OUT_AZURE=$(PATCH_OUT_AZURE) \
	--build-arg PATCH_OUT_OPENROUTER=$(PATCH_OUT_OPENROUTER) \
	--build-arg PATCH_OUT_VERCEL=$(PATCH_OUT_VERCEL) \
	--build-arg PATCH_OUT_HYPER=$(PATCH_OUT_HYPER) \
	--build-arg PATCH_OUT_COPILOT=$(PATCH_OUT_COPILOT) \
	--build-arg PATCH_OUT_CHATGPT_OAUTH=$(PATCH_OUT_CHATGPT_OAUTH) \
	--build-arg PATCH_OUT_GROK_OAUTH=$(PATCH_OUT_GROK_OAUTH) \
	--build-arg PATCH_OUT_PLUGIN_OAUTH=$(PATCH_OUT_PLUGIN_OAUTH) \
	--build-arg PATCH_OUT_PLUGIN_INSTALL=$(PATCH_OUT_PLUGIN_INSTALL)

# Offline/airgap vendoring (see tasks/archive/2026/08/22/vendor-build-sources-for-airgap-rebuild.md). `make vendor`
# (ONLINE) pre-fetches the Crush source + all its Go module deps into $(VENDOR_DIR)/crush; then
# `make image CRUSH_VENDORED=1` rebuilds the image from that with NO network. VENDOR_DIR is the
# host folder that gets zipped and carried to the airgap box. When CRUSH_VENDORED=1 the image build
# bind-mounts it read-only at /vendor/crush (podman build --volume) and the Dockerfile builds it
# with `GOPROXY=off go build -mod=vendor`. NOTE: only the internet-sourced Crush is vendored — the
# Fedora base image + dnf packages are the airgapped system's own (not vendored).
VENDOR_DIR     ?= $(CURDIR)/vendor
CRUSH_VENDORED ?= 0
# VENDOR_TOOLS bakes the `hf` CLI into the image — needed ONLY to run `make vendor` (the online
# GGUF download) inside the image. Default 0 so a normal/airgap `make image` does NOT install it
# (the airgap rebuild uses the vendored GGUF and never downloads). `vendor.sh` builds with =1.
VENDOR_TOOLS   ?= 0
ifeq ($(CRUSH_VENDORED),1)
# --volume mounts the vendored checkout into every build RUN step; :ro keeps it read-only. If an
# enforcing-SELinux host denies the mount, add ,z (e.g. :ro,z).
CRUSH_VENDOR_FLAGS := --volume $(VENDOR_DIR)/crush:/vendor/crush:ro --build-arg CRUSH_VENDORED=1 \
    $(if $(wildcard $(VENDOR_DIR)/wheels),--volume $(VENDOR_DIR)/wheels:/vendor/wheels:ro) \
    $(if $(wildcard $(VENDOR_DIR)/elan),--volume $(VENDOR_DIR)/elan:/vendor/elan:ro) \
    $(if $(wildcard $(VENDOR_DIR)/go),--volume $(VENDOR_DIR)/go:/vendor/go:ro)
# ^ the elan volume (only when `make vendor` produced it) lets entrypoint/install-lean.sh
#   install Lean OFFLINE from the vendored toolchain instead of curl'ing elan online.
# ^ the second volume (only when `make vendor` produced it) is for an EL9 base's offline
#   `pip install --no-index --find-links /vendor/wheels ty`; unused by the Fedora build.
# ^ the go volume holds the pinned Go tarball, used only when the base's Go is older than Crush's
#   go.mod (03-build-crush.sh).
else
CRUSH_VENDOR_FLAGS :=
endif

# The project Crush works on, mounted at /work. Defaults to the dir you run make from.
PROJECT ?= $(CURDIR)

# Extra `podman run` flags for shell/shell-exec, passed verbatim: bind mounts
# (EXTRA_PODMAN_FLAGS="-v /host/path:/path:z"), environment (-e VAR=value), or any
# other run flag. For a bind mount, use ":z" or no label flag — NEVER ":Z": this container runs label=disable
# (SELINUX_OPT below), so ":Z" gains nothing and relabels the host directory
# with this container's private SELinux category pair, locking out normal
# confined containers (e.g. a host-side `podman build` of that repo) until
# `sudo restorecon -R <dir>`.
EXTRA_PODMAN_FLAGS ?=
# EXTRA_MOUNTS is the old name, still accepted (it is appended after EXTRA_PODMAN_FLAGS).
EXTRA_MOUNTS ?=

# Push credentials never enter the container: the maintainer pushes from the host, an agent
# never does (github.com/billsix/runClaudeInContainer tasks/reference/git-workflow-conventions.md,
# "Pushing is mine"). The first recipe line of shell and shell-exec: refuse
# EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS that name an ssh-agent socket (by name, by the usual socket
# paths, or by the host's own $SSH_AUTH_SOCK value, since the shell expands $SSH_AUTH_SOCK before
# make sees it) or anything under ~/.ssh. entrypoint/shell.sh refuses the same inside. The
# launchers' tunnel ssh runs on the host and is not affected.
# The host's whole $XDG_RUNTIME_DIR is refused too: the agents' sockets are in it.
PUSH_CREDENTIAL_PATTERNS := SSH_AUTH_SOCK ssh-agent /agent. S.gpg-agent.ssh keyring/ssh gcr/ssh .ssh $(SSH_AUTH_SOCK) \
	$(if $(XDG_RUNTIME_DIR),$(XDG_RUNTIME_DIR): $(XDG_RUNTIME_DIR)/:)
NO_PUSH_CREDENTIALS = $(if $(strip $(foreach p,$(PUSH_CREDENTIAL_PATTERNS),$(findstring $(p),$(EXTRA_PODMAN_FLAGS) $(EXTRA_MOUNTS)))),$(error refusing: EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS name an ssh-agent socket, ~/.ssh or all of XDG_RUNTIME_DIR. No push credential enters a container; push from the host (tasks/reference/container-file-layout.md, "What is never mounted")))

# Signing keys never enter the container either: a signature means the maintainer made the
# commit, and agents commit unsigned. Refuse EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS that name ~/.gnupg
# or a gpg-agent socket. The host ~/.gnupg is not mounted.
SIGNING_KEY_PATTERNS := .gnupg S.gpg-agent
NO_SIGNING_KEYS = $(if $(strip $(foreach p,$(SIGNING_KEY_PATTERNS),$(findstring $(p),$(EXTRA_PODMAN_FLAGS) $(EXTRA_MOUNTS)))),$(error refusing: EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS name ~/.gnupg or a gpg-agent socket. No signing key enters a container; agents commit unsigned))

# --network=host (Linux) so 127.0.0.1:8080 in the container is the host's SSH-forwarded
# port. This is why the client is Linux-only for now.
NET_FLAGS ?= --network=host

# Localhost-only egress mode (opt-in: `make shell LOCALHOST_ONLY=1`). Default off = the
# --network=host above (full host network). When on, the container gets ONLY its own
# loopback (--network=none) and reaches the model through unix sockets bind-mounted from
# $(MUSE_SOCK_DIR) -> /run/muse, which a socat bridge in shell.sh re-exposes as
# 127.0.0.1:8080-8087 -- so Crush's config is unchanged, but the container can reach
# NOTHING but the model (no internet, no other host). Requires the host to SSH-forward the
# model to those unix sockets instead of TCP (the shell.sh banner + README show both forms).
# Combined with NESTED_PODMAN=1 (the launchers' default), nested builds have no network: a
# `FROM` must name an image in the read-only host store, and RUN steps can't download. The one-shot launchers runCrush{NoInternet,WithInternet}.sh drive it
# end-to-end. Design: tasks/reference/client-network-modes-and-launchers.md.
LOCALHOST_ONLY ?= 0
MUSE_SOCK_DIR ?= $(HOME)/.cache/runcrush-muse-sockets
ifeq ($(LOCALHOST_ONLY),1)
NET_FLAGS := --network=none
$(shell mkdir -p $(MUSE_SOCK_DIR))
LOCALHOST_ONLY_MOUNT := -v $(MUSE_SOCK_DIR):/run/muse:z
else
LOCALHOST_ONLY_MOUNT :=
endif

# Gemini API key for the hosted Gemini 4 Carbon (tasks/reference/hosted-gemini-carbon.md).
# Mounted read-only at /run/gemini/api-key only when the host file exists AND the run has
# internet (LOCALHOST_ONLY=0); the crushrc registers the Carbon provider only when it sees
# the file. The key is never baked into the image or passed in the environment.
GEMINI_API_KEY_FILE ?= $(HOME)/.config/runcrush/gemini-api-key
GEMINI_KEY_REAL_PATH := $(shell readlink -f $(GEMINI_API_KEY_FILE) 2>/dev/null)
ifeq ($(LOCALHOST_ONLY),1)
GEMINI_KEY_MOUNT :=
else
GEMINI_KEY_MOUNT := $(shell if [ -f "$(GEMINI_KEY_REAL_PATH)" ]; then echo "-v $(GEMINI_KEY_REAL_PATH):/run/gemini/api-key:ro,z" ; fi)
endif


# Extra flags for every container `run` THIS Makefile performs. Auto-set when this Makefile
# itself runs nested inside a runClaudeInContainer/runCrushInContainer sandbox (which exports
# NESTED_PODMAN=1 — the three-deep client case); empty, and byte-identical behavior, on a normal
# Linux host. Overridable per invocation. Threaded into `run` lines only, never `build`
# (podman build rejects --cgroups and doesn't need it). Convention:
# runClaudeInContainer tasks/reference/nested-podman-design.md ("The PODMAN_RUN_FLAGS convention").
# NOTE: distinct from the NESTED_PODMAN launch flag below (which makes the container this
# Makefile LAUNCHES nested-capable); both read the env via `?=`, so a nested session also
# inherits the launch flag — capability deliberately carries inward.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))

# SELinux: run the container UNCONFINED, matching how the sibling runClaudeInContainer runs
# under NESTED_PODMAN=1. Without this, on an enforcing host the confined container is denied
# access to bind-mounted host dirs and — the case that bit us — cannot follow symlinks that
# jump out to a host path like /mnt/sda1 ("permission denied"), even with :z on the mount.
# This is a local dev sandbox reaching a local LLM, so the confinement buys little. To run
# confined instead, override with an empty value: `make shell SELINUX_OPT=`.
SELINUX_OPT ?= --security-opt label=disable

# Conditional host-config mounts (matching runClaudeInContainer): mount the user's tmux, git
# and vim config into the container only when the host file exists (never ~/.gnupg or ~/.ssh). `readlink -f` resolves
# symlinks; the `[ -f ]` / `[ -d ]` test skips a missing file so the run still works without it.
TMUX_FILE := $(HOME)/.tmux.conf
TMUX_REAL_PATH := $(shell readlink -f $(TMUX_FILE))
TMUX_MOUNT := $(shell if [ -f $(TMUX_REAL_PATH) ]; then echo "-v $(TMUX_REAL_PATH):/root/.tmux.conf:z" ; fi)

GITCONFIG_FILE := $(HOME)/.gitconfig
GITCONFIG_REAL_PATH := $(shell readlink -f $(GITCONFIG_FILE))
GITCONFIG_MOUNT := $(shell if [ -f $(GITCONFIG_REAL_PATH) ]; then echo "-v $(GITCONFIG_REAL_PATH):/root/.gitconfig:z" ; fi)

# Host ~/.vimrc shadows the baked entrypoint/dotfiles/.vimrc when present (2026-09-10); conditional
# like tmux/gitconfig — a vim user without a dotfile gets the baked defaults, nothing breaks.
VIMRC_FILE := $(HOME)/.vimrc
VIMRC_REAL_PATH := $(shell readlink -f $(VIMRC_FILE))
VIMRC_MOUNT := $(shell if [ -f $(VIMRC_REAL_PATH) ]; then echo "-v $(VIMRC_REAL_PATH):/root/.vimrc:z" ; fi)

# Personal-overlay mount (UNCONDITIONAL): the baked conventions CLAUDE.md `@`-imports
# ai-coding-conventions.personal.md, so that path must always resolve. `touch` the host file at
# parse time (created blank if absent) and mount it over the baked blank default, so a maintainer's
# host overlay layers in while the tracked default stays generic. Host file is dotted; container
# path is un-dotted (matches runClaudeInContainer).
PERSONAL_FILE := $(HOME)/.ai-coding-conventions.personal.md
PERSONAL_MOUNT := $(shell touch $(PERSONAL_FILE) 2>/dev/null; echo "-v $(PERSONAL_FILE):/root/.config/crush/ai-coding-conventions.personal.md:z")
# The overlay's read-on-demand half (the container-template spec): not @-imported, so it costs no
# context until a session reads it; the overlay names it. Same touch-then-mount shape as above.
PERSONAL_TEMPLATE_FILE := $(HOME)/.ai-coding-conventions.personal.template.md
PERSONAL_MOUNT += $(shell touch $(PERSONAL_TEMPLATE_FILE) 2>/dev/null; echo "-v $(PERSONAL_TEMPLATE_FILE):/root/.config/crush/ai-coding-conventions.personal.template.md:z")

# Diversion stack (UNCONDITIONAL): the host's ~/.config/crush/stack.md, mounted over the baked
# starter. The baked conventions CLAUDE.md `@`-imports it, so it is in context from the first
# message and survives the --rm container. The client's own file, not runClaudeInContainer's
# ~/.claude/stack.md: two agents never write one file, and the Claude stack never fills a 64k
# window (tasks/archive/2026/12/11/port-host-persisted-diversion-stack.md). Created and seeded
# at parse time if absent, like PERSONAL_MOUNT, because a missing @-import target stays literal
# text. \043 is printf's octal for '#', which would start a make comment here.
STACK_DIR := $(HOME)/.config/crush
STACK_FILE := $(STACK_DIR)/stack.md
STACK_MOUNT := $(shell mkdir -p $(STACK_DIR) && { [ -f $(STACK_FILE) ] || printf '\043 Work stack\n\nRead BOTTOM-up: the bottom of each descent names its root purpose. Empty for now.\n' > $(STACK_FILE); }; echo "-v $(STACK_FILE):/root/.config/crush/stack.md:z")

# The reference documents (UNCONDITIONAL): this repository's tasks/reference/, which a session
# reads at ~/.config/crush/reference/ whatever PROJECT is. Mounted, not baked, so there is one
# copy and an edit is live. Writable, so a session can correct a document. An absolute path,
# because the launchers run this Makefile with `make -C`.
REFERENCE_MOUNT := -v $(abspath $(CURDIR)/../tasks/reference):/root/.config/crush/reference:z

CRUSHRC_MOUNT := -v $(abspath $(CURDIR)/entrypoint/crushrc):/root/.config/crush/crushrc:z

# Nested podman (opt-in: `make shell NESTED_PODMAN=1`): run podman INSIDE the client so Crush can
# build/run a project's own containers nested (make image/run/shell for container-per-project repos).
# Inner storage uses native kernel overlay (entrypoint/dotfiles/.config/containers/storage.conf). Inner
# `podman run`s get `--cgroups=disabled` from each project's PODMAN_RUN_FLAGS; on the current host stack
# the sandbox /sys/fs/cgroup is writable and they would also run without it (it was read-only before
# 2026-08-29).
# See tasks/reference/nested-podman-design.md. NOTE the client is often itself run nested, so a
# project build inside it is podman-in-podman-in-podman — run the client on the host (or an
# outer sandbox with NESTED_PODMAN=1) for a clean single level.
# The value is ALSO passed into the container as $NESTED_PODMAN (0/1, see the `run` below) so the
# agent can detect it directly — the make VARIABLE alone is host-side and invisible inside; pair
# `$NESTED_PODMAN` (intent) with `test -e /dev/fuse && podman info` (does it actually work).
NESTED_PODMAN ?= 0
# Backend for the inner podman image store (/var/lib/containers), used only when
# NESTED_PODMAN=1:
#   dir   (default) -- an EPHEMERAL directory on the host's DISK, bind-mounted in and
#                      `rm`'d when `make shell` exits (a trap). No RAM ceiling: the old
#                      tmpfs filled RAM and OOM'd on big images and at layer-commit
#                      (the 22.3 GB client image itself needed size=50g); disk is plentiful.
#   tmpfs           -- a RAM-backed store (bounded by RAM; gone at exit). Select with
#                      `make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=tmpfs`; size it
#                      with NESTED_PODMAN_TMPFS_SIZE.
# A dir on the host's real fs (like the tmpfs) is not overlay, so native kernel overlay runs
# on it -- unlike the sandbox's own overlay rootfs (overlay-on-overlay is kernel-rejected).
# One sandbox per store dir at a time. Design + host-verification checklist:
# runClaudeInContainer tasks/archive/2026/09/27/dir-backed-nested-podman-storage.md.
NESTED_PODMAN_STORE ?= dir
NESTED_PODMAN_STORE_BASE ?= $(HOME)/.cache
NESTED_PODMAN_TMPFS_SIZE ?= 8g
# Reuse images built OUTSIDE the project: the host's rootless image store is bind-mounted
# READ-ONLY and offered to the inner podman as an additionalimagestore (see
# entrypoint/dotfiles/.config/containers/storage.conf), so a nested `make image` reuses
# host-built base images without re-pulling. Set empty to disable; auto-skipped if the
# path does not exist.
NESTED_PODMAN_HOST_IMAGESTORE ?= $(HOME)/.local/share/containers/storage
ifeq ($(NESTED_PODMAN),1)
# label=disable is already always-on via SELINUX_OPT. unmask=ALL lets the inner rootful netavark
# write per-interface sysctls (bridged networking); net_admin is for its veth/bridge over netlink;
# /dev/fuse is kept for fuse-based tools; the store is the inner image store. No libpod-shadow
# tmpfs is needed here (unlike runClaudeInContainer) because the client does NOT mount the host's
# $XDG_RUNTIME_DIR, so there's no host podman state to collide with.
# Store mount: tmpfs mode adds the RAM tmpfs here; dir mode's ephemeral disk bind mount is
# created + cleaned per-recipe (needs a fresh dir + cleanup trap), so nothing is added here.
ifeq ($(NESTED_PODMAN_STORE),tmpfs)
NESTED_PODMAN_STORE_FLAG := --tmpfs /var/lib/containers:rw,size=$(NESTED_PODMAN_TMPFS_SIZE)
else
NESTED_PODMAN_STORE_FLAG :=
endif
# Read-only host image store for reuse (storage.conf reads it at /var/lib/shared-images).
# Mounted only when the host path exists, so a machine without it just skips reuse.
NESTED_PODMAN_IMAGESTORE_MOUNT := $(shell if [ -n "$(NESTED_PODMAN_HOST_IMAGESTORE)" ] && [ -d "$(NESTED_PODMAN_HOST_IMAGESTORE)" ]; then echo "-v $(NESTED_PODMAN_HOST_IMAGESTORE):/var/lib/shared-images:ro"; fi)
NESTED_PODMAN_FLAGS := --device /dev/fuse \
	--device /dev/net/tun \
	--security-opt unmask=ALL \
	--cap-add=sys_admin,mknod,net_admin \
	$(NESTED_PODMAN_STORE_FLAG) \
	$(NESTED_PODMAN_IMAGESTORE_MOUNT)
else
NESTED_PODMAN_FLAGS :=
endif

# Opt-in /dev/kvm for the sandbox, so a project's container nested inside it can run a
# hardware-accelerated guest (the Android emulator, qemu). Off by default. It only makes
# sense with nesting, so it requires NESTED_PODMAN=1, and it stops with a message when
# the host has no /dev/kvm. The node is mode 0660, group kvm: the host user must be in
# that group, and --group-add keep-groups carries the membership in. The session sees
# SANDBOX_KVM=1; a project Makefile adds `--device /dev/kvm` to its own run line when the
# node exists (`$(shell [ -e /dev/kvm ] && echo "--device /dev/kvm")`).
#   usage: make shell NESTED_PODMAN=1 KVM=1
KVM ?= 0
ifeq ($(KVM),1)
  ifneq ($(NESTED_PODMAN),1)
    $(error KVM=1 needs NESTED_PODMAN=1: the guest runs in a container nested in the sandbox)
  endif
  ifeq ($(wildcard /dev/kvm),)
    $(error KVM=1 but this host has no /dev/kvm: enable virtualization in the firmware and load the kvm module)
  endif
  KVM_FLAGS := --device /dev/kvm --group-add keep-groups -e SANDBOX_KVM=1
else
  KVM_FLAGS :=
endif

.PHONY: all
all: image ## Build the image

.PHONY: image
image: ## build the client image: full toolchain + Crush built from source (pinned CRUSH_TAG). CRUSH_VENDORED=1 builds offline from ./vendor; PATCH_OUT_<X>=0/1 flips any egress patch (see the flag block above)
	$(CONTAINER_CMD) build -t $(CONTAINER_NAME) \
		--build-arg BASE=$(BASE) \
		--build-arg TY_VERSION=$(TY_VERSION) \
		--build-arg GO_VERSION=$(GO_VERSION) \
		--build-arg GO_SHA256=$(GO_SHA256) \
		--build-arg CRUSH_TAG=$(CRUSH_TAG) \
		--build-arg CRUSH_AT_IMPORT=$(CRUSH_AT_IMPORT) \
		--build-arg CRUSH_SHELL_HISTORY=$(CRUSH_SHELL_HISTORY) \
		--build-arg CRUSH_REFUSE_GIT_PUSH=$(CRUSH_REFUSE_GIT_PUSH) \
		--build-arg CRUSH_CONTEXT_DEBUG=$(CRUSH_CONTEXT_DEBUG) \
		--build-arg CRUSH_LSP_ASYNC=$(CRUSH_LSP_ASYNC) \
		--build-arg ELAN_VERSION=$(ELAN_VERSION) \
		--build-arg LEAN_TOOLCHAIN=$(LEAN_TOOLCHAIN) \
		--build-arg VENDOR_TOOLS=$(VENDOR_TOOLS) \
		$(PATCH_FLAGS) \
		$(CRUSH_VENDOR_FLAGS) .

.PHONY: vendor
vendor: image ## [ONLINE] pre-fetch Crush source + Go deps into $(VENDOR_DIR)/crush (+ the RHEL 9 ty wheel into $(VENDOR_DIR)/wheels) for an offline (CRUSH_VENDORED=1) rebuild
	@mkdir -p $(VENDOR_DIR)
	$(CONTAINER_CMD) run --rm --entrypoint /bin/bash \
		$(PODMAN_RUN_FLAGS) \
		$(SELINUX_OPT) \
		-e CRUSH_TAG=$(CRUSH_TAG) \
		-v $(VENDOR_DIR):/vendor:z \
		$(CONTAINER_NAME) \
		-c '/usr/local/bin/vendor/vendor-crush.sh /vendor/crush'
	@# The RHEL 9 `ty` wheel (see TY_VERSION). `--only-binary` refuses a source build — ty is a prebuilt
	@# Rust binary and must arrive as a manylinux wheel; `--python-version 3.11` targets RHEL 9's
	@# AppStream interpreter (the wheel is py3-none, so this is a guard, not a selector).
	$(CONTAINER_CMD) run --rm --entrypoint /bin/bash \
		$(PODMAN_RUN_FLAGS) \
		$(SELINUX_OPT) \
		-v $(VENDOR_DIR):/vendor:z \
		$(CONTAINER_NAME) \
		-c 'python3 -m pip download --only-binary=:all: --python-version 3.11 -d /vendor/wheels ty==$(TY_VERSION)'
	@# elan + the stable Lean 4 toolchain, for an OFFLINE Lean install: install-lean.sh copies
	@# /vendor/elan → /root/.elan under CRUSH_VENDORED=1. Mirrors the Crush/ty vendoring above.
	$(CONTAINER_CMD) run --rm --entrypoint /bin/bash \
		$(PODMAN_RUN_FLAGS) \
		$(SELINUX_OPT) \
		-v $(VENDOR_DIR):/vendor:z \
		$(CONTAINER_NAME) \
		-c '/usr/local/bin/vendor/vendor-lean.sh /vendor/elan'
	@# The pinned Go tarball, for an airgap rebuild on a base whose own Go is older than go.mod.
	$(CONTAINER_CMD) run --rm --entrypoint /bin/bash \
		$(PODMAN_RUN_FLAGS) \
		$(SELINUX_OPT) \
		-e GO_VERSION=$(GO_VERSION) -e GO_SHA256=$(GO_SHA256) \
		-v $(VENDOR_DIR):/vendor:z \
		$(CONTAINER_NAME) \
		-c '/usr/local/bin/vendor/vendor-go.sh /vendor/go'
	@echo "vendored Crush into $(VENDOR_DIR)/crush + the ty $(TY_VERSION) wheel into $(VENDOR_DIR)/wheels + elan/Lean into $(VENDOR_DIR)/elan + Go $(GO_VERSION) into $(VENDOR_DIR)/go — carry the repo (with ./vendor and server/) to the airgap box, then: make image CRUSH_VENDORED=1"

# --- shell / shell-exec share ONE container invocation, defined here so the two
# targets can never drift. Scoped to this pair ONLY. See runClaudeInContainer
# github.com/billsix/runClaudeInContainer tasks/archive/2026/08/29/add-shell-exec-target.md for the design.
SHELL_RUN_FLAGS = \
		--entrypoint /bin/bash \
		$(PODMAN_RUN_FLAGS) \
		-v ./entrypoint/shell.sh:/shell.sh:z \
		-e NESTED_PODMAN=$(NESTED_PODMAN) \
		-e LOCALHOST_ONLY=$(LOCALHOST_ONLY) \
		-e MUSE_SOCK_DIR=$(MUSE_SOCK_DIR) \
		$(SELINUX_OPT) \
		$(NET_FLAGS) \
		$(LOCALHOST_ONLY_MOUNT) \
		$(GEMINI_KEY_MOUNT) \
		-v $(PROJECT):/work \
		$(TMUX_MOUNT) \
		$(GITCONFIG_MOUNT) \
		$(VIMRC_MOUNT) \
		$(PERSONAL_MOUNT) \
		$(STACK_MOUNT) \
		$(REFERENCE_MOUNT) \
		$(CRUSHRC_MOUNT) \
		$(NESTED_PODMAN_FLAGS) \
		$(KVM_FLAGS) \
		$(EXTRA_PODMAN_FLAGS) \
		$(EXTRA_MOUNTS)

# In-container mount path of the driven PROJECT (matches -v $(PROJECT):/work).
REPO_MOUNT = /work

# shell-exec payload: cd to the project root (independent of shell.sh's own cd),
# then run the inline CMD, else the project-relative SCRIPT. Prefers CMD if both set.
SHELL_EXEC_ARGS = -c 'cd $(REPO_MOUNT) && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

# Nested `dir` store: make a fresh EPHEMERAL host dir, bind it at the inner
# /var/lib/containers, and `rm` it when the run exits (trap). The cleanup runs via
# `$(CONTAINER_CMD) unshare` so it executes inside the rootless user namespace: the inner
# rootful podman writes image layers owned by MAPPED SUBUIDS and with the image's read-only
# dir perms (dr-xr-x---), so a plain host `rm -rf` is neither the owner nor root over them and
# dies with "Permission denied", leaking the dir on EVERY exit; `podman unshare` makes the host
# user root over its whole subuid range (CAP_DAC_OVERRIDE) so rm can delete it all. As root (a
# sandbox's own Makefile run inside a sandbox) `podman unshare` refuses ("please use unshare
# with rootless") and is not needed, root already overriding the modes, so the trap runs a
# plain `rm -rf` when `id -u` is 0. Every exit
# also appends a block (timestamp, store, rm output + exit code, clean/LEFTOVER) to
# $(NESTED_PODMAN_STORE_BASE)/crush-nested-cleanup.log -- outside the store dir so it survives
# the rm and a later session can read what the trap did. tmpfs mode /
# non-nested runs leave STORE empty, so the ${STORE:+…} adds nothing (the tmpfs flag, if any, is
# already in SHELL_RUN_FLAGS). Duplicated verbatim in shell + shell-exec on purpose (a
# define/call recipe is fragile); keep the two blocks identical. See the runClaudeInContainer
# task nested-store-cleanup-permission-denied.md.
.PHONY: shell
shell: ## run Crush in an ephemeral container; mounts PROJECT at /work (NESTED_PODMAN=1 for podman-in-podman; NESTED_PODMAN_STORE=tmpfs for the RAM store vs the default ephemeral disk dir). Run 'make image' first.
	$(NO_PUSH_CREDENTIALS)
	$(NO_SIGNING_KEYS)
	@STORE=""; \
	if [ "$(NESTED_PODMAN)" = "1" ] && [ "$(NESTED_PODMAN_STORE)" = "dir" ]; then \
	  mkdir -p "$(NESTED_PODMAN_STORE_BASE)"; \
	  STORE="$$(mktemp -d "$(NESTED_PODMAN_STORE_BASE)/crush-nested.XXXXXX")"; \
	  trap 'LOG="$(NESTED_PODMAN_STORE_BASE)/crush-nested-cleanup.log"; \
	    { echo "== $$(date -Is) store=$$STORE"; \
	      if [ "$$(id -u)" = 0 ]; then rm -rf "$$STORE"; else $(CONTAINER_CMD) unshare rm -rf "$$STORE"; fi 2>&1; echo "== rm exit=$$?"; \
	      [ -e "$$STORE" ] && echo "== LEFTOVER: $$STORE" || echo "== clean"; \
	    } 2>&1 | tee -a "$$LOG"' EXIT INT TERM HUP; \
	fi; \
	$(CONTAINER_CMD) run -it --rm $${STORE:+-v "$$STORE":/var/lib/containers:z} $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh

.PHONY: shell-exec
# First line of a target that runs in the image and must not build it: say what to run
# when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }

shell-exec: ## run a script/command in the container env (no TTY): make shell-exec SCRIPT=path | CMD='...' (run 'make image' first)
	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec SCRIPT=<path under PROJECT> | CMD="..."))
	$(NO_PUSH_CREDENTIALS)
	$(NO_SIGNING_KEYS)
	$(REQUIRE_IMAGE)
	@STORE=""; \
	if [ "$(NESTED_PODMAN)" = "1" ] && [ "$(NESTED_PODMAN_STORE)" = "dir" ]; then \
	  mkdir -p "$(NESTED_PODMAN_STORE_BASE)"; \
	  STORE="$$(mktemp -d "$(NESTED_PODMAN_STORE_BASE)/crush-nested.XXXXXX")"; \
	  trap 'LOG="$(NESTED_PODMAN_STORE_BASE)/crush-nested-cleanup.log"; \
	    { echo "== $$(date -Is) store=$$STORE"; \
	      if [ "$$(id -u)" = 0 ]; then rm -rf "$$STORE"; else $(CONTAINER_CMD) unshare rm -rf "$$STORE"; fi 2>&1; echo "== rm exit=$$?"; \
	      [ -e "$$STORE" ] && echo "== LEFTOVER: $$STORE" || echo "== clean"; \
	    } 2>&1 | tee -a "$$LOG"' EXIT INT TERM HUP; \
	fi; \
	$(CONTAINER_CMD) run --rm $${STORE:+-v "$$STORE":/var/lib/containers:z} $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh $(SHELL_EXEC_ARGS)

.PHONY: format
format: image ## format the client shell scripts (shfmt) and the repo's Markdown (mdformat), in the built image
	$(CONTAINER_CMD) run --rm --entrypoint /bin/bash \
		$(PODMAN_RUN_FLAGS) \
		$(SELINUX_OPT) \
		-v $(abspath $(CURDIR)/..):/src -w /src/client \
		$(CONTAINER_NAME) \
		/src/client/entrypoint/format.sh

.PHONY: manifest
manifest: ## print the container file layout (what the Dockerfile bakes, what the Makefile mounts, final paths) — read-only, no image build
	@cat ../tasks/reference/container-file-layout.md

.PHONY: image-export
image-export: ## save the built image to a timestamped tar (podman save)
	$(CONTAINER_CMD) save $(CONTAINER_NAME) -o $(CONTAINER_NAME)-$(shell date +%m-%d-%Y_%H-%M-%S).tar

.PHONY: image-import
image-import: ## load an image from a tar: make image-import FILE=foo.tar
	@[ -n "$(FILE)" ] || { echo 'usage: make image-import FILE=<image tar>'; exit 2; }
	$(CONTAINER_CMD) load -i $(FILE)

# Lists each target whose line carries a "## description" comment, such as
# "image: ## Build the image". The pattern matches a target name (letters, digits,
# "_", "-") and a colon, then "## " and the text; awk splits each match at
# ":...## " into the name and the description.
.PHONY: help
help:
	@grep --extended-regexp '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-14s\033[0m %s\n", $$1, $$2}'
