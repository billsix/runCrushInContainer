# A soft line-length limit, applied by the formatter (Markdown included)

How the maintainer's projects keep lines to a soft maximum (about 88 columns)
automatically, per file type, and where the exceptions are. States what was measured on
2026-12-02; mirrored byte-identically in github.com/billsix/runCrushInContainer.
Produced by `tasks/archive/2026/12/02/soft-line-length-limit-automation.md`; the rollout
is `tasks/archive/2026/12/03/soft-line-length-rollout.md`.

## L0

Code already has this: each language's formatter enforces a width from one config file
(ruff `line-length`, clang-format `ColumnLimit`, rustfmt `max_width`), and the
conventions say line length is the formatter's job. Markdown has nothing, and it is
where the long lines are. **mdformat** (Python, pip) can do for Markdown what ruff does
for Python: rewrap every paragraph and list item to the width, leave code blocks, tables
and HTML alone, and refuse to write a file whose rendered HTML would change. So the
automatic, soft limit is: mdformat in each project's `make format`, configured once in a
root `.mdformat.toml`, with tables, code blocks and long URLs as the natural exceptions.
A path-scoped rule file or a Claude Code hook can tell the agent the width, but only a
formatter rewrites a file.

## The measurement

**Survey (2026-12-02).** Across the maintainer's repos in `/mnt/sda1`
(`git ls-files '*.md'`, vendored `elpa/`, `node_modules/`, `vendor/`, `third_party/`
excluded), Markdown lines longer than 88 columns number in the thousands per active repo
(geometricalgebra 18,892; runCrushInContainer 12,410; runClaudeInContainer 8,016;
Programming3DComputerGraphics 7,429; modelviewprojection 7,322; imps 7,090), but lines
longer than 120 are a tenth of that (691; 527; 517; 986; 928; 1,232). Task and reference
docs are written about 100–105 wide, so most "long" lines are just over 88.

**Formatters tried** at width 88 on five real docs: a reference doc with code blocks and
lists (runClaudeInContainer `tasks/reference/emacs-container-contract.md`), one with a
wide table (`tasks/reference/claude-folder-setup-comparison.md`), one with a 22-item
ordered list (github.com/billsix/towersofhanoi `tasks/reference/feature-spec.md`), one
with ASCII stack-frame diagrams (github.com/billsix/spimulator
`tasks/reference/mips-asm-teaching-style.md`), and runCrushInContainer's `README.md`
(tables, block quotes, a diagram). For each: lines over 88 before and after, whether the
CommonMark+GFM rendering (markdown-it-py, whitespace collapsed) was unchanged, and
whether a second run changed anything.

| Tool (version) | Rendering kept | Idempotent | Lines > 88 left | Other changes beyond wrapping |
| -- | -- | -- | -- | -- |
| mdformat 0.7.22 + mdformat-gfm 1.0 + mdformat-tables 1.0, `--wrap 88 --number --compact-tables` | 5 of 5 | yes | tables and code blocks only (1–45 per file) | table separator rows normalised (`\|---\|` → `\| -- \|`); a ``` ``x`` ``` code span simplified to `` `x` ``; **in a list of ten or more, numbers zero-padded** (`01.`) |
| prettier 3.10.1, `--prose-wrap always --print-width 88` | 5 of 5 | yes | same | `*emphasis*` rewritten as `_emphasis_` everywhere; table columns padded |
| deno fmt 2.9.8, `--prose-wrap always --line-width 88` | **3 of 5** | yes | same | **removes the leading spaces of a code block's first line**, which breaks ASCII diagrams (seen in both diagram files) |

mdformat without `--number` renumbers every ordered list to `1.`, and without
`--compact-tables` it pads table cells to the widest one, which makes table rows longer.

## Why mdformat

- **It checks its own work.** By default mdformat renders the file before and after and
  refuses to write if the HTML differs, so a formatter bug cannot silently change a
  document.
