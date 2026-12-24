# Container file layout — baked files, mounts, and final runtime paths

**What this is:** the single source of truth for where every file in the client
container comes from — what `client/Dockerfile` bakes, what `client/Makefile` mounts
over it, and where each file ends up at run time. Written for the agent running INSIDE
the container ("where do my files live?") as much as for a human editing the build.
Print it on the host with `make -C client manifest`.

**In the container** it is `~/.config/crush/reference/container-file-layout.md`, through
the mount of `tasks/reference/`, also when the session works on another project.

**Re-sync check:** compare `client/Dockerfile`'s `COPY` lines and the `client/Makefile`
`SHELL_RUN_FLAGS` block against the tables below; a `COPY` or `-v` flag not listed here
means this doc has rotted. Last verified 2026-12-24 against the Crush `v1.0.0` build.

**Origin:** an agent session inside the container was asked how it was built and had to
reverse-engineer this layout from the Dockerfile + Makefile, hitting exactly the
ambiguities the tables below resolve (work record:
`tasks/archive/2026/08/30/document-container-file-layout-and-manifest.md`, with the
session log alongside it).

## Where am I? (orientation for the agent in the container)

- **The project you were pointed at is mounted at `/work`** (`-v $(PROJECT):/work`;
  `PROJECT` defaults to the directory `make shell` ran from). `shell.sh` cd's there at
  launch.
- **Any other repo path you find yourself in came from `EXTRA_PODMAN_FLAGS`** —
  user-supplied, and invisible to these docs and the Makefile conventions. If your cwd
  is not under `/work`, that is why; nothing else about the layout changes.
- Your own config and conventions live under `~/.config/crush/` (=
  `/root/.config/crush/`); the tables below say which of those files are baked and which
  are mounted from the host.

## Baked files (Dockerfile `COPY`, in build order)

