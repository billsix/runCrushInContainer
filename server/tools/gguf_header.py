"""Print a GGUF file's metadata and the KV-cache size llama.cpp would allocate for it.

Reads only the header, so a truncated file works: fetch the first 16 MiB of a remote
GGUF with ``curl -sSL -r 0-16777215 -o head.gguf <resolve URL>`` and pass ``head.gguf``.
Standard library only, so it runs on the Mac with no venv.

The KV estimate follows llama.cpp's sizing at the pinned ``LLAMACPP_TAG`` for one slot
(``--parallel 1``) and the default f16 cache: a full-attention layer holds ``ctx``
cells, a sliding-window layer holds ``pad256(min(ctx, n_swa + n_ubatch))`` cells
(``llama_kv_cache_iswa``'s constructor), and one cell of one layer costs
``2 bytes * head_count_kv * (key_length + value_length)``. The method and the worked
Glimmer numbers are in ``tasks/reference/llama-server-memory-and-flags.md``.

Usage::

    python3 tools/gguf_header.py models/<file>.gguf [--ctx 65536 131072] [--ubatch 512]
"""

import argparse
import struct
import sys
from collections.abc import Mapping, Sequence
from typing import BinaryIO

# struct formats of the fixed-size GGUF value types, keyed by the GGUF type id.
SCALAR_FORMATS: dict[int, str] = {
    0: "<B",
    1: "<b",
    2: "<H",
    3: "<h",
    4: "<I",
    5: "<i",
    6: "<f",
    7: "<?",
    10: "<Q",
    11: "<q",
    12: "<d",
}
GGUF_STRING: int = 8
GGUF_ARRAY: int = 9
# Arrays longer than this (token tables, merges) are summarized, not printed.
ARRAY_PRINT_LIMIT: int = 64
F16_BYTES: int = 2


def read_value(stream: BinaryIO, kind: int) -> object:
    """Read one GGUF value of type ``kind`` from ``stream``.

    Args:
        stream: positioned at the value.
        kind: the GGUF type id that precedes the value.

    Returns:
        object: an int, float, bool, str, or list of those.

    Raises:
        ValueError: ``kind`` is not a GGUF type id.
    """
    match kind:
        case 8:
            (length,) = struct.unpack("<Q", stream.read(8))
            return stream.read(length).decode("utf-8", "replace")
        case 9:
            (item_kind, count) = struct.unpack("<IQ", stream.read(12))
            return [read_value(stream, item_kind) for _ in range(count)]
        case _ if kind in SCALAR_FORMATS:
            value_format: str = SCALAR_FORMATS[kind]
            return struct.unpack(
                value_format, stream.read(struct.calcsize(value_format))
            )[0]
        case _:
            raise ValueError(f"unknown GGUF value type {kind}")


def read_metadata(path: str) -> dict[str, object]:
    """Read every metadata key/value of the GGUF file at ``path``.

    Args:
        path: a GGUF file, whole or only its leading bytes.

    Returns:
        dict[str, object]: the metadata, in file order.

    Raises:
        ValueError: the file does not start with the GGUF magic.
    """
    with open(path, "rb") as stream:
        (magic, _version, _tensor_count, key_count) = struct.unpack(
            "<4sIQQ", stream.read(24)
        )
        if magic != b"GGUF":
            raise ValueError(f"{path}: not a GGUF file (magic {magic!r})")
        metadata: dict[str, object] = {}
        for _ in range(key_count):
            (key_length,) = struct.unpack("<Q", stream.read(8))
            key: str = stream.read(key_length).decode("utf-8")
            (value_kind,) = struct.unpack("<I", stream.read(4))
            metadata[key] = read_value(stream, value_kind)
        return metadata


def pad_to(value: int, multiple: int) -> int:
    """Round ``value`` up to a multiple of ``multiple`` (llama.cpp's ``GGML_PAD``).

    Args:
        value: the number to round.
        multiple: the step.

    Returns:
        int: the smallest multiple of ``multiple`` that is at least ``value``.

    Example:
        >>> pad_to(2560, 256)
        2560
        >>> pad_to(2561, 256)
        2816
    """
    return (value + multiple - 1) // multiple * multiple


