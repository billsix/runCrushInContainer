#!/bin/bash
# List every mention of a language coding standard in the tracked files of one
# repository, as file:line:text, and save it as this task's worklist.
#
#   bash discover.sh [repository root] > data/<name>.txt
#
# The frozen review records under tasks/review/ are left out: they are never
# edited.
cd "${1:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel)}" || exit 1
# A standard's file name: lower-case words joined by hyphens (or a placeholder
# such as <language>), then "-coding-standard.md", e.g. emacs-lisp-coding-standard.md
git grep -n -E '([a-z-]+|<[a-z]+>)-coding-standard\.md' -- . ':!tasks/review'
