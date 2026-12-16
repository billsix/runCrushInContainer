# Crush capabilities vs Claude Code — what ports, what doesn't

**Reference document** — a verified map of Crush's extensibility/context features, so
the runClaudeInContainer→runCrushInContainer convention port can target real mechanisms
instead of guesses. Not a task; update in place. Companion to
`tasks/port-runclaude-conventions-systems.md` (the ordered plan built on this). Last
updated 2026-08-19 by William Emerison Six <billsix@gmail.com>.

## Version banner + re-sync check

Pinned to **Crush `v1.0.0`** (commit `4ffa23c`, 2026-12-10) — the tag the client image
builds (`client/Makefile` `CRUSH_TAG`). The doc was written from v0.89.0's source
(commit `ba531a4`, 2026-08-12) and re-checked at v1.0.0 on 2026-12-15: the claims below
hold there except where "v1.0.0:" says otherwise. Every `file:line` is v0.89.0's; search
by symbol at v1.0.0. Crush is young and moving fast, so a version bump can be a
structural refactor, not line drift.

**Re-sync:** if `client/Makefile`'s `CRUSH_TAG` no longer reads `v1.0.0`, re-clone that
tag and re-verify the claims here before trusting them — treat "ABSENT" verdicts as
version-specific (several absent features are on Crush's in-repo `docs/*/FUTURE.md`
roadmap).

## The three findings that shape the whole port

