"""Read an OpenGL framebuffer with ``glReadPixels`` and save it as a PNG.

A program copies this file next to its own code.  It needs PyOpenGL, numpy and
Pillow, and nothing from the window toolkit: the caller passes the framebuffer's
size (``glfw.get_framebuffer_size(window)``, never the window size, which is
smaller on a HiDPI display).

How a screenshot is asked for with no keyboard, by an agent or a test, is three
environment variables that every program uses under the same names:

``SCREENSHOT_PATH``
    Where to write the PNG.  When it is set the program writes one picture and
    exits with status 0.
``SCREENSHOT_FRAME``
    Which frame to photograph, counted from 0.  Default 6: a Dear ImGui window
    takes its first size on its second frame.
``SCREENSHOT_IMGUI``
    ``1`` (the default) for the picture with the Dear ImGui windows, ``0`` for
    the scene alone.

Canonical copy: github.com/billsix/runClaudeInContainer
``tasks/reference/opengl-screenshots/screenshot.py``; the document beside that
folder, ``opengl-screenshots-with-readpixels.md``, explains each line.
"""

import dataclasses
import os
import pathlib
import typing

import numpy as np
import PIL.Image
from OpenGL import GL

#: The frame photographed when ``SCREENSHOT_FRAME`` is not set.
SETTLED_FRAME: int = 6


def read_framebuffer(width: int, height: int) -> np.ndarray:
    """The bound read framebuffer as rows of RGB pixels, top row first.

    Call it after the drawing to be photographed and before the buffers are
    swapped.  The result has shape ``(height, width, 3)`` and type ``uint8``.
    """
    # rows are packed with no padding, whatever the width
    GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
    raw: bytes = GL.glReadPixels(
        0,
        0,
        width,
        height,
        GL.GL_RGB,
        GL.GL_UNSIGNED_BYTE,
    )
    bottom_up: np.ndarray = np.frombuffer(raw, dtype=np.uint8).reshape(
        height,
        width,
        3,
    )
    # OpenGL's row 0 is the bottom of the picture; a PNG's is the top
    return np.flipud(bottom_up)


def save_png(pixels: np.ndarray, path: pathlib.Path) -> None:
    """Write ``pixels`` (rows of RGB, top row first) to ``path`` as a PNG."""
    path.parent.mkdir(parents=True, exist_ok=True)
    PIL.Image.fromarray(np.ascontiguousarray(pixels), mode="RGB").save(path)


def count_unlike(pixels: np.ndarray, background: tuple[int, int, int]) -> int:
    """How many pixels are not exactly ``background``.

    >>> picture: np.ndarray = np.zeros((2, 3, 3), dtype=np.uint8)
    >>> picture[0, 1] = (255, 0, 0)
    >>> count_unlike(picture, (0, 0, 0))
    1
    """
    return int(np.any(pixels != np.array(background, dtype=np.uint8), axis=2).sum())


@dataclasses.dataclass(frozen=True)
class ScreenshotRequest:
    """One picture asked for through the environment."""

    path: pathlib.Path
    frame: int
    with_imgui: bool

    @classmethod
    def from_environment(
        cls,
        environment: typing.Mapping[str, str] = os.environ,
    ) -> "ScreenshotRequest | None":
        """The request the three variables describe, or None when no path is set.

        >>> ScreenshotRequest.from_environment({}) is None
        True
        >>> ScreenshotRequest.from_environment(
        ...     {"SCREENSHOT_PATH": "out/a.png", "SCREENSHOT_IMGUI": "0"},
        ... )
        ScreenshotRequest(path=PosixPath('out/a.png'), frame=6, with_imgui=False)
        """
        path: str | None = environment.get("SCREENSHOT_PATH")
        if not path:
            return None
        return cls(
            path=pathlib.Path(path),
            frame=int(environment.get("SCREENSHOT_FRAME", SETTLED_FRAME)),
            with_imgui=environment.get("SCREENSHOT_IMGUI", "1") != "0",
        )


@dataclasses.dataclass
class DrawCallCounts:
    """Find the draw call that draws nothing, or the one that wipes the others.

    Call ``after("name")`` after each draw call of one frame; each call reads
    the framebuffer and records how many pixels differ from the background.
    A count that does not rise names a call that drew nothing; a count that
    falls names a call that erased what came before it.  It is slow (one full
    read per call): use it on one frame while looking for a fault.
    """

    width: int
    height: int
    background: tuple[int, int, int]
    rows: list[tuple[str, int]] = dataclasses.field(default_factory=list)

    def after(self, name: str) -> int:
        """Record and return the count of non-background pixels so far."""
        count: int = count_unlike(
            read_framebuffer(self.width, self.height),
            self.background,
        )
        self.rows.append((name, count))
        return count

    def report(self) -> str:
        """One line for each call: its name, the count and the change."""
        lines: list[str] = []
        before: int = 0
        name: str
        count: int
        for name, count in self.rows:
            lines.append(f"{name:<24} {count:>9} ({count - before:+d})")
            before = count
        return "\n".join(lines)
