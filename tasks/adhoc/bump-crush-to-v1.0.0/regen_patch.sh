#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# Re-port one client/patches/*.patch onto a new Crush tag, against a pristine scratch
# git repository of the `go mod vendor`ed tree (every file committed, vendor/ included).
#
#   regen_patch.sh <work-repo> start <name>        reset to pristine, apply the old patch
#                                                  with fuzz (patch -F3); rejects are kept
#                                                  as *.rej for hand-porting
#   regen_patch.sh <work-repo> emit <name> <ctx>   write client/patches/<name>.patch: the old
#                                                  patch's description header, then
#                                                  `git diff -U<ctx>` of the work tree
#                                                  (ctx 0 for a patch that shares a file)
#
# <name> is the patch file name without .patch. Paths are relative to this script.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
work="$1"
action="$2"
name="$3"
patch_file="$repo_root/client/patches/$name.patch"

case "$action" in
start)
    git -C "$work" checkout -q -- .
    git -C "$work" clean -fdq
    status=0
    (cd "$work" && patch -p1 -F3 --no-backup-if-mismatch <"$patch_file") || status=$?
    echo "patch exit: $status"
    (cd "$work" && find . -name '*.rej' -not -path './.git/*')
    ;;
emit)
    ctx="$4"
    header="$(mktemp)"
    # The description: everything before the first "diff --git" line.
    sed -n '/^diff --git /q;p' "$patch_file" >"$header"
    # New files become intent-to-add so `git diff HEAD` shows them; deletions and
    # edits show against HEAD without staging anything.
    git -C "$work" ls-files -z --others --exclude-standard | xargs -0 -r git -C "$work" add -N --
    {
        cat "$header"
        git -C "$work" diff HEAD "-U$ctx" --no-color
    } >"$patch_file"
    rm -f "$header"
    git -C "$work" reset -q
    echo "wrote $patch_file"
    ;;
*)
    echo "usage: $0 <work-repo> start|emit <name> [ctx]" >&2
    exit 2
    ;;
esac
