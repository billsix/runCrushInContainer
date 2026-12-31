"""Reproduce the ways a ``glReadPixels`` screenshot goes wrong, and print what happens.

    python traps.py

Opens one hidden-size window 641 pixels wide (an odd width, so that a row of
RGB bytes is not a multiple of 4) and runs each case, printing what was read.
Nothing is asserted: the output is the record, and it differs between drivers
where OpenGL leaves the result undefined.  The document beside this folder,
``opengl-screenshots-with-readpixels.md``, quotes a run under Mesa's llvmpipe.

Needs glfw, PyOpenGL and numpy.
"""

import ctypes
import sys

import glfw
import numpy as np
from OpenGL import GL
from OpenGL.raw.GL.VERSION import GL_1_0 as RAW

WIDTH: int = 641
HEIGHT: int = 480
RED: tuple[int, int, int] = (255, 0, 0)
BLUE: tuple[int, int, int] = (0, 0, 255)


def say(text: str) -> None:
    """Print one line of the record."""
    sys.stdout.write(text + "\n")


def clear(color: tuple[int, int, int]) -> None:
    """Clear the bound framebuffer to ``color``."""
    GL.glClearColor(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 1.0)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT)


def read_raw(width: int, height: int, alignment: int) -> np.ndarray:
    """The bytes the C function writes, with the given pack alignment.

    PyOpenGL's own ``GL.glReadPixels`` is not used here: it sets the pack
    alignment to 1 itself.  This is the call a C, C++ or Rust program makes.
    """
    RAW.glPixelStorei(GL.GL_PACK_ALIGNMENT, alignment)
    row_bytes: int = -(-3 * width // alignment) * alignment
    buffer: ctypes.Array[ctypes.c_ubyte] = (ctypes.c_ubyte * (row_bytes * height))()
    RAW.glReadPixels(0, 0, width, height, GL.GL_RGB, GL.GL_UNSIGNED_BYTE, buffer)
    return np.frombuffer(buffer, dtype=np.uint8)


def pack_alignment() -> None:
    """An odd width read with the default alignment of 4, taken for tight rows."""
    say("== pack alignment, width 641 (3 * 641 = 1923 bytes a row)")
    clear(RED)
    padded: np.ndarray = read_raw(WIDTH, HEIGHT, 4)
    say(f"alignment 4: {padded.size} bytes, {padded.size // HEIGHT} a row")
    # a program that assumes 3 * width bytes a row reads the padded bytes so:
    assumed: np.ndarray = padded[: 3 * WIDTH * HEIGHT].reshape(HEIGHT, WIDTH, 3)
    wrong: int = int(np.any(assumed != np.array(RED, dtype=np.uint8), axis=2).sum())
    say(f"read as tight rows: {wrong} of {WIDTH * HEIGHT} pixels are not red")
    say(f"row 1 starts {assumed[1, 0].tolist()}, row 2 starts {assumed[2, 0].tolist()}")
    tight: np.ndarray = read_raw(WIDTH, HEIGHT, 1).reshape(HEIGHT, WIDTH, 3)
    wrong = int(np.any(tight != np.array(RED, dtype=np.uint8), axis=2).sum())
    say(f"alignment 1: {tight.size} bytes, {wrong} pixels are not red")
    GL.glReadPixels(0, 0, 4, 4, GL.GL_RGB, GL.GL_UNSIGNED_BYTE)
    after: int = GL.glGetIntegerv(GL.GL_PACK_ALIGNMENT)
    say(f"after PyOpenGL's own glReadPixels, GL_PACK_ALIGNMENT is {after}")


def row_order() -> None:
    """Top half red, bottom half blue: which is row 0?"""
    say("== row order")
    clear(BLUE)
    GL.glEnable(GL.GL_SCISSOR_TEST)
    GL.glScissor(0, HEIGHT // 2, WIDTH, HEIGHT // 2)
    clear(RED)
    GL.glDisable(GL.GL_SCISSOR_TEST)
    rows: np.ndarray = read_raw(WIDTH, HEIGHT, 1).reshape(HEIGHT, WIDTH, 3)
    say(f"top half cleared red, bottom half blue; row 0 read is {rows[0, 0].tolist()}")
    say(f"last row read is {rows[-1, 0].tolist()}")


def after_swap(window: object) -> None:
    """Read the back buffer after the swap."""
    say("== read after the swap")
    clear(RED)
    before: np.ndarray = read_raw(WIDTH, HEIGHT, 1).reshape(HEIGHT, WIDTH, 3)
    glfw.swap_buffers(window)
    after: np.ndarray = read_raw(WIDTH, HEIGHT, 1).reshape(HEIGHT, WIDTH, 3)
    say(f"before the swap {before[0, 0].tolist()}, after it {after[0, 0].tolist()}")
    same: int = int(np.all(after == before, axis=2).sum())
    say(f"{same} of {WIDTH * HEIGHT} pixels are the same (undefined by OpenGL)")


def viewport_and_scissor() -> None:
    """A read takes the rectangle it is given; a clear obeys the scissor only."""
    say("== viewport and scissor")
    clear(BLUE)
    GL.glViewport(0, 0, WIDTH // 2, HEIGHT // 2)
    clear(RED)
    rows: np.ndarray = read_raw(WIDTH, HEIGHT, 1).reshape(HEIGHT, WIDTH, 3)
    red: int = int(np.all(rows == np.array(RED, dtype=np.uint8), axis=2).sum())
    say(f"viewport a quarter of the window, then a clear: {red} pixels red")
    say(f"the read returned {rows.shape[1]}x{rows.shape[0]} (the viewport is ignored)")
    GL.glViewport(0, 0, WIDTH, HEIGHT)
    clear(BLUE)
    GL.glEnable(GL.GL_SCISSOR_TEST)
    GL.glScissor(0, 0, 100, 100)
    clear(RED)
    rows = read_raw(WIDTH, HEIGHT, 1).reshape(HEIGHT, WIDTH, 3)
    GL.glDisable(GL.GL_SCISSOR_TEST)
    red = int(np.all(rows == np.array(RED, dtype=np.uint8), axis=2).sum())
    say(f"scissor 100x100, then a clear, read with the scissor on: {red} pixels red")
    say(f"the read returned {rows.shape[1]}x{rows.shape[0]} (a read is not scissored)")


def multisampled_framebuffer() -> None:
    """Reading a multisampled framebuffer object, directly and after a blit."""
    say("== multisampled framebuffer object")
    size: int = 64
    multisampled: int = GL.glGenFramebuffers(1)
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, multisampled)
    samples: int = GL.glGenRenderbuffers(1)
    GL.glBindRenderbuffer(GL.GL_RENDERBUFFER, samples)
    GL.glRenderbufferStorageMultisample(GL.GL_RENDERBUFFER, 4, GL.GL_RGB8, size, size)
    GL.glFramebufferRenderbuffer(
        GL.GL_FRAMEBUFFER,
        GL.GL_COLOR_ATTACHMENT0,
        GL.GL_RENDERBUFFER,
        samples,
    )
    GL.glViewport(0, 0, size, size)
    clear(RED)
    # PyOpenGL turns an OpenGL error into an exception; a C program must call
    # glGetError itself, and otherwise gets a buffer nothing was written to
    try:
        read_raw(size, size, 1)
        say("direct read: no error")
    except GL.GLError as error:
        say(f"direct read: error {error.err:#06x} (GL_INVALID_OPERATION is 0x0502)")

    single: int = GL.glGenFramebuffers(1)
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, single)
    resolved: int = GL.glGenRenderbuffers(1)
    GL.glBindRenderbuffer(GL.GL_RENDERBUFFER, resolved)
    GL.glRenderbufferStorage(GL.GL_RENDERBUFFER, GL.GL_RGB8, size, size)
    GL.glFramebufferRenderbuffer(
        GL.GL_FRAMEBUFFER,
        GL.GL_COLOR_ATTACHMENT0,
        GL.GL_RENDERBUFFER,
        resolved,
    )
    GL.glBindFramebuffer(GL.GL_READ_FRAMEBUFFER, multisampled)
    GL.glBindFramebuffer(GL.GL_DRAW_FRAMEBUFFER, single)
    GL.glBlitFramebuffer(
        0,
        0,
        size,
        size,
        0,
        0,
        size,
        size,
        GL.GL_COLOR_BUFFER_BIT,
        GL.GL_NEAREST,
    )
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, single)
    blitted: np.ndarray = read_raw(size, size, 1).reshape(size, size, 3)
    say(f"after a blit to a single-sample one: first pixel {blitted[0, 0].tolist()}")
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, 0)
    GL.glViewport(0, 0, WIDTH, HEIGHT)


