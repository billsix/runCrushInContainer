"""Insert the v1.0.0 egress guards for one new patch into a Crush work tree.

Usage: python3 add_egress_guards.py <work-tree> <patch-name>

Each guard is a first statement that returns an explicit error, placed in the
function every request of that feature goes through, the same shape as
no-copilot.patch and no-hyper.patch. The script adds the "errors" import where
a file lacks it and leaves import ordering to gofmt. Running it twice on the
same tree changes nothing: a function that already starts with the guard is
skipped.
"""

import pathlib
import re
import subprocess
import sys
import typing


class Guard(typing.NamedTuple):
    """One function to guard.

    Attributes:
        path: The file, relative to the work tree.
        signature: The exact first line of the function, ending in "{".
        zero: The return values that precede the error, e.g. "nil, ".
    """

    path: str
    signature: str
    zero: str


class PatchSpec(typing.NamedTuple):
    """A patch's guards and the wording of its error.

    Attributes:
        feature: What the error says is removed.
        flag: The build flag that restores it.
        guards: The functions to guard.
    """

    feature: str
    flag: str
    guards: list[Guard]


SPECS: dict[str, PatchSpec] = {
    "no-chatgpt-oauth": PatchSpec(
        feature="ChatGPT sign-in",
        flag="PATCH_OUT_CHATGPT_OAUTH",
        guards=[
            Guard(
                "internal/oauth/openai/oauth.go",
                "func requestToken(ctx context.Context, vals url.Values)"
                " (*oauth.Token, error) {",
                "nil, ",
            ),
            Guard(
                "internal/oauth/openai/models.go",
                "func Models(ctx context.Context, token *oauth.Token)"
                " ([]catwalk.Model, error) {",
                "nil, ",
            ),
            Guard(
                "internal/oauth/openai/transport.go",
                "func (t *Transport) RoundTrip(req *http.Request)"
                " (*http.Response, error) {",
                "nil, ",
            ),
        ],
    ),
    "no-grok-oauth": PatchSpec(
        feature="Grok sign-in",
        flag="PATCH_OUT_GROK_OAUTH",
        guards=[
            Guard(
                "internal/oauth/grok/oauth.go",
                "func requestToken(ctx context.Context, vals url.Values)"
                " (*oauth.Token, error) {",
                "nil, ",
            ),
            Guard(
                "internal/oauth/grok/device.go",
                "func RequestDeviceCode(ctx context.Context)"
                " (*DeviceCode, error) {",
                "nil, ",
            ),
            Guard(
                "internal/oauth/grok/models.go",
                "func Models(ctx context.Context, token *oauth.Token)"
                " ([]catwalk.Model, error) {",
                "nil, ",
            ),
        ],
    ),
    "no-plugin-oauth": PatchSpec(
        feature="plugin OAuth and usage fetch",
        flag="PATCH_OUT_PLUGIN_OAUTH",
        guards=[
            Guard(
                "internal/oauth/generic/generic.go",
                "func discover(ctx context.Context, issuer string)"
                " (metadata, error) {",
                "metadata{}, ",
            ),
            Guard(
                "internal/oauth/generic/generic.go",
                "func postForm(ctx context.Context, spec *oauth.AuthSpec,"
                " endpoint string, vals url.Values, target any) error {",
                "",
            ),
            Guard(
                "internal/usage/usage.go",
                "func Fetch(ctx context.Context, spec *oauth.UsageSpec,"
                " bearer string, headers map[string]string)"
                " ([]Meter, error) {",
                "nil, ",
            ),
        ],
    ),
    "no-plugin-install": PatchSpec(
        feature="plugin install from GitHub",
        flag="PATCH_OUT_PLUGIN_INSTALL",
        guards=[
            Guard(
                "internal/plugins/github.go",
                "func (g GitHub) Tarball(ctx context.Context, src Source,"
                " sha string) (io.ReadCloser, error) {",
                "nil, ",
            ),
            Guard(
                "internal/plugins/github.go",
                "func (g GitHub) getJSON(ctx context.Context, src Source,"
                " url string, out any) error {",
                "",
            ),
        ],
    ),
}


def guard_line(spec: PatchSpec, patch: str, zero: str) -> str:
    """Return the guard statement for one function.

    Args:
        spec: The patch the guard belongs to.
        patch: The patch's file name without ".patch".
        zero: The return values that precede the error.

    Returns:
        The tab-indented return statement, without a newline.
    """
    message: str = (
        f"{spec.feature} removed by {patch}.patch"
        f" (rebuild with {spec.flag}=0 to restore)"
    )
    return f'\treturn {zero}errors.New("{message}")'


def ensure_errors_import(text: str) -> str:
    """Add "errors" to a file's import block when it is missing.

    Args:
        text: The Go source.

    Returns:
        The source with "errors" imported.
    """
    if re.search(r'^\t"errors"$', text, flags=re.MULTILINE):
        return text
    return text.replace("import (\n", 'import (\n\t"errors"\n', 1)


def apply(work: pathlib.Path, patch: str) -> None:
    """Insert every guard of one patch into the work tree.

    Args:
        work: The Crush work tree.
        patch: The patch's file name without ".patch".

    Raises:
        SystemExit: A signature is missing or not unique.
    """
    spec: PatchSpec = SPECS[patch]
    touched: set[pathlib.Path] = set()
    for guard in spec.guards:
        path: pathlib.Path = work / guard.path
        text: str = path.read_text()
        line: str = guard_line(spec, patch, guard.zero)
        if text.count(guard.signature + "\n") != 1:
            sys.exit(f"{guard.path}: signature not found once: {guard.signature}")
        if guard.signature + "\n" + line + "\n" in text:
            continue
        text = text.replace(guard.signature + "\n", guard.signature + "\n" + line + "\n")
        path.write_text(ensure_errors_import(text))
        touched.add(path)
    if touched:
        subprocess.run(["gofmt", "-w", *map(str, sorted(touched))], check=True)


def main() -> None:
    """Parse the arguments and apply the guards."""
    if len(sys.argv) != 3 or sys.argv[2] not in SPECS:
        sys.exit(f"usage: {sys.argv[0]} <work-tree> {{{'|'.join(SPECS)}}}")
    apply(pathlib.Path(sys.argv[1]), sys.argv[2])


if __name__ == "__main__":
    main()
