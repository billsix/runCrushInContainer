# Dev containers: let Zed (and other editors) open the template's projects in their image

**Status:** proposed — research done; the maintainer read it on 2026-12-15 and deferred
the decisions and the work (William Emerison Six <billsix@gmail.com>)

**Priority:** 7

**Difficulty:** 5

**Created:** 2026-12-15 (William Emerison Six <billsix@gmail.com>)

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/dev-containers-and-zed.md`, the canonical copy; decisions are recorded there
first and copied here.

## BLUF

The maintainer asked whether the template's Dockerfiles are development Dockerfiles,
what dev containers are, and how every template project could open in an external editor
such as Zed while keeping the Makefile contract. The research is done and below. In
short:

- The images are development-environment images.
- `.devcontainer/devcontainer.json` is the standard way to declare one, and Zed reads it
  (stable since Zed v0.218, January 2026).
- The template can adopt it as an optional file that points at the image `make image`
  builds, without renaming or restructuring anything.

Done means the maintainer has decided the Open questions, the decisions are written into
the shared docs and the template spec, and one pilot project opens in Zed on the
maintainer's host.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-15):** "study my
  dotfiles runClaude runCrush code, everything in those repos, and tell me, are my
  dockerfiles development dockerfiles? And study online, what are dev containers?
  although I use embedded emacs, how could I get all of my projects with my template to
  use dev containers, and connect an external editor like zed? … I asumme that when most
  people see "Dockerfile" they think production application, am I correct? should I
  change my Dockerfile Makefile contract, and build a make target or something for
  development from zed?" The follow-on work, once decided, updates runClaudeInContainer,
  runCrushInContainer, and in github.com/billsix/dotfiles the personal overlay and the
  template spec.
- **The template spec:** github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md`, mounted into the sandboxes next to the
  personal overlay. It calls each project "a Fedora-45 + Podman, ephemeral-container dev
  environment".
- **Shell targets:** `tasks/reference/shell-exec-and-container-template.md` describes
  the `shell`/`shell-exec` pair.
- **Editor contract:** `tasks/reference/emacs-container-contract.md` covers the Emacs
  that runs inside each image.
- **No dev container config yet:** no project under the maintainer's mounts has a
  `.devcontainer/` or `devcontainer.json` (searched 2026-12-15).
- **Zed packaging:** Fedora 45 does not package Zed (`dnf repoquery zed zed-editor`
  finds nothing). `nodejs` 22 is packaged.

## Findings

### Are the template's Dockerfiles development Dockerfiles?

Yes. Each image is a workstation for one project, not a runtime for a deployed service:

- It installs the toolchain, the gates (ruff, ty, clang-format, mdformat), tmux, an
  optional Emacs with its language servers (`USE_EMACS`), and optional X11/Wayland and
  GL libraries (`USE_X_WINDOWS`, `USE_GRAPHICS`).
- It runs as root and has no `CMD` that serves anything.
- `make shell` bind-mounts the live tree and reinstalls the project's own source
  editable or rebuilds it offline, so host edits show up without a rebuild. This is the
  "Self-contained images + live source" section of the template spec.
- Some images also build and test the project at image-build time (spimulator, Craft),
  and modelviewprojection bakes its source so a pulled image runs standalone. Those are
  still development images that also build. None is a lean runtime image: they keep the
  compilers, run as root and carry the editor.

### Do most people read "Dockerfile" as a production image?

Mostly, yes. This is a judgment from the sources, not a measurement:

- Docker's own guides teach the Dockerfile as the way to package an application, and its
  multi-stage guide treats the final stage as the slim image that ships. A development
  environment there is an extra stage selected with `--target`.
- Separate files such as `Dockerfile.dev` are a third-party convention, not Docker's.
- The convention readers recognise for "this is the development environment" is a
  `.devcontainer/` directory. Its `devcontainer.json` often points at a Dockerfile, and
  the spec allows that Dockerfile to live anywhere, including the repository root.

So a reader seeing only a root `Dockerfile` will probably expect it to build the
product. One header comment in the Dockerfile and one line in the README remove that
guess. A `.devcontainer/devcontainer.json` would also state it in the form tools read.

### What dev containers are

The Development Container Specification (containers.dev) is an open spec with a
reference CLI, `@devcontainers/cli`. The CLI is Node-based and MIT-licensed; its
commands include `up`, `build`, `exec` and `stop`. VS Code, GitHub Codespaces, Zed and
others implement it. A project describes its container in
`.devcontainer/devcontainer.json`.

| Property | What it does |
| -- | -- |
| `image` | Use an existing image. |
| `build.dockerfile`, `build.context` | Build from a Dockerfile; both paths are relative to the json file. |
| `build.args`, `build.target` | Build arguments and the build target. |
| `runArgs` | Extra arguments for the container `run`. |
| `mounts` | Extra mounts, in `--mount` syntax. |
| `workspaceMount`, `workspaceFolder` | Where the source tree is mounted and where tools open. |
| `containerEnv` | Environment for the whole container. |
| `remoteEnv` | Environment for the tool's processes only. |
| `remoteUser`, `containerUser` | Which user the tool runs as, and which user the container runs as. |
| `updateRemoteUserUID` | Remaps a non-root user to the host UID on Linux. |
| `forwardPorts`, `appPort` | Publish ports. |
| `features` | Install add-on bundles from a registry. |
| `customizations.<tool>` | Per-editor settings. |

