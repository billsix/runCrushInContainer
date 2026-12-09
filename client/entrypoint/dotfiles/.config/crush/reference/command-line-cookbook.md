# Command-line cookbook: the one command for each common lookup

Read this when a question has a known one-command answer: newest file, biggest
directory, what changed, who changed it, what is running, what is in a JSON file. The
goal is to run the known command instead of reasoning out a pipeline, or reading files
to answer what one `ls`, `git`, `rg` or `jq` call says. The maintainer asked for the
list on 2026-12-09; the agent wrote it and ran every command in the sandbox that day
(record: `tasks/archive/2026/12/09/command-line-cookbook.md`).

**The harness's own tools come first where they fit:** Read (with `offset`/`limit`),
Grep and Glob for reading and searching file contents. This doc covers what they do not
answer in one call: time order, counts, sizes, git history, processes, containers, JSON.

**Two sandbox rules apply to every row:**

- The Bash tool runs zsh. A command with a glob, `[…]`, a process substitution or a
  heredoc goes in `bash -c '…'` (`tasks/reference/shell-and-gate-scripts.md`).
- Read output by exit status and a short `tail`/`head`, never a whole log
  (`tasks/reference/token-and-context-economy.md`).

`<dir>`, `<file>`, `<pattern>`, `<sha>` are placeholders. Run each from the repo root
unless the row says otherwise.

## Files and directories

| To find / do | Command |
| -- | -- |
| Newest file in a directory | `ls -t <dir> \| head -1` |
| Files oldest-first, newest last (the newest task) | `ls -ltr tasks/*.md` (in `bash -c`) |
| Newest files anywhere under a tree | `fd -t f --changed-within 1d . <dir>` |
| Files changed in the last N minutes | `find <dir> -type f -mmin -30` |
| Find a file by name | `fd <name>` or `fd -g '*.md' <dir>`; tracked files only: `git ls-files '*<name>*'` |
| Largest files under a tree | `find <dir> -type f -printf '%s %p\n' \| sort -rn \| head` |
| Size of each subdirectory, biggest last | `du -sh <dir>/* \| sort -h` (in `bash -c`) |
| Free disk space | `df -h <dir>` |
| Directory structure, two levels | `tree -L 2 <dir>` (`-I 'node_modules\|.git'` to skip) |
| File type, encoding, line endings | `file <file>` |
| Size, mode, mtime of one file | `stat <file>` |
| Line count of a file | `wc -l <file>` |
| Line counts per file, biggest last | `git ls-files '*.py' \| xargs wc -l \| sort -n \| tail` |
| Count files by extension | `git ls-files \| sed 's/.*\.//' \| sort \| uniq -c \| sort -rn \| head` |
| Are two files identical | `cmp <a> <b>` (exit 0 = same); differences: `diff -u <a> <b>` |
| Compare two directory trees | `diff -rq <dirA> <dirB>` |
| Lines in A but not B | `comm -23 <(sort a) <(sort b)` (in `bash -c`) |
| Is a script executable | `git ls-files -s -- '*.sh'` (mode `100755`) |

## Searching contents

| To find / do | Command |
| -- | -- |
| Which files mention a string | `rg -l '<pattern>'` (tracked only: `git grep -l '<pattern>'`) |
| Count matches per file | `rg -c '<pattern>' \| sort -t: -k2 -n` |
| Matches with context | `rg -n -C 3 '<pattern>' <path>` |
| Literal string (no regex) | `rg -F '<text>'` |
| Only in one file type | `rg -t py '<pattern>'`; by glob: `rg -g '*.lean' '<pattern>'` |
| Files that do NOT contain a string | `rg --files-without-match '<pattern>' <dir>` |
| A whole word | `rg -w '<word>'` |
| Include ignored and hidden files | `rg -uu '<pattern>'` |
| Where a Python function or class is defined | `rg -n '^\s*(def\|class) <name>\b'` |

