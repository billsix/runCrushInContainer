# Add Inkling 2 Mini to the model registry

**Done:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)

Thinking Machines Lab's Inkling 2 Mini (released 2026-11-20) was added as the sixth
model, on port 8085, classified **US** for the `MODEL_COUNTRIES` gate, with llama.cpp
bumped to `v1.1.0` so the server can load its architecture.

## Request and decision

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): "add inkling 2 mini to
  the list of models, figure out where the country of origin is, and classify it
  correctly".
- The license question (William Emerison Six <billsix@gmail.com>, 2026-12-02): "it looks
  to me like the weights are Apache 2 licensed, am I correct? research online. if so,
  then yes, go ahead." Research the same day confirmed it: the official card
  (https://huggingface.co/thinkingmachines/Inkling-2-Mini) and its Hub metadata give
  `apache-2.0` for the weights, as does the GGUF repo, and the release coverage
  (https://venturebeat.com/technology/thinking-machines-wows-with-inkling-2-mini-looped-transformer-model-that-runs-locally-on-laptops,
  https://artificialanalysis.ai/articles/inkling-2-mini) agrees. The
  [Model Acceptable Use Policy](https://thinkingmachines.ai/model-acceptable-use-policy/)
  is a separate document linked beside the license; it binds by use, with restrictions
  of the kind that excluded the DeepSeek and Llama licenses, but the OSI-only policy
  tests the weights license, so the model was added and the AUP noted in the README row
  and the reference doc (`tasks/reference/model-registry-country-gate-and-checksums.md`,
  "The OSI-only policy").

## Facts used

- 26.4B parameters, 3.4B active; sparse MoE (8 of 128 experts); a looped transformer
  (architecture `inkling2_loop`); text and image in, text out. The card warns it is less
  reliable than larger models at following detailed instructions in tool use and can
  loop in long reasoning; the README row says so.
- Country: US. Thinking Machines Lab, Inc. is headquartered in San Francisco, California
  (https://en.wikipedia.org/wiki/Thinking_Machines_Lab, read 2026-12-02).
- GGUF: `unsloth/Inkling-2-Mini-GGUF`, file `Inkling-2-Mini-UD-Q4_K_M.gguf`
  (16,610,544,608 bytes; there is no plain `Q4_K_M`). Vision would need
  `mmproj-F16.gguf`, which was not added.
- llama.cpp: the architecture merged in PR #32694 (2026-11-20); Unsloth's notes say the
  GGUFs need b12611 or later, and older builds give wrong output. llama.cpp now cuts
  semver releases; `v1.1.0` (2026-11-26) is the newest non-pre-release, 163 commits past
  b12611, and its notes list the Inkling 2 family.

## What changed

- `server/Makefile`: `LLAMACPP_TAG` `b10883` → `v1.1.0`; the `inkling` row
  (`unsloth/Inkling-2-Mini-GGUF`, `Inkling-2-Mini-UD-Q4_K_M.gguf`, alias
  `inkling-2-mini`, port 8085, country US).
- `server/models.CHECKSUMS`: the Inkling row from `make checksums-refresh`; its SHA-256
  matches the one Hugging Face publishes for the file, and the five existing rows are
  unchanged.
- Port range extended to 8085 (and "five" to "six" models) in the client:
  `client/entrypoint/crushrc` (the `try_model 8085` provider, 65,536 context),
  `client/entrypoint/shell.sh`, `client/entrypoint/00-install-minimal.sh`,
  `client/runCrush-common.sh` (`MODEL_PORTS`), both launchers, `client/Makefile`; and in
  `CLAUDE.md`, `README.md`, `FORKING.md` and the reference docs (`architecture`,
  `client-network-modes-and-launchers`, `crush-capabilities`,
  `model-registry-country-gate-and-checksums`, `new-hardware-bringup`). The frozen
  `tasks/review/` record was left as written.
- README: the model's row, its AUP and reliability notes, the pin paragraph, and the
  download sizes (~70 GB for US, ~103 GB for ALL).

## Verification

- `bash -n` on the edited scripts; their `+x` modes kept. `make -n serve MODEL=inkling`
  resolves, and the country guard refuses it under `MODEL_COUNTRIES=FR`.
- `make pull` downloaded the file (the system `hf` from `python3-huggingface-hub`, added
  to the sandbox base lists the same day, because `server/.venv`'s `hf` could not import
  `huggingface_hub`).
- Smoke test in the sandbox, not on the Mac: llama.cpp `v1.1.0` built for CPU,
  `llama-server` loaded the model in 625 s (disk shared with image builds) and answered
  "Reply with exactly: pong" with "pong" at 10.4 tokens/s. The server is native macOS
  with no `shell-exec` target, so this ran outside any project container.
- Not verified: the Metal build of `v1.1.0` on the Mac, `make serve MODEL=inkling` and
  `make smoke` there, and whether Glimmer and Gemma still serve on the new pin. Owed on
  the Mac.
