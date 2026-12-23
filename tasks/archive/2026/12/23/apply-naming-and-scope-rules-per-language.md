# Apply the naming and scope rules, per language (Python, bash)

**Completed:** 2026-12-23 (William Emerison Six <billsix@gmail.com>), by the agent in an
overnight batch, on branch `naming-and-scope-2026-12-23`. Created 2026-11-25.

**Source:** github.com/billsix/towersofhanoi
`tasks/apply-naming-and-scope-rules-per-language-across-repositories.md` (the fleet task
that wrote this one).

## The rules

Five naming and scope rules, written per language in the coding standards of
github.com/billsix/runClaudeInContainer `tasks/reference/`: inline a binding used once;
a binding used twice does not automatically earn a name; declare at the point of use;
nest a one-caller helper in its caller (in C, a `static` function directly above it; not
in bash); shadow deliberately where the language allows it.

## Decisions

1. **In scope:** `tools/*.py`, `server/tools/*.py`, and the shell scripts in `tools/`
   and `client/`. Out: `tasks/adhoc/` (one-shot scripts of their own tasks),
   `client/entrypoint/` (done in the 2026-11-26 fleet pass), Emacs Lisp.
2. **The mirrored tools were changed in github.com/billsix/runClaudeInContainer** and
   copied here byte-identical; its record of this task says what changed in them and
   which tools were left because other projects hold copies.
3. **A helper nests only where its caller stays readable.** A named phase of a `main()`
   stays at module level.

## What changed

- **Mirrors:** `add_trailing_commas.py`, `review_status.py` and `source_coverage.py` in
  `tasks/reference/` and in the baked client copy
  (`client/entrypoint/dotfiles/.config/crush/reference/`), and
  `tools/verify_history_copy.py`. `cmp` against the canonical files is clean.
- `server/tools/checksum.py`: `name` and `size` in `load_manifest` inlined, with a
  comment giving the manifest line's fields.
- `tools/measure_context.py`: `body` and `source` inlined; a comment says why
  `expanded_text` must stay a statement (the substitution fills `children`).
- `tools/sweep_egress_patch_combos.py`: `digest` and `now` inlined.
- `tools/ty_lsp_probe.py`: `caps`, bound sixty lines above its one use, inlined there.

## Left alone

- **Phases and documented steps with one caller:** the readers in `gguf_header.py`, the
  table and path helpers in `measure_context.py`, `scan_module` and `classify` in
  `triage_dependency_egress.py`, `finished_task` and `print_row` in
  `watch_prefix_reuse.py`, `check_setup`, `_read`.
- **`key` in `gguf_header.py`:** it reads the stream before the next read moves it.
- **Values computed once for a loop, or that an f-string would hide:** `signals`,
  `mounts`, `width`, `size_text`, `shares`, `share`, `mode`, `missing` and `extra`.
- **bash:** every lead is a kept case: `status=$?`, named positional parameters, before
  and after snapshots in `check_launchers.sh`, per-command environment assignments, and
  one-caller functions that name a phase (`build_forward_flags`, `wait_for_tunnel`).

## Verification

Checked directly in the sandbox; the client image was not built, by decision, so the
baked copies were compared with `cmp` but not run in the image. On the four files
changed only here: `ty check` clean, `ruff check` clean, 7 doctests pass, and
`ruff format` reports only the line in `sweep_egress_patch_combos.py` it reported
before.

The old and the new version of each printed identical output: `checksum.py` writing,
verifying and refusing a manifest; `measure_context.py` with its estimate and against a
stub `/tokenize` server; `sweep_egress_patch_combos.py --list` and its manifest of the
vendored tree (the sweep itself, which builds Crush for each combination, was not run);
`ty_lsp_probe.py` in its four modes, timings aside.