1. **Crush DOES auto-load a conventions file** — `CLAUDE.md`, `AGENTS.md`, `CRUSH.md`
   (and `.local`/case variants, plus Cursor/Copilot/Gemini files) are read from the
   working directory and spliced into the system prompt. So the runClaudeInContainer
   conventions body has a real home. **But discovery is cwd-only for instruction files —
   no walk up to the git root** (config files *do* walk up; instruction files don't).
   `internal/config/config.go:28` (`defaultContextPaths`),
   `internal/agent/prompt/prompt.go:110` (`processContextPath`,
   `SmartJoin(WorkingDir(), p)`).
2. **Crush has NO recursive `@`-import.** A `@path` written inside a loaded `CLAUDE.md`/
   `AGENTS.md`/`CRUSH.md` is passed to the model as **literal text** — `processFile` is
   just `os.ReadFile` with no scanning (`prompt.go:99`). This breaks
   runClaudeInContainer's entire delivery mechanism, which `@`-imports the 5 reference
   docs + the personal overlay into every session. **The replacement:** register each
   file as its own **global context path** (below), which Crush loads and splices
   natively — cleaner than `@`-import, just more explicit. **Update (2026-08-20):** this
   repo also carries a **local patch** that adds recursive `@`-import to Crush itself
   (`client/patches/crush-at-import.patch`, applied at image build when
   `CRUSH_AT_IMPORT=1`), so under the patched image a `@path` on its own line *is*
   spliced — see `tasks/archive/2026/08/21/patch-crush-for-at-imports.md`. This finding
   describes **stock** v0.89.0; global-context-path stays the zero-maintenance fallback.
   **Update (2026-08-27, revised 2026-08-29):** a second local patch,
   `client/patches/crush-no-update-check.patch`, removes the unconditional startup
   update check (`go app.checkForUpdates(ctx)`, `internal/app/app.go` → GET
   `api.github.com/.../releases/latest`). It is one of **twenty** build-time patches,
   each behind a defaulted flag (`PATCH_OUT_UPDATE_CHECK ?= 1` for this one) — see the
   egress patch/flag system in `architecture.md` and the decisions in
   `dependency-network-audit.md`. Every build clones (or copies the vendored tree) +
   builds from source; `go install …@tag` is no longer used. Telemetry to
   `data.charm.land` is disabled separately via env
   (`CRUSH_DISABLE_METRICS`/`DO_NOT_TRACK`) + `option metrics false`. See
   `tasks/disable-crush-telemetry.md`.
3. **Custom commands exist and port**, but the file format differs: the **entire `.md`
   file is the prompt body** (no YAML frontmatter parsing — `loadCommand` at
   `commands.go:174` reads the whole file as `Content`; the filename is the command
   name), and arguments are any `$UPPERCASE` token, each auto-becoming a **required**
   arg Crush prompts for in a dialog (`extractArgNames`, regex `\$([A-Z][A-Z0-9_]*)`,
   `commands.go:18,190`). No `$ARGUMENTS` catch-all.

## Context / instruction files

- **Auto-loaded filenames** (`config.go:28-45`): `.github/copilot-instructions.md`,
  `.cursorrules`, `.cursor/rules/` (dir, walked recursively), `CLAUDE.md`,
  `CLAUDE.local.md`, `GEMINI.md`/`gemini.md`, `crush.md`/`Crush.md`/`CRUSH.md`
  (+`.local`), `AGENTS.md`/`agents.md`/ `Agents.md`. `crush init` writes `AGENTS.md` by
  default (`option initialize-as`, `config.go:25,332`).
- **Add more project context files:** `option context-path <p>` (crushrc) /
  `context_paths` (JSON). User paths are **appended to** the defaults, not replacing
  them (`load.go:593`). `option reset context-path` clears.
- **Global (per-user) context — the `@`-import replacement:**
  `option global-context-path <p>` / `global_context_paths` (`config.go:316`). Defaults
  to `~/.config/crush/CRUSH.md` and `~/.config/AGENTS.md` (`load.go:546-552`); it's an
  **extendable list of absolute paths**, each loaded and spliced. Point entries at the
  reference docs + personal overlay to make them always-in-context.
- Path values expand `~` and `$VAR` (`prompt.go:139`).

## Custom commands (the slash-command analogue)

- **Load dirs** (`commands.go:121-136`): `~/.config/crush/commands/` and
  `~/.crush/commands/` (both `user:` prefix), and `<data-dir>/commands/` (default
  `.crush/commands`, `project:` prefix). `.md` only, walked recursively; nested dirs →
  `:`-joined IDs.
- **Format:** whole file = prompt body; filename = name; `$UPPERCASE` tokens = required
  prompted args (no frontmatter, no `$ARGUMENTS`). Porting a Claude command = drop its
  YAML frontmatter and rename `$ARGUMENTS` → a named token like `$SLUG`.
- MCP-server prompts and user-invocable skills also surface in the command palette
  (`commands.go:64,89`).

## Config system

- **`crushrc` is the modern format; `crush.json` is deprecated** (confirmed:
  `docs/config/README.md:66-69`, `569-573`). `crushrc` is an executable **Bash** script
  run through the embedded `mvdan.cc/sh` interpreter, exposing builtins: `provider`,
  `model`, `mcp`, `lsp`, `hook`, `permissions`, `option`.
- **Discovery/precedence** (`load.go:915-948`): global `/etc/crush/crush.json`,
  `~/.config/crush/{crushrc,crush.json}`, machine-state JSON
  `~/.local/share/crush/crush.json` (never executed); project configs found by walking
  **up from cwd to the git-worktree root**. Per-dir name priority
  `.crushrc > crushrc > .crush.json > crush.json`; project overrides global; crushrc
  overrides JSON.
- Env expansion: native in crushrc (Bash); selected string fields expanded in JSON.
  `$CRUSH_VERSION` exposed for version-gating.
- Per-project data dir `.crush/` holds `crush.db` (SQLite) and machine state.
- **The crushrc is executed Bash — treat edits as code (2026-09-10).** A broken crushrc
  means Crush refuses to start (`Failed to load config … unknown flag …`), and each
  `lsp add` flag takes ONE value per occurrence (`--filetypes a --filetypes b`, never
  `--filetypes a b` — see `crush-lsp-integration.md` §4). Cheap gate before a
  `make image`: build the vendored tree
  (`cd client/vendor/crush && GOPROXY=off go build -mod=vendor -o /tmp/crush .`) and run
  `crush models` with the edited file at `$HOME/.config/crush/crushrc` — a parse error
  shows there. Origin:
  `tasks/archive/2026/09/22/crushrc-startup-failure-and-model-preselect.md`.

## Other features (relevant to the port)

- **Hooks — SUPPORTED, Claude-Code-compatible.** Only `PreToolUse` fired in v0.89.0;
  **v1.0.0:** `PreToolUse`, `PostToolUse`, `PostToolUseFailure` and `SessionStart`
  (startup and resume, `internal/app/hooks.go`).
  `hook add PreToolUse --matcher … --command …` in crushrc; exit-code + JSON-envelope
  contract; `docs/hooks/README.md`, `internal/hooks`, `internal/agent/hooked_tool.go`.
  Only top-level agent tool calls are hooked, not sub-agents'.
- **Skills — SUPPORTED, interoperates with Claude Code.** Project skills auto-discovered
  from `.agents/skills`, `.crush/skills`, `.claude/skills`, `.cursor/skills` (cwd + git
  root); global from `~/.config/crush/skills`, `~/.claude/skills`, etc.
  (`load.go:1338-1372`).
- **Permissions — SUPPORTED:** `permissions allow/deny <tool>`, interactive ask default,
  `--yolo`/`-y` skip-all, per-session auto-approve. (Verified from source 2026-08-22:)
  `allow` **accumulates + dedups** across lines and skips the prompt for the listed
  tools; `deny` writes `options.disabled_tools`, which **hides** the tool from the agent
  entirely (not merely prompts). The tool names come from the registry
  **`internal/config` `allToolNames`** (35 tools at v1.0.0, checked 2026-12-15 — file:
  `view edit multiedit write ls glob grep`; network:
  `fetch agentic_fetch download sourcegraph`; MCP:
  `list_mcp_resources read_mcp_resource`; sub-agents:
  `agent agent_dispatch agent_send agent_status agent_stop`; LSP:
  `lsp_diagnostics lsp_references lsp_restart lsp_symbols lsp_definition lsp_call_hierarchy lsp_rename lsp_replace_symbol`;
  plus
  `bash terminal crush_info crush_logs job_output job_kill job_list question todos`). A
  PreToolUse hook can override per-call: stdout `{"decision":"allow"}` skips the prompt,
  `"deny"` blocks, `"none"`/omit falls through to the normal prompt; the command is in
  `$CRUSH_TOOL_INPUT_COMMAND`.
  - **Modes and command lists (v1.0.0, read from source 2026-12-16).**
    `option default-mode normal|yolo|sysadmin|plan` (`options.default_mode`): `yolo`
    never prompts and refuses dangerous commands; `sysadmin` never prompts and refuses
    nothing; `-y`, `-yy` and `--normal` outrank it, and `crush run` ignores it.
    `permissions safe "<exact line>"` skips the prompt for that exact command;
    `permissions block <name>` adds to the dangerous list (`defaultBlockedCommands`,
    `internal/agent/tools/bash.go`: network tools, `sudo`, package managers, system
    tools), and `permissions unblock <name>` removes from it, defaults included. Both
    match a command **name** only; subcommand rules (`dnf install`, `go install`,
    `npm install -g`, …) are built into `blockFuncs` and no setting lifts them.
  - **Why v1.0.0 prompts more than v0.89.0.** v0.89.0 skipped the prompt for any shell
    command that *began with* an entry of its safe list (`ls`, `git diff`, …), so
    `ls -la` or `git log --oneline` ran unasked. v1.0.0 (`internal/agent/tools/safe.go`)
    matches exact argument tokens, restricts flags per entry, requires every command in
    a pipeline to be safe, and drops `env`, `kill`, `set` and others from the list; and
    16 of its 35 tools are new and were in no allow list. runCrush's answer is
    `default-mode yolo` (`architecture.md`, "Permissions").
- **MCP — SUPPORTED:** stdio/sse/http transports, per-server tool allow/deny, OAuth for
  http.
- **LSP — SUPPORTED, first-class:** `lsp add …`, `option auto-lsp`, LSP-backed edit/view
  tools. The baked crushrc declares six dnf-installed servers (python/go/c/rust/sh/glsl)
  explicitly — see `crush-lsp-integration.md` §4 for which capability each offers.
- **Sessions — SUPPORTED:** SQLite `crush.db`; `--continue`/`-C`, `--session`/`-s`;
  `option auto-summarize` for compaction.
- **Context window & compaction:** the effective context is
  `min(server -c, model context_window)`. Crush auto-summarizes when the remaining
  budget drops below **~20% of `context_window`** (a flat 20k buffer if `> 200k`);
  `context_window == 0` (unknown) **skips** compaction entirely
  (`internal/agent/agent.go:1038-1053`). For a `llamacpp` provider the enricher sets
  `context_window` from the server's `n_ctx` (`internal/discover/llamacpp.go`); pin it
  explicitly with `model add … --context-window N`. `option auto-summarize false`
  disables compaction. Read the server's live window from `/v1/models` `meta.n_ctx` /
  `n_ctx_train`. Full write-up: `tasks/archive/2026/08/20/context-window-sizing.md`.
- **Ignore files — SUPPORTED:** `.gitignore` + `.crushignore` (per-dir) +
  `~/.config/crush/ignore`.
- **Model switching — SUPPORTED:** `large`/`small` slots, `model add`, `provider add`.

## Provider & model selection — the built-in catalog and how to suppress it

Crush ships an embedded **Catwalk provider catalog** (OpenAI/Anthropic/… — *hundreds* of
models) that it merges in by default and offers in the model picker. The list is built
by `config.Providers(cfg)` (`internal/config/provider.go:170`), which returns the
catalog UNLESS **`disable_default_providers`** is set (`provider.go:175,186`
short-circuit to custom-only). Two behaviors that surprise you:

- **The picker/onboarding shows the catalog when no usable provider is configured.**
  `IsConfigured()` = ≥1 enabled provider (`config.go:720`); if false, Crush enters
  onboarding and lists the catalog (`internal/ui/model/ui.go:491`).
- **A custom provider (e.g. `llamacpp`) with no explicit models auto-triggers
  discovery** at load (`GET /v1/models`, 3-second timeout, `load.go:382-475`); if
  discovery fails (endpoint down / airgapped) the provider is **deleted**
  (`load.go:471`), leaving zero providers → onboarding → the catalog appears. This is
  why an offline `crushrc` that relied on discovery showed ~15-20 models.

**To offer only local models** (crushrc): `option default-providers false` (inverted →
sets `disable_default_providers`, `options.go:191`) **plus** an explicit
`model add <provider>/<id>` per provider so each survives without discovery.
runCrushInContainer's baked `crushrc` does exactly this for its local providers (since
2026-09-20 it **autodiscovers** the live ones across the fixed model ports
`8080`–`8086`, registering only those answering — default the US set; the models dialog
`ctrl+l` — also `ctrl+m`, `keys.go:89` — switches). Verified `crush models` drops from
**1532** to just the local ones. Full history:
`tasks/archive/2026/08/20/suppress-embedded-provider-catalog.md`; the model set + gate:
`tasks/reference/model-registry-country-gate-and-checksums.md`.

