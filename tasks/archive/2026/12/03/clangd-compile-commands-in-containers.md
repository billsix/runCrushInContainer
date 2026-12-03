# clangd and compile_commands.json in the container template

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/03/clangd-compile-commands-in-containers.md` (the full record:
every repo it was applied to, what was skipped and why, the verification).

## What changed and why

A `compile_commands.json` generated under another mount path breaks clangd in a
project's container. The fix is a committed `.clangd` naming the build dir, plus a
`shell.sh` that reconfigures the build dir when its recorded source differs from the
mount. It is now the rule for every C/C++ project whose container ships clangd. Source:
github.com/billsix/spimulator
`tasks/archive/2026/12/03/clangd-compile-commands-path-mismatch.md`.

## What was done in this repo

`tasks/reference/emacs-container-contract.md` carries the rule, and what the fleet sweep
added to it, byte-identical to runClaudeInContainer's. The contract is not among the
docs baked into the client image. This repo builds no C/C++ project of its own, so
nothing else changed here.
