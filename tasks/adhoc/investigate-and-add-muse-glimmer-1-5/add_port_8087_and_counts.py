# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
"""Add port 8087 (the ``glimmer15`` row) to every port range, port list and model count.

The client scripts and the docs name the server's fixed model ports as ranges
(``8080-8086``), as tunnel lines (``-L 8086:127.0.0.1:8086``), as lists
(``8085 inkling, 8086 qwen4``) and as counts ("seven"). This script rewrites each
to include the eighth model. Every edit is a literal replacement; the prose that
describes the new model is edited by hand, not here.

Run it from anywhere; paths are relative to the repository root, found from this
file's location. It is idempotent: a second run changes nothing and says so.

Example:
    python3 tasks/adhoc/investigate-and-add-muse-glimmer-1-5/add_port_8087_and_counts.py
"""

from __future__ import annotations

import pathlib
import sys

REPO_ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

# A span of text that cannot occur in the files, standing in for an already-made edit.
PLACEHOLDER: str = "\x00DONE\x00"

# Replacements tried in every file below: the range and tunnel spellings.
EVERYWHERE: list[tuple[str, str]] = [
    ("8080`–`8086`", "8080`–`8087`"),
    ("8080–8086", "8080–8087"),
    ("8080-8086", "8080-8087"),
    ("8080..8086", "8080..8087"),
    ("8082-8086", "8082-8087"),
    ("… -L 8086:127.0.0.1:8086", "… -L 8087:127.0.0.1:8087"),
    ("... -L 8086:127.0.0.1:8086", "... -L 8087:127.0.0.1:8087"),
    ("-L 8080:… … -L 8086:…", "-L 8080:… … -L 8087:…"),
    (
        "-L 8086:127.0.0.1:8086 you@",
        "-L 8086:127.0.0.1:8086 -L 8087:127.0.0.1:8087 you@",
    ),
]