### Which model is active at startup, and what a `ctrl+l` switch does (verified v0.89.0, 2026-09-10)

Four facts a two-pinned-provider setup runs into (all read from the vendored tag):

- **No startup probe, no startup picker.** A pinned model is never health-checked; the
  onboarding picker appears only when `IsConfigured()` is false, i.e. **zero** enabled
  providers (`config.go:720`, `ui.go:491`). With providers configured Crush silently
  starts on whatever `models.large` resolves to, and a wrong choice surfaces only as
  `connection refused` on the first message. That is why the baked crushrc probes
  `127.0.0.1:8080`–`8086` itself at load (`curl -sf -m 2 …/v1/models`), registers each
  one that answers and preselects the first — legal because the crushrc runs through the
  same shell interpreter as the bash tool (`internal/shellconfig/load.go`: `$(cmd)` and
  external commands work, 30 s `loadTimeout`).
- **Mid-session switching is supported.** `ctrl+l` → `handleSelectModel` (`ui.go:2241`)
  refuses only while the agent is busy ("Agent is busy, please wait…"); otherwise it
  persists the choice and refreshes the agents in place — no restart.
- **A `ctrl+l` choice outranks the crushrc's `model large`.** The switch is written with
  `UpdatePreferredModel(ScopeGlobal, …)` to `~/.local/share/crush/crush.json`
  (`store.go:94,518`), and `lookupConfigs` (`load.go:917-947`) merges files in the order
  system → `~/.config/crush/crush.json` → `crushrc` → **that data-dir JSON** → project
  configs, later winning. In the client that data path is on the ephemeral `--rm`
  overlay, so a manual switch sticks for the life of one container and the crushrc probe
  decides again at the next `make shell`.
