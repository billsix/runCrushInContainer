"""Name the seventh model (qwen4, port 8086, CN) and the v1.1.1 pin in the repo's docs.

GLOBAL edits replace every occurrence in every listed doc; SPECIFIC edits must match once.
Idempotent: a GLOBAL edit runs only where its old text remains, and a SPECIFIC edit whose new
text is present is skipped.
"""

import pathlib

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
DOCS: list[str] = [
    "CLAUDE.md",
    "FORKING.md",
    "README.md",
    "tasks/reference/architecture.md",
    "tasks/reference/client-network-modes-and-launchers.md",
    "tasks/reference/crush-capabilities.md",
    "tasks/reference/model-registry-country-gate-and-checksums.md",
    "tasks/reference/new-hardware-bringup.md",
]
GLOBAL: list[tuple[str, str]] = [
    ("8080`–`8085", "8080`–`8086"),
    ("8080–8085", "8080–8086"),
    ("8080-8085", "8080-8086"),
    ("add 8082-8085 the same way", "add 8082-8086 the same way"),
    ("… -L 8085:127.0.0.1:8085", "… -L 8086:127.0.0.1:8086"),
    ("… -L 8085:…", "… -L 8086:…"),
    (
        "-L 8085:127.0.0.1:8085 you@mac-studio.local",
        "-L 8085:127.0.0.1:8085 -L 8086:127.0.0.1:8086 you@mac-studio.local",
    ),
    ("8084 qwen, 8085 inkling", "8084 qwen, 8085 inkling, 8086 qwen4"),
    ("8084 qwen · 8085 inkling", "8084 qwen · 8085 inkling · 8086 qwen4"),
    ("six serving ports", "seven serving ports"),
]
SPECIFIC: list[tuple[str, str, str]] = [
    ("CLAUDE.md", "devstral|qwen|inkling`,", "devstral|qwen|inkling|qwen4`,"),
    ("CLAUDE.md", "**As of 2026-12-02\n  there are SIX OSI", "**As of 2026-12-09\n  there are SEVEN OSI"),
    ("CLAUDE.md", "inkling `8085` (US) — gated", "inkling `8085` (US), qwen4 `8086` (CN) — gated"),
    ("CLAUDE.md", "(one tunnel forwards all six)", "(one tunnel forwards all seven)"),
    ("CLAUDE.md", "`LLAMACPP_TAG` `v1.1.0`", "`LLAMACPP_TAG` `v1.1.1`"),
    ("CLAUDE.md", "`b12611` for Inkling 2 Mini;", "`b12611` for Inkling 2 Mini, `b12973` for Qwen 4;"),
    ("FORKING.md", "probes the six ports", "probes the seven ports"),
    ("README.md", "## The models — six open-weight coders", "## The models — seven open-weight models"),
    ("README.md", "Six models, **every one Apache-2.0**", "Seven models, **every one Apache-2.0**"),
    (
        "README.md",
        "Unsloth UD-Q4_K_M, ~16.6 GB | `8085` |\n",
        "Unsloth UD-Q4_K_M, ~16.6 GB | `8085` |\n"
        "| `qwen4` | [Qwen 4 35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), MoE (3B active), text+image+video in | Alibaba / 🇨🇳 CN | AtomicChat AD-Q4-Quality, 2 shards, ~35.9 GB (~23.6 GB on the GPU) | `8086` |\n",
    ),
    ("README.md", "`ALL` adds Qwen. DeepSeek", "`ALL` (or `CN`) adds the two Qwen models. DeepSeek"),
    (
        "README.md",
        "following detailed instructions and project conventions, and can loop in long reasoning.\n",
        "following detailed instructions and project conventions, and can loop in long reasoning.\n"
        "Qwen 4's GGUF comes in two shards: shard 2 is its n-gram lookup table, which llama.cpp\n"
        "pages from disk, so only ~23.6 GB of the ~35.9 GB has to fit in GPU memory; the setup\n"
        "follows [Atomic Chat's guide](https://atomic.chat/blog/guides/how-to-run-qwen-4-35b-locally)\n"
        "(`tasks/archive/2026/12/09/add-qwen4-35b-model.md`).\n",
    ),
    (
        "README.md",
        "later. The server pins **`v1.1.0`** (2026-11-26).",
        "later; Qwen 4 35B-A3B needs `b12973` (2026-12-03) or later. The server pins **`v1.1.1`**\n"
        "(2026-12-04).",
    ),
    ("README.md", "Pull all six with `make pull MODEL_COUNTRIES=ALL`", "Pull all seven with `make pull MODEL_COUNTRIES=ALL`"),
    (
        "README.md",
        "# ALL six models (adds Devstral FR + Qwen CN, ~103 GB total):",
        "# ALL seven models (adds Devstral FR + the two Qwen CN, ~139 GB total):",
    ),
    ("README.md", "forward **all\nsix** model ports", "forward **all\nseven** model ports"),
    (
        "README.md",
        "`127.0.0.1:8080`, where `llama-server` serves Muse Glimmer; the other four do the same\n"
        "  for gemma (8081), granite (8082), devstral (8083), qwen (8084) and inkling (8085). A",
        "`127.0.0.1:8080`, where `llama-server` serves Muse Glimmer; the others do the same\n"
        "  for gemma (8081), granite (8082), devstral (8083), qwen (8084), inkling (8085) and\n"
        "  qwen4 (8086). A",
    ),
    (
        "README.md",
        "-L 8085:127.0.0.1:8085 you@mac-studio.local   # returns immediately",
        "-L 8085:127.0.0.1:8085 -L 8086:127.0.0.1:8086 you@mac-studio.local   # returns immediately",
    ),
    (
        "README.md",
        "8084 qwen, 8085\n> inkling); a forward",
        "8084 qwen, 8085\n> inkling, 8086 qwen4); a forward",
    ),
    (
        "tasks/reference/architecture.md",
        "on CPU in the sandbox, and its Mac Metal build is pending.",
        "on CPU in the sandbox, and its Mac Metal build is pending. **Bumped `v1.1.0` → `v1.1.1`**\n"
        "  (2026-12-04, the newest non-pre-release) on 2026-12-09 for Qwen 4 35B-A3B, whose\n"
        "  `model: qwen4` support (#33626) first shipped in b12969; Atomic Chat's guide asks for\n"
        "  b12973 or newer (`tasks/archive/2026/12/09/add-qwen4-35b-model.md`).",
    ),
    ("tasks/reference/architecture.md", "**probes all six model ports with `curl`**", "**probes all seven model ports with `curl`**"),
    (
        "tasks/reference/architecture.md",
        "8084 qwen3-coder, 8085 inkling-2-mini)",
        "8084 qwen3-coder, 8085 inkling-2-mini,\n  8086 qwen4-35b)",
    ),
    (
        "tasks/reference/model-registry-country-gate-and-checksums.md",
        "`MODEL_CTX_<m>` / `MODEL_ARGS_<m>` / `MODEL_DRAFT_<m>` (the serving columns: default\n"
        "context, extra llama-server flags, drafter;",
        "`MODEL_CTX_<m>` / `MODEL_ARGS_<m>` / `MODEL_DRAFT_<m>` (the serving columns: default\n"
        "context, extra llama-server flags, drafter;",
    ),
    (
        "tasks/reference/model-registry-country-gate-and-checksums.md",
        "(fixed), and **`MODEL_COUNTRY_<m>`** (ISO-3166 alpha-2). The set as of 2026-12-02 —",
        "(fixed), **`MODEL_COUNTRY_<m>`** (ISO-3166 alpha-2), and `MODEL_SHARDS_<m>` (a split\n"
        "GGUF's shard 2 onward: `-m` gets shard 1, which `MODEL_FILE_<m>` names, and llama.cpp\n"
        "finds the rest beside it; `pull` fetches the shards and the checksum targets pin them).\n"
        "The set as of 2026-12-09 —",
    ),
    (
        "tasks/reference/model-registry-country-gate-and-checksums.md",
        "| inkling | unsloth/Inkling-2-Mini-GGUF | US | 8085 | Apache-2.0 (Thinking Machines Lab), plus a separate Model AUP |\n",
        "| inkling | unsloth/Inkling-2-Mini-GGUF | US | 8085 | Apache-2.0 (Thinking Machines Lab), plus a separate Model AUP |\n"
        "| qwen4 | AtomicChat/Qwen4-35B-A3B-GGUF | CN | 8086 | Apache-2.0 (Qwen upstream + AtomicChat GGUF) |\n",
    ),
    (
        "tasks/reference/model-registry-country-gate-and-checksums.md",
        "2026-12-02, took the next free port, 8085, rather than renumbering the others); keep the",
        "2026-12-02, took the next free port, 8085, rather than renumbering the others, and Qwen 4,\n"
        "added 2026-12-09, took 8086 the same way); keep the",
    ),
    (
        "tasks/reference/model-registry-country-gate-and-checksums.md",
        "`ALL` → all six; `China` → qwen\nonly.",
        "`ALL` → all seven; `China` → qwen and\nqwen4.",
    ),
]


def main() -> None:
    """Apply the global edits, then the specific ones; report what changed."""
    doc: str
    old: str
    new: str
    for doc in DOCS:
        file: pathlib.Path = ROOT / doc
        text: str = file.read_text()
        for old, new in GLOBAL:
            if old in text and new not in text.replace(old, "", 0):
                count: int = text.count(old)
                text = text.replace(old, new)
                print(f"global x{count}: {doc}: {old}")
        file.write_text(text)
    for doc, old, new in SPECIFIC:
        file = ROOT / doc
        text = file.read_text()
        if new in text:
            continue
        if text.count(old) != 1:
            raise SystemExit(f"{doc}: anchor not unique or missing: {old[:60]!r}")
        file.write_text(text.replace(old, new))
        print(f"specific: {doc}: {old.splitlines()[0][:60]}")


if __name__ == "__main__":
    main()
