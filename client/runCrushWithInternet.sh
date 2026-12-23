#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# One command, WITH internet: run Crush against the model on your Mac with the container on the
# host's network (it reaches the model and the internet).
#
# LAUNCHES TO COPY. Settings are environment variables in front of the script; the full
# list is in client/Makefile. PROJECT, LOCALHOST_ONLY and MUSE_SOCK_DIR are set by the
# script, so setting them does nothing.
#
# The ordinary session. Run it from the project's directory, which is mounted at /work.
#   /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# More host directories (":z" or no label, never ":Z").
#   /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local "-v /host/data:/data:z"
# An environment variable for the session.
#   /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local "-e NAME=value"
# Nested image store in RAM instead of on disk: the fastest builds, limited by memory.
#   NESTED_PODMAN_STORE=tmpfs NESTED_PODMAN_TMPFS_SIZE=16g /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# The nested store on another disk.
#   NESTED_PODMAN_STORE_BASE=/path/to/disk/containerStorage /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# /dev/kvm passed in: an emulator or a virtual machine in a nested container.
#   KVM=1 /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# No podman inside.
#   NESTED_PODMAN=0 /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# Nothing reused from the host's images: a nested build pulls everything itself.
#   NESTED_PODMAN_HOST_IMAGESTORE= /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# A Gemini key kept somewhere other than ~/.config/runcrush/gemini-api-key.
#   GEMINI_API_KEY_FILE=/path/to/key /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
#
# These change the image. Every launch runs `make image`, so give the variable each
# time: a launch without it builds the ordinary image again.
#
# Crush without its web tools.
#   PATCH_OUT_WEB_TOOLS=1 /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
# Crush with its context measurements in the log.
#   CRUSH_CONTEXT_DEBUG=1 /path/to/runCrushInContainer/client/runCrushWithInternet.sh you@mac-studio.local ""
#
# ARGUMENTS
#
#   $1  user@host of the Mac serving the model (any ssh target; ~/.ssh/config aliases work)
#   $2  extra `podman run` flags (bind mounts -v, env -e), one string, "" for none — REQUIRED,
#       e.g. "-v /host/data:/data:z" (use ":z" or no label, never ":Z")
#
# WHAT IT DOES
#
# Does everything as one unit: builds the image if needed; SSH-forwards the eight model ports to
# 127.0.0.1:808x on this host, blocking until the forward is up (and prompting for your
# password/passphrase if ssh needs one) — "Address already in use" here means another ssh -L
# already holds one of those ports, close it first; runs `make shell` (--network=host) with this
# directory mounted at /work; and on exit — normal, error, or ctrl-C — closes the tunnel and
# removes its temp dir.
# Runs on the Linux HOST only (it drives podman directly), never inside a container. The
# client it launches can run podman, reusing host-built images read-only (NESTED_PODMAN=1 by
# default; `NESTED_PODMAN=0 <this script> …` opts out).
# Twin: runCrushNoInternet.sh. Shared body: runCrush-common.sh.
RUNCRUSH_LOCALHOST_ONLY=0
# shellcheck source-path=SCRIPTDIR
# shellcheck source=runCrush-common.sh
source "$(dirname "${BASH_SOURCE[0]}")/runCrush-common.sh"
runcrush_main "$@"