Lifecycle commands:

- `initializeCommand` runs **on the host**, on every create and start.
- `onCreateCommand`, `updateContentCommand` and `postCreateCommand` run inside on first
  creation.
- `postStartCommand` runs on every start, and `postAttachCommand` on every attach.
- `${localEnv:VAR}` reads the host environment in any value.

Two defaults matter for this template:

- **`overrideCommand` defaults to `true` for an image or Dockerfile.** The tool replaces
  the image's entrypoint with `/bin/sh -c "while sleep 1000; do :; done"`, so
  `entrypoint.sh`/`shell.sh` setup does not run unless a lifecycle command runs it.
- **The container persists.** `shutdownAction` defaults to `stopContainer`, and the
  container is reused on the next open, unlike the template's `podman run --rm`.

### How Zed uses them

- **Opening a project:** Zed (v0.218 and later, stable on 2026-01-07) offers "Open in
  Container" when a project has `.devcontainer/devcontainer.json`. The same option is
  under "Project: Open Remote" → "Connect Dev Container".
- **What Zed runs:** it calls the dev container CLI's `devcontainer up`. It then starts
  its headless remote server inside the container over a `docker exec` transport, the
  same two-process model as its SSH remote development. Language servers, tasks and the
  terminal run in the container; the UI runs on the host.
- **Podman:** Docker or Podman must be on `PATH`. For Podman, set `"use_podman": true`
  in Zed's `settings.json`.
- **Ports:** Zed honours `appPort`, not `forwardPorts`.
- **Extensions:** `customizations.zed.extensions` names Zed extensions to load. Zed's
  January blog post said this was not yet possible, while the current docs document it.
- **Rebuilds:** Zed does not rebuild when `devcontainer.json` changes. Remove the
  container and reopen.
- **The CLI on the host:** Zed's source reports "devcontainer CLI not found on path" and
  falls back to a copy under `node_modules`. Whether the maintainer must
  `npm install -g @devcontainers/cli` on the host is not settled by the docs; the pilot
  answers it.
- **No arbitrary containers:** Zed has no documented way to attach to a container that
  was not started from a `devcontainer.json`, so it cannot attach to a running
  `make shell` container.

### How the template maps onto devcontainer.json

A sketch for a Python project with `REPO_MOUNT = /methodfinder`:

```jsonc
{
  "name": "methodfinder",
  // Use the image `make image` builds, so the Makefile stays the one place
  // that knows the build args and feature flags.
  "image": "localhost/methodfinder",
  "initializeCommand": "podman image exists localhost/methodfinder || make image",
  "workspaceMount": "source=${localWorkspaceFolder},target=/methodfinder,type=bind",
  "workspaceFolder": "/methodfinder",
  // The setup shell.sh does for `make shell` (editable install), then exit.
  "postStartCommand": "bash /methodfinder/entrypoint/shell.sh -c true",
  "mounts": ["source=${localEnv:HOME}/.gitconfig,target=/root/.gitconfig,type=bind,readonly"],
  "appPort": ["127.0.0.1:8888:8888"]
}
```

What carries over, and the frictions:

- **The single source of truth stays the Makefile.** Pointing `image` at the
  Makefile-built image, with `initializeCommand` building it when it is missing, avoids
  a second build path with its own tags and flag defaults. With `build.dockerfile`
  instead, the build args would have to be repeated in `build.args`, and the CLI builds
  its own image tag.
- **Setup:** `overrideCommand` replaces the entrypoint, so `postStartCommand` runs
  `shell.sh`'s setup. `shell.sh` already ends `exec bash "$@"`, so `-c true` runs the
  setup and exits.
- **Mounts duplicate `FILES_TO_MOUNT`.** The workspace, `.gitconfig`, the tmux config
  and the Emacs `elpa/` mount are listed again in json, which is a drift risk. A
  `make devcontainer` target that writes the file from the Makefile's own variables
  would remove it.
- **SELinux and Podman (unverified):**
  - The workspace mount needs a relabel on an enforcing host. `--mount` takes
    `relabel=private` under Podman, or `runArgs` can carry
    `--security-opt label=disable`.
  - Rootless Podman maps container root to the host user, so `remoteUser` stays root
    (the default) and new files are owned by the maintainer, as with `make shell` today.
    `updateRemoteUserUID` applies only to a non-root user.
  - The devcontainer CLI has Podman-specific code paths but documents no Podman example.
    An attempt to run `devcontainer up` under nested Podman in the sandbox on 2026-12-15
    was blocked by the sandbox's permission check, so all of this is still to be checked
    on the pilot.
- **GUI targets:** `runArgs` can carry the same X11/Wayland flags as `make shell`
  (`-e WAYLAND_DISPLAY=${localEnv:WAYLAND_DISPLAY}`, the socket mount). A dev container
  is for editing, though; the GUI `make` targets keep working as they are.