| Repo source (under `client/`) | Container path | Shadowed at run time? |
| -- | -- | -- |
| `entrypoint/00-install-minimal.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — (always run at build) |
| `entrypoint/01-install-base.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — (always run at build) |
| `entrypoint/01-install-base-el9.sh` | not in the image: bind-mounted into the two package `RUN`s and the ty `RUN` | — (runs instead of the Fedora scripts on an EL9 `BASE`, reading their package lists; on EL9 it also installs `ty` into `/venv`, which is on `PATH`) |
| `entrypoint/01b-install-binary-tools.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — (shfmt from its upstream binary) |
| `entrypoint/install-lean.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — (Lean 4 via elan, pinned `ELAN_VERSION` / `LEAN_TOOLCHAIN`; offline-copies /vendor/elan when it is mounted) |
| `patches/` | `/patches/` | no |
| `entrypoint/vendor/` (`vendor-crush.sh`, `vendor-lean.sh`, `vendor-go.sh`) | `/usr/local/bin/vendor/` (`chmod +x`) | no |
| `entrypoint/03-build-crush.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — |
| — (built by `03-build-crush.sh`) | `/usr/local/bin/crush` (via `GOBIN`) | no |
| — (`03-build-crush.sh`, only when the base's Go is older than Crush's `go.mod`) | `/usr/local/go` (the pinned `GO_VERSION` tarball) | no |
| `entrypoint/02-install-vendor-tools.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — (run iff `VENDOR_TOOLS=1`) |
| `entrypoint/install-lean.sh` | not in the image: bind-mounted into the `RUN` that executes it (github.com/billsix/runClaudeInContainer `tasks/reference/build-time-bind-mounts-for-install-scripts.md`) | — (Lean 4 via elan; offline-copies /vendor/elan iff `CRUSH_VENDORED=1`, else online) |
| `entrypoint/dotfiles/.extrabashrc` | `/root/.extrabashrc` | no |
| `entrypoint/dotfiles/.vimrc` | `/root/.vimrc` | yes — by the host's `~/.vimrc` when it exists (2026-09-10) |
| `entrypoint/dotfiles/.config/containers/storage.conf` | `/root/.config/containers/storage.conf`, and again as `/etc/containers/storage.conf.d/50-crush-nested.conf` | no (nested podman: native overlay, host image store) |
| `entrypoint/dotfiles/.config/containers/containers.conf` | `/root/.config/containers/containers.conf`, and again as `/etc/containers/containers.conf.d/50-crush-nested.conf` | no (buildah's temp dir on the store volume) |
| `entrypoint/dotfiles/.config/crush/CLAUDE.md` | `/root/.config/crush/CLAUDE.md` | no (always-loaded conventions) |
| `entrypoint/dotfiles/.config/crush/commands/` (14 files) | `/root/.config/crush/commands/` | no (slash commands) |
| `entrypoint/dotfiles/.config/crush/ai-coding-conventions.personal.md` (blank default) | `/root/.config/crush/ai-coding-conventions.personal.md` | **YES — host overlay mounted over it** |
| `entrypoint/dotfiles/.config/crush/stack.md` (starter) | `/root/.config/crush/stack.md` | **YES — host stack mounted over it** (2026-12-11) |
| `entrypoint/dotfiles/.config/crush/ai-coding-conventions.personal.example.md` | `/root/.config/crush/ai-coding-conventions.personal.example.md` | no |
| `entrypoint/crushrc` | `/root/.config/crush/crushrc` | no (model pin, catalog off, file-tool auto-allow) |
| `entrypoint/shell.sh` | `/shell.sh` | **YES — bind-mounted over by `make shell`** |

Build-generated state that is not a `COPY`: the `~/.bashrc` line
`source ~/.extrabashrc`; `/usr/share/containers/mounts.conf` emptied (only when the full
toolchain installed it);
`ENV CRUSH_DISABLE_METRICS=1 DO_NOT_TRACK=1 GOBIN=/usr/local/bin GOFLAGS=-trimpath`.

## Run-time mounts (`SHELL_RUN_FLAGS`, shared by `make shell` and `make shell-exec`)

| Host path | Container path | When |
| -- | -- | -- |
| `client/entrypoint/shell.sh` | `/shell.sh` | always — **overrides the baked copy**, so a `shell.sh` edit is live with no `make image` |
| `$(PROJECT)` (default: dir `make` ran from) | `/work` | always (no `:Z` on purpose — see the SELinux note in `architecture.md`) |
| `~/.tmux.conf` | `/root/.tmux.conf` | only if it exists on the host |
| `~/.gitconfig` | `/root/.gitconfig` | only if it exists on the host |
| `~/.vimrc` | `/root/.vimrc` | only if it exists on the host — shadows the baked `entrypoint/dotfiles/.vimrc` (2026-09-10) |
| `~/.ai-coding-conventions.personal.md` | `/root/.config/crush/ai-coding-conventions.personal.md` | always (`touch`ed blank if absent) — **overrides the baked blank**; note the dotted host name → un-dotted container name |
| `~/.config/crush/stack.md` | `/root/.config/crush/stack.md` | always (created with a starter if absent) — **overrides the baked starter**; the diversion stack, `@`-imported by the conventions `CLAUDE.md` (2026-12-11) |
| `tasks/reference/` of this repository | `/root/.config/crush/reference` | always, writable: the reference documents and the tools beside them, one copy, live without `make image` (2026-12-24) |
| `EXTRA_PODMAN_FLAGS` | user-chosen | user-supplied; no doc covers these paths |
| `$(MUSE_SOCK_DIR)` (default `~/.cache/runcrush-muse-sockets`; the launchers pass a per-run `mktemp -d`) | `/run/muse` | only under `LOCALHOST_ONLY=1` — the SSH-forwarded model unix sockets (`808x.sock`) that `shell.sh`'s socat bridge re-exposes as `127.0.0.1:808x`; carries `:Z` (harmless on a throwaway dir). See `client-network-modes-and-launchers.md` |
| `$(GEMINI_API_KEY_FILE)` (default `~/.config/runcrush/gemini-api-key`) | `/run/gemini/api-key` (read-only) | only when the host file exists and `LOCALHOST_ONLY=0`; the crushrc then registers Gemini 4 Carbon and Crush reads the key at request time |
| a per-session `mktemp -d` under `NESTED_PODMAN_STORE_BASE` (default `~/.cache/crush-nested.XXXXXX`) | `/var/lib/containers` | only under `NESTED_PODMAN=1` with the default `NESTED_PODMAN_STORE=dir` (`:z`; removed on exit) |
| `NESTED_PODMAN_HOST_IMAGESTORE` (default the host's `~/.local/share/containers/storage`) | `/var/lib/shared-images` (read-only) | only under `NESTED_PODMAN=1`, when the path exists |

Non-mount run flags that also shape the environment: `--network=host` (`NET_FLAGS`;
`--network=none` under `LOCALHOST_ONLY=1`, plus `-e LOCALHOST_ONLY -e MUSE_SOCK_DIR`),
`--security-opt label=disable` (`SELINUX_OPT`), `-e NESTED_PODMAN=0|1`, and under
`NESTED_PODMAN=1` the device/cap flags plus the inner image store at
`/var/lib/containers` (a per-session host disk dir by default, a tmpfs under
`NESTED_PODMAN_STORE=tmpfs`) and the host image store read-only at
`/var/lib/shared-images` — see `nested-podman-design.md`.

## What is never mounted: push credentials

No push credential reaches the client container: no ssh-agent socket (`SSH_AUTH_SOCK`,
gpg-agent's `S.gpg-agent.ssh` included), no SSH private key, no `~/.ssh`, no deploy key
or push token. The maintainer pushes from the host; an agent never does (William
Emerison Six <billsix@gmail.com>, 2026-12-14). None of the mounts above carries one, and
two guards stop one arriving through the `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS`
passthrough:

- `client/Makefile`'s `NO_PUSH_CREDENTIALS`, the first recipe line of `shell` and
  `shell-exec`, refuses flags that name an ssh-agent socket (`SSH_AUTH_SOCK`,
  `ssh-agent`, `/agent.`, `S.gpg-agent.ssh`, `keyring/ssh`, `gcr/ssh`, or the host's own
  `$SSH_AUTH_SOCK` value), the host's whole `$XDG_RUNTIME_DIR`, or anything under
  `.ssh`;
- `client/entrypoint/shell.sh` exits 1 before any setup when `SSH_AUTH_SOCK` is set, an
  ssh or gpg agent's socket is in a runtime directory, or a file under `~/.ssh` holds a
  private key.

The launchers' own `ssh` (the model tunnel) runs on the Linux host and never reaches the
container (the repo's `tasks/reference/client-network-modes-and-launchers.md`). The rule
and its reasons: github.com/billsix/runClaudeInContainer
`tasks/reference/git-workflow-conventions.md` ("Pushing is mine").

**Nor are signing keys:** the host `~/.gnupg` is not mounted (it was until 2026-12-14).
`NO_SIGNING_KEYS` and `shell.sh` refuse `~/.gnupg`, a gpg-agent socket or GPG private
keys under `~/.gnupg`, because agents commit unsigned.

## Reference documents: one copy, mounted

`tasks/reference/` is the only folder of reference documents in this repository. Nothing
of it is baked: the image has no `~/.config/crush/reference/` of its own, so a container
started without this repository's Makefile has none. Until 2026-12-24 a second copy
under `client/entrypoint/dotfiles/` was baked, and the two drifted apart
(`tasks/archive/2026/12/24/one-copy-of-each-reference-doc.md`).

**Which path to cite:** `~/.config/crush/reference/…` in what a session reads from any
project (the delivered `CLAUDE.md`, the commands, the shared documents);
`tasks/reference/…` elsewhere in this repository.

Many of the documents and tools are also in github.com/billsix/runClaudeInContainer,
whose file is the canonical one: edit there, then copy here. A few differ on purpose
(`diversion-stack-and-scope.md`, `sandbox-capability-map.md`,
`shell-and-gate-scripts.md`), and say so at the top.

## Notes

- `make -C client manifest` prints this doc. Static on purpose — it `cat`s the repo copy
  rather than generating from the Makefile/Dockerfile (decision: William Emerison Six
  <billsix@gmail.com>, 2026-08-30 — start static, add dynamic generation only if drift
  becomes a real problem).
- `server/` is native macOS, not containerized, and is deliberately out of scope here
  (decision: William Emerison Six <billsix@gmail.com>, 2026-08-30).
- The `CRUSH_AT_IMPORT` patch is what makes the baked `CLAUDE.md`'s `@`-import of the
  personal overlay work; `crushrc` registers that `CLAUDE.md` as a
  `global-context-path`.
