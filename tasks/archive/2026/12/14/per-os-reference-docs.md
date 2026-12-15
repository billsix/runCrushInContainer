# One reference doc per operating system: mirrored from runClaude into the client

**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-14.

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/14/per-os-reference-docs.md` (how the facts were gathered and
checked, and the judgment calls).

runClaudeInContainer gained `operating-systems.md` (the index), `fedora-45.md` and
`fedora-44.md` in its `tasks/reference/`, and a line in `sandbox-capability-map.md`
pointing at them. Here:

- The three docs and the updated `sandbox-capability-map.md` are baked into
  `client/entrypoint/dotfiles/.config/crush/reference/`, byte-identical to runClaude's
  (like the capability map, they are baked only, not kept in this repo's
  `tasks/reference/`), and listed in both copies of `container-file-layout.md`.
- The client's `CLAUDE.md` points at the index next to its capability-map pointer.
- `tasks/decide-system-packages-per-project.md` cites the Fedora 45 doc's Python
  section.