Never `grep -r` from a directory holding several repositories or a vendored tree: it can
run for minutes. Use `git grep` per repository, or `rg`, which skips ignored files.

## Git: state

| To find / do | Command |
| -- | -- |
| Current branch | `git branch --show-current` |
| Short status | `git status --short` |
| What is staged | `git diff --cached --stat`; full: `git diff --cached` |
| Branches by last commit, newest first | `git branch --sort=-committerdate` |
| Branches not merged into master | `git branch --no-merged master` |
| Commits on this branch, not on master | `git log --oneline master..HEAD` |
| Ahead of or behind the remote | `git rev-list --left-right --count origin/master...HEAD` (left = behind, right = ahead) |
| Remotes and URLs | `git remote -v`; the GitHub URL: `git remote get-url github` |
| Does a commit still exist | `git cat-file -e <sha>^{commit}` (exit 0 = yes) |
| Tags, version-sorted | `git tag --sort=v:refname` |
| Latest tag reachable from HEAD | `git describe --tags --abbrev=0` |
| Repository root | `git rev-parse --show-toplevel` |
| Ignored files that exist | `git status --ignored --short \| rg '^!!'` |
| Why a file is ignored | `git check-ignore -v <file>` |

## Git: history

| To find / do | Command |
| -- | -- |
| Last N commits | `git log --oneline -10` |
| Last commit's files | `git show --stat HEAD` |
| History of one file, through renames | `git log --oneline --follow -- <file>` |
| The commit that added or removed a string (pickaxe) | `git log -S '<text>' --oneline` (regex: `-G '<re>'`) |
| Commits whose message mentions a word | `git log --oneline -i --grep='<word>'` |
| Who last changed each line | `git blame -L 10,30 <file>` |
| A file as it was at a commit | `git show <sha>:<path>` |
| Files changed between two refs | `git diff --stat <a>..<b>` or `--name-only` |
| Files touched most often | `git log --name-only --format= \| sort \| uniq -c \| sort -rn \| head` |
| Commits since a date | `git log --oneline --since='2 weeks ago'` |
| When a file was first added | `git log --diff-filter=A --format='%h %ad %s' --date=short -- <file>` |
| Where a deleted file went | `git log --diff-filter=D --oneline -- <path>` |
| Commits per author | `git shortlog -sn` |
| The commit that broke something | `git bisect start <bad> <good>`, then `git bisect run <test command>` |
| Most recently archived task | `git log --diff-filter=A --name-only --format= -- tasks/archive \| head -1` |

## Processes and the system

| To find / do | Command |
| -- | -- |
| Is a program running | `pgrep -fa '[p]attern'` (the brackets stop it matching its own shell) |
| Top memory users | `ps aux --sort=-%mem \| head` |
| Top CPU users | `ps aux --sort=-%cpu \| head` |
| What listens on a port | `ss -ltnp \| rg ':8888'` |
| Memory and swap | `free -h` |
| CPU count | `nproc` |
| OS release | `cat /etc/os-release` |
| Which binary a command runs | `command -v <cmd>`; every match on PATH: `type -a <cmd>` |
| Which package owns a file | `rpm -qf <path>` |
| Which package provides a command | `dnf provides '*/bin/<cmd>'` |
| Is a package installed | `rpm -q <package>` |
| Is an environment variable set | `printenv <NAME>` (exit 1 = unset) |
| Time a command | `time <cmd>`; compare several: `hyperfine '<cmd a>' '<cmd b>'` |
| Re-run a command when files change | `fd -e py \| entr -c <cmd>` |
| How to use a command | `tldr <cmd>` (short examples), then `<cmd> --help` or `man <cmd>` |

## Containers (podman)