def srgb_framebuffer() -> None:
    """The same shader output read from an sRGB framebuffer, conversion off and on."""
    say("== sRGB framebuffer object, clear color 0.5")
    size: int = 16
    framebuffer: int = GL.glGenFramebuffers(1)
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, framebuffer)
    texture: int = GL.glGenTextures(1)
    GL.glBindTexture(GL.GL_TEXTURE_2D, texture)
    GL.glTexImage2D(
        GL.GL_TEXTURE_2D,
        0,
        GL.GL_SRGB8_ALPHA8,
        size,
        size,
        0,
        GL.GL_RGBA,
        GL.GL_UNSIGNED_BYTE,
        None,
    )
    GL.glFramebufferTexture2D(
        GL.GL_FRAMEBUFFER,
        GL.GL_COLOR_ATTACHMENT0,
        GL.GL_TEXTURE_2D,
        texture,
        0,
    )
    GL.glViewport(0, 0, size, size)
    enabled: bool
    for enabled in (False, True):
        if enabled:
            GL.glEnable(GL.GL_FRAMEBUFFER_SRGB)
        else:
            GL.glDisable(GL.GL_FRAMEBUFFER_SRGB)
        GL.glClearColor(0.5, 0.5, 0.5, 1.0)
        GL.glClear(GL.GL_COLOR_BUFFER_BIT)
        pixel: list[int] = read_raw(size, size, 1).reshape(size, size, 3)[0, 0].tolist()
        say(f"GL_FRAMEBUFFER_SRGB {'on' if enabled else 'off'}: read {pixel}")
    GL.glDisable(GL.GL_FRAMEBUFFER_SRGB)
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, 0)
    GL.glViewport(0, 0, WIDTH, HEIGHT)


