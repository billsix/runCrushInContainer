# Re-copy the reference docs that gain the epix-mirror batch's lessons

**Status:** proposed — waits on the canonical task, whose open questions are repeated below
**Priority:** 5 (follows the canonical task; no deadline)
**Difficulty:** 2 (copy up to nine files into one or two places each, then compare)
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in both runClaudeInContainer and runCrushInContainer")
**Depends on:** github.com/billsix/runClaudeInContainer `tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md` (the canonical task: it holds the 30 lessons and edits the canonical docs)

## BLUF

A 64-commit batch on github.com/billsix/epix-mirror (branch `review-follow-ups-2`, 2026-11-30) taught
about 30 things the shared C++, C and Python reference docs do not say. The canonical task writes them
into github.com/billsix/runClaudeInContainer `tasks/reference/`. This task copies each edited doc over
this repository's copies. Done = every copy listed under "The copies" is byte-identical to its
canonical file, and the Crush-only wording, if any, is kept.

## Context

**Read first:** the canonical task named in `**Depends on:**`. Its section "The lessons" says what
each doc gains and why, with the evidence; nothing here repeats that list. Then this repository's
`CLAUDE.md` for how the baked reference set reaches the client image.

**Do not edit a doc here.** The header of each copied doc names runClaudeInContainer as canonical.
Edit there, copy here.

**The related task.** `tasks/audit-baked-reference-doc-drift.md` (proposed) audits every copy and adds
a check that fails on drift. This task is one re-copy by hand and does not wait for that check; if the
check exists by the time this runs, use it for the comparison below.

## The copies

State on 2026-12-01, by `ls` and `cmp` against the canonical files. "Baked" is
`client/entrypoint/dotfiles/.config/crush/reference/`.

| Doc | `tasks/reference/` | Baked | Lessons it gains (canonical task's item numbers) |
|---|---|---|---|
| `cpp-coding-standard.md` | identical | identical | 1 to 8 |
| `c-coding-standard.md` | identical | identical | 9, if open question 1 is answered yes |
| `cpp-ownership-migration.md` | identical | identical | 10 to 14 |
| `cpp-build-modernization.md` | identical | identical | 15, 16 |
| `cpp-python-bindings.md` | identical | identical | 26 to 29 |
| `python-coding-standard.md` | identical | identical | 23 to 25 |
| `shell-and-gate-scripts.md` | no copy | present, not compared | 17 to 21 |
| `codegen-conventions.md` | present, not compared | no copy | 22 |
| `repo-review-conventions.md` | present, not compared | present, not compared | 30, if it goes there |
| `shell-exec-and-container-template.md` | no copy | no copy | 21, if open question 5 is answered (a); nothing to copy here |

For the three rows marked "not compared": before copying, `diff` the copy against the canonical file
as it was before the canonical task's edits (`git show <parent>:tasks/reference/<doc>` in
runClaudeInContainer). A copy that already differed may hold wording specific to Crush, such as a
`~/.config/crush/reference/` path where the canonical says `~/.claude/reference/`; keep that wording
and carry over only the new entries.

## Plan

- [ ] Confirm the canonical task's edits are staged or committed in runClaudeInContainer.
- [ ] For the six rows marked identical: copy the canonical file over both copies.
- [ ] For the three rows marked "not compared": diff first, as above, then copy or merge.
- [ ] Compare: `cmp` each copy against its canonical file, or against the merged result where Crush
      wording was kept; list any file that differs on purpose here, with the reason.
- [ ] If the shared conventions file gained a sentence (open question 2, answer (b)), make the same
      change in this repository's baked conventions for the Crush client, if it has that section;
      find it with `git grep -n "Verification gates in nested"`.
- [ ] Rebuild nothing: the baked docs reach the client image at the next `[HOST]` image build, which
      is the maintainer's.
- [ ] Stage the changed files by path.

## Open questions

These are the canonical task's five questions, repeated so this doc can be read alone. Answer them
once; the answers are recorded in the canonical task and this task follows them. The item numbers are
that task's.

1. **C doc.** Should the four unsigned-wrap shapes (item 9: `n - 1` on a zero count, a signed
   difference passed as an unsigned count, mixed signed and unsigned in a comparison or division, a
   1-based index checked only at its upper bound) go into `c-coding-standard.md` with C++ evidence
   only? Recommendation: yes.
2. **Negative controls.** The rule "every new gate is shown to fail on a deliberately broken input"
   (item 17) as (a) a section in `shell-and-gate-scripts.md` only, or (b) that plus one sentence in
   the shared conventions file under "Verification gates in nested containers"? Recommendation: (b).
3. **Singletons.** "A singleton is a function-local static value" (item 2) as (a) the rule for
   libraries only, leaving "owned by one application object" for applications, or (b) the rule
   everywhere? Recommendation: (a).
4. **Doctest exception.** Should "a fork that merges from upstream keeps its tests in its own files"
   (item 7) become a general exception to doctests-beside-the-code in the C++ standard?
   Recommendation: yes.
5. **Container items.** "A utility `make` target does not depend on the image-build target" and
   "JupyterLab on `127.0.0.1` only" (item 21) as (a) entries written by the canonical task in
   `shell-exec-and-container-template.md`, or (b) left to
   `tasks/standardize-project-container-template.md`, which exists in both repositories?
   Recommendation: (a) for the doc entry.
