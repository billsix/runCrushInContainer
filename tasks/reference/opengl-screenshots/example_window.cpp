// A window that photographs itself, with the Dear ImGui windows or without.
//
// SDL2, OpenGL 3.3 core and Dear ImGui: an orange rectangle on a dark blue
// background, and one Dear ImGui window.  The Python example beside this file
// is the fuller one; this shows the same two reads in C++:
//
//     build the Dear ImGui frame          (nothing is drawn yet)
//     draw the scene
//     read here   -> the scene alone
//     ImGui::Render(), ImGui_ImplOpenGL3_RenderDrawData(...)
//     read here   -> the scene and the Dear ImGui windows
//     SDL_GL_SwapWindow                   (after this the back buffer is undefined)
//
// F12 writes screenshot.ppm with the windows, Shift+F12 screenshot-scene.ppm
// without.  With SCREENSHOT_PATH set it writes that file on frame
// SCREENSHOT_FRAME (default 6), with the windows unless SCREENSHOT_IMGUI=0, and
// exits 0.  The file is a binary PPM, which needs no library; `magick a.ppm
// a.png` converts it.  With stb_image_write.h, call
// stbi_flip_vertically_on_write(1) and stbi_write_png on the unflipped rows.
//
// Build, with IMGUI a Dear ImGui source tree that has backends/: compile this
// file with imgui.cpp, imgui_draw.cpp, imgui_tables.cpp, imgui_widgets.cpp,
// backends/imgui_impl_sdl2.cpp and backends/imgui_impl_opengl3.cpp, with
// -std=c++20 -I$IMGUI -I$IMGUI/backends, the flags `pkg-config --cflags --libs
// sdl2` prints, and -lGL.

#define GL_GLEXT_PROTOTYPES
#include <GL/gl.h>
#include <GL/glext.h>
#include <SDL.h>

#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <optional>
#include <string>
#include <vector>

#include "imgui.h"
#include "imgui_impl_opengl3.h"
#include "imgui_impl_sdl2.h"

namespace {

struct Picture {
  int width;
  int height;
  // rows of RGB bytes, top row first
  std::vector<std::uint8_t> pixels;
};

// The bound read framebuffer, top row first.  Call it after the drawing to be
// photographed and before the swap.
Picture read_framebuffer(const int width, const int height) {
  const auto row_bytes = static_cast<std::size_t>(width) * 3;
  std::vector<std::uint8_t> bottom_up(row_bytes * static_cast<std::size_t>(height));
  // rows are packed with no padding, whatever the width; the default of 4
  // pads each row when 3 * width is not a multiple of 4
  glPixelStorei(GL_PACK_ALIGNMENT, 1);
  glReadPixels(0, 0, width, height, GL_RGB, GL_UNSIGNED_BYTE, bottom_up.data());

  // OpenGL's row 0 is the bottom of the picture; a picture file's is the top
  Picture picture{width, height, std::vector<std::uint8_t>(bottom_up.size())};
  for (int row = 0; row < height; ++row) {
    const auto from = bottom_up.begin() + static_cast<std::ptrdiff_t>(row_bytes) * (height - 1 - row);
    std::copy(from, from + static_cast<std::ptrdiff_t>(row_bytes),
              picture.pixels.begin() + static_cast<std::ptrdiff_t>(row_bytes) * row);
  }
  return picture;
}

bool save_ppm(const Picture& picture, const std::string& path) {
  std::ofstream file(path, std::ios::binary);
  file << "P6\n" << picture.width << ' ' << picture.height << "\n255\n";
  file.write(reinterpret_cast<const char*>(picture.pixels.data()),
             static_cast<std::streamsize>(picture.pixels.size()));
  return file.good();
}

struct Request {
  std::string path;
  int frame;
  bool with_imgui;
};

// The picture asked for through the environment, if SCREENSHOT_PATH is set.
std::optional<Request> request_from_environment() {
  const char* const path = std::getenv("SCREENSHOT_PATH");
  if (path == nullptr || *path == '\0') {
    return std::nullopt;
  }
  const char* const frame = std::getenv("SCREENSHOT_FRAME");
  const char* const with_imgui = std::getenv("SCREENSHOT_IMGUI");
  return Request{path, frame != nullptr ? std::atoi(frame) : 6,
                 with_imgui == nullptr || std::string(with_imgui) != "0"};
}

void draw_scene(const int width, const int height) {
  glViewport(0, 0, width, height);
  glClearColor(26.0F / 255.0F, 51.0F / 255.0F, 77.0F / 255.0F, 1.0F);
  glClear(GL_COLOR_BUFFER_BIT);
  // the "scene": an orange rectangle in the right half, drawn as a scissored
  // clear so that the example needs no shader
  glEnable(GL_SCISSOR_TEST);
  glScissor(width / 2 + 40, height / 4, width / 4, height / 2);
  glClearColor(1.0F, 0.5F, 0.0F, 1.0F);
  glClear(GL_COLOR_BUFFER_BIT);
  glDisable(GL_SCISSOR_TEST);
}

}  // namespace

