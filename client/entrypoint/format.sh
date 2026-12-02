#!/usr/bin/env bash
# Copyright (c) 2026 William Emerison Six
# SPDX-License-Identifier: Apache-2.0
# Format the client's shell scripts with shfmt, and the whole repo's Markdown with mdformat.
#
# Portable: runs from the client/ dir either in the built image (`make format`) or on the host
# (`cd client && ./entrypoint/format.sh`, needs shfmt and mdformat on PATH). Both format in
# place. Accumulate status so the gate reports ALL problems yet still fails if ANY step
# failed — never fail-fast (`set -e` would lose the report-everything property).
set -uo pipefail

status=0
shfmt -w -i 4 entrypoint/*.sh entrypoint/vendor/*.sh runCrush*.sh || status=1
# The repo's Markdown, from the repo root (configured by its .mdformat.toml).
(cd .. && bash client/entrypoint/format-markdown.sh) || status=1
exit $status
