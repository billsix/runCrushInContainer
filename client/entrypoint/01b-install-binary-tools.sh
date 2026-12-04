#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# 01b-install-binary-tools.sh -- install the CLI tool the sandbox ships that is NO LONGER
# packaged in Fedora 45, from its upstream release binary:
#
#   shfmt  (mvdan/sh)     -- shell formatter; dropped from Fedora 45 (it now survives
#                            only bundled inside nodejs-bash-language-server). Kept on
#                            purpose: `make format` runs it and no Fedora 45 package
#                            formats shell.
#
# It was a plain `dnf install` entry in 01-install-base.sh under Fedora 44. Kept here, in
# its own script, so 01-install-base.sh stays a single pure `dnf install` call and so the
# same install works on a bare Fedora host/guest (not only during `podman build`). Pinned
# by version; bump SHFMT_VERSION and SHFMT_SHA256 to update. x86_64 only (the sandbox is
# x86_64).
#
# Several steps, so accumulate the exit status rather than fail-fast.
set -uo pipefail

SHFMT_VERSION=v3.14.1
# SHA-256 of the exact release asset above, pinned 2026-11-15 from a download (the project
# publishes no checksum file for it). Bump with the version: download, `sha256sum`.
SHFMT_SHA256=76e77641faa025814b77f153b29796b8e6fa2fca03e0c76a691608b86c7ea7bf

for tool in curl install sha256sum; do
    command -v "$tool" >/dev/null 2>&1 || {
        echo "01b-install-binary-tools: needs '$tool', not found." >&2
        exit 1
    }
done

status=0
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# shfmt: a single statically-linked binary published per platform.
if curl -fsSL -o "$tmp/shfmt" \
    "https://github.com/mvdan/sh/releases/download/${SHFMT_VERSION}/shfmt_${SHFMT_VERSION}_linux_amd64"; then
    echo "$SHFMT_SHA256  $tmp/shfmt" | sha256sum -c --quiet - &&
        install -m 0755 "$tmp/shfmt" /usr/local/bin/shfmt || status=1
    shfmt --version || status=1
else
    echo "01b-install-binary-tools: failed to fetch shfmt ${SHFMT_VERSION}" >&2
    status=1
fi

exit $status
