#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
# What `make shell` runs. Barebones: land in the mounted project and remind the user how to
# reach the model. No auth (keyless local server); the conventions layering is baked into the
# image and loaded by the crushrc, not by this script.
# Fail-fast setup (there's no heavy setup here, but this is the template convention;
# the final `exec bash` is a fresh bash not under -e). NOTE: the Dockerfile bakes this
# file at /shell.sh as a fallback, but `make shell` bind-mounts the repo copy over it
# (SHELL_RUN_FLAGS), so an edit here is live on the next launch — no `make image` needed.
# Full baked-vs-mounted map: tasks/reference/container-file-layout.md.
set -e

# Push credentials never enter this container: the maintainer pushes from the host, an agent
# never does (~/.config/crush/reference/container-file-layout.md, "What is never mounted").
# Refuse to start, before any setup, with a forwarded ssh-agent socket, an ssh or gpg agent's
# socket in a runtime directory, or a private key under ~/.ssh. client/Makefile refuses
# EXTRA_PODMAN_FLAGS that name one; this catches whatever got past it.
# (test -S, not find's -type s: for a socket mounted by itself, -type s reports the file it covers.)
agent_socket=$(find /run/user "${XDG_RUNTIME_DIR:-/run/user}" -maxdepth 4 \
    \( -name '*ssh*' -o -name 'S.gpg-agent*' -o -path '*/keyring/*' \) \
    -exec test -S {} \; -print -quit 2>/dev/null || true)
if [ -n "${SSH_AUTH_SOCK:-}" ] || [ -n "$agent_socket" ] || grep -rqs -- 'PRIVATE KEY' "$HOME/.ssh"; then
    if [ -n "${SSH_AUTH_SOCK:-}" ]; then
        found="an ssh-agent socket (SSH_AUTH_SOCK=$SSH_AUTH_SOCK)"
    elif [ -n "$agent_socket" ]; then
        found="an ssh or gpg agent's socket ($agent_socket)"
    else
        found="a private key under ~/.ssh"
    fi
    printf '\033[31m[push credentials]\033[0m refusing to start: this container has %s.\n' "$found" >&2
    printf '  No push credential enters a container; push from the host. See\n' >&2
    printf '  ~/.config/crush/reference/container-file-layout.md ("What is never mounted").\n' >&2
    exit 1
fi

# Signing keys never enter this container either: refuse to start with GPG private keys under
# ~/.gnupg (a signature means the maintainer made the commit; agents commit unsigned).
if [ -n "$(ls -A "$HOME/.gnupg/private-keys-v1.d" 2>/dev/null)" ] || [ -s "$HOME/.gnupg/secring.gpg" ]; then
    printf '\033[31m[signing keys]\033[0m refusing to start: this container has GPG private keys under ~/.gnupg.\n' >&2
    printf '  No signing key enters a container; agents commit unsigned.\n' >&2
    exit 1
fi

# A second guard behind Crush's own refusal (the crush-refuse-git-push patch), for a push the
# agent runs where Crush cannot see it, such as inside `bash -c`: git rewrites every push URL to
# one that cannot connect. Fetch is unchanged. A remote with an explicit pushurl is not covered,
# and the variables can be unset; the missing push credentials above are the hard stop.
export GIT_CONFIG_COUNT=1
export GIT_CONFIG_KEY_0=url.git-push-is-refused-in-this-container:.pushInsteadOf
export GIT_CONFIG_VALUE_0=

cd /work 2>/dev/null || cd /

# Localhost-only mode (make LOCALHOST_ONLY=1): the container runs --network=none, so it has
# ONLY its own loopback and NO route off the box. The model is bind-mounted in as unix sockets
# at /run/muse (from the host's unix-socket SSH forward); bridge each to the 127.0.0.1 port
# Crush's crushrc probes, so the model still works while the container reaches nothing else.
# One port per model (server/Makefile MODEL_PORT_<m>): 8080 glimmer, 8081 gemma, 8082 granite,
# 8083 devstral, 8084 qwen, 8085 inkling, 8086 qwen4, 8087 glimmer15. Only sockets the host actually forwards get bridged (the `-S` test),
# so listing all eight is harmless when fewer are served.
# socat backgrounds (the `&` returns 0, so `set -e` is fine) and dies with the --rm container.
# Set the forward up on the host BEFORE launching (the sockets must exist for the bridge) — or
# let runCrushNoInternet.sh do all of it. See tasks/reference/client-network-modes-and-launchers.md.
if [ "${LOCALHOST_ONLY:-0}" = "1" ]; then
    for port in 8080 8081 8082 8083 8084 8085 8086 8087; do
        if [ -S "/run/muse/$port.sock" ]; then
            socat "TCP-LISTEN:$port,bind=127.0.0.1,reuseaddr,fork" \
                "UNIX-CONNECT:/run/muse/$port.sock" &
        fi
    done
fi

