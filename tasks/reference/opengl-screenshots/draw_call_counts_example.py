"""Find which draw call of a frame draws nothing, or wipes the others.

    python draw_call_counts_example.py

Draws one frame of ``example_window.py``'s triangle with two faults put in on
purpose, a draw call with no program bound and a stray clear, and prints
``screenshot.DrawCallCounts``'s report: the count of non-background pixels
after each call.  The call whose count does not rise drew nothing; the call
whose count falls erased the picture.
"""

import sys

import glfw
from OpenGL import GL

import example_window
import screenshot


def main() -> int:
    """Open a window, draw the faulty frame once and print the counts."""
    if not glfw.init():
        return 1
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, glfw.TRUE)
    window = glfw.create_window(640, 480, "draw call counts", None, None)
    if not window:
        glfw.terminate()
        return 1
    glfw.make_context_current(window)
    program: int
    vertex_array: int
    program, vertex_array = example_window.make_triangle()
    width: int
    height: int
    width, height = glfw.get_framebuffer_size(window)
    counts: screenshot.DrawCallCounts = screenshot.DrawCallCounts(
        width=width,
        height=height,
        background=example_window.BACKGROUND,
    )

    GL.glViewport(0, 0, width, height)
    GL.glClearColor(26 / 255.0, 51 / 255.0, 77 / 255.0, 1.0)
    GL.glClear(GL.GL_COLOR_BUFFER_BIT)
    counts.after("clear")
    # fault 1: no program is bound, so this draw call produces no fragments
    GL.glUseProgram(0)
    GL.glBindVertexArray(vertex_array)
    GL.glDrawArrays(GL.GL_TRIANGLES, 0, 3)
    counts.after("triangle, no program")
    GL.glUseProgram(program)
    GL.glDrawArrays(GL.GL_TRIANGLES, 0, 3)
    counts.after("triangle")
    # fault 2: a clear after the drawing
    GL.glClear(GL.GL_COLOR_BUFFER_BIT)
    counts.after("stray clear")

    sys.stdout.write(counts.report() + "\n")
    glfw.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
