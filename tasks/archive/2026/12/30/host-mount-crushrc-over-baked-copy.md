# The Makefile always mounts the host crushrc over the baked copy

**Status:** done, 2026-12-30 (retroactive record)

**Created:** 2026-12-30 (William Emerison Six <billsix@gmail.com>)

**Commit:** `2903df3` (2026-12-30)

## What happened

The maintainer's internet was down, and an LLM was still needed. The only
client image available was an old `runCrushInContainer` build, made a few
weeks earlier. That was also the first attempt to run Muse Glimmer 1.5
(`muse-glimmer-1-5`, port 8087) instead of Muse Glimmer (`8080`); no other
model had been run before.

The old image failed to autodiscover 8087. Its crushrc was baked in at build
time (`client/Dockerfile:234`, `COPY entrypoint/crushrc
/root/.config/crush/crushrc`) and predated the 8087 probe in
`client/entrypoint/crushrc`, so no amount of tunnel forwarding made the
container offer glimmer15. Rebuilding the image was not an option while the
internet was down.

## What was done

`client/Makefile:301` now defines an unconditional mount of the host checkout's
crushrc over the baked path, and `client/Makefile:465` adds it to
`SHELL_RUN_FLAGS`:

```make
CRUSHRC_MOUNT := -v $(abspath $(CURDIR)/entrypoint/crushrc):/root/.config/crush/crushrc:z
```

Both `make shell` (`client/Makefile:509`) and `make shell-exec`
(`client/Makefile:532`) run with `SHELL_RUN_FLAGS`, so both pick it up; the
`runCrush*.sh` launchers reach the same flags through `make -C`. The
`abspath $(CURDIR)` form and the `:z` relabel match the neighbouring
`REFERENCE_MOUNT`. An edit to `client/entrypoint/crushrc` is now live on the
next launch, with no `make image` in between, exactly like the reference
documents.

The maintainer accepted an always-on override, with no toggle, for development
purposes. The baked copy remains as the fallback for an image run directly,
without the Makefile.

## Checks

- The session in which this record was written reports `muse-glimmer-1-5` as
  its active model, consistent with the 8087 probe in the host crushrc
  reaching the container.
- The change is the whole of commit `2903df3`: one file, three lines added.
  Other local edits present in the working tree at write time (commented-out
  options in `client/entrypoint/crushrc`, the `make image` step removed from
  `client/runCrush-common.sh`) were not part of that commit and were left
  unstaged.
