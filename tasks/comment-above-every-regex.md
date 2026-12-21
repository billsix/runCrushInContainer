# A comment above every regular expression

**Completed:** 2026-12-21, on branch `cgroups-and-regex-comments` (William Emerison Six
<billsix@gmail.com>: "it's always helpful to have a comment above a regular expression
explaining its usage … Mirror this task in runCrush"), mirroring the sibling task in
github.com/billsix/runClaudeInContainer (archived there as
`tasks/archive/2026/12/21/comment-above-every-regex.md`).

## What was done

- **The rule** in the client's baked conventions: a bullet under "Code conventions" in
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, and the new section of
  `client/entrypoint/dotfiles/.config/crush/reference/code-style-conventions.md` (a
  byte-identical copy of runClaudeInContainer's).
- **The mirrored shared tools** (`ci_local.py`, `nest_one_caller.py`,
  `review_status.py`, `source_coverage.py`, `survey_names_and_scope.py` in
  `tasks/reference/` and the client's baked `reference/`, and
  `tools/check_lexical_binding_cookie.sh`) re-copied from runClaudeInContainer, which
  commented them; each was byte-identical to the old canonical before the copy.
- **This repository's own code:** `tasks/adhoc/comment-above-every-regex/discover.sh`
  (the sibling's, unchanged) lists 79 sites; comments were added in
  `tools/measure_context.py` (6), `tools/triage_dependency_egress.py` (6) and
  `tasks/adhoc/verify-language-servers-on-rhel9/check_fedora_servers.sh` (1). The other
  sites were the copied tools or already had a comment
  (`client/entrypoint/01-install-base-el9.sh`, `IMPORT_LINE`, `URL_RE`/`URL_NOISE`, the
  plain import-path signals under their dict's comment).

## Verification

`python3 -m py_compile` on every Python file; `bash -n` on the changed shell scripts
(one comment sits inside a single-quoted `bash -c` payload, and holds no apostrophe);
ruff passes on the two changed tools, as before.
