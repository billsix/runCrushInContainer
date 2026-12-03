# Roll out the soft line-length limit (mdformat in `make format`) to every project

**Done:** 2026-12-03 (created 2026-12-02, William Emerison Six <billsix@gmail.com>)

**Source:** `tasks/reference/soft-line-length.md` (the investigation and the resulting
setup)

**Mirrored:** kept byte-identical in github.com/billsix/runClaudeInContainer and
github.com/billsix/runCrushInContainer.

**Follow-up:** github.com/billsix/runClaudeInContainer `tasks/soft-line-length-imps.md`
(blocked).

Every owned repo under `/mnt/sda1` except imps now formats its Markdown with mdformat at
88 columns, configured by a root `.mdformat.toml`. The setup and what the rollout
learned are in the reference doc above.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-02)

Answers: "1) 88 2) yes, archived tasks too. in the future, reviews should be formatted
when they are made, I don't know if runClaude/runCrush need an update. ok, you have
enough info, go ahead and do the work yourself commiting and archiving unsigned on a
branch".

1. **Width 88.**
2. **`tasks/archive/` was formatted too.** Frozen `tasks/review/` records stayed
   excluded.
3. **A review record is formatted when it is written**, before it is frozen: the review
   conventions and `/audit-repo` in both sandboxes say so.
4. **Workflow:** a `soft-line-length` branch per repo, cut from the branch it was on,
   with unsigned commits.
5. **baldwin was left out** (William Emerison Six <billsix@gmail.com>, 2026-12-03:
   "leave it out"): private records, not a software project, whose quoted messages may
   depend on their line breaks.

## What was done

Each repo got four commits: the tooling, the header split (blank lines only,
`separate_header_fields.py`), the mdformat rewrap, and `.git-blame-ignore-revs` listing
the two reformat commits. `rewrap_repo.sh` ran the header codemod and the formatter
twice in every repo; the second run changed nothing every time. `scan_line_structure.py`
stopped about ten repos before the rewrap; every hit was a double space in a header
line, a code span already broken across lines, or a `│`/`⊕` symbol in prose, so each was
rerun with `SCAN_REVIEWED=1`.

How the step was wired:

- **`format.sh` runs from the repo root and gained a line:** runClaudeInContainer,
  runCrushInContainer (the client `format` target now mounts the repo root), spimulator,
  geometricalgebra, Programming3DComputerGraphics, modelviewprojection (its branch was
  cut from the unmerged `overnight-2026-12-02`, so it carries those three commits).
- **A `format-markdown` target, run last by `format`** (`wire_make_target.py`; there
  `format.sh` runs in a subdirectory or the target mounts part of the tree):
  CodeTheClassics, Craft, McNopperOpenGL, OpenGLSuperBibleV4Code, apue, duckgamevst,
  epix-mirror, gltron, methodfinder, multivariate-math, openglredbook4.5, sb7code,
  smalltalk, smc, texExpToPng.
- **`format-markdown` plus a new `format` target** (an image but no format step before):
  buildLineageOS, essentialsOfProgrammingLanguages2ndEdition, graphicalcontainer.
- **Root targets plus a `checks.yml` job (`check-format-markdown`):** hanoi (the root
  image), impo (the `openstax/tooling` image).
- **No image or gate; the files in `tools/` for a manual run:** billsEmacsConfigs,
  buildGZDoom, dotfiles, hearnBakerCarithers4thEdition, mathnotebooks, whitakers-words,
  whitelistnetwork.

hanoi, gltron and essentialsOfProgrammingLanguages2ndEdition have an allowlist
`.dockerignore`; each gained `!entrypoint/install-mdformat.sh` and
`!entrypoint/mdformat-requirements.txt` in a fifth commit.

Upstream-authored Markdown excluded in `.mdformat.toml` (each checked unchanged on the
branch): Craft `deps/**`; McNopperOpenGL `AGENTS.md`, `Binaries/README.md`, `README.md`,
`THIRD-PARTY.md`; epix-mirror, openglredbook4.5, smc, whitakers-words `README.md`;
sb7code `README.md`, `extern/**`; smc `third_party/**`; spimulator
`Documentation/SourceForge/**`; hearnBakerCarithers4thEdition `contrib/**`.

The personal project template (github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`) gained the step on that repo's
`soft-line-length` branch.

## Verification

- runClaudeInContainer and the runCrushInContainer client: image rebuilt nested,
  `make format` run twice, no diff after either.
- texExpToPng: image rebuilt, `make format` (with the new `format-markdown` step) run
  twice, no diff.
- `make ci-local` passed in spimulator, hanoi, impo, geometricalgebra (format, test,
  generated, notebooks, lean) and Programming3DComputerGraphics (format, type;
  `release.yml` not run, it uses secrets), with no diff left.
- The other repos' images were not rebuilt with the new layer, so their container gate
  is unverified. Only Markdown, the new last Dockerfile layer and `format` wiring
  changed there.
- apue, smalltalk and texExpToPng pass `-it` in their `format` recipe. Podman only warns
  without a terminal; Docker and CI would fail. Left as it was.

## Not done

- **imps:** its `master` had a staged change (the `fix-shell-exec-cmd-guard` archive
  move), and imps is stage-only, so staging the rollout would have put two units into
  the maintainer's next commit: the follow-up above.
- **osbooks-algebra-1:** its only Markdown is the upstream `README.md`.
- **baldwin:** left out (decision 5).