# The Crush/tunnel hint is interactive-only: skip it when `make shell-exec` passes a
# script/command (args present).
if [ "$#" -eq 0 ]; then
    printf '\n\033[36m[runCrushInContainer]\033[0m Crush is on your PATH. Before starting it, make\n'
    printf '  sure the SSH tunnel to the Mac is up \033[33mon the host\033[0m:\n'
    if [ "${LOCALHOST_ONLY:-0}" = "1" ]; then
        sd="${MUSE_SOCK_DIR:-\$HOME/.cache/runcrush-muse-sockets}"
        printf '  \033[33mlocalhost-only mode\033[0m (--network=none; the container reaches ONLY the model).\n'
        printf '  Forward the model to UNIX SOCKETS on the host (not TCP), one per served port:\n'
        printf '    \033[36mssh -N -L %s/8080.sock:127.0.0.1:8080 ... -L %s/8087.sock:127.0.0.1:8087 you@mac-studio\033[0m\n' "$sd" "$sd"
    else
        printf '    \033[36mssh -N -L 8080:127.0.0.1:8080 ... -L 8087:127.0.0.1:8087 you@mac-studio\033[0m\n'
    fi
    printf '  (ports: 8080 glimmer, 8081 gemma, 8082 granite, 8083 devstral, 8084 qwen, 8085 inkling, 8086 qwen4, 8087 glimmer15; forward\n'
    printf '   whichever you serve — MODEL_COUNTRIES on the Mac gates which models exist)\n'
    printf '  then run:  \033[36mcrush\033[0m   (it starts on whichever port answers; ctrl+l switches)\n\n'
fi

# Nested podman: warn when the host image store is mounted (NESTED_PODMAN=1, the launchers'
# default) but podman does not list it as an additional image store. Then nested builds silently
# rebuild from scratch, and in no-internet mode cannot get a base image at all. The usual cause is
# a vendor storage drop-in overriding ours (~/.config/crush/reference/nested-podman-design.md,
# "Which storage config the nested podman reads"). Interactive only, and bounded by a timeout so a
# held store lock cannot stall the shell; when podman gives no answer in that time, the message
# says the check was skipped, with the exit status of podman info.
if [ "$#" -eq 0 ] && [ -d /var/lib/shared-images/overlay-images ] && command -v podman >/dev/null; then
    info_status=0
    stores=$(timeout 10 podman info --format '{{json .Store.GraphOptions.additionalImageStores}}' 2>/dev/null) || info_status=$?
    case "$info_status:$stores" in
    0:*'"/var/lib/shared-images"'*) ;;
    0:*)
        printf '\n\033[33m[nested podman]\033[0m The host image store is mounted at /var/lib/shared-images,\n'
        printf '  but podman is not using it (additional stores: %s).\n' "${stores:-none}"
        printf '  Nested builds will not reuse host images. See ~/.config/crush/reference/nested-podman-design.md.\n\n'
        ;;
    *)
        printf '\n\033[33m[nested podman]\033[0m `podman info` gave no answer (exit status %s; 124 means it was\n' "$info_status"
        printf '  stopped after 10 s), so whether podman uses the host image store at\n'
        printf '  /var/lib/shared-images was not checked. The first podman call in a new store can\n'
        printf '  take that long on a slow disk. To check by hand:\n'
        printf '    podman info --format "{{json .Store.GraphOptions.additionalImageStores}}"\n\n'
        ;;
    esac
fi

# Nested podman: buildah keeps its temp files (each build's context mount) in
# /var/lib/containers/tmp, on the store volume, because the kernel refuses a native overlay on
# this container's own overlay root (containers.conf.d/50-crush-nested.conf). Create it for
# interactive and batch runs alike. Then, interactively, warn when podman does not report a
# native overlay diff: an image built before the switch from fuse-overlayfs walks the whole
# image on every layer commit. Rebuild it (`make image` on the host).
if [ "${NESTED_PODMAN:-0}" = 1 ]; then
    mkdir -p /var/lib/containers/tmp
    if [ "$#" -eq 0 ] && command -v podman >/dev/null; then
        info_status=0
        native=$(timeout 10 podman info --format '{{index .Store.GraphStatus "Native Overlay Diff"}}' 2>/dev/null) || info_status=$?
        case "$info_status:$native" in
        0:true) ;;
        0:*)
            printf '\n\033[33m[nested podman]\033[0m podman reports no native overlay diff (%s), so every\n' "${native:-no value}"
            printf '  nested layer commit walks the whole image. Rebuild the client image on the host\n'
            printf '  (`make -C client image`). See ~/.config/crush/reference/nested-podman-design.md.\n\n'
            ;;
        *)
            printf '\n\033[33m[nested podman]\033[0m `podman info` gave no answer (exit status %s; 124 means it was\n' "$info_status"
            printf '  stopped after 10 s), so whether podman has a native overlay diff was not checked.\n'
            printf '  To check by hand:\n'
            printf "    podman info --format '{{index .Store.GraphStatus \"Native Overlay Diff\"}}'\n\n"
            ;;
        esac
    fi
fi

# No args -> interactive shell (as before). Args (a `-c '...'` payload from
# `make shell-exec`) -> run them after setup, in a fresh bash not under -e.
exec bash "$@"
