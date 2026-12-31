"""A window that photographs itself, with the Dear ImGui windows or without.

GLFW, PyOpenGL and imgui_bundle: one triangle on a dark blue background, and one
Dear ImGui window.  It shows where in a frame each read goes:

    build the Dear ImGui frame      (nothing is drawn yet)
    draw the scene
    read here     -> the scene alone
    imgui.render(), impl.render(...)
    read here     -> the scene and the Dear ImGui windows
    swap buffers                    (after this the back buffer is undefined)

Asked for by the user: F12 writes ``screenshot-<time>.png`` in the working
directory (or ``SCREENSHOT_DIR``) with the windows, Shift+F12 writes
``screenshot-<time>-scene.png`` without them.

Asked for by an agent or a test: ``SCREENSHOT_PATH``, ``SCREENSHOT_FRAME`` and
``SCREENSHOT_IMGUI`` (see ``screenshot.py``); the program writes the picture and
exits 0.  ``SCREENSHOT_SCALE=2`` instead draws the scene once more into an
offscreen framebuffer twice the window's size and saves that, without windows.

    SCREENSHOT_PATH=out/with.png python example_window.py
    SCREENSHOT_PATH=out/scene.png SCREENSHOT_IMGUI=0 python example_window.py
    SCREENSHOT_PATH=out/big.png SCREENSHOT_SCALE=2 python example_window.py
"""

import ctypes
import datetime
import os
import pathlib
import sys

import glfw
import numpy as np
from imgui_bundle import imgui
from imgui_bundle.python_backends.glfw_backend import GlfwRenderer
from OpenGL import GL
from OpenGL.GL import shaders

import screenshot

WIDTH: int = 640
HEIGHT: int = 480
#: The clear color, as the bytes a read returns for it.
BACKGROUND: tuple[int, int, int] = (26, 51, 77)
#: Where the Dear ImGui window is put, in pixels from the top-left corner.
WINDOW_POSITION: tuple[float, float] = (20.0, 40.0)
WINDOW_SIZE: tuple[float, float] = (220.0, 120.0)

VERTEX_SHADER: str = """
#version 330 core
layout (location = 0) in vec2 position;
layout (location = 1) in vec3 color;
out vec3 vertex_color;
void main() {
    vertex_color = color;
    gl_Position = vec4(position, 0.0, 1.0);
}
"""

FRAGMENT_SHADER: str = """
#version 330 core
in vec3 vertex_color;
out vec4 fragment_color;
void main() {
    fragment_color = vec4(vertex_color, 1.0);
}
"""

# x, y, red, green, blue for each corner: a triangle in the right half of the
# window, clear of the Dear ImGui window on the left
TRIANGLE: np.ndarray = np.array(
    [
        [0.1, -0.6, 1.0, 0.0, 0.0],
        [0.9, -0.6, 0.0, 1.0, 0.0],
        [0.5, 0.6, 0.0, 0.0, 1.0],
    ],
    dtype=np.float32,
)


def make_triangle() -> tuple[int, int]:
    """The shader program and the vertex array of the triangle."""
    program: int = shaders.compileProgram(
        shaders.compileShader(VERTEX_SHADER, GL.GL_VERTEX_SHADER),
        shaders.compileShader(FRAGMENT_SHADER, GL.GL_FRAGMENT_SHADER),
    )
    vertex_array: int = GL.glGenVertexArrays(1)
    GL.glBindVertexArray(vertex_array)
    buffer: int = GL.glGenBuffers(1)
    GL.glBindBuffer(GL.GL_ARRAY_BUFFER, buffer)
    GL.glBufferData(GL.GL_ARRAY_BUFFER, TRIANGLE.nbytes, TRIANGLE, GL.GL_STATIC_DRAW)
    stride: int = 5 * TRIANGLE.itemsize
    GL.glEnableVertexAttribArray(0)
    GL.glVertexAttribPointer(0, 2, GL.GL_FLOAT, GL.GL_FALSE, stride, None)
    GL.glEnableVertexAttribArray(1)
    GL.glVertexAttribPointer(
        1,
        3,
        GL.GL_FLOAT,
        GL.GL_FALSE,
        stride,
        ctypes.c_void_p(2 * TRIANGLE.itemsize),
    )
    return program, vertex_array


def draw_scene(program: int, vertex_array: int, width: int, height: int) -> None:
    """Clear to the background and draw the triangle, into the bound framebuffer."""
    GL.glViewport(0, 0, width, height)
    GL.glClearColor(
        BACKGROUND[0] / 255.0,
        BACKGROUND[1] / 255.0,
        BACKGROUND[2] / 255.0,
        1.0,
    )
    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
    GL.glUseProgram(program)
    GL.glBindVertexArray(vertex_array)
    GL.glDrawArrays(GL.GL_TRIANGLES, 0, 3)


