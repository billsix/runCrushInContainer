# Emacs Lisp: which rules of its standard a program can check

The rules of `tasks/reference/coding-standards/emacs-lisp-coding-standard.md` on
2026-12-23. What the classes mean, what was tested and which checks are worth building:
`tasks/reference/coding-standard-checks/README.md`.

| Rule | Section of the standard | Class | How |
| -- | -- | -- | -- |
| Line 1 has the lexical-binding cookie | Rule 1 | TOOL | tools/check_lexical_binding_cookie.sh (shell, not Python); gap: only tracked .emacs.d/*.el, so tools/*.el and project modes are not read. The byte compiler warns too |
| A config file's line 1 is exactly the dedicated cookie line | Rule 1 | WRITABLE | Compare line 1 with the fixed string; the tool above accepts any valid cookie; no false reports |
| A library file's header carries the cookie and a summary | Rule 1 | WRITABLE | Regexp on line 1; checkdoc reports a missing header or summary, not the cookie |
| Third-party Elisp is never edited | Scope | JUDGMENT | Needs the ownership list; a diff touching elpa/ is a lead |
| A let on another package's variable is declared special first | Converting | LINTER | Byte compiler warning: Unused lexical variable (tested); needs a batch-byte-compile step in a gate |
| No symbol-value, boundp, set or eval on a let-bound local | Converting | WRITABLE | Read forms: quoted symbol that is also a let name in the function; few false reports |
| Lambda in a hook or timer that captures a local is reviewed | Converting | WRITABLE | Walk forms: free variable of a lambda under add-hook or run-with-timer; most reports are fine code |
| Global is declared with defvar or defcustom before use | A new file | LINTER | Byte compiler warning: assignment to free variable (tested); config files set package variables, so expect noise unless packages are loaded |
| defvar and defcustom have a docstring | A new file | LINTER | checkdoc (built in; tested, it reported missing documentation) |
| Library file ends with provide and the ends here line | A new file | LINTER | checkdoc (tested); the check should skip config files |
| Global names carry the file's or project's prefix | A new file | LINTER | package-lint from MELPA (unverified, not installed); easy to write: defun and defvar names against the file name |