def kv_cache_bytes(
    block_count: int,
    head_count_kv: int,
    key_length: int,
    value_length: int,
    sliding_window: int,
    swa_pattern: Sequence[bool],
    ctx: int,
    ubatch: int,
) -> tuple[int, int]:
    """The f16 KV-cache bytes of the full-attention and the sliding-window layers.

    Args:
        block_count: the number of layers.
        head_count_kv: KV heads per layer.
        key_length: dimensions per key head.
        value_length: dimensions per value head.
        sliding_window: the window in tokens, 0 for none.
        swa_pattern: per layer, True when that layer is windowed; empty counts every
            layer as full attention (an upper bound).
        ctx: the context size, ``-c``.
        ubatch: the physical batch size, ``-ub`` (llama.cpp's default is 512).

    Returns:
        tuple[int, int]: bytes for the full layers, bytes for the windowed layers.

    Example:
        Muse Glimmer 30B: 52 layers, 2 KV heads of 128, three windowed layers of 2048
        tokens then one full layer.

        >>> pattern: list[bool] = [True, True, True, False] * 13
        >>> kv_cache_bytes(52, 2, 128, 128, 2048, pattern, 131072, 512)
        (1744830464, 102236160)
    """
    cell_bytes: int = F16_BYTES * head_count_kv * (key_length + value_length)
    windowed_layers: int = sum(swa_pattern[:block_count]) if sliding_window else 0
    swa_cells: int = pad_to(min(ctx, sliding_window + ubatch), 256)
    return (
        (block_count - windowed_layers) * ctx * cell_bytes,
        windowed_layers * swa_cells * cell_bytes,
    )


def int_field(
    metadata: Mapping[str, object], key: str, default: int | None = None
) -> int:
    """The integer metadata value at ``key``.

    Args:
        metadata: the file's metadata.
        key: the full key, architecture prefix included.
        default: returned when the key is absent; None makes absence an error.

    Returns:
        int: the value.

    Raises:
        KeyError: the key is absent and there is no default.
        TypeError: the value is not a single integer (a per-layer array, say).
    """
    value: object = metadata.get(key, default)
    if value is None:
        raise KeyError(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{key} is {value!r}, not one integer")
    return value


def print_kv_estimate(
    metadata: Mapping[str, object],
    contexts: Sequence[int],
    ubatch: int,
) -> None:
    """Print the KV-cache estimate for each context size, if the header allows one.

    Args:
        metadata: the file's metadata.
        contexts: the ``-c`` values to size.
        ubatch: the physical batch size.
    """
    prefix: str = f"{metadata.get('general.architecture')}."
    swa_pattern: object = metadata.get(f"{prefix}attention.sliding_window_pattern", [])
    try:
        shape: tuple[int, int, int, int, int] = (
            int_field(metadata, f"{prefix}block_count"),
            int_field(metadata, f"{prefix}attention.head_count_kv"),
            int_field(metadata, f"{prefix}attention.key_length"),
            int_field(metadata, f"{prefix}attention.value_length"),
            int_field(metadata, f"{prefix}attention.sliding_window", 0),
        )
    except (KeyError, TypeError) as error:
        print(f"\nKV estimate: skipped ({error})")
        return
    print(f"\nKV cache, f16, --parallel 1, ubatch {ubatch}:")
    if shape[4] and not swa_pattern:
        print("  (a sliding window but no pattern: every layer counted as full)")
    for ctx in contexts:
        (full_bytes, windowed_bytes) = kv_cache_bytes(
            *shape,
            [bool(flag) for flag in swa_pattern]
            if isinstance(swa_pattern, list)
            else [],
            ctx,
            ubatch,
        )
        print(
            f"  -c {ctx}: full layers {full_bytes / 1e9:.2f} GB + windowed layers "
            f"{windowed_bytes / 1e9:.2f} GB = {(full_bytes + windowed_bytes) / 1e9:.2f} GB"
        )


def main() -> int:
    """Print the metadata and KV estimate of the file named on the command line.

    Returns:
        int: the process exit status.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0]
    )
    parser.add_argument("path", help="a GGUF file, or its first bytes")
    parser.add_argument(
        "--ctx", type=int, nargs="+", default=[65536, 131072], help="-c values to size"
    )
    parser.add_argument(
        "--ubatch", type=int, default=512, help="-ub (llama.cpp default 512)"
    )
    arguments: argparse.Namespace = parser.parse_args()
    metadata: dict[str, object] = read_metadata(arguments.path)
    for key, value in metadata.items():
        if key == "tokenizer.chat_template":
            print(f"{key} = <{len(str(value))} characters>")
        elif isinstance(value, list) and len(value) > ARRAY_PRINT_LIMIT:
            print(f"{key} = <array of {len(value)}>")
        else:
            print(f"{key} = {value}")
    print_kv_estimate(metadata, arguments.ctx, arguments.ubatch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
