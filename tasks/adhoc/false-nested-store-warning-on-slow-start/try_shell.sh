#!/usr/bin/env bash
# Run a sandbox shell.sh four times with no arguments (the interactive path; stdin is
# /dev/null, so the final `exec bash` exits at once) and print what each run says:
# with the real podman, then with a stand-in podman that sleeps past the timeout, one
# that answers `null` / `false`, and one that fails.
# Usage: try_shell.sh <path to shell.sh>
set -u
script=$(readlink -f "$1")
shims=$(mktemp -d)
trap 'rm -rf "$shims"' EXIT

run() {
    local label=$1 shim=$2
    echo "=== $label"
    if [ -n "$shim" ]; then
        mkdir -p "$shims/$label"
        printf '#!/bin/sh\n%s\n' "$shim" >"$shims/$label/podman"
        chmod +x "$shims/$label/podman"
        PATH="$shims/$label:$PATH" NESTED_PODMAN=1 bash "$script" </dev/null 2>&1 | grep -A6 'nested podman'
    else
        NESTED_PODMAN=1 bash "$script" </dev/null 2>&1 | grep -A6 'nested podman'
    fi
    echo "--- end"
}

run real ''
run slow 'sleep 30'
# The stand-in tells the two calls apart by their format string.
run absent 'case "$*" in *additionalImageStores*) echo null ;; *) echo false ;; esac'
run fails 'exit 125'
