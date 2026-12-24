# The Dear ImGui guide explains widget IDs

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-24)

**Priority:** 2

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

Dear ImGui knows a widget by an ID made from its label and from where it is defined, so
two buttons with the same text in the same place clash. The guide says nothing about it.
Done means it explains how an ID is made, what a clash does, and how to decide when to
push an ID of one's own.

## Context

- The guide: `tasks/reference/imgui-native-and-webassembly.md`, and its baked copy in
  `client/entrypoint/dotfiles/.config/crush/reference/`.
- The same task, with the same text for the guide, is in
  github.com/billsix/runClaudeInContainer.
- Where it came up: github.com/billsix/spimulator `tasks/imgui-ids-guide-and-fix.md`,
  which has the clash and its cause.

## Plan

1. Read the FAQ ("About the ID Stack system") and the source of the version that
   spimulator vendors.
2. Add the section, checked against that source; keep the copies identical.
3. Name it at the guide's trigger in the shared instructions, so that it is read before
   widgets are written.