- **Ports:** `appPort` with `127.0.0.1:` keeps the loopback-only rule. Zed ignores
  `forwardPorts`.
- **Persistence:** the container lives across sessions, unlike `--rm`. A stale container
  must be removed after an image rebuild or a json change.
- **Offline:** Zed downloads its remote server into the container, and by default its
  language servers too, on first connect. The image itself stays self-contained, but
  editing in Zed needs the network the first time. Zed can be pointed at a language
  server already in the image (its `lsp.<server>.binary.path` setting, for example the
  pinned basedpyright or clangd). Whether that covers every language is unverified.
- **Format on exit:** the shell's `exit` hook that runs `format.sh` has no equivalent in
  Zed. Zed formats on save with the same ruff or clang-format, found in the container.
  The gates (`make format`, `make type-check`, CI) do not change.
- **Emacs is unaffected.** It keeps running inside the image through `make shell`. Emacs
  29+ TRAMP can also open files in a running container (`/podman:<container>:/path`),
  which is unverified here and not needed.

### The other ways to get Zed onto a container

| Option | How it works | Verdict |
| -- | -- | -- |
| A. `devcontainer.json` (above) | Zed's native path; also serves VS Code and Codespaces | recommended |
| B. `make zed`: run Zed inside the image, like Emacs, with Wayland passthrough | no spec friction, but Zed is not in Fedora, so an optional install script with Zed's tarball and a GPU (`/dev/dri`) passthrough for its renderer | possible fallback |
| C. Zed's SSH remote development into an sshd in the container | needs sshd and authorized keys plumbed into every container | rejected: credential plumbing the no-keys-in-containers rule (2026-12-14) avoids |

### Should the Dockerfile/Makefile contract change?

The recommendation is an additive change:

- **Keep the names.** `Dockerfile` stays, so `podman build` and the Makefile are
  unchanged.
- **Label it.** One header comment and one README line say it builds the project's
  development environment, not a deployable image.
- **Add an optional file.** `.devcontainer/devcontainer.json` becomes an optional tier
  that reuses the Makefile-built image, ideally generated by a `make devcontainer`
  target so the mounts cannot drift.
- **Keep everything else.** No rename to `Containerfile`/`Dockerfile.dev`, no
  multi-stage split, no change to `shell`, `shell-exec` or the gates.

## Plan (after the decisions)

1. Pilot in github.com/billsix/methodfinder, the smallest template project: write its
   `devcontainer.json` (or the `make devcontainer` generator), open it in Zed on the
   maintainer's host with `use_podman`, and record what worked. In particular: the
   SELinux relabel, whether the devcontainer CLI is needed on the host, and Zed's
   language servers offline.
2. Write the result into runClaudeInContainer `tasks/reference/dev-containers.md`; here,
   bake a byte-identical copy into `client/entrypoint/dotfiles/.config/crush/reference/`
   and add its row to both copies of `container-file-layout.md`.
3. Add the optional tier and its conformance line to the template spec, and a pointer to
   the personal overlay's "My project layout" section, both in
   github.com/billsix/dotfiles.
4. Roll out to the other template projects only if the maintainer asks (a fleet task per
   repo, as with `shell-exec`).

## Open questions

1. Adopt `.devcontainer/devcontainer.json` as an optional tier of the template?
   Recommended: yes.
2. Should the dev container use the image `make image` builds (`image` plus an
   `initializeCommand` that builds it when missing) rather than building its own from
   `build.dockerfile`? Recommended: yes, so the Makefile stays the one place that knows
   the build args.
3. Should a `make devcontainer` target generate `devcontainer.json` from the Makefile's
   variables, rather than each project carrying a hand-written copy? Recommended:
   generate.
4. Is methodfinder the right pilot (it needs a Zed session on your host, which the
   sandbox cannot run)? Recommended: yes.
5. Should every template Dockerfile get a header comment saying it builds a development
   environment? Recommended: yes; it is one line per project.

## Sources

- Zed, "Dev Containers": https://zed.dev/docs/dev-containers
- Zed blog, "Run Your Project in a Dev Container, in Zed" (2026-01-07):
  https://zed.dev/blog/dev-containers
- Zed, "Remote Development": https://zed.dev/docs/remote-development
- Zed source, `crates/dev_container/src/devcontainer_api.rs` (v0.223.2), the "not found
  on path" fallback:
  https://git.secluded.site/zed/blob/v0.223.2/crates/dev_container/src/devcontainer_api.rs
- Development Containers spec and json reference:
  https://containers.dev/implementors/spec and
  https://containers.dev/implementors/json_reference/
- Dev container CLI: https://github.com/devcontainers/cli
- Docker, multi-stage builds: https://docs.docker.com/build/building/multi-stage/
- Divio, "A Guide on Using Multiple Dockerfiles":
  https://www.divio.com/blog/guide-using-multiple-dockerfiles/
- Ubuntu Discourse, VS Code dev containers with Podman (userns and `dockerPath`
  wrapper):
  https://discourse.ubuntu.com/t/vs-code-devcontainers-with-podman-on-ubuntu-25-10-authd/80847
