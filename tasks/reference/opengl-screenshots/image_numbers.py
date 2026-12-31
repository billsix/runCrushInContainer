"""Describe a picture in numbers, for a reader that cannot look at it.

    python image_numbers.py IMAGE [--rect NAME=LEFT,TOP,RIGHT,BOTTOM]...
                                  [--against OTHER]

Prints the size, the background (the most common color), how many pixels are not
the background and the box that holds them, the five most common colors, the
same count inside each named rectangle (pixels, top-left origin, right and
bottom not included), and with ``--against`` how many pixels differ from a
second picture of the same size and the box that holds those.

A picture that is all one color says nothing drew, or the clear came last.
A box smaller than expected says the viewport or the scissor cut the drawing.
Geometry that is present but one flat dark color says lighting or a uniform.

Needs numpy and Pillow.  Canonical copy: github.com/billsix/runClaudeInContainer
``tasks/reference/opengl-screenshots/image_numbers.py``.
"""

import argparse
import pathlib
import sys

import numpy as np
import PIL.Image

#: (left, top, right, bottom), right and bottom not included.
type Box = tuple[int, int, int, int]


def load(path: pathlib.Path) -> np.ndarray:
    """The picture at ``path`` as rows of RGB pixels."""
    return np.asarray(PIL.Image.open(path).convert("RGB"))


def common_colors(pixels: np.ndarray, count: int) -> list[tuple[tuple[int, ...], int]]:
    """The ``count`` most common colors with how many pixels have each.

    >>> picture: np.ndarray = np.zeros((2, 2, 3), dtype=np.uint8)
    >>> picture[0, 0] = (9, 8, 7)
    >>> common_colors(picture, 2)
    [((0, 0, 0), 3), ((9, 8, 7), 1)]
    """
    colors: np.ndarray
    counts: np.ndarray
    colors, counts = np.unique(pixels.reshape(-1, 3), axis=0, return_counts=True)
    order: np.ndarray = np.argsort(-counts, kind="stable")[:count]
    return [
        (tuple(int(channel) for channel in colors[index]), int(counts[index]))
        for index in order
    ]


def box_of(mask: np.ndarray) -> Box | None:
    """The smallest box holding every true cell of ``mask``, or None if none is.

    >>> mask: np.ndarray = np.zeros((4, 5), dtype=bool)
    >>> mask[1, 2] = mask[2, 3] = True
    >>> box_of(mask)
    (2, 1, 4, 3)
    >>> box_of(np.zeros((2, 2), dtype=bool)) is None
    True
    """
    rows: np.ndarray = np.flatnonzero(mask.any(axis=1))
    columns: np.ndarray = np.flatnonzero(mask.any(axis=0))
    if rows.size == 0:
        return None
    return (int(columns[0]), int(rows[0]), int(columns[-1]) + 1, int(rows[-1]) + 1)


def parse_rect(text: str) -> tuple[str, Box]:
    """A ``--rect`` value as its name and box.

    >>> parse_rect("window=20,40,220,160")
    ('window', (20, 40, 220, 160))
    """
    name: str
    numbers: str
    name, numbers = text.split("=")
    left: int
    top: int
    right: int
    bottom: int
    left, top, right, bottom = (int(number) for number in numbers.split(","))
    return name, (left, top, right, bottom)


def describe(
    pixels: np.ndarray,
    rects: list[tuple[str, Box]],
    other: np.ndarray | None,
) -> list[str]:
    """The lines ``main`` prints for one picture."""
    height: int = pixels.shape[0]
    width: int = pixels.shape[1]
    colors: list[tuple[tuple[int, ...], int]] = common_colors(pixels, 5)
    background: tuple[int, ...] = colors[0][0]
    drawn: np.ndarray = np.any(pixels != np.array(background, dtype=np.uint8), axis=2)
    lines: list[str] = [
        f"size {width}x{height}",
        f"background {background}",
        f"not background {int(drawn.sum())} pixels, box {box_of(drawn)}",
        *(f"color {color} {count}" for color, count in colors),
    ]
    name: str
    box: Box
    for name, box in rects:
        inside: np.ndarray = drawn[box[1] : box[3], box[0] : box[2]]
        lines.append(f"rect {name} {box}: not background {int(inside.sum())}")
    if other is not None:
        if other.shape != pixels.shape:
            lines.append(f"against: sizes differ, {other.shape[1]}x{other.shape[0]}")
        else:
            changed: np.ndarray = np.any(pixels != other, axis=2)
            lines.append(
                f"against: {int(changed.sum())} pixels differ, box {box_of(changed)}",
            )
            for name, box in rects:
                inside = changed[box[1] : box[3], box[0] : box[2]]
                lines.append(f"against rect {name}: {int(inside.sum())} differ")
    return lines


def main() -> None:
    """Parse the command line and print the description."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=pathlib.Path)
    parser.add_argument("--rect", action="append", default=[], type=parse_rect)
    parser.add_argument("--against", type=pathlib.Path)
    arguments: argparse.Namespace = parser.parse_args()
    sys.stdout.write(
        "\n".join(
            describe(
                load(arguments.image),
                arguments.rect,
                load(arguments.against) if arguments.against else None,
            ),
        )
        + "\n",
    )


if __name__ == "__main__":
    main()