int main() {
  const std::optional<Request> request = request_from_environment();

  if (SDL_Init(SDL_INIT_VIDEO) != 0) {
    std::cerr << "SDL did not start: " << SDL_GetError() << '\n';
    return 1;
  }
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
  SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER, 1);
  SDL_Window* const window =
      SDL_CreateWindow("screenshot example", SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, 640,
                       480, SDL_WINDOW_OPENGL | SDL_WINDOW_ALLOW_HIGHDPI);
  if (window == nullptr) {
    std::cerr << "no window: " << SDL_GetError() << '\n';
    SDL_Quit();
    return 1;
  }
  const SDL_GLContext context = SDL_GL_CreateContext(window);
  SDL_GL_MakeCurrent(window, context);

  ImGui::CreateContext();
  // no imgui.ini: a saved window position from an earlier run would override
  // the one set below and make the picture depend on that run
  ImGui::GetIO().IniFilename = nullptr;
  ImGui_ImplSDL2_InitForOpenGL(window, context);
  ImGui_ImplOpenGL3_Init("#version 330 core");

  int status = 0;
  bool running = true;
  for (int frame = 0; running; ++frame) {
    SDL_Event event;
    while (SDL_PollEvent(&event) != 0) {
      ImGui_ImplSDL2_ProcessEvent(&event);
      if (event.type == SDL_QUIT) {
        running = false;
      }
    }

    // build the Dear ImGui frame; this draws nothing
    ImGui_ImplOpenGL3_NewFrame();
    ImGui_ImplSDL2_NewFrame();
    ImGui::NewFrame();
    ImGui::SetNextWindowPos(ImVec2(20.0F, 40.0F), ImGuiCond_Always);
    ImGui::SetNextWindowSize(ImVec2(220.0F, 120.0F), ImGuiCond_Always);
    ImGui::Begin("Controls");
    ImGui::TextUnformatted("F12: screenshot");
    ImGui::TextUnformatted("Shift+F12: scene only");
    ImGui::End();
    const bool key_pressed = ImGui::IsKeyPressed(ImGuiKey_F12);
    const bool scene_only_key = key_pressed && ImGui::GetIO().KeyShift;
    const bool with_imgui_key = key_pressed && !scene_only_key;

    // the drawable's size, not the window's: they differ on a HiDPI display
    int width = 0;
    int height = 0;
    SDL_GL_GetDrawableSize(window, &width, &height);
    const bool on_this_frame = request.has_value() && frame == request->frame;
    draw_scene(width, height);

    // the scene alone: Dear ImGui has not drawn yet
    if (scene_only_key) {
      save_ppm(read_framebuffer(width, height), "screenshot-scene.ppm");
    }
    if (on_this_frame && !request->with_imgui) {
      status = save_ppm(read_framebuffer(width, height), request->path) ? 0 : 1;
      break;
    }

    ImGui::Render();
    ImGui_ImplOpenGL3_RenderDrawData(ImGui::GetDrawData());

    // the scene and the Dear ImGui windows: after the backend drew them,
    // before the swap
    if (with_imgui_key) {
      save_ppm(read_framebuffer(width, height), "screenshot.ppm");
    }
    if (on_this_frame) {
      status = save_ppm(read_framebuffer(width, height), request->path) ? 0 : 1;
      break;
    }

    SDL_GL_SwapWindow(window);
  }

  ImGui_ImplOpenGL3_Shutdown();
  ImGui_ImplSDL2_Shutdown();
  ImGui::DestroyContext();
  SDL_GL_DeleteContext(context);
  SDL_DestroyWindow(window);
  SDL_Quit();
  return status;
}
