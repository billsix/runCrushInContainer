#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# discover_el9_packages.sh -- which of the client's Fedora package names exist on UBI 9
# with EPEL 9 enabled.
#
# Reads the package names from client/entrypoint/00-install-minimal.sh and
# 01-install-base.sh, asks a throwaway UBI 9 container (EPEL 9 added, its UBI repos
# including codeready-builder) which of them are available, and writes
#   data/el9-available.txt  names UBI 9 + EPEL 9 provides
#   data/el9-missing.txt    names it does not
# Run from anywhere; paths are relative to this script. Needs podman and network.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
data="$here/data"
mkdir -p "$data"

# A package line in those scripts is four spaces, a name, and a trailing backslash or
# nothing; comments and the dnf command itself do not match.
sed -nE 's/^    ([A-Za-z0-9][A-Za-z0-9_.+-]*)( \\)?$/\1/p' \
    "$root/client/entrypoint/00-install-minimal.sh" \
    "$root/client/entrypoint/01-install-base.sh" | sort -u >"$data/fedora-names.txt"

podman run --rm -i --network=host -v "$data:/data:z" \
    registry.access.redhat.com/ubi9/ubi:latest bash -s <<'EOF'
set -euo pipefail
dnf install -y -q https://dl.fedoraproject.org/pub/epel/epel-release-latest-9.noarch.rpm >/dev/null
dnf repoquery -q --available --qf '%{name}\n' $(cat /data/fedora-names.txt) 2>/dev/null |
    sort -u >/data/el9-available.txt
comm -23 /data/fedora-names.txt /data/el9-available.txt >/data/el9-missing.txt
EOF

echo "fedora names: $(wc -l <"$data/fedora-names.txt")"
echo "on UBI 9 + EPEL 9: $(wc -l <"$data/el9-available.txt")"
echo "missing: $(wc -l <"$data/el9-missing.txt")"
