# Convention: check script-generated code against the coding standard, then fix it

**Done:** 2026-12-23. Requested by William Emerison Six <billsix@gmail.com>, 2026-12-22:
"whenever generating code using an ad-hoc script or whatever. After you do that, analyze
the coding standard and apply the updates. It's fine to do that across multiple
commits."

The rule: after a codemod, a port or a generator writes code, compare the result with
that language's standard and apply the corrections. It was prompted by
github.com/billsix/gltron, whose Lua data was ported to C by script and came out with
447 positional struct initializers that nothing flagged, because the port worked.

## Where it is written

`client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, "Ad-hoc scripts": the rule, the
checkers to run, and the two cases (a one-shot script, a generator that runs again). The
reasons are in github.com/billsix/runClaudeInContainer
`tasks/reference/codegen-conventions.md`, "After a script writes code". That doc is not
mirrored here, so nothing else changed.

It was applied for the first time the same day: gltron's
`tasks/archive/2026/12/23/use-designated-initializers.md` commits the codemod's output
and its corrections separately.
