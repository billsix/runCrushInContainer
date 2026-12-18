# The Emacs contract — how a project's vendored Emacs is set up in its container

**Reference document.** The maintainer's Emacs setup, as every container-template
project carries it, written as a contract in the same tiers as the Dockerfile/Makefile
contract (personal overlay, github.com/billsix/dotfiles
`.ai-coding-conventions.personal.md`): **invariant** (true of every config), **common**
(most), **variant** (legitimately differs). Derived 2026-11-07 (William Emerison Six
<billsix@gmail.com> asked for it) by surveying all 34 vendored configs: the repos with a
git-tracked `.emacs.d/init.el` (billsEmacsConfigs' 20 language folders, Craft, apue,
dotfiles = the host Emacs, geometricalgebra, gltron, hanoi ×3, modelviewprojection,
multivariate-math, runClaudeInContainer, smalltalk, spimulator, texExpToPng), grouping
identical files by hash and reading each variant. **Read this before creating or
changing a project's `.emacs.d`, or conforming a new project.** The conformance snapshot
at the end lists the known drift.

## Where it lives

```
<project>/entrypoint/dotfiles/.emacs.d/
├── init.el                     # invariant shape; the language block varies
├── helm.el                     # invariant, byte-identical everywhere
├── preferences.el              # common, byte-identical across most projects
├── install-melpa-packages.el   # invariant shape; the package list varies by language
└── elpa/                       # vendored packages, source only (.elc/.eln gitignored)
```

A subproject layout (hanoi) has one `.emacs.d` per language folder, each standalone. The
host Emacs is github.com/billsix/dotfiles `.emacs.d/` (same `helm.el`; its own
`bills-preferences.el` and per-mode files).

**Line 1 of every `.el` file listed above (not `elpa/`) is
`;; -*- lexical-binding: t; -*-`**, on a line of its own. Emacs 31 warns at load about a
file without it. The rule, the conversion check and the reasons are in
`emacs-lisp-coding-standard.md` ("Rule 1");
`tools/check_lexical_binding_cookie.sh <repo>` (in
github.com/billsix/runClaudeInContainer) checks a repository.

## Container side (summary; the authoritative rule is in the personal overlay)

- **Invariant:** Emacs is installed **binary-only** (`dnf install emacs …` plus the
  language server), gated by the `USE_EMACS` build flag (Makefile default `1`,
  Dockerfile ARG default `0`). **No MELPA download or compile runs at image build**: no
  `emacs --batch --load install-melpa-packages.el`, no `byte-compile`/`package-install`
  in any `RUN`. A build-time install is network-dependent, slow, re-runs whenever an
  earlier layer changes, and is hidden at `make shell` by the `elpa/` mount anyway.

