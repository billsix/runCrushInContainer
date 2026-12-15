#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# [ONLINE] Pre-fetch the pinned Go release tarball (GO_VERSION, checked against GO_SHA256)
# into $1 so an airgap image build (CRUSH_VENDORED=1) on a base whose distro Go is older
# than Crush's go.mod can still build Crush. Mirrors vendor-lean.sh. Run inside the image
# by `make vendor`; writes to $1 (the mounted /vendor/go). 03-build-crush.sh installs from
# there only when the distro Go is too old. Host-runnable too.
set -euo pipefail
DEST="${1:?usage: vendor-go.sh <dest-dir>}"
tarball="go${GO_VERSION:?}.linux-amd64.tar.gz"
mkdir -p "$DEST"
curl -fsSL -o "$DEST/$tarball.part" "https://go.dev/dl/$tarball"
echo "${GO_SHA256:?}  $DEST/$tarball.part" | sha256sum -c --quiet -
mv "$DEST/$tarball.part" "$DEST/$tarball"
echo "vendored $tarball into $DEST"