def alpha() -> None:
    """What GL_RGBA returns for a framebuffer cleared with alpha 0."""
    say("== alpha")
    GL.glClearColor(1.0, 0.0, 0.0, 0.0)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT)
    RAW.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
    buffer: ctypes.Array[ctypes.c_ubyte] = (ctypes.c_ubyte * 4)()
    RAW.glReadPixels(0, 0, 1, 1, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, buffer)
    say(f"cleared with alpha 0, read as GL_RGBA: {list(buffer)}")


def main() -> int:
    """Open the window and run every case."""
    if not glfw.init():
        say("GLFW did not start")
        return 1
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, glfw.TRUE)
    glfw.window_hint(glfw.RESIZABLE, glfw.FALSE)
    window = glfw.create_window(WIDTH, HEIGHT, "screenshot traps", None, None)
    if not window:
        glfw.terminate()
        say("no window: is DISPLAY set?")
        return 1
    glfw.make_context_current(window)
    say(f"renderer: {GL.glGetString(GL.GL_RENDERER).decode()}")
    say(f"version: {GL.glGetString(GL.GL_VERSION).decode()}")
    say(f"framebuffer: {glfw.get_framebuffer_size(window)}")
    pack_alignment()
    row_order()
    viewport_and_scissor()
    multisampled_framebuffer()
    srgb_framebuffer()
    alpha()
    after_swap(window)
    glfw.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
