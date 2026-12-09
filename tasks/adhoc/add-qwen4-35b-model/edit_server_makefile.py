"""Add the qwen4 row, the MODEL_SHARDS_<m> column and the v1.1.1 pin to server/Makefile.

Idempotent: an edit whose new text is already present is skipped.
"""

import pathlib

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
MAKEFILE: pathlib.Path = ROOT / "server" / "Makefile"

EDITS: list[tuple[str, str]] = [
    (
        "#  SIX models, ONE way to run each: `MODEL=<m>` where <m> is glimmer (default),\n"
        "#  gemma, granite, devstral, qwen or inkling.  Each has a FIXED, non-configurable port\n"
        "#  (8080..8085) so the client discovers whichever is live -- see the table below.",
        "#  SEVEN models, ONE way to run each: `MODEL=<m>` where <m> is glimmer (default),\n"
        "#  gemma, granite, devstral, qwen, inkling or qwen4.  Each has a FIXED, non-configurable\n"
        "#  port (8080..8086) so the client discovers whichever is live -- see the table below.",
    ),
    (
        "# notes list the Inkling 2 family.  Not yet built or smoked on the Mac.\n"
        "LLAMACPP_TAG  ?= v1.1.0",
        "# notes list the Inkling 2 family.  Not yet built or smoked on the Mac.\n"
        "# Bumped v1.1.0 -> v1.1.1 (2026-12-04, the newest non-pre-release) on 2026-12-09 for Qwen 4\n"
        "# 35B-A3B: its `model: qwen4` support (#33626) first shipped in b12969, the Atomic Chat guide\n"
        "# asks for b12973 or newer, and v1.1.1 is 4 commits past b12973 with notes that say it adds\n"
        "# Qwen4-35B-A3B (tasks/archive/2026/12/09/add-qwen4-35b-model.md).  Not yet built on the Mac.\n"
        "LLAMACPP_TAG  ?= v1.1.1",
    ),
    (
        "#   MODEL_DRAFT_<m>  a speculative-decoding drafter GGUF from the same repo, or empty.  `pull`\n"
        "#                    fetches it and the checksum targets pin it; `make serve DRAFT=1` uses it.\n",
        "#   MODEL_DRAFT_<m>  a speculative-decoding drafter GGUF from the same repo, or empty.  `pull`\n"
        "#                    fetches it and the checksum targets pin it; `make serve DRAFT=1` uses it.\n"
        "#   MODEL_SHARDS_<m> the other files of a split GGUF (shard 2 onward), or empty.  `-m` gets\n"
        "#                    MODEL_FILE_<m> (shard 1) and llama.cpp finds the rest beside it; `pull`\n"
        "#                    fetches them and the checksum targets and `serve` pin and check them.\n",
    ),
    (
        "#           Acceptable Use Policy beside it.  US (San Francisco).  Needs llama.cpp >= b12611.\n"
        "MODELS := glimmer gemma granite devstral qwen inkling",
        "#           Acceptable Use Policy beside it.  US (San Francisco).  Needs llama.cpp >= b12611.\n"
        "# qwen4:    Alibaba's Qwen 4 35B-A3B (MoE, 3B active; text, image and video in), AtomicChat's\n"
        "#           AD-Q4-Quality in two shards (35.87 GB on disk; 23.57 GB on the GPU, since llama.cpp\n"
        "#           pages shard 2, the n-gram table, from disk), Apache-2.0.  CN.  Qwen publishes no\n"
        "#           GGUF.  Sampling is Qwen's thinking-mode set, from the Atomic Chat guide.  Needs\n"
        "#           llama.cpp >= b12973.  CTX=131072 is the guide's 36 GB figure; 65536 until a Mac run.\n"
        "MODELS := glimmer gemma granite devstral qwen inkling qwen4",
    ),
    (
        "MODEL_ARGS_inkling    :=\n"
        "MODEL_DRAFT_inkling   :=\n",
        "MODEL_ARGS_inkling    :=\n"
        "MODEL_DRAFT_inkling   :=\n"
        "\n"
        "MODEL_REPO_qwen4    := AtomicChat/Qwen4-35B-A3B-GGUF\n"
        "MODEL_FILE_qwen4    := Qwen4-35B-A3B-AD-Q4-Quality-00001-of-00002.gguf\n"
        "MODEL_SHARDS_qwen4  := Qwen4-35B-A3B-AD-Q4-Quality-00002-of-00002.gguf\n"
        "MODEL_ALIAS_qwen4   := qwen4-35b\n"
        "MODEL_PORT_qwen4    := 8086\n"
        "MODEL_COUNTRY_qwen4 := CN\n"
        "MODEL_CTX_qwen4     := 65536\n"
        "MODEL_ARGS_qwen4    := --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0\n"
        "MODEL_DRAFT_qwen4   :=\n",
    ),
    (
        "#   make pull MODEL_COUNTRIES=ALL   -> all six",
        "#   make pull MODEL_COUNTRIES=CN    -> Qwen3-Coder and Qwen 4 (CN)\n"
        "#   make pull MODEL_COUNTRIES=ALL   -> all seven",
    ),
    (
        "# Every GGUF the ACTIVE rows name: each model file and each non-empty drafter.  pull fetches them,\n"
        "# and checksums-refresh/-verify pin and check them.\n"
        "ACTIVE_FILES := $(strip $(foreach m,$(ACTIVE_MODELS),$(MODEL_FILE_$(m)) $(MODEL_DRAFT_$(m))))",
        "# Every GGUF the ACTIVE rows name: each model file, its other shards and each non-empty drafter.\n"
        "# pull fetches them, and checksums-refresh/-verify pin and check them.\n"
        "ACTIVE_FILES := $(strip $(foreach m,$(ACTIVE_MODELS),$(MODEL_FILE_$(m)) $(MODEL_SHARDS_$(m)) $(MODEL_DRAFT_$(m))))",
    ),
    (
        "MODEL_DRAFT   := $(MODEL_DRAFT_$(MODEL))\n",
        "MODEL_DRAFT   := $(MODEL_DRAFT_$(MODEL))\n"
        "MODEL_SHARDS  := $(MODEL_SHARDS_$(MODEL))\n",
    ),
    (
        "\t@# The row's drafter, if it has one (MODEL_DRAFT_<m>), so `make serve DRAFT=1` works offline.\n",
        "\t@# The row's other shards, if its GGUF is split (MODEL_SHARDS_<m>), into the same folder.\n"
        "\t@$(foreach m,$(ACTIVE_MODELS),$(foreach s,$(MODEL_SHARDS_$m),echo \">> [$m shard] $(MODEL_REPO_$m)  $s\" && \\\n"
        "\t    $(HF_BIN) download $(MODEL_REPO_$m) --include \"$s\" --local-dir $(MODEL_DIR) || exit 1;)) :\n"
        "\t@# The row's drafter, if it has one (MODEL_DRAFT_<m>), so `make serve DRAFT=1` works offline.\n",
    ),
    (
        "serve: serve-country-guard ## [MAC] verify checksum + run llama-server for MODEL=<glimmer|gemma|granite|devstral|qwen|inkling> on its port (OpenAI /v1)",
        "serve: serve-country-guard ## [MAC] verify checksum + run llama-server for MODEL=<glimmer|gemma|granite|devstral|qwen|inkling|qwen4> on its port (OpenAI /v1)",
    ),
    (
        "\t@# DRAFT=1 also verifies the drafter, and refuses a model that has none.\n",
        "\t@# DRAFT=1 also verifies the drafter, and refuses a model that has none.  A split GGUF's other\n"
        "\t@# shards (MODEL_SHARDS) are verified with shard 1.\n",
    ),
    (
        "\t@$(PY) $(CHECKSUM_TOOL) verify --warn-unpinned $(CHECKSUMS) $(MODEL_DIR)/$(MODEL_FILE) \\\n",
        "\t@$(PY) $(CHECKSUM_TOOL) verify --warn-unpinned $(CHECKSUMS) $(MODEL_DIR)/$(MODEL_FILE) \\\n"
        "\t    $(foreach s,$(MODEL_SHARDS),$(MODEL_DIR)/$(s)) \\\n",
    ),
]


def main() -> None:
    """Apply each edit once; report what changed."""
    text: str = MAKEFILE.read_text()
    old: str
    new: str
    for old, new in EDITS:
        if new in text:
            continue
        if text.count(old) != 1:
            raise SystemExit(f"anchor not unique or missing: {old[:60]!r}")
        text = text.replace(old, new)
        print(f"applied: {old.splitlines()[0][:70]}")
    MAKEFILE.write_text(text)


if __name__ == "__main__":
    main()
