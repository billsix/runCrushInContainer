"""Put the folder ``coding-standards/`` into every path that names a language
coding standard.

    python move_and_rewrite.py [REPOSITORY_ROOT]

A path is one of the three places a standard is read from, followed by the
standard's file name: ``tasks/reference/``, ``~/.claude/reference/`` or
``~/.config/crush/reference/``.  A bare file name in prose is left as it is: the
files keep their names.  The frozen review records under ``tasks/review/`` are
not touched.  A second run changes nothing.

It rewrites text only.  The files themselves are moved with ``git mv``.
"""

import pathlib
import re
import subprocess
import sys

#: The 20 standards, and the two placeholders the conventions use for "any of
#: them".
NAMES: tuple[str, ...] = (
    "c",
    "cpp",
    "csharp",
    "emacs-lisp",
    "go",
    "haskell",
    "java",
    "javascript",
    "kotlin",
    "nushell",
    "ocaml",
    "python",
    "racket",
    "ruby",
    "rust",
    "scala",
    "shell",
    "swift",
    "typescript",
    "zig",
    "<language>",
    "<name>",
)

# One of the three reference folders, then a standard's file name, e.g.
# "~/.claude/reference/emacs-lisp-coding-standard.md".  Group 1 is the folder
# with its trailing slash, group 2 the file name.  A path that already has
# "coding-standards/" between them does not match, and neither does the old
# baked copy "client/entrypoint/dotfiles/.config/crush/reference/...", which
# the archive names as a place that no longer exists.
PATH_TO_A_STANDARD: re.Pattern[str] = re.compile(
    r"((?:tasks/reference|~/\.claude/reference|~/\.config/crush/reference)/)"
    r"((?:" + "|".join(re.escape(name) for name in NAMES) + r")-coding-standard\.md)"
)


def with_folder(text: str) -> str:
    """``text`` with ``coding-standards/`` in each path to a standard.

    >>> with_folder("see `tasks/reference/c-coding-standard.md`, and c-coding-standard.md")
    'see `tasks/reference/coding-standards/c-coding-standard.md`, and c-coding-standard.md'
    >>> with_folder("~/.claude/reference/<language>-coding-standard.md")
    '~/.claude/reference/coding-standards/<language>-coding-standard.md'
    >>> once: str = with_folder("~/.config/crush/reference/emacs-lisp-coding-standard.md")
    >>> with_folder(once) == once
    True
    >>> with_folder("tasks/reference/python-coding-standard-gacalc.md")
    'tasks/reference/python-coding-standard-gacalc.md'
    """
    return PATH_TO_A_STANDARD.sub(r"\1coding-standards/\2", text)


def main(root: pathlib.Path) -> None:
    """Rewrite every tracked text file under ``root`` and list the changed ones."""
    listed: str = subprocess.run(
        [
            "git",
            "ls-files",
            "-z",
            "--",
            ".",
            ":!tasks/review",
            # this script's own examples, the worklists, and the task that
            # describes the move in terms of the old paths
            ":!tasks/adhoc/coding-standards-in-their-own-folder",
            ":!tasks/coding-standards-in-their-own-folder.md",
        ],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    changed: int = 0
    name: str
    for name in filter(None, listed.split("\0")):
        path: pathlib.Path = root / name
        if path.is_symlink() or not path.is_file():
            continue
        try:
            before: str = path.read_text()
        except UnicodeDecodeError:
            continue  # a binary file names no path
        after: str = with_folder(before)
        if after != before:
            path.write_text(after)
            changed += 1
            sys.stdout.write(f"{name}\n")
    sys.stdout.write(f"{changed} files changed\n")


if __name__ == "__main__":
    main(
        pathlib.Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else pathlib.Path(__file__).resolve().parents[3]
    )
