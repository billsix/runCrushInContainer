# The format gate covers files that git does not track yet

**Status:** done, 2026-12-24

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

`make format` rewrapped only the Markdown that git tracked, so a new task file was
skipped, without a word, until after its first commit. On 2026-12-24 three task files
were committed, reported as formatted and merged like that, and towersofhanoi's Markdown
job failed on GitHub.

- **`client/entrypoint/format-markdown.sh`** now lists new files that are not ignored
  too, and leaves out a file that was deleted without staging the deletion, which used
  to stop mdformat before it formatted anything. Tested in a scratch repository: new,
  tracked and oddly named files were rewrapped, ignored and excluded ones were not, and
  a file mdformat cannot read still fails the gate.
- **`tools/check_lexical_binding_cookie.sh`** and the format commands in
  `tasks/reference/coding-standards/java-coding-standard.md` and
  `tasks/reference/coding-standards/nushell-coding-standard.md` had the same gap and got
  the same change. Both repositories were searched for others by text (`ls-files`);
  there were none.
- **The rule** "Run the repo's format gate before every commit you make" now says that a
  gate which lists its files with `git ls-files` does not see a new file before
  `git add`.

github.com/billsix/runClaudeInContainer has the same change.
