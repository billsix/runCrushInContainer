#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# 01-install-base-el9.sh -- install a Fedora package list on an EL9 base (UBI 9, RHEL 9,
# CentOS Stream 9).
#
# Usage: 01-install-base-el9.sh <fedora-install-script>
#        01-install-base-el9.sh ty
#
# The first form reads the package names from one of the Fedora install scripts
# (00-install-minimal.sh or 01-install-base.sh), so there is one list to maintain, maps the
# few names EL9 spells differently, enables EPEL 9, and installs with strict=0: dnf installs
# every package the configured repositories provide and skips the rest. UBI 9's repositories
# are a subset of RHEL 9's, so a UBI base skips more (emacs and tmux among them) than a
# subscribed RHEL 9 or CentOS Stream 9 base; the skipped names are printed at the end.
#
# The second form installs the Python language server into /venv. EL9 packages none, and ty
# needs Python 3.11 (AppStream), so it comes from the pinned wheel (TY_VERSION): offline from
# /vendor/wheels when CRUSH_VENDORED=1, else from PyPI.
# tasks/reference/crush-lsp-integration.md, "RHEL 9".
set -uo pipefail

mode="${1:?usage: 01-install-base-el9.sh <fedora-install-script> | ty}"

if ! grep -q '^PLATFORM_ID="platform:el9"' /etc/os-release 2>/dev/null; then
    echo "01-install-base-el9.sh: not an EL9 system (/etc/os-release)." >&2
    exit 1
fi

status=0

if [ "$mode" = "ty" ]; then
    dnf install -y python3.11 python3.11-pip || status=1
    python3.11 -m venv --system-site-packages /venv || status=1
    if [ "${CRUSH_VENDORED:-0}" = "1" ]; then
        /venv/bin/pip install --no-index --find-links /vendor/wheels "ty==${TY_VERSION:?}" || status=1
    else
        /venv/bin/pip install --disable-pip-version-check "ty==${TY_VERSION:?}" || status=1
    fi
    /venv/bin/ty --version || status=1
    exit $status
fi

fedora_script="$mode"

# EPEL 9 carries ripgrep, git-lfs, ShellCheck, gopls and much of the rest.
if ! rpm -q epel-release >/dev/null 2>&1; then
    dnf install -y https://dl.fedoraproject.org/pub/epel/epel-release-latest-9.noarch.rpm ||
        status=1
fi

# A package line in the Fedora scripts is four spaces, a name, and an optional trailing
# backslash. EL9 names that differ from Fedora's are mapped here.
mapfile -t packages < <(
    sed -nE 's/^    ([A-Za-z0-9][A-Za-z0-9_.+-]*)( \\)?$/\1/p' "$fedora_script" |
        sed -e 's/^gopls$/golang-x-tools-gopls/'
)

dnf install -y --setopt=strict=0 --setopt=install_weak_deps=False "${packages[@]}" || status=1

missing=()
for package in "${packages[@]}"; do
    rpm -q --whatprovides "$package" >/dev/null 2>&1 || missing+=("$package")
done
echo "01-install-base-el9.sh: ${#missing[@]} of ${#packages[@]} packages not available on this base:"
printf '  %s\n' "${missing[@]}"

exit $status