- **Everything else stays off.** `option default-providers false` still suppresses the
  catalog, and the `PATCH_OUT_<X>` patches remove or guard Google/Vertex, Bedrock,
  Azure, OpenRouter, Vercel, Hyper and Copilot at build time, so the dialog lists
  exactly the two loopback providers.

## What Crush does NOT have (so the port must drop or rework these)

- **Recursive `@`-import** — see finding 2. Use `global-context-path` instead.
- **User-defined named sub-agents** — only two hardcoded agents (`coder`, `task`); no
  `.claude/agents/*.md` analogue (`config.go:847-871`; `Agents` map is `json:"-"`).
  Sub-agent *delegation* exists (the `agent` tool); custom named agents don't.
  **v1.0.0:** still only `coder` and `task`, but delegation grew `agent_dispatch`,
  `agent_send`, `agent_status` and `agent_stop` (background sub-agents).
- **Cross-session "memory"** — no auto-memory / persistent-notes feature (only an
  in-session TODO tool + session resume). runClaudeInContainer's `~/.claude/.../memory/`
  has no analogue — and it was never wanted for Crush anyway. **v1.0.0:** an opt-in
  per-session memory, `option compaction observe-memory true` (default off), distills
  each turn into a ledger kept beside checkpoints so decisions survive compaction. Still
  per-session, not cross-session.
- **Output styles** — none. Themes were a placeholder in v0.89.0; **v1.0.0** has real
  themes (a theme picker and editor, `internal/ui/dialog/theme*.go`), but nothing like
  Claude Code's output styles.
- **Instruction-file hierarchy walk** — cwd-only; a conventions file must sit at the
  working dir Crush is launched in (or be registered as a global context path).

## Confidence

Every verdict above was code-verified against v0.89.0 and re-checked at v1.0.0
(2026-12-15: context-file names and cwd-only discovery, `processFile`, command dirs,
hook events, agents, memory, themes, the `ctrl+l` binding). Findings 1–3 and the
global-context-path mechanism were independently re-checked at the source
(`config.go:28`, `prompt.go:99`, `commands.go:174`, `load.go:548`) before this doc was
written, because the whole port plan rests on them. Not done: a diff against `main`
(shallow tag clone only) — so "ABSENT" is a v0.89.0 statement, not a permanent one.
