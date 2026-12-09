"""Add the seventh model port (8086, qwen4) to the client's port lists and comments.

Idempotent: an edit whose new text is already present is skipped.
"""

import pathlib

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

EDITS: list[tuple[str, str, str]] = [
    ("client/Makefile", "# 127.0.0.1:8080-8085 -- so", "# 127.0.0.1:8080-8086 -- so"),
    (
        "client/entrypoint/00-install-minimal.sh",
        "probes 127.0.0.1:8080-8085 at load",
        "probes 127.0.0.1:8080-8086 at load",
    ),
    (
        "client/entrypoint/crushrc",
        "# Gemma 4 8081, IBM Granite Code 8082, Devstral 8083, Qwen3-Coder 8084, Inkling 2 Mini 8085. At load\n"
        "# this file PROBES\n"
        "# each port",
        "# Gemma 4 8081, IBM Granite Code 8082, Devstral 8083, Qwen3-Coder 8084, Inkling 2 Mini 8085,\n"
        "# Qwen 4 35B-A3B 8086. At load this file PROBES each port",
    ),
    (
        "client/entrypoint/crushrc",
        "-L 8084:127.0.0.1:8084 -L 8085:127.0.0.1:8085 you@mac-studio\n",
        "-L 8084:127.0.0.1:8084 -L 8085:127.0.0.1:8085 \\\n"
        "#            -L 8086:127.0.0.1:8086 you@mac-studio\n",
    ),
    (
        "client/entrypoint/crushrc",
        "probing six closed ports",
        "probing seven closed ports",
    ),
    (
        "client/entrypoint/crushrc",
        'try_model 8085 inkling-2-mini "Inkling 2 Mini"        65536\n',
        'try_model 8085 inkling-2-mini "Inkling 2 Mini"        65536\n'
        'try_model 8086 qwen4-35b    "Qwen 4 35B-A3B"          65536\n',
    ),
    (
        "client/entrypoint/shell.sh",
        "# 8083 devstral, 8084 qwen, 8085 inkling. Only sockets",
        "# 8083 devstral, 8084 qwen, 8085 inkling, 8086 qwen4. Only sockets",
    ),
    ("client/entrypoint/shell.sh", "# so listing all six is", "# so listing all seven is"),
    (
        "client/entrypoint/shell.sh",
        "for port in 8080 8081 8082 8083 8084 8085; do",
        "for port in 8080 8081 8082 8083 8084 8085 8086; do",
    ),
    (
        "client/entrypoint/shell.sh",
        "... -L %s/8085.sock:127.0.0.1:8085 you@mac-studio",
        "... -L %s/8086.sock:127.0.0.1:8086 you@mac-studio",
    ),
    (
        "client/entrypoint/shell.sh",
        "... -L 8085:127.0.0.1:8085 you@mac-studio",
        "... -L 8086:127.0.0.1:8086 you@mac-studio",
    ),
    (
        "client/entrypoint/shell.sh",
        "8084 qwen, 8085 inkling; forward",
        "8084 qwen, 8085 inkling, 8086 qwen4; forward",
    ),
    (
        "client/runCrush-common.sh",
        "# 8083 devstral, 8084 qwen, 8085 inkling. All six are forwarded",
        "# 8083 devstral, 8084 qwen, 8085 inkling, 8086 qwen4. All seven are forwarded",
    ),
    (
        "client/runCrush-common.sh",
        'MODEL_PORTS="8080 8081 8082 8083 8084 8085"',
        'MODEL_PORTS="8080 8081 8082 8083 8084 8085 8086"',
    ),
    ("client/runCrush-common.sh", "with the six -L flags", "with the seven -L flags"),
    ("client/runCrushNoInternet.sh", "SSH-forwards the six model", "SSH-forwards the seven model"),
    ("client/runCrushWithInternet.sh", "SSH-forwards the six model", "SSH-forwards the seven model"),
]


def main() -> None:
    """Apply each edit once; report what changed."""
    path: str
    old: str
    new: str
    for path, old, new in EDITS:
        file: pathlib.Path = ROOT / path
        text: str = file.read_text()
        if new in text:
            continue
        if text.count(old) != 1:
            raise SystemExit(f"{path}: anchor not unique or missing: {old[:60]!r}")
        file.write_text(text.replace(old, new))
        print(f"applied: {path}: {old.splitlines()[0][:60]}")


if __name__ == "__main__":
    main()
