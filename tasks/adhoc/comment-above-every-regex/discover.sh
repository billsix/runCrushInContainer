#!/usr/bin/env bash
# Lists every regular-expression use in the repository's own code, as path:line:text,
# into data/regex-sites.txt. Run from anywhere; paths are repo-root-relative.
# Skipped: Markdown, vendored Emacs packages (elpa/), frozen review records, the
# baked dotfiles copies of the shared reference tools are kept (they are code).
cd "$(git rev-parse --show-toplevel)" || exit 1
out=tasks/adhoc/comment-above-every-regex/data/regex-sites.txt
# Python re.* calls; shell grep -E/-P, sed -E/-r, [[ =~ ]], awk match(); Emacs Lisp
# string-match/re-search/looking-at/replace-regexp; Rust/C++ Regex constructors.
git grep -n -E \
    -e '\bre\.(compile|search|match|fullmatch|sub|subn|findall|finditer|split)\(' \
    -e '\b(grep|rg)( +-[a-zA-Z]+)* +-[a-zA-Z]*[EP]' \
    -e '\bsed( +-[a-zA-Z]+)* +-[a-zA-Z]*[Er]' \
    -e '=~' \
    -e '\b(string-match|string-match-p|re-search-forward|re-search-backward|looking-at|replace-regexp-in-string)\b' \
    -e '\bRegex::new\(|std::regex\b' \
    -- ':!*.md' ':!**/elpa/**' ':!tasks/review/**' ':!tasks/archive/**' \
    ':!tasks/adhoc/comment-above-every-regex/**' >"$out"
wc -l <"$out"
