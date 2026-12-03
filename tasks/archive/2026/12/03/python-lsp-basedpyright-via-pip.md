# Python language server: basedpyright from pip, no npm

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Mirror of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/03/python-lsp-basedpyright-via-pip.md` (the full record: the
reason, the sandbox install, the offline verification).

**Next:** `tasks/archive/2026/12/03/python-lsp-basedpyright-fleet-sweep.md`;
`tasks/evaluate-ty-1-as-python-language-server.md` (blocked).

## What changed and why

The house rule for the Python language server under Emacs changed from npm `pyright` to
basedpyright installed by pip: its wheel brings Node.js, so an image needs no
`nodejs`/`npm` and fetches nothing at run time, and it shows inlay hints. Decision
(William Emerison Six <billsix@gmail.com>, 2026-12-03): basedpyright only, everywhere,
gates included. The rule is in `tasks/reference/emacs-container-contract.md` ("Invariant
(Python)").

## What was done in this repo

- `tasks/reference/emacs-container-contract.md` carries the rule byte-identical to
  runClaudeInContainer's, including the refinement that a server only Emacs uses gets
  its own venv at `/opt/basedpyright`.
- This repo has no vendored Emacs config, so the `init.el` and install-script steps were
  runClaudeInContainer's only. Crush's own Python server (`ty server`,
  `client/entrypoint/crushrc`) is not part of this rule.

Commits on branch `overnight-2026-12-03`: `3fb3dd3` (rule), `2209cb9` (own venv for
Emacs-only installs).