- **Python and pip**, like ruff: it installs into a project's `/venv` with the rest of
  the pinned tools (the conventions' pip-into-venv rule), with no Node and no extra
  binary download. Deno was ruled out by the diagram damage; prettier needs npm.
- **One config file**: `.mdformat.toml` at the repo root (`wrap = 88`, `number = true`,
  and `[plugin.tables] compact_tables = true`), so `make format` and a hand run agree,
  as the line-length rule in the conventions requires.
- **Every project carries its own copy, because mdformat has no global configuration.**
  For each file, mdformat 0.7.22 reads the first `.mdformat.toml` in that file's
  directory or a parent (`mdformat/_conf.py`, `read_toml_opts`); there is no `~/.config`
  or system-wide file. Without one it uses its defaults, `wrap = "keep"` and
  `number = false`, so long lines stay as written and every ordered list is renumbered
  to `1.`, with no warning. A project mounted at `/work` (the Crush client) or `/<name>`
  has no parent directory holding one. Passing `--wrap 88 --number` on the command line
  instead would put the setting in every invocation (`make format`, a hand run, an
  editor) rather than one file. As of 2026-12-11 every project of the maintainer's that
  runs mdformat has the file
  (`tasks/archive/2026/12/11/mdformat-config-per-project.md`).
- Its quirk, zero-padded numbers in long ordered lists, is cosmetic and renders the
  same.

## One `tables` plugin: mdformat-gfm's, never mdformat-tables

mdformat-gfm 1.0 ships its own `tables` plugin, and mdformat-tables 1.0 registers the
same name. With both installed, mdformat loads whichever entry point it reads last, in
the directory order of site-packages, which the build host's filesystem decides.
mdformat-gfm's plugin reads `[plugin.tables] compact_tables = true`; mdformat-tables
reads only a top-level `compact_tables` and ignores it, so it pads every table. The
first pins carried both: every image built on the maintainer's disk loaded gfm's plugin
and passed, and GitHub's runner, building the same Dockerfile, loaded mdformat-tables,
so the `check-format` jobs of spimulator, hanoi, geometricalgebra and
Programming3DComputerGraphics failed on padded tables (2026-12-04). Removing the
ambiguity, not shipping a built image, was the maintainer's fix (William Emerison Six
<billsix@gmail.com>, 2026-12-04). To check an image:
`grep -h ^tables /opt/mdformat/lib/python3*/site-packages/*.dist-info/entry_points.txt`
prints one line.

## What stays long (the "soft" part)

mdformat does not wrap table rows, fenced or indented code blocks, HTML blocks,
headings, or a single word longer than the width (a URL). Those are the exceptions the
request allows, and they need no markers. A whole file can be skipped with `--exclude`
(for example a generated file, or a frozen `tasks/review/` record that must never be
edited).

## How it is set up (rollout, 2026-12-02)

**Four shared files**, canonical in github.com/billsix/runClaudeInContainer, copied
byte-identically into each project (compare with `cmp` after editing the canonical):

- `entrypoint/install-mdformat.sh` and `entrypoint/mdformat-requirements.txt`: a venv at
  `/opt/mdformat` with every package pinned (mdformat 0.7.22, mdformat-gfm 1.0.0,
  mdformat-frontmatter 2.1.2 and their dependencies; never mdformat-tables, below),
  linked as `/usr/local/bin/mdformat`. Its own venv, so it never touches a project's
  `/venv` and `constraints.txt`. The Dockerfile runs it in one `RUN` with both files
  bind-mounted (`tasks/reference/build-time-bind-mounts-for-install-scripts.md`); it
  installs `python3` and `git-core` first when the image lacks them.
- `entrypoint/format-markdown.sh`: mdformat over what
  `git ls-files --cached --others --exclude-standard '*.md'` lists and exists: every
  tracked file, and every new one that is not ignored, so a file is formatted before its
  first commit (until 2026-12-24 it took tracked files only, and three new task files
  were merged unformatted). It runs with `safe.directory='*'` because the mounted repo's
  owner differs inside the container, and with each line of the root `.mdformat-exclude`
  (below) as an `:(exclude,glob)` pathspec. Without mdformat it fails inside a container
  and only warns on a host. A project's `format.sh` calls it as one more step
  (`bash entrypoint/format-markdown.sh || status=1`), so `check-format` CI covers
  Markdown with no CI change.
- `.mdformat.toml` at the root: `wrap = 88`, `number = true`, `end_of_line = "lf"`,
  `[plugin.tables] compact_tables = true`.

