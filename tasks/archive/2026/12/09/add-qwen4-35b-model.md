# Add Qwen 4 35B-A3B as a seventh served model (CN, port 8086)

**Created:** 2026-12-09 (William Emerison Six <billsix@gmail.com>) **Done:** 2026-12-09

The maintainer asked for three things: read Atomic Chat's guide "How to run Qwen 4 35B
locally" (https://atomic.chat/blog/guides/how-to-run-qwen-4-35b-locally, 2026-12-04),
work out how this project could serve Qwen 4 35B-A3B on the Mac Studio, and implement
it. The server now has a `qwen4` row and the client probes its port. The model was
pulled, its checksums were pinned, and it was smoke-tested on CPU in the sandbox. The
Mac run is the open task `tasks/verify-qwen4-on-the-mac.md`.

## What was found

- **The model** is `Qwen/Qwen4-35B-A3B`, Apache-2.0, released 2026-12-04 by Alibaba's
  Qwen lab, so the country is CN.
  - It is an MoE, 35B in total with 3B active, taking text, image and video.
  - Its native context is 1M.
  - The header's architecture is `qwen4exp`: 41 blocks, 30 of them Gated DeltaNet and 11
    attention blocks with a compression ratio of 4. Block 40 is the MTP layer.
- **The GGUF.** Qwen publishes none. The article's author, AtomicChat
  (`AtomicChat/Qwen4-35B-A3B-GGUF`), splits every quant into two shards. Shard 2 holds
  only the n-gram table (`per_layer_token_embd.weight`), which llama.cpp pages from
  disk, so only shard 1's weights need GPU memory. unsloth
  (`unsloth/Qwen4-35B-A3B-GGUF`) splits its quants the same way.
- **llama.cpp.** The `model: qwen4` support (#33626) is in b12969, and the article asks
  for b12973 or newer. v1.1.1 (2026-12-04) is the newest non-pre-release. It is 4
  commits past b12973, and its notes say it adds Qwen4-35B-A3B. The old pin, v1.1.0,
  predates the support.
- **Settings.** The guide's sampling for thinking mode is
  `--jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0`, which matches the GGUF's own
  `general.sampling.*` keys. Reasoning effort is set per request through
  `chat_template_kwargs.reasoning_effort` (`low` / `high` / `xhigh`). MTP is optional:
  `--spec-type draft-mtp --spec-draft-n-max 1`.

## What was done

- `server/Makefile`:
  - The `qwen4` row: AtomicChat `AD-Q4-Quality`, shard 1 as `MODEL_FILE_qwen4`; alias
    `qwen4-35b`; port 8086; CN; `-c 65536`; the guide's sampling.
  - A new column, `MODEL_SHARDS_<m>`, for a split GGUF's shard 2 onward. It is wired
    into `ACTIVE_FILES` (so `pull` and the checksum targets cover the shards), into
    `pull`, and into `serve`'s verification.
  - `LLAMACPP_TAG` v1.1.0 → v1.1.1, with the header comments updated.
- `server/models.CHECKSUMS`: both shards pinned (MD5, SHA-256 and BLAKE2b). The SHA-256s
  match Hugging Face's LFS hashes.
- The client:
  - `try_model 8086 qwen4-35b "Qwen 4 35B-A3B" 65536` in the crushrc;
  - 8086 in the port lists of `shell.sh` and `runCrush-common.sh`;
  - the ranges and counts in `client/Makefile`, `00-install-minimal.sh` and both
    launchers.
- The docs:
  - `CLAUDE.md`, `README.md` (a model-table row, the shard note, the pin, the tunnel
    lines) and `FORKING.md`;
  - the reference docs `architecture.md` (the pin history), `model-registry-...md` (the
    table row and the `MODEL_SHARDS_<m>` column), `llama-server-memory-and-flags.md` (a
    "Qwen 4 35B-A3B" sizing subsection), `client-network-modes-and-launchers.md`,
    `crush-capabilities.md` and `new-hardware-bringup.md`;
  - the stale "five ports" in `client-network-modes-and-launchers.md`, which predated
    Inkling, was corrected at the same time.
- Three idempotent codemods under `tasks/adhoc/add-qwen4-35b-model/` made the edits:
  `edit_server_makefile.py`, `edit_client_ports.py` and `edit_docs.py`. Each was run
  twice; the second run changed nothing.

## Decisions (agent's discretion, as authorized)

- **Add a row rather than replace `qwen` (Qwen3-Coder).** Adding takes nothing away. The
  new row takes the next free port, 8086, as Inkling took 8085. CN keeps it opt-in.
- **The quant is AD-Q4-Quality, not AD-Q4_K_M.** Both the guide and the model card name
  it as the place to start on a 36 GB Mac. It matches BF16's next token on 92.76% of
  positions against 92.59%, for nearly the same GPU footprint (23.57 GB).
- **Context 65536, not the guide's 128K.** At 128K the estimate of about 27.6 GB sits at
  the edge of the GPU working set, so 128K stays a `CTX=131072` opt-in until the Mac
  measures it.
- **MTP off.** It costs memory and has not been measured, the same caution as Glimmer's
  `DRAFT=1`.

## Verification

- `make -n` of `serve`, `pull` and `checksums-verify` for glimmer, gemma, granite and
  inkling, against the `master` Makefile. The commands were identical apart from comment
  lines, a no-op `:` and an empty line continuation.
  `make -n serve MODEL=qwen4 MODEL_COUNTRIES=CN` passes `-m` shard 1, and checks shard 1
  and shard 2. The country guard refuses `qwen4` under the default `US`.
- `make pull MODEL_COUNTRIES=CN` downloaded both shards through the new code path.
  `make checksums-refresh MODEL_COUNTRIES=CN` pinned them.
- `bash -n` passed on every edited shell file, their `100755` modes were kept, and
  `tools/check_launchers.sh` reported ALL PASS. The client format gate was clean.
- **CPU smoke test in the sandbox**, not on the Mac. The server is native macOS, with no
  `shell-exec`, so this ran outside any project container, as Inkling's did.
  - llama.cpp v1.1.1 (build 12977) was built for CPU, in `server/llama.cpp/build-cpu`.
  - `llama-server -m <shard 1>` loaded in 111 s and reached 29 GiB resident.
  - The smoke request ("Reply with exactly the word: OK") got `OK`, at 10.5 tokens/s of
    prompt processing and 6.0 tokens/s of generation.
  - A request with a `bash` tool and `reasoning_effort: low` came back with
    `finish_reason: tool_calls` and `{"command":"ls -la /tmp"}`.
- **Not verified, and owed on the Mac** (`tasks/verify-qwen4-on-the-mac.md`):
  - the Metal build of v1.1.1, and the GPU memory figures;
  - Crush driving the model, and the crushrc gate (`crush models` against a vendored
    build, `tasks/reference/crush-capabilities.md`); the crushrc change is one more
    `try_model` line, checked with `bash -n`;
  - whether Glimmer, Gemma and Inkling still serve on the new pin.
