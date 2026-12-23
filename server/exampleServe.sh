#!/bin/sh
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
#
# [MAC] Example ways to serve a model: the main one runs, the others are commented out,
# ready to copy. Run them in server/, after `make llama` once and `make pull`.
#
# Settings are variables, given after `make` or in the environment:
#   MODEL            which model (the table in server/Makefile); each has its own port, so
#                    several can be served at once, one terminal each, if memory allows
#   MODEL_COUNTRIES  which countries' models may be pulled and served: US (default), a
#                    list such as US,FR, or ALL
#   CTX              context length in tokens (default: the model's own in the table).
#                    Keep client/entrypoint/crushrc's --context-window in step with it
#   DRAFT=1          speculative decoding, for the two Glimmer models (1.6 to 1.9 GB more)
#   MODEL_DIR        where the model files are (default ./models)
cd "$(dirname "$0")" || exit 1

# The main workflow: the default model, Muse Glimmer 1.5 (US), port 8087.
make serve

# Fetch the model files first: the US ones, or every one in the table.
#make pull
#make pull MODEL_COUNTRIES=ALL

# The other US models: Muse Glimmer (8080), Gemma 4 (8081), Granite Code (8082),
# Inkling 2 Mini (8085).
#make serve MODEL=glimmer
#make serve MODEL=gemma
#make serve MODEL=granite
#make serve MODEL=inkling

# From other countries: Devstral (France, 8083), Qwen3-Coder (China, 8084), Qwen 4 (China, 8086).
#make serve MODEL=devstral MODEL_COUNTRIES=US,FR
#make serve MODEL=qwen MODEL_COUNTRIES=US,CN
#make serve MODEL=qwen4 MODEL_COUNTRIES=US,CN

# Less memory: half the context.
#make serve CTX=65536

# More context than the default, for a long session (glimmer15 is trained to 1048576).
#make serve CTX=262144

# Speculative decoding.
#make serve DRAFT=1

# Model files on another disk.
#make serve MODEL_DIR=/Volumes/models

# Check it from another terminal: does it answer, and does it generate?
#make probe
#make smoke