Each project adds a root `.mdformat-exclude`: one git glob per line, always
`tasks/review/**` and `**/elpa/**`, plus its vendored, generated and upstream-owned
Markdown. It is not `.mdformat.toml`'s `exclude` key because mdformat refuses that key
below Python 3.13 (`'exclude' patterns are only available on Python 3.13+`), and an EL9
image runs mdformat on 3.11. A hand run of `mdformat FILE` therefore does format an
excluded file; `format-markdown.sh` is the way to format a tree.

**Things the rollout found that the measurement did not:**

- **Task headers.** Consecutive `**Status:**`, `**Priority:**`, ... lines are one
  Markdown paragraph, so the rewrap merged them onto shared lines. Each header field is
  now its own paragraph (a blank line between fields): the `/new-task` skeleton and
  `tasks/reference/task-doc-conventions.md` say so, and a one-shot codemod,
  `separate_header_fields.py` (in `tasks/adhoc/soft-line-length-rollout/` until
  2026-12-12; `git show 6d09092:<that path>`), converted the existing docs before each
  repo's rewrap. A long field still wraps, so `review_status.py` and
  `source_coverage.py` join a field's continuation lines (`logical_lines`).
- **YAML front matter** (a jupytext header, a slash command's `description:`) is turned
  into a horizontal rule and a heading by plain mdformat; the frontmatter plugin leaves
  it alone. Front matter that is not strict YAML (Claude Code's `argument-hint: [key]`)
  gets a warning and is also left alone.
- **Escapes.** When wrapping moves a `+`, `-`, `#` or `1.` to the start of a line,
  mdformat escapes it (`\+`) so it does not start a list or heading. It renders the
  same; runClaudeInContainer gained 34 in 162 files.
- **Lists** that contain a multi-paragraph item get a blank line between every item
  (they were already loose lists, so the rendering is unchanged).
- **Line breaks with meaning outside a code fence** (an ASCII diagram, aligned columns)
  would be joined without changing the HTML, so mdformat's own check cannot catch it.
  The rollout's `scan_line_structure.py` (same folder and commit) listed such lines
  before each repo's rewrap, to be fenced or excluded first; a quoted string holding a
  run of spaces counts too (put it in a code span).
- **Review records** are formatted once, when written (`/audit-repo`), then excluded.
- **`format.sh` does not always run from the repo root.** Where it runs in a
  subdirectory, or the `format` target mounts only part of the tree, the project instead
  gets a `format-markdown` Makefile target that mounts the whole repo and runs
  `entrypoint/format-markdown.sh`, and `format` runs it last (a new `format` target
  where there was none). hanoi and impo also have `check-format-markdown` and a CI job.
- **An allowlist `.dockerignore`** (`*` then `!entrypoint/...`) hides the two install
  files from the build context, so the mdformat `RUN` fails until both are allowlisted.
- **Where it is rolled out**, wired which way, and what each repo excludes:
  `tasks/archive/2026/12/03/soft-line-length-rollout.md`; imps followed on 2026-12-12
  (files in `tools/`, no excludes: `tasks/archive/2026/12/12/soft-line-length-imps.md`).

**Why the mirrored network's sweep formatted differently (2026-12-16):** two faults,
both in the EL9 (UBI 9) image, where the Python is 3.11 rather than Fedora's 3.15. The
venv was made through a temporary `python3` symlink the Dockerfile then deleted, so
`mdformat` died with `bad interpreter`; and once that was fixed, mdformat refused
`.mdformat.toml`'s `exclude` key on Python 3.11. Either way the pinned formatter could
not run, and the agent's sweep fell back to something else. `install-mdformat.sh` now
makes the venv from `$PYTHON` (the EL9 build passes `python3.11`), the excludes live in
`.mdformat-exclude`, and `format-markdown.sh` stops with a "rebuild the image" message
when mdformat cannot start. With both fixed, the UBI 9 and Fedora images rewrite the
same files of runCrushInContainer's tree, byte for byte. Record:
github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/16/markdown-format-drift-on-the-mirrored-network.md`.

Each repo's rewrap is its own commit, listed with the header-split commit in its
`.git-blame-ignore-revs`. Not done: a Claude Code `PostToolUse` hook (`make format` runs
on every shell exit in most projects already); a path-scoped rule could tell the agent
the width so a first draft is close (`tasks/path-scoped-rules-for-coding-standards.md`).