- **Invariant:** the vendored packages are **byte-compiled at run time, by Emacs
  itself**, the first time Emacs starts in `make shell`: right after
  `(package-initialize)`, `init.el` runs the **compile block** below, which calls
  package.el's `package-recompile` (the compile `package-install` uses) on each package
  whose directory has no `.elc` yet. The `.elc` files land in the bind-mounted host
  `elpa/`, so they persist across containers: the first start after
  `make update-emacs-packages` compiles everything (about 10 s), later starts compile
  nothing (about 1 s). They are gitignored and `update-emacs-packages` strips them, so
  git only ever holds source. (Decided by William Emerison Six <billsix@gmail.com>,
  2026-11-08.)

  ```elisp
  (dolist (entry package-alist)
    (let ((desc (cadr entry)))
      (unless (directory-files-recursively (package-desc-dir desc) "\\.elc\\'")
        (with-demoted-errors "Error while compiling: %S"
          (package-recompile desc)))))
  ```

  Why per package and not `(byte-recompile-directory package-user-dir 0)` (the first
  form, used until 2026-11-08): `byte-recompile-directory` retries every `.el` with no
  `.elc` on every start, and the vendored `compat` package's
  `compat-26.el`…`compat-30.el` backports never compile on Emacs 31
  (`Cannot open load file … compat-macs.el`, under package.el's compile too), so each
  start logged those errors again. The per-package check sees compat's other `.elc` and
  skips it. Why not `package-recompile-all`: it deletes and rebuilds every `.elc` on
  every call.

- **Invariant:** packages are **vendored** in `elpa/`, committed source-only
  (`*.elc`/`*.eln` in `.gitignore`), refreshed by **`make update-emacs-packages`**
  (mounts `elpa/` + `install-melpa-packages.el`, wipes, reinstalls from MELPA, strips
  compiled files, `git add -f`).

- **Invariant:** `.dockerignore` excludes `entrypoint/dotfiles/.emacs.d/elpa`, so the
  vendored packages are never baked into the image.

- **Invariant:** the Makefile's **`ELPA_MOUNT`** bind-mounts **only `elpa/`**
  (`-v …/.emacs.d/elpa:/root/.emacs.d/elpa:U,z`), in `shell`/`shell-exec` only.
  Everything else in `.emacs.d` reaches the image through the Dockerfile's dotfiles
  `COPY`, so **an edit to `init.el`, `helm.el`, or `preferences.el` needs
  `make image`**; an `elpa/` change does not.

- **Common:** the install lives in an `entrypoint/0N-install-emacs.sh` group script
  dispatched by the `USE_EMACS` `if` (geometricalgebra `05-install-emacs.sh`,
  modelviewprojection `04-install-emacs.sh`).

- **Invariant (Python):** the Python language server is **basedpyright, installed by pip
  and pinned**, driven by `lsp-pyright` with
  `(setq lsp-pyright-langserver-command "basedpyright")` in the package's `:init`. Its
  wheel depends on `nodejs-wheel-binaries`, so pip brings Node.js: the image needs no
  `nodejs`/`npm` and nothing is fetched at run time (checked offline 2026-12-03:
  `--network=none`, empty `~/.cache`). Where it goes depends on who uses it:

  - **Emacs only:** the `0N-install-emacs.sh` script runs a byte-identical copy of
    `entrypoint/install-basedpyright.sh` with `entrypoint/basedpyright-requirements.txt`
    (canonical in this repo), which makes its own venv at `/opt/basedpyright` and links
    `basedpyright-langserver` into `/usr/local/bin`. It stays out of the project's
    `/venv`, so a `USE_EMACS=0` / `MINIMAL_IMAGE=1` image carries no Node.js.
  - **Also a gate** (a CI or notebook type check): it is a normal pinned dependency of
    the project's `/venv` (`constraints.txt`), which Emacs uses too.

  Never the pip **`pyright`** package: it is a launcher that downloads Node and the
  server on first use and silently fails offline. (William Emerison Six
  <billsix@gmail.com>, 2026-12-03; record:
  `tasks/archive/2026/12/03/python-lsp-basedpyright-via-pip.md`.)

- **Invariant (Python):** the project's ruff config **excludes the vendored tree**:
  `extend-exclude = ["entrypoint"]` under `[tool.ruff]` in `pyproject.toml`
  (geometricalgebra adds `"tasks/adhoc"` too). `elpa/` ships third-party `.py` files
  (treemacs's helpers), so a `format.sh` that runs `ruff check .` / `ruff format` over
  the whole tree rewrites upstream code; the config-level exclude covers every
  invocation, including an editor's. Naming the source directories in `format.sh`
  instead (modelviewprojection's `ruff check src tests …`) also works but leaves a bare
  `ruff format` exposed. Learned 2026-11-07: hanoi `python/`'s `make format` reformatted
  six vendored treemacs files; fixed with the exclude.

## `init.el` — invariant order, then the language block

Every `init.el` follows this order (geometricalgebra's and modelviewprojection's are
good models):

1. `(package-initialize)`, then the compile block (the run-time compile; see "Container
   side").
2. `(load-file "~/.emacs.d/helm.el")`, then `(load-file "~/.emacs.d/preferences.el")`.
3. **Theme block:** exactly one active `(load-theme '<theme> t)` with the others
   commented out on the lines around it (`modus-vivendi`, `material`, `dracula`,
   `monokai`, `zenburn`). Which one is active is variant (`material` in
   geometricalgebra/modelviewprojection, `modus-vivendi` in the C projects and
   billsEmacsConfigs).
4. `(global-auto-revert-mode)` + `(setq auto-revert-avoid-polling t)`: buffers follow
   edits made outside Emacs (the agent, the host).
5. **The language block** (variant content, invariant rules):
   - **lsp-mode is the language client.** `use-package lsp-mode` hooked to the project's
     modes (`lsp` or `lsp-deferred`), plus `lsp-ui`, plus the language package
     (`lsp-pyright`, `rust-mode`, `go-mode`, `lsp-java`, …). The server comes from dnf
     or pip in the image.

   - **The LSP root is pinned to the repo's container mount path.**
     `(setq lsp-auto-guess-root nil)` and an `:override` advice on `lsp--calculate-root`
     returning the mount (`"/craft/"`, `"/gacalc/"`), which must equal the Makefile's
     `REPO_MOUNT`. Without it, lsp-mode asks which root to use, or guesses `/`. hanoi
     additionally ignores the build/cache dirs under the mount in
     `lsp-file-watch-ignored-directories`, and enables yasnippet (its `CLAUDE.md`).

   - `(add-hook 'prog-mode-hook #'lsp-deferred)`.

   - **Inlay hints are on: a call site shows each argument's parameter name** (William
     Emerison Six <billsix@gmail.com>, 2026-12-02). Every language block sets, before
     lsp-mode starts a server:

     ```elisp
     ;; Show parameter names (and other inlay hints) at call sites.
     (setq lsp-inlay-hint-enable t)
     ;; rust-analyzer: lsp-mode sends parameterHints false unless this is set.
     (setq lsp-rust-analyzer-display-parameter-hints t)
     ```

     `lsp-inlay-hint-enable` (lsp-mode 9.0+; the vendored `lsp-mode-20260606` has it)
     makes lsp-mode ask for hints and turn on `lsp-inlay-hints-mode` in every buffer
     whose server offers them. Both lines go in every config: `lsp-rust` ships inside
     lsp-mode, and setting its variable in a config that never opens Rust does nothing.
     What each server shows: clangd (C/C++) shows parameter names by default;
     rust-analyzer shows them with the line above; basedpyright (the Python server,
     above) shows them through `lsp-pyright`'s `lsp-pyright-basedpyright-inlay-hints-*`
     variables, on by default (npm `pyright` had none); haskell-language-server has no
     parameter-name hints. A config whose project language is served by **eglot**
     instead (billsEmacsConfigs' csharp, nushell and swift) needs no line: eglot turns
     on `eglot-inlay-hints-mode` in every buffer it manages (Emacs 31.1 `eglot.el`).
     `tools/check_lsp_inlay_hints.sh <.emacs.d> <source file>` checks a config in its
     project's container: it loads the config and passes when the server's hints appear
     as overlays.

   - **One language client per buffer.** eglot serves emacs-lisp only; the project
     language is lsp-mode's. A config that also hooks eglot to the project language
     removes that hook (`(remove-hook 'python-mode-hook 'eglot-ensure)`), so two clients
     never attach to one buffer.

   - Language extras as needed: clang-format on `C-c f` (C/C++, `:after cc-mode`),
     `lsp-pyright-typechecking-mode "basic"`.

   - **clangd finds the compile database through a committed `.clangd`, and the build
     dir matches the container's mount** (C/C++ with an out-of-tree build: meson always,
     CMake with `CMAKE_EXPORT_COMPILE_COMMANDS`). `compile_commands.json` holds an
     absolute `directory` per entry, and the relative file and `-I` paths resolve
     against it, so a database generated under another path (the sandbox's
     `/mnt/sda1/<repo>` against the project container's `/<repo>`) gives "file not
     found" on every header and no cross-file definition. Two parts: (1) a `.clangd` at
     the repo root, `CompileFlags: CompilationDatabase: <build dir>`, so clangd finds
     the database with no editor setting (it also serves eglot, VS Code and Zed; no
     `--compile-commands-dir` in `init.el`); (2) the container's `entrypoint/shell.sh`
     reconfigures the build dir when the source path it recorded differs from the mount
     (meson: `"source"` in `<build dir>/meson-info/meson-info.json`; CMake:
     `CMAKE_HOME_DIRECTORY` in `<build dir>/CMakeCache.txt`), so the database in the
     bind-mounted repo always describes this container. Gitignore `.cache/` (clangd's
     background index, needed before a definition in another file resolves). A meson
     build dir is not relocatable, so (2) wipes and re-runs `meson setup`. Source:
     github.com/billsix/spimulator
     `tasks/archive/2026/12/03/clangd-compile-commands-path-mismatch.md`. Found applying
     it across the fleet (2026-12-03):

     - It applies where the project's container ships clangd: a vendored `.emacs.d` with
       the C/C++ lsp-mode block, or `clang-tools-extra` installed for in-container
       editing or clang-tidy (which reads the same database). A container with no clangd
       gets neither part.
     - (2) also reconfigures, in place, a build dir whose source matches but which has
       no database (configured before the export flag was on), and wipes only on a
       source mismatch, so a cached dependency build (a fetched JUCE, say) survives.
     - A build dir outside the mount (`/opt/<name>-build`, configured by the image and
       by `shell.sh`) works the same: the `.clangd` names it by its absolute path.
     - `shell.sh` must end in `exec bash "$@"`; a bare `exec bash` drops
       `make shell-exec`'s payload, which then prints nothing.
     - clangd's `--check` "N errors" total counts its own refactoring self-tests
       (`tweak: … FAIL`); the check is the "Loaded compilation database" line and no
       "file not found".

   - **Common:** `yafolding` and/or `hs-minor-mode` folding on `prog-mode`.

## `helm.el` — invariant, byte-identical

```elisp
;; sample `helm' configuration use https://github.com/emacs-helm/helm/ for details
(helm-mode)
(require 'helm-xref)
(define-key global-map [remap find-file] #'helm-find-files)
;; C-x C-f on a file name prefills it using Emacs's own find-file-at-point
;; guesser, which also looks in parent folders.  Docs cite files relative to the
;; repository root (tasks/reference/x.md written inside tasks/foo.md); without
;; this, helm prefills tasks/tasks/reference/x.md, which does not exist.
(setq helm-ff-guess-ffap-filenames t)
(define-key global-map [remap execute-extended-command] #'helm-M-x)
(define-key global-map [remap switch-to-buffer] #'helm-mini)
```

helm owns `C-x C-f`, `M-x`, and `C-x b`. The ffap setting makes `C-x C-f` on a
repo-root-relative doc path open the file (2026-11-07; check with
`tools/check_helm_file_at_point.sh <.emacs.d>`, 7 ERT cases).

## `preferences.el` — common, byte-identical across 25 of 34 configs

Copy it from Craft's `entrypoint/dotfiles/.emacs.d/preferences.el`. What it sets:

- Look: black background, white foreground; `show-paren-mode`; no tool bar, no menu bar,
  no startup message; face height 180; in a terminal frame, an unspecified background
  ("force transparency for streaming").
- Editing: spaces, never tabs (`indent-tabs-mode nil`); `delete-trailing-whitespace` on
  save; `global-visual-line-mode`; `global-display-line-numbers-mode`; unix line
  endings; no backup files.
- `region-generate-sha1` (an interactive command that copies the SHA-1 of the region).
- eglot for **emacs-lisp only**, with the comment explaining the one-client rule.
- `global-company-mode` with `company-idle-delay 0` and
  `company-minimum-prefix-length 1`.
- `which-key-mode`: after a prefix key (`C-x`, `C-c @`, ...), a pause lists the keys
  that can follow. The package is built into Emacs 31; no config vendors MELPA's copy.

The Python projects' variant also binds `C-c C-SPC` to `company-complete`.

## `install-melpa-packages.el` — invariant shape, variant list

Shape: `(require 'package)`, add the `melpa` archive (`https://melpa.org/packages/`),
`(package-initialize)`, `(setq package-selected-packages '(…))`, then install them. The
list, from the 34-config survey:

- **In every config (34/34):**
  `company flycheck magit markdown-mode projectile which-key yasnippet`.
- **Near-universal (26–33):**
  `material-theme dracula-theme lsp-mode hydra helm-xref org-modern better-defaults helm-lsp lsp-ui`.
  A new config includes these.
- **Common extras (≈11):**
  `yafolding fold-this markdown-preview-mode discover zenburn-theme monokai-theme`.
- **Per language:** `clang-format` (C/C++); `lsp-pyright elpy blacken` (Python);
  `rust-mode`, `go-mode`, `lsp-java`, `lsp-haskell`/`haskell-mode`, `kotlin-mode`,
  `scala-mode`/`lsp-metals`, `swift-mode`, `tuareg`, `racket-mode`, `csharp-mode`,
  `zig-mode`, `nushell-mode`, `smalltalk-mode`, `typescript-mode`, `cmake-mode`,
  `toml-mode` as the language needs.

## Checking a config

- `bash tools/check_helm_file_at_point.sh <path>/.emacs.d` (this repo): the helm
  `C-x C-f` behavior against the config's own vendored helm.
- `bash tools/check_lexical_binding_cookie.sh <repo>` (this repo): every `.emacs.d/*.el`
  outside `elpa/` has the line-1 `lexical-binding` cookie.
- `md5sum <path>/.emacs.d/helm.el` against the canonical (any conforming project's
  copy): it must match byte for byte. Same for `preferences.el` unless the project is a
  documented variant.
- In the container: `make shell`, open a source file (one LSP client attaches, rooted at
  the mount) and a task doc (`C-x C-f` on a `tasks/…` path opens it).

## Conformance snapshot (2026-11-07, updated 2026-11-08) — known drift

Fixing these is `tasks/emacs-contract-conformance.md`.

- **hanoi (`cpp/`, `python/`, `rust/`): the config conforms** since 2026-11-07 (hanoi
  `tasks/archive/2026/11/07/emacs-config-match-geometricalgebra.md`). Its vendored
  `elpa/` trees still predate helm until the maintainer runs
  `make update-emacs-packages` in each folder.
- **The shared `preferences.el` comment says "C/C++ are served by lsp-mode + clangd"**
  in every copy, including the Python, Rust, Go, … ones. The rule it explains, eglot for
  emacs-lisp only, is language-neutral, so the wording should be too.
- **Emacs install not in a `0N-install-emacs.sh` group script:** apue and smalltalk
  install Emacs inline under `USE_EMACS` (they have no `0N-install-*.sh` group scripts
  at all), and billsEmacsConfigs' 20 folders do the same. Craft (`03-install-emacs.sh`)
  and gltron (`03-install-emacs.sh`) were fixed 2026-11-08.
- **No `ELPA_MOUNT` / `update-emacs-packages`:** runClaudeInContainer (the sandbox
  installs its packages differently; `USE_EMACS_CONFIG` flag). smalltalk gained both
  2026-11-08.
- **Whole-`.emacs.d` mount instead of `elpa/` only:** gltron, apue, texExpToPng, and
  billsEmacsConfigs' 20 folders bake no Emacs config, so they mount the whole vendored
  `.emacs.d/` (config edits stay live without `make image`). A documented variant, not
  drift (each repo's 2026-11-08 task records why).
- **Contradictory eglot hook:** geometricalgebra, modelviewprojection,
  multivariate-math, and runClaudeInContainer hook eglot to `python-mode` in
  `preferences.el`, then `init.el` removes that hook. It works, but the contract is
  "eglot for emacs-lisp only", stated once.
- **spimulator's `preferences.el`** has no eglot block at all.
- **Theme:** `material` vs `modus-vivendi` as the active theme (a variant, unless one is
  chosen as the standard).
- **modelviewprojection has no `lexical-binding` cookies yet.** The 2026-12-04 sweep
  (`tasks/archive/2026/12/04/emacs-lexical-binding-cookies-fleet.md`) converted the
  other 13 repositories but could not reach this one: it was not mounted in that
  sandbox. Prepend `;; -*- lexical-binding: t; -*-` to its four `.emacs.d/*.el`, then
  run `tools/check_lexical_binding_cookie.sh` on it.
