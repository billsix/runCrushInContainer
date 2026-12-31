"""List the reference documents that tracked files name but that do not exist.

    python tools/check_reference_paths.py [REPOSITORY_ROOT]

Reads every tracked text file outside ``tasks/review/`` (frozen records) and
collects each path written as ``tasks/reference/...``, ``~/.claude/reference/...``
or ``~/.config/crush/reference/...``.  All three are this repository's
``tasks/reference/`` folder (the sandboxes mount it at the other two).  A path
with a placeholder in it (``<slug>``, ``*``, ``…``) is skipped.

Prints one ``file:line: path`` row for each path that names no file or folder,
then a count, and exits 1 when there is any.  A document may name another
repository's ``tasks/reference/`` file, which this cannot tell apart: compare a
run before a change with a run after it, and look at the rows that are new.
"""

import pathlib
import re
import subprocess
import sys

# A reference folder as a session or a document writes it, then the path inside
# it: letters, digits and "._-/<>*" up to the first other character, e.g.
# "~/.claude/reference/coding-standards/c-coding-standard.md".  Group 1 is the
# path inside the folder.
REFERENCE_PATH: re.Pattern[str] = re.compile(
    r"(?:tasks/reference|~/\.claude/reference|~/\.config/crush/reference)/"
    r"([A-Za-z0-9._<>*/-]+)"
)


def paths_named(line: str) -> list[str]:
    """The paths inside the reference folder that ``line`` names, without
    sentence punctuation at their end and without those holding a placeholder.

    >>> paths_named("see `tasks/reference/a-b.md`, and ~/.claude/reference/c/d.md.")
    ['a-b.md', 'c/d.md']
    >>> paths_named("each `tasks/reference/<slug>.md` and tasks/reference/*.md")
    []
    """
    named: list[str] = [
        match.group(1).rstrip("./") for match in REFERENCE_PATH.finditer(line)
    ]
    return [path for path in named if path and not re.search(r"[<>*]", path)]


def main(root: pathlib.Path) -> int:
    """Print the rows and return the process's exit status."""
    listed: str = subprocess.run(
        ["git", "ls-files", "-z", "--", ".", ":!tasks/review"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    missing: int = 0
    name: str
    for name in filter(None, listed.split("\0")):
        file: pathlib.Path = root / name
        if file.is_symlink() or not file.is_file():
            continue
        try:
            lines: list[str] = file.read_text().splitlines()
        except UnicodeDecodeError:
            continue  # a binary file names no path
        number: int
        line: str
        for number, line in enumerate(lines, start=1):
            path: str
            for path in paths_named(line):
                if not (root / "tasks" / "reference" / path).exists():
                    missing += 1
                    sys.stdout.write(f"{name}:{number}: {path}\n")
    sys.stdout.write(f"{missing} paths name nothing\n")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(
        main(
            pathlib.Path(sys.argv[1]).resolve()
            if len(sys.argv) > 1
            else pathlib.Path(__file__).resolve().parents[1]
        )
    )
