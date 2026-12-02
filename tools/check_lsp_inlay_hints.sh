#!/bin/bash
# Check that an Emacs config shows LSP inlay hints (parameter names at call
# sites, tasks/reference/emacs-container-contract.md): loads the config's
# init.el in batch Emacs, opens a source file, and passes when the language
# server's hints appear as overlays. Run it in the project's own container
# (`make shell-exec CMD=...`), where the server, the build directory and the
# config's pinned LSP root exist.
#
#   bash tools/check_lsp_inlay_hints.sh <.emacs.d> <source file> [timeout seconds, default 90]
#
# Exit status: 0 when hints appear, 1 when they do not, 2 on a usage error.
# Needs `emacs` on PATH and the config's elpa/ in place.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ "$#" -ge 2 ] || { echo "usage: $0 <.emacs.d> <source file> [timeout]" >&2; exit 2; }
emacsd="$(cd "$1" && pwd)"
file="$(readlink -f "$2")"
timeout="${3:-90}"
[ -f "$emacsd/init.el" ] || { echo "no init.el in $emacsd" >&2; exit 2; }
[ -f "$file" ] || { echo "no such file: $2" >&2; exit 2; }
# A config loads its own files by ~/.emacs.d paths (helm.el, elpa/), so give
# Emacs a throwaway HOME whose .emacs.d is the config under test.
home="$(mktemp -d)"
trap 'rm -rf "$home"' EXIT
ln -s "$emacsd" "$home/.emacs.d"
HOME="$home" emacs --batch \
    --eval "(setq bill/test-emacs-d \"$emacsd\" bill/test-file \"$file\" bill/test-timeout $timeout)" \
    -l "$here/check_lsp_inlay_hints.el"
