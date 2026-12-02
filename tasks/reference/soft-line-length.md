# A soft line-length limit, applied by the formatter (Markdown included)

How the maintainer's projects keep lines to a soft maximum (about 88 columns) automatically, per file
type, and where the exceptions are. States what was measured on 2026-12-02; mirrored byte-identically in
github.com/billsix/runCrushInContainer. Produced by `tasks/soft-line-length-limit-automation.md`
(archived on completion); the rollout is `tasks/soft-line-length-rollout.md`.

## L0

Code already has this: each language's formatter enforces a width from one config file (ruff
`line-length`, clang-format `ColumnLimit`, rustfmt `max_width`), and the conventions say line length is
the formatter's job. Markdown has nothing, and it is where the long lines are. **mdformat** (Python,
pip) can do for Markdown what ruff does for Python: rewrap every paragraph and list item to the width,
leave code blocks, tables and HTML alone, and refuse to write a file whose rendered HTML would change.
So the automatic, soft limit is: mdformat in each project's `make format`, configured once in a
root `.mdformat.toml`, with tables, code blocks and long URLs as the natural exceptions. A path-scoped
rule file or a Claude Code hook can tell the agent the width, but only a formatter rewrites a file.

## The measurement

**Survey (2026-12-02).** Across the maintainer's repos in `/mnt/sda1` (`git ls-files '*.md'`, vendored
`elpa/`, `node_modules/`, `vendor/`, `third_party/` excluded), Markdown lines longer than 88 columns
number in the thousands per active repo (geometricalgebra 18,892; runCrushInContainer 12,410;
runClaudeInContainer 8,016; Programming3DComputerGraphics 7,429; modelviewprojection 7,322; imps 7,090),
but lines longer than 120 are a tenth of that (691; 527; 517; 986; 928; 1,232). Task and reference docs
are written about 100–105 wide, so most "long" lines are just over 88.

**Formatters tried** at width 88 on five real docs: a reference doc with code blocks and lists
(runClaudeInContainer `tasks/reference/emacs-container-contract.md`), one with a wide table
(`tasks/reference/claude-folder-setup-comparison.md`), one with a 22-item ordered list
(github.com/billsix/towersofhanoi `tasks/reference/feature-spec.md`), one with ASCII stack-frame
diagrams (github.com/billsix/spimulator `tasks/reference/mips-asm-teaching-style.md`), and
runCrushInContainer's `README.md` (tables, block quotes, a diagram). For each: lines over 88 before
and after, whether the CommonMark+GFM rendering (markdown-it-py, whitespace collapsed) was unchanged,
and whether a second run changed anything.

| Tool (version) | Rendering kept | Idempotent | Lines > 88 left | Other changes beyond wrapping |
|---|---|---|---|---|
| mdformat 0.7.22 + mdformat-gfm 1.0 + mdformat-tables 1.0, `--wrap 88 --number --compact-tables` | 5 of 5 | yes | tables and code blocks only (1–45 per file) | table separator rows normalised (`\|---\|` → `\| -- \|`); a ``` ``x`` ``` code span simplified to `` `x` ``; **in a list of ten or more, numbers zero-padded** (`01.`) |
| prettier 3.10.1, `--prose-wrap always --print-width 88` | 5 of 5 | yes | same | `*emphasis*` rewritten as `_emphasis_` everywhere; table columns padded |
| deno fmt 2.9.8, `--prose-wrap always --line-width 88` | **3 of 5** | yes | same | **removes the leading spaces of a code block's first line**, which breaks ASCII diagrams (seen in both diagram files) |

mdformat without `--number` renumbers every ordered list to `1.`, and without `--compact-tables` it
pads table cells to the widest one, which makes table rows longer.

## Why mdformat

- **It checks its own work.** By default mdformat renders the file before and after and refuses to
  write if the HTML differs, so a formatter bug cannot silently change a document.
- **Python and pip**, like ruff: it installs into a project's `/venv` with the rest of the pinned tools
  (the conventions' pip-into-venv rule), with no Node and no extra binary download. Deno was ruled out by
  the diagram damage; prettier needs npm.
- **One config file**: `.mdformat.toml` at the repo root (`wrap = 88`, `number = true`, and
  `[plugin.tables] compact_tables = true`), so `make format` and a hand run agree, as the
  line-length rule in the conventions requires.
- Its quirk, zero-padded numbers in long ordered lists, is cosmetic and renders the same.

## What stays long (the "soft" part)

mdformat does not wrap table rows, fenced or indented code blocks, HTML blocks, headings, or a single
word longer than the width (a URL). Those are the exceptions the request allows, and they need no
markers. A whole file can be skipped with `--exclude` (for example a generated file, or a frozen
`tasks/review/` record that must never be edited).

## Where it would live

- **Each project's `make format`** (its `entrypoint/format.sh`), over `git ls-files '*.md'` minus
  vendored and frozen paths, and its `check-format` CI job (format, then `git diff --exit-code`). This is
  the automatic part.
- **The project template** in the personal overlay's template file, so new projects start with it.
- **The two sandboxes**: runClaudeInContainer and runCrushInContainer have Markdown-heavy `tasks/` but
  their `format.sh` covers shell scripts only; add the mdformat step there too.
- **Not** a Claude Code `PostToolUse` hook for now: mdformat is not packaged in Fedora, so the sandbox
  would need its own venv for it, and `make format` runs on every shell exit in most projects anyway. A
  path-scoped rule (`tasks/path-scoped-rules-for-coding-standards.md`) could tell the agent the width so
  its first draft is close.
- The first run in a repo is one large rewrap commit; list it in `.git-blame-ignore-revs` so blame
  skips it.
