# Add Qwen 4 35B-A3B as a seventh served model (CN, port 8086)

**Status:** open — authorized 2026-12-09 (read the article, then implement)

**Priority:** 3

**Difficulty:** 4

**Created:** 2026-12-09 (William Emerison Six <billsix@gmail.com>)

## BLUF

The maintainer asked to read Atomic Chat's guide "How to run Qwen 4 35B locally"
(https://atomic.chat/blog/guides/how-to-run-qwen-4-35b-locally, 2026-12-04). From it,
update this project so the Mac Studio can serve Qwen 4 35B-A3B, and implement the
change.

"Done" means four things:

- `make serve MODEL=qwen4 MODEL_COUNTRIES=CN` exists on the server side.
- The client probes the new port and offers the model.
- The llama.cpp pin is new enough to load the model.
- Every port list and doc names the seventh model.

The Mac run is the maintainer's: `make llama`, `make pull`, `make checksums-refresh`,
`make serve`, `make smoke`.

## Context

- The model is `Qwen/Qwen4-35B-A3B`, released 2026-12-04 under Apache-2.0 (checked on
  the Hugging Face API, 2026-12-09). Qwen is Alibaba's lab, so the country is CN.
  - It is an MoE: 35B parameters in total, 3B active per token.
  - Input is text, image and video. Native context is 1M tokens.
  - The checkpoint also holds a multi-token-prediction (MTP) layer and a 20B n-gram
    lookup table. llama.cpp pages that table from disk, so it costs no GPU memory.
- Qwen publishes no GGUF of its own (`Qwen/Qwen4-35B-A3B-GGUF` does not exist). There
  are two GGUF publishers:
  - `AtomicChat/Qwen4-35B-A3B-GGUF`, the article's author. Its quants are split into two
    shards: shard 1 holds the weights, and shard 2 holds only the n-gram table
    (`per_layer_token_embd.weight`). Both shards must sit in one folder, and llama.cpp
    opens shard 1.
  - `unsloth/Qwen4-35B-A3B-GGUF`. Its quants are split the same way.
- llama.cpp support:
  - The `model: qwen4` support (#33626) is in b12969 (2026-12-03), and the article asks
    for b12973 or newer.
  - The newest non-pre-release is **v1.1.1** (2026-12-04). It is 4 commits ahead of
    b12973, and its notes say it "adds Qwen4-35B-A3B" (GitHub API, 2026-12-09).
  - The current pin, v1.1.0 (2026-11-26), predates the support.
- The article's settings:
  - Sampling for thinking mode: `--jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0`.
  - Reasoning effort is set per request, through `chat_template_kwargs.reasoning_effort`
    (`low` / `high` / `xhigh`).
  - MTP speculative decoding is optional: `--spec-type draft-mtp --spec-draft-n-max 1`,
    at about 1.5 GB more memory.
  - On a 36 GB Mac the article picks AD-Q4_K_M or AD-Q4-Quality with about 128K of
    context. Only the "on GPU" size has to fit in the ~27 GB Metal share.
- The precedent is Inkling 2 Mini, added on 2026-12-02 in commit 510f153. That commit
  shows every file a new row touches.
- Related docs:
  - `tasks/reference/model-registry-country-gate-and-checksums.md`
  - `tasks/reference/llama-server-memory-and-flags.md`
  - `tasks/reference/architecture.md`

## Decisions (agent's discretion, as authorized)

- **Add a row; do not replace `qwen` (Qwen3-Coder).** Replacing the coder would drop a
  model the maintainer chose, and adding one takes nothing away. The new row is `qwen4`,
  alias `qwen4-35b` (the article's `--alias`), port **8086** (the next free port, as
  Inkling took 8085), country CN. Because CN is outside the default `US` allowlist, it
  is opt-in, like Qwen3-Coder.
- **The quant is AtomicChat `AD-Q4-Quality`, both shards (35.87 GB on disk, 23.57 GB on
  the GPU).** The article and the AtomicChat model card both name it as the start for a
  36 GB Mac. It matches BF16's next token on 92.76% of positions, against AD-Q4_K_M's
  92.59%, with nearly the same GPU footprint. The publisher is not Qwen, but neither is
  unsloth (the Qwen3-Coder and Inkling precedent), and the repo's licence field is
  Apache-2.0.
- **Split GGUFs get a new table column, `MODEL_SHARDS_<m>`.** It lists the other shards
  of the row's model. `pull` fetches them, `checksums-*` pins and checks them, and
  `serve` verifies them. `-m` still gets `MODEL_FILE_<m>`, which is shard 1. The column
  is empty for every other row.
- **Context: 65536, the repo's floor for real work.** On the 36 GB Mac, the 23.57 GB
  weights plus the ~1.6 GB KV cache at 64K leave room. The article's 128K (KV ~4 GB)
  puts the total near the GPU share, so it stays a `make serve CTX=131072` opt-in until
  a Mac run shows the headroom.
- **Sampling: the article's thinking-mode values,** in `MODEL_ARGS_qwen4`. MTP is not
  turned on, the same caution as Glimmer's `DRAFT=1`: it costs memory, and no Mac run
  has measured it yet.
- **Bump `LLAMACPP_TAG` from v1.1.0 to v1.1.1.** It is the newest non-pre-release, and
  it contains the Qwen4 support.
- **No checksum line yet.** The manifest needs MD5, SHA-256 and BLAKE2b of the
  downloaded files, and the 36 GB download belongs on the Mac. Until
  `make checksums-refresh` runs there, `make serve` warns about an unpinned file and
  serves it, as designed.

## Plan

1. `server/Makefile`:
   - the `qwen4` row;
   - the `MODEL_SHARDS_<m>` column, wired into `ACTIVE_FILES`, `pull` and `serve`;
   - the pin bump and the header comments.
2. The client: the crushrc `try_model 8086` line; the port lists in `shell.sh`,
   `runCrush-common.sh`, `client/Makefile` and `00-install-minimal.sh`; and the
   launchers' comments.
3. The docs: `CLAUDE.md`, `README.md`, `FORKING.md`, and the reference docs that list
   the ports or the models.
4. Gates:
   - `make -n` dry runs of `pull`/`serve` for `qwen4`, and one for an unsharded model
     (to show nothing changed there);
   - `bash -n` on the edited shell files, and `tools/check_launchers.sh`;
   - the client format gate (`client/entrypoint/format.sh`);
   - `make check-repo MODEL=qwen4` (Hugging Face API).
5. Done-record, archive. Leave the Mac run as a `blocked` follow-up task.