# Replacements for one file each: the lists and the counts.
# tasks/disable-crush-telemetry.md is left out on purpose: its 8080-8086 is what an strace
# run observed before this model existed, not a description of the current files.
PER_FILE: dict[str, list[tuple[str, str]]] = {
    "CLAUDE.md": [
        ("(one tunnel forwards all seven)", "(one tunnel forwards all eight)"),
        (
            "MODEL=glimmer|gemma|granite|devstral|qwen|inkling|qwen4`",
            "MODEL=glimmer|gemma|granite|devstral|qwen|inkling|qwen4|glimmer15`",
        ),
    ],
    "FORKING.md": [
        ("seven serving ports are fixed", "eight serving ports are fixed"),
        ("probes the seven ports", "probes the eight ports"),
    ],
    "README.md": [
        ("(the seven serving ports", "(the eight serving ports"),
        (
            "8085 inkling · 8086 qwen4  (fixed ports)",
            "8085 inkling · 8086 qwen4 · 8087 glimmer15  (fixed ports)",
        ),
        (
            "## The models — seven open-weight models",
            "## The models — eight open-weight models",
        ),
        (
            "Seven models, **every one Apache-2.0**",
            "Eight models, **every one Apache-2.0**",
        ),
        ("Pull all seven with", "Pull all eight with"),
        ("# ALL seven models", "# ALL eight models"),
        ("forward **all\nseven** model ports", "forward **all\neight** model ports"),
        (
            "inkling (8085) and qwen4\n  (8086).",
            "inkling (8085), qwen4\n  (8086) and glimmer15 (8087).",
        ),
        (
            "8085 inkling, 8086 qwen4):",
            "8085 inkling, 8086 qwen4, 8087 glimmer15):",
        ),
        (
            "8085\n> inkling, 8086 qwen4);",
            "8085\n> inkling, 8086 qwen4, 8087 glimmer15);",
        ),
    ],
    "client/Makefile": [],
    "client/entrypoint/00-install-minimal.sh": [],
    "client/entrypoint/crushrc": [
        (
            "# Qwen 4 35B-A3B 8086. At load",
            "# Qwen 4 35B-A3B 8086, Muse Glimmer 1.5 8087. At load",
        ),
        ("probing seven closed ports", "probing eight closed ports"),
    ],
    "client/entrypoint/shell.sh": [
        (
            "8085 inkling, 8086 qwen4. Only sockets",
            "8085 inkling, 8086 qwen4, 8087 glimmer15. Only sockets",
        ),
        ("so listing all seven is harmless", "so listing all eight is harmless"),
        (
            "for port in 8080 8081 8082 8083 8084 8085 8086; do",
            "for port in 8080 8081 8082 8083 8084 8085 8086 8087; do",
        ),
        (
            "... -L %s/8086.sock:127.0.0.1:8086 you@",
            "... -L %s/8087.sock:127.0.0.1:8087 you@",
        ),
        (
            "8085 inkling, 8086 qwen4; forward",
            "8085 inkling, 8086 qwen4, 8087 glimmer15; forward",
        ),
    ],
    "client/runCrush-common.sh": [
        (
            "8085 inkling, 8086 qwen4. All seven are forwarded",
            "8085 inkling, 8086 qwen4, 8087 glimmer15. All eight are forwarded",
        ),
        (
            'MODEL_PORTS="8080 8081 8082 8083 8084 8085 8086"',
            'MODEL_PORTS="8080 8081 8082 8083 8084 8085 8086 8087"',
        ),
        ("with the seven -L flags", "with the eight -L flags"),
    ],
    "client/runCrushNoInternet.sh": [
        ("SSH-forwards the seven model ports", "SSH-forwards the eight model ports"),
    ],
    "client/runCrushWithInternet.sh": [
        ("SSH-forwards the seven model ports", "SSH-forwards the eight model ports"),
    ],
    "tasks/decide-granite-keep-or-remove.md": [],
    "tasks/reference/architecture.md": [
        (
            "**probes all seven model ports with `curl`**",
            "**probes all eight model ports with `curl`**",
        ),
        (
            "8085 inkling-2-mini, 8086 qwen4-35b),",
            "8085 inkling-2-mini, 8086 qwen4-35b, 8087 muse-glimmer-1-5),",
        ),
    ],
    "tasks/reference/client-network-modes-and-launchers.md": [
        ("(which probes the seven fixed ports", "(which probes the eight fixed ports"),
        (
            "8085 inkling, 8086 qwen4) is identical",
            "8085 inkling, 8086 qwen4, 8087 glimmer15) is identical",
        ),
        ("the seven forwarded `.sock` files", "the eight forwarded `.sock` files"),
        ("All seven ports are forwarded", "All eight ports are forwarded"),
        ("all seven `.sock` files", "all eight `.sock` files"),
    ],
    "tasks/reference/crush-capabilities.md": [],
    "tasks/reference/dependency-network-audit.md": [],
    "tasks/reference/model-registry-country-gate-and-checksums.md": [
        ("`ALL` → all seven;", "`ALL` → all eight;"),
    ],
    "tasks/reference/new-hardware-bringup.md": [
        (
            "8085 inkling, 8086 qwen4).",
            "8085 inkling, 8086 qwen4, 8087 glimmer15).",
        ),
    ],
    "tools/watch_prefix_reuse.py": [
        ("range(8080, 8087)", "range(8080, 8088)"),
    ],
}


def replace_once_made(text: str, old: str, new: str) -> str:
    """Replace ``old`` with ``new``, leaving alone any ``new`` already in the text.

    Hiding the existing copies of ``new`` first is what makes an edit whose ``new``
    contains its ``old`` safe to repeat.

    Args:
        text (str): the file's contents.
        old (str): the literal to replace.
        new (str): its replacement.

    Returns:
        str: the text with every remaining ``old`` replaced.

    Example:
        >>> replace_once_made("a 8086 b", "8086", "8086, 8087")
        'a 8086, 8087 b'
        >>> replace_once_made("a 8086, 8087 b", "8086", "8086, 8087")
        'a 8086, 8087 b'
    """
    return text.replace(new, PLACEHOLDER).replace(old, new).replace(PLACEHOLDER, new)


def main() -> int:
    """Apply every edit and report the files it changed.

    Returns:
        int: 0 when every per-file edit is present afterwards, 1 when one found
        neither its old nor its new text (the file has drifted from this script).
    """
    status: int = 0
    changed_count: int = 0
    for relative_path, edits in PER_FILE.items():
        path: pathlib.Path = REPO_ROOT / relative_path
        before: str = path.read_text(encoding="utf-8")
        after: str = before
        for old, new in EVERYWHERE + edits:
            after = replace_once_made(after, old, new)
        for old, new in edits:
            # Compared with whitespace collapsed: mdformat may have rewrapped the paragraph.
            if " ".join(new.split()) not in " ".join(after.split()):
                print(f"MISSING in {relative_path}: {old!r}", file=sys.stderr)
                status = 1
        if after != before:
            path.write_text(after, encoding="utf-8")
            changed_count += 1
            print(f"edited {relative_path}")
    print(f"{changed_count} file(s) changed")
    return status


if __name__ == "__main__":
    sys.exit(main())