def read_scene_offscreen(
    program: int,
    vertex_array: int,
    width: int,
    height: int,
) -> np.ndarray:
    """Draw the scene into a framebuffer of the given size and read it.

    The size need not be the window's.  The window's own framebuffer is bound
    again before returning.
    """
    framebuffer: int = GL.glGenFramebuffers(1)
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, framebuffer)
    color: int = GL.glGenRenderbuffers(1)
    GL.glBindRenderbuffer(GL.GL_RENDERBUFFER, color)
    GL.glRenderbufferStorage(GL.GL_RENDERBUFFER, GL.GL_RGB8, width, height)
    GL.glFramebufferRenderbuffer(
        GL.GL_FRAMEBUFFER,
        GL.GL_COLOR_ATTACHMENT0,
        GL.GL_RENDERBUFFER,
        color,
    )
    depth: int = GL.glGenRenderbuffers(1)
    GL.glBindRenderbuffer(GL.GL_RENDERBUFFER, depth)
    GL.glRenderbufferStorage(
        GL.GL_RENDERBUFFER,
        GL.GL_DEPTH_COMPONENT24,
        width,
        height,
    )
    GL.glFramebufferRenderbuffer(
        GL.GL_FRAMEBUFFER,
        GL.GL_DEPTH_ATTACHMENT,
        GL.GL_RENDERBUFFER,
        depth,
    )
    status: int = GL.glCheckFramebufferStatus(GL.GL_FRAMEBUFFER)
    if status != GL.GL_FRAMEBUFFER_COMPLETE:
        raise RuntimeError(f"offscreen framebuffer is incomplete: {status:#x}")
    draw_scene(program, vertex_array, width, height)
    pixels: np.ndarray = screenshot.read_framebuffer(width, height)
    GL.glBindFramebuffer(GL.GL_FRAMEBUFFER, 0)
    GL.glDeleteRenderbuffers(2, [color, depth])
    GL.glDeleteFramebuffers(1, [framebuffer])
    return pixels


def timestamped_path(suffix: str) -> pathlib.Path:
    """``screenshot-<time><suffix>.png`` in ``SCREENSHOT_DIR`` or the working directory."""
    stamp: str = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    return pathlib.Path(os.environ.get("SCREENSHOT_DIR", ".")) / (
        f"screenshot-{stamp}{suffix}.png"
    )


def main() -> int:
    """Open the window and run until it is closed or the asked-for picture is written."""
    request: screenshot.ScreenshotRequest | None = (
        screenshot.ScreenshotRequest.from_environment()
    )
    scale: int = int(os.environ.get("SCREENSHOT_SCALE", "1"))

    if not glfw.init():
        sys.stderr.write("GLFW did not start\n")
        return 1
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, glfw.TRUE)
    window = glfw.create_window(WIDTH, HEIGHT, "screenshot example", None, None)
    if not window:
        glfw.terminate()
        sys.stderr.write("no window: is DISPLAY set?\n")
        return 1
    glfw.make_context_current(window)

    imgui.create_context()
    # no imgui.ini: a saved window position from an earlier run would override
    # the one set below and make the picture depend on that run
    imgui.get_io().set_ini_filename("")
    impl: GlfwRenderer = GlfwRenderer(window)

    program: int
    vertex_array: int
    program, vertex_array = make_triangle()
    brightness: float = 0.5
    frame: int = 0
    while not glfw.window_should_close(window):
        glfw.poll_events()
        impl.process_inputs()

        # build the Dear ImGui frame; this draws nothing
        imgui.new_frame()
        imgui.set_next_window_pos(WINDOW_POSITION, imgui.Cond_.always)
        imgui.set_next_window_size(WINDOW_SIZE, imgui.Cond_.always)
        imgui.begin("Controls")
        imgui.text("F12: screenshot")
        imgui.text("Shift+F12: scene only")
        brightness = imgui.slider_float("brightness", brightness, 0.0, 1.0)[1]
        imgui.end()
        key_pressed: bool = imgui.is_key_pressed(imgui.Key.f12)
        scene_only_key: bool = key_pressed and imgui.get_io().key_shift
        with_imgui_key: bool = key_pressed and not scene_only_key

        # the framebuffer's size, not the window's: they differ on a HiDPI display
        width: int
        height: int
        width, height = glfw.get_framebuffer_size(window)
        on_this_frame: bool = request is not None and frame == request.frame
        draw_scene(program, vertex_array, width, height)

        # the scene alone: Dear ImGui has not drawn yet
        if scene_only_key:
            screenshot.save_png(
                screenshot.read_framebuffer(width, height),
                timestamped_path("-scene"),
            )
        if request is not None and on_this_frame and scale != 1:
            screenshot.save_png(
                read_scene_offscreen(
                    program,
                    vertex_array,
                    width * scale,
                    height * scale,
                ),
                request.path,
            )
            break
        if request is not None and on_this_frame and not request.with_imgui:
            screenshot.save_png(
                screenshot.read_framebuffer(width, height),
                request.path,
            )
            break

        imgui.render()
        impl.render(imgui.get_draw_data())

        # the scene and the Dear ImGui windows: after the backend drew them,
        # before the swap
        if with_imgui_key:
            screenshot.save_png(
                screenshot.read_framebuffer(width, height),
                timestamped_path(""),
            )
        if request is not None and on_this_frame:
            screenshot.save_png(
                screenshot.read_framebuffer(width, height),
                request.path,
            )
            break

        glfw.swap_buffers(window)
        frame += 1

    impl.shutdown()
    glfw.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
