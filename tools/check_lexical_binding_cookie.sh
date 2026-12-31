#!/usr/bin/env bash
# Check, with Emacs's own loader, that no Emacs config file (a .el directly inside a
# .emacs.d/, never under elpa/; tracked by git, or new and not ignored) in each
# repository given would raise Emacs 31's "Missing 'lexical-binding' cookie" warning. Each file's line 1 alone is copied to
# a temporary file and loaded with `emacs -Q --batch`. The warning depends only on line
# 1, and none of the config's code runs (install-melpa-packages.el would install
# packages from the network). The rule it checks is "Rule 1" of
# tasks/reference/coding-standards/emacs-lisp-coding-standard.md.
#
# Usage: bash tools/check_lexical_binding_cookie.sh REPO_ROOT...
#   prints a MISSING line per failing file and a count; exits 1 if any file fails.
set -u
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
status=0
checked=0
for repo in "$@"; do
    while IFS= read -r file; do
        # A deleted file is listed until its deletion is staged.
        [ -e "$repo/$file" ] || continue
        head -n 1 "$repo/$file" >"$scratch/probe.el"
        output=$(emacs -Q --batch --eval "(progn (load \"$scratch/probe.el\" nil t) (with-current-buffer (get-buffer-create \"*Warnings*\") (princ (buffer-string))))" 2>&1)
        checked=$((checked + 1))
        case "$output" in
        *"Missing ‘lexical-binding’ cookie"*)
            echo "MISSING: $repo/$file"
            status=1
            ;;
        *) ;;
        esac
    # Only .el files directly inside a .emacs.d folder, so not those in elpa/; one
    # match is "entrypoint/dotfiles/.emacs.d/init.el".
    done < <(git -C "$repo" ls-files --cached --others --exclude-standard |
        grep -E '(^|/)\.emacs\.d/[^/]+\.el$')
done
echo "checked $checked files"
exit "$status"