| To find / do | Command |
| -- | -- |
| Images, with age | `podman images` |
| Which images come read-only from the host store | `podman images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Created}} {{.ReadOnly}}'` |
| Running containers | `podman ps`; all: `podman ps -a` |
| Is a build still running | `pgrep -fa '[p]odman build'` |
| Disk used by images and containers | `podman system df` |
| Layers of an image and their sizes | `podman history <image>` |
| One field of an image | `podman inspect <image> --format '{{.Created}}'` |
| Logs of a container | `podman logs --tail 50 <name>` |
| Run a project's code | `make shell-exec CMD='<cmd>'` (the rule: `tasks/reference/nested-run-and-gates.md`) |

## JSON, YAML, TOML and tables

| To find / do | Command |
| -- | -- |
| Pretty-print JSON | `jq . <file>` |
| Top-level keys | `jq 'keys' <file>` |
| One field from each array element | `jq -r '.[].name' <file>` |
| Filter array elements | `jq '.[] \| select(.status == "failed")' <file>` |
| Count array elements | `jq length <file>` |
| A YAML field | `yq '.jobs \| keys' .github/workflows/checks.yml` |
| A TOML field | `python3 -c 'import tomllib,sys; print(tomllib.load(open(sys.argv[1],"rb"))["project"]["version"])' pyproject.toml` |
| Align columns | `column -t -s, <file.csv>` |
| Query a CSV with SQL | `sqlite3 :memory: '.import --csv <file> t' 'select count(*) from t'` |

## Text processing

| To find / do | Command |
| -- | -- |
| Lines N to M of a file | `sed -n '10,30p' <file>` |
| Last lines of a log | `tail -n 40 <file>` |
| Reverse line order | `tac <file>` |
| Unique lines, counted, most common first | `sort <file> \| uniq -c \| sort -rn` |
| Field N of each line | `awk '{print $2}'`; with a delimiter: `cut -d: -f1` |
| Sum a column | `awk '{s += $1} END {print s}'` |
| Replace across tracked files | `git grep -l '<old>' \| xargs sed -i 's/<old>/<new>/g'` (then `git diff`) |
| Strip trailing whitespace | `sed -i 's/[[:space:]]*$//' <file>` |
| Show invisible characters | `cat -A <file> \| head` |
| Convert CRLF line endings | `sed -i 's/\r$//' <file>` |
| Run a command per line, in parallel | `<list> \| parallel -j 4 '<cmd> {}'` (or `xargs -P 4 -I{} <cmd> {}`) |
| File names with spaces | `fd -0 … \| xargs -0 <cmd>`; `git ls-files -z … \| xargs -0 <cmd>` |

## Network

| To find / do | Command |
| -- | -- |
| HTTP status of a URL | `curl -s -o /dev/null -w '%{http_code}\n' <url>` |
| Response headers only | `curl -sI <url>` |
| Download to a file | `curl -fsSL -o <file> <url>` |
| A GitHub Actions result, no login | `curl -s https://api.github.com/repos/<owner>/<repo>/actions/runs \| jq '.workflow_runs[0] \| {head_branch, status, conclusion}'` |
| The newest PyPI version of a package | `curl -s https://pypi.org/pypi/<pkg>/json \| jq -r .info.version` |
| A remote's branches and tags, without fetching | `git ls-remote --heads --tags <remote>` |

## Sources

The rows come from two places. The first is the agent's own list, from what sessions in
this fleet ask most often: task files, branch state, images, CI results. The second is
the command sets that guides for programmers commonly name, searched on 2026-12-09:

- Red Hat, "20 essential Linux commands for every user":
  https://www.redhat.com/en/blog/20-essential-linux-commands-every-user
- thoughtbot, "Enough Unix to get by": https://thoughtbot.com/blog/enough-unix-to-get-by
- The GitHub blog, "CLI tricks every developer should know":
  https://github.blog/developer-skills/programming-languages-and-frameworks/cli-tricks-every-developer-should-know/
- The git-scm.com cheat sheet, for the log, pickaxe and blame rows:
  https://git-scm.com/cheat-sheet

A row belongs here when its command answers the question in one call and the sandbox
image ships the tool (`tasks/reference/sandbox-capability-map.md`). Add a row when a
session spends more than one call on a lookup that one command answers.
