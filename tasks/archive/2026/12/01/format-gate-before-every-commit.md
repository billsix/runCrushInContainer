# Run the format gate before every commit an agent makes, and once per batch the way CI does

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "when I push to github … it complains that the format check failed. … update it so that before you do a commit yourself, you do a \"make format\"? make a task for that")

## What was done

The rule was added to `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, after the authorized-batch workflow: before every commit an agent makes (only when the maintainer authorized committing), run
the gate the repository's CI format job runs (`make format`, or `make check-format`'s steps) on the tree being committed,
and commit only on a clean result; a rewrite outside the work means a red baseline, committed separately or reported.
Once per batch, and before asking for a merge, run CI's exact command (`make check-format MINIMAL_IMAGE=1` where CI builds
the lean image) in a freshly built image, and report any unpinned gate tool. The same rule went into github.com/billsix/runClaudeInContainer (canonical), github.com/billsix/runCrushInContainer and github.com/billsix/dotfiles, each with this task.

**Why "make format" alone was not enough.** The failing pushes were investigated first
(github.com/billsix/geometricalgebra `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`): `make format` in the
maintainer's 4-day-old image was clean, and CI failed because its freshly built lean image installed a newer `ty` from an
unpinned Fedora package, which renamed a rule. So the rule asks for the CI-shaped check in a fresh image as well, and calls
an unpinned gate tool a finding; the geometricalgebra fix renamed the rule, and pinning `ty` and `ruff` is proposed there as
`tasks/pin-ty-and-ruff-in-constraints.md`.

Gate: the repository's `make format` formats shell scripts only (shfmt) and it has no CI format job; these commits change Markdown only, so there was nothing for it to check.
