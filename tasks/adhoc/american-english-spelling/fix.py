#!/usr/bin/env python3
"""Rewrite the British spellings in this repository's own prose to American ones.

Run from anywhere in the repository::

    python3 tasks/adhoc/american-english-spelling/fix.py

The words are the British ones ``discover.sh`` listed on 2026-12-26
(``data/words.txt``), each matched as a stem so that its inflections follow. The
files are the tracked ones ``discover.sh`` searches. A second run changes nothing.
"""

import pathlib
import re
import subprocess
import sys

#: British stem -> American stem. Every key is matched with the case ignored, and the
#: replacement keeps the case of the stem's first letter (and of an all-capitals stem).
STEMS: dict[str, str] = {
    "behaviour": "behavior",
    "colour": "color",
    "favour": "favor",
    "flavour": "flavor",
    "honour": "honor",
    "neighbour": "neighbor",
    "labelled": "labeled",
    "labelling": "labeling",
    "licence": "license",
    "analogue": "analog",
    "catalogue": "catalog",
    "recognis": "recogniz",
    "virtualis": "virtualiz",
    "analysed": "analyzed",
    "generalis": "generaliz",
    "internalis": "internaliz",
    "minimis": "minimiz",
    "normalis": "normaliz",
    "optimis": "optimiz",
    "parenthesise": "parenthesize",
    "singularis": "singulariz",
    "summaris": "summariz",
    "synchronis": "synchroniz",
    "artefact": "artifact",
    "defence": "defense",
    "judgement": "judgment",
    "sizeable": "sizable",
    "towards": "toward",
}

#: A line holding one of these is left as it is: a field name that tools and other
#: repositories' data files read, a proper name, a link, and another project's
#: function name.
KEPT: tuple[str, ...] = (
    'licence = "',
    "HarbourMasters",
    "harbourmasters",
    "towardsai.net",
    "labelling_for_round_trip",
)

#: The paths ``discover.sh`` leaves out, as git pathspecs.
EXCLUDED: tuple[str, ...] = (
    ":(exclude)tasks/archive",
    ":(exclude)tasks/review",
    ":(exclude)tasks/adhoc/american-english-spelling",
    ":(exclude)tasks/american-english-spelling.md",
    ":(exclude)tasks/reference/american-english-spelling.md",
    ":(exclude)*/.emacs.d/elpa/*",
    ":(exclude)*.patch",
    ":(exclude)LICENSE*",
    ":(exclude)*/LICENSE*",
)

# Any of the British stems, anywhere in a word: "behaviour" in "behavioural",
# "labelled" in "relabelled". Group 1 is the stem as the text spells it.
BRITISH: re.Pattern[str] = re.compile(
    "(" + "|".join(sorted(STEMS, key=len, reverse=True)) + ")",
    flags=re.IGNORECASE,
)


def american(match: re.Match[str]) -> str:
    """The American spelling of a matched British stem, in the same case."""
    found: str = match.group(1)
    replacement: str = STEMS[found.lower()]
    if found.isupper():
        return replacement.upper()
    if found[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement


def rewritten(text: str) -> str:
    """``text`` with each British stem replaced, the kept lines untouched."""
    return "".join(
        line if any(kept in line for kept in KEPT) else BRITISH.sub(american, line)
        for line in text.splitlines(keepends=True)
    )


def main() -> int:
    """Rewrite every searched file in place; print each changed path."""
    root: pathlib.Path = pathlib.Path(
        subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip(),
    )
    listed: str = subprocess.run(
        ["git", "ls-files", "-z", "--", ".", *EXCLUDED],
        capture_output=True,
        text=True,
        check=True,
        cwd=root,
    ).stdout
    changed: int = 0
    name: str
    for name in filter(None, listed.split("\0")):
        path: pathlib.Path = root / name
        if path.is_symlink() or not path.is_file():
            continue
        try:
            before: str = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        after: str = rewritten(text=before)
        if after != before:
            path.write_text(after, encoding="utf-8")
            changed += 1
            print(name)
    print(f"{changed} files changed", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
