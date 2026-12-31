# How an OpenGL program is structured: pipeline objects, and state set in blocks

**Reference document** — two rules for the maintainer's OpenGL programs, in Python, C++
and C. Read on demand (NOT auto-loaded). Update in place. States what is **true now**,
agent-facing. (Written 2026-12-31 — William Emerison Six <billsix@gmail.com> asked for
both patterns and for this document — from what was built and checked that day in
github.com/billsix/geometricalgebra.)

> **Shared across both sandboxes — two byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/opengl-program-structure.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/opengl-program-structure.md`. The copy in runCrushInContainer
> (github.com/billsix/runCrushInContainer):
> `tasks/reference/opengl-program-structure.md`, mounted in a Crush session at
> `~/.config/crush/reference/opengl-program-structure.md`. Edit the canonical, then
> re-copy it over the other.

**When to read it:** before writing or reviewing an OpenGL or other 3D graphics program
that uses shaders, in any language.

**The two rules:**

1. **One pipeline object per shader program.** A small immutable record, named for the
   program, holds the program's handle and the locations of that program's own uniforms
   and attributes, and one function builds it.
2. **A call that changes what is current goes in a block that puts it back.** Making a
   program, vertex array, buffer, texture or framebuffer current, or turning a
   capability on or off, is done for a block of code; when the block ends, however it
   ends, the state goes back.

Related: `opengl-screenshots-with-readpixels.md` (how to see what the program drew) and
`imgui-native-and-webassembly.md` (Dear ImGui), both beside this file.

## Rule 1: one pipeline object per shader program

```python
@dataclasses.dataclass(frozen=True)
class UniformColorPipeline:
    """``uniform_color.vert`` + ``passthrough.frag``: one color for the whole
    draw call, set through ``u_color``."""

    program: int
    u_m: int
    u_v: int
    u_p: int
    u_color: int
    attr_position: int


def build_uniform_color_pipeline(shader_dir: str) -> UniformColorPipeline:
    """Compile the program from ``shader_dir`` and look up its locations."""
    program: int = compile_program("uniform_color.vert", "passthrough.frag", shader_dir)
    return UniformColorPipeline(
        program=program,
        u_m=GL.glGetUniformLocation(program, "mMatrix"),
        u_v=GL.glGetUniformLocation(program, "vMatrix"),
        u_p=GL.glGetUniformLocation(program, "pMatrix"),
        u_color=GL.glGetUniformLocation(program, "color"),
        attr_position=GL.glGetAttribLocation(program, "position"),
    )
```

What it holds, and what it does not:

- **The program and its own locations, and nothing else.** Uniform fields start `u_`,
  attribute fields `attr_`. The class is named for the program, and its docstring names
  the shader files.
- **No field that only another program has.** With one class per program, a draw routine
  that reaches for a uniform its program lacks is an attribute error to the type
  checker. In one shared class with optional fields, the missing location is `-1`, and
  OpenGL ignores a `glUniform*` call on `-1` without an error: nothing is drawn wrong
  loudly, a value is silently not set.
- **No vertex arrays, buffers or meshes.** One program draws many meshes, so a mesh is
  an argument of the draw routine, not a field of the pipeline.
- **A builder function per program,** which compiles and links it and looks up every
  location once. Draw routines never call `glGetUniformLocation`.
- **No base class or protocol.** A helper that sets the matrices takes the three
  locations as integers; nothing needs "any pipeline" as a type.

Where it comes from and where to see it:
github.com/billsix/Programming3DComputerGraphics
`src/programming3dcomputergraphics/demos/demo21/demo21.py` (`TrianglePipeline`,
`GroundPipeline`, with a comment above the first that explains the pattern);
github.com/billsix/geometricalgebra `src/gacalc/gl/shader_pipelines.py` and
`labels.BillboardPipeline`, and the rule in its `tasks/reference/gl-toolkit.md` ("One
pipeline object per shader program"). The older shape, one shared class with `-1`
fields, is still in that repository's `_pipeline.Pipeline` for `cayley_gl`'s five
programs; do not copy it into new code.

## Rule 2: state is set for a block and put back

OpenGL keeps a current program, vertex array, buffers, textures and framebuffer, and a
set of capabilities that are on. A draw call uses whichever are current. Code that sets
one and does not put it back leaves it set for everything drawn later, in that frame and
the next.

```python
with gl_state.use_program(pipeline.program), gl_state.bound_vertex_array(mesh.vao):
    GL.glUniform3f(pipeline.u_color, *color)
    GL.glDrawArrays(GL.GL_LINES, 0, mesh.count)
# here no program is current, and the window's default vertex array is bound
```

Each manager is a `contextlib.contextmanager` function with the reset in a `finally`,
the form a matrix stack's push and pop take:

```python
@contextlib.contextmanager
def use_program(program: int) -> typing.Generator[None]:
    """Make ``program`` current for the block; afterwards none is."""
    GL.glUseProgram(program)
    try:
        yield
    finally:
        GL.glUseProgram(0)
```

### The calls, and what each goes back to

| Call | Manager (gacalc's name) | Afterwards |
| -- | -- | -- |
| `glUseProgram` | `use_program(program)` | program 0 |
| `glBindVertexArray` | `bound_vertex_array(vertex_array)` | the window's default vertex array, not 0 |
| `glBindBuffer` | `bound_buffer(target, buffer)` | buffer 0 on that target |
| `glBindTexture`, `glActiveTexture` | `bound_texture(target, texture, unit)` | texture 0 on that unit; `GL_TEXTURE0` active |
| `glBindFramebuffer` | `bound_framebuffer(target, framebuffer)` | framebuffer 0, the window's |
| `glEnable` | `enabled(*capabilities)` | each capability as it was |
| `glDisable` | `disabled(*capabilities)` | each capability as it was |

- **The vertex array is the exception to 0.** A core-profile context has no usable
  vertex array 0, and Apple's driver refuses a draw or an attribute call made while 0 is
  bound (Mesa and NVIDIA let it pass, so the fault shows only on a Mac). A window makes
  one vertex array of its own at startup and keeps it bound whenever no mesh's is;
  `bound_vertex_array` goes back to that one. Never write `glBindVertexArray(0)` in a
  core-profile program.
- **A binding goes back to its default, not to what it was before.** Finding out what
  was bound takes a `glGet*` round trip to the driver, and "always the default" is a
  state every routine can count on at its start.
- **So blocks of one kind do not nest.** Leaving an inner `use_program` block leaves no
  program current for the rest of the outer one. A helper that is called inside a
  `use_program` block does not open its own; its caller makes the program current, and
  the helper says so in a comment. Nothing checks this at run time.
- **A capability goes back to what it was,** read once with `glIsEnabled` on entry.
  Capabilities have no one default: one pane of a window draws with blending on and the
  next with it off, and code both call must leave each as it found it. (The agent's
  choice in gacalc on 2026-12-31; the maintainer had asked for "the default" with the
  bindings in mind, and has not yet reviewed this part.)
- **Calls that set a value are made directly:** `glViewport`, `glScissor`,
  `glBlendFunc`, `glPolygonOffset`, `glHint`, `glClearColor`. Set one inside the block
  of the capability it belongs to. A framebuffer block does not change the viewport: set
  it inside the block for the framebuffer's size, and again after it.
- **`GL_ELEMENT_ARRAY_BUFFER` belongs to the bound vertex array.** Leaving its block
  while the vertex array is still bound takes the index buffer away from that vertex
  array. `GL_ARRAY_BUFFER` is safe to unbind: a vertex array remembers the buffer each
  attribute was pointed at.
- **Per-frame setup is one block around the frame's drawing,** not a list of `glEnable`
  calls at the top of the frame that nothing undoes.
- **A `begin()` / `end()` pair** (a renderer whose caller draws between the two) keeps
  its managers in a `contextlib.ExitStack` that `end()` closes.
- **Dear ImGui's OpenGL renderer needs no care here.** It saves the program, active
  texture unit, array and element buffers, vertex array and the capabilities it sets
  before it draws, and restores them (`imgui_bundle` 1.93's
  `python_backends/opengl_backend_programmable.py`, read 2026-12-31).

### What it costs

Timed in plain Python with a stand-in for the GL call (200,000 runs): two bare calls 91
ns, a `contextlib.contextmanager` block 735 ns, a class with `__enter__` and `__exit__`
212 ns. At 100 blocks a frame the generator form adds 0.065 ms to a 16.7 ms frame. A
real frame was not timed.

### How a project checks it

A step of the format gate reads the source and fails on a direct call to a wrapped
function outside the module that defines the managers:
github.com/billsix/geometricalgebra `tools/check_gl_state_calls.py`. It is Python that
walks the files, not `git grep`, because the gate runs inside an image that has no
`git`. A line that must stay direct carries a comment that says why
(`# gl-state: the window's default, set once`). The managers are tested without a
window, by replacing the module's `GL` with an object that records the calls
(`tests/test_gl_state.py` there).

A refactor to this pattern should leave every picture unchanged. Take pictures before
and after with `glReadPixels` and compare the files byte for byte
(`opengl-screenshots-with-readpixels.md`); in gacalc nine pictures of three programs
were identical at each commit.

### Where it is shown working

github.com/billsix/geometricalgebra: `src/gacalc/gl/gl_state.py` (the managers),
`grapher2d.py`, `grapher3d.py`, `labels.py`, `cayley_gl.py` (the callers), and the rule
in `tasks/reference/gl-toolkit.md` ("GL state is set in context managers").
github.com/billsix/Programming3DComputerGraphics will import the same module in its
later demos once a gacalc release carries it (its
`tasks/gl-global-state-in-context-managers.md`); its early demos keep the bare calls on
purpose, so that a reader sees the call before the block that wraps it. The model for
the form is that repository's `mathutils.push_transformation`.

## In C++

The pipeline object is a struct per program, built by one function. The block is a scope
guard: a class whose constructor sets the state and whose destructor puts it back, not
copyable, held in a `const` local. Both examples were checked with
`g++ -std=c++20 -Wall -Wextra -Wpedantic -fsyntax-only` and `gcc -std=c23` with the same
warnings; they were not linked or run, and no project of the maintainer's uses them yet.

```cpp
// One shader program and the locations of its own uniforms and attributes.
struct UniformColorPipeline {
  GLuint program;
  GLint u_mvp;
  GLint u_color;
  GLint attr_position;
};

UniformColorPipeline build_uniform_color_pipeline(const GLuint program) {
  return UniformColorPipeline{
      .program = program,
      .u_mvp = glGetUniformLocation(program, "mvp"),
      .u_color = glGetUniformLocation(program, "color"),
      .attr_position = glGetAttribLocation(program, "position"),
  };
}

// Makes a program current for the enclosing scope; none is current after it.
class UseProgram {
public:
  explicit UseProgram(const GLuint program) { glUseProgram(program); }
  ~UseProgram() { glUseProgram(0); }
  UseProgram(const UseProgram &) = delete;
  UseProgram &operator=(const UseProgram &) = delete;
};

// Binds a vertex array for the enclosing scope, then the window's default one.
class BoundVertexArray {
public:
  BoundVertexArray(const GLuint vertex_array, const GLuint default_vertex_array)
      : default_vertex_array_(default_vertex_array) {
    glBindVertexArray(vertex_array);
  }
  ~BoundVertexArray() { glBindVertexArray(default_vertex_array_); }
  BoundVertexArray(const BoundVertexArray &) = delete;
  BoundVertexArray &operator=(const BoundVertexArray &) = delete;

private:
  GLuint default_vertex_array_;
};

void draw_lines(const UniformColorPipeline &pipeline, const GLuint vertex_array,
                const GLuint default_vertex_array, const GLsizei count) {
  const UseProgram program_in_use{pipeline.program};
  const BoundVertexArray vertex_array_bound{vertex_array, default_vertex_array};
  glUniform3f(pipeline.u_color, 1.0F, 1.0F, 1.0F);
  glDrawArrays(GL_LINES, 0, count);
}
```

The guard takes the default vertex array as an argument because a guard has nowhere else
to read it from without a global.

## In C

A struct per program, as in C++ (`struct uniform_color_pipeline`). C has no destructor,
so the block is a set call and a reset call in one function, with the reset on every
path out. A function with more than one exit reaches the reset through one label:

```c
static bool upload(GLuint buffer, const float *vertices, GLsizeiptr size) {
  bool uploaded = false;
  glBindBuffer(GL_ARRAY_BUFFER, buffer);
  if (vertices == NULL || size <= 0) {
    goto unbind;
  }
  glBufferData(GL_ARRAY_BUFFER, size, vertices, GL_DYNAMIC_DRAW);
  uploaded = true;
unbind:
  glBindBuffer(GL_ARRAY_BUFFER, 0);
  return uploaded;
}

void draw_lines(const struct uniform_color_pipeline *pipeline,
                GLuint vertex_array, GLuint default_vertex_array,
                GLsizei count) {
  glUseProgram(pipeline->program);
  glBindVertexArray(vertex_array);
  glUniform3f(pipeline->u_color, 1.0F, 1.0F, 1.0F);
  glDrawArrays(GL_LINES, 0, count);
  glBindVertexArray(default_vertex_array);
  glUseProgram(0);
}
```

A function with a single exit sets, draws and resets in a straight line. Do not hide the
pair in a macro that opens a brace in one place and closes it in another.

## Not covered

Fixed-function OpenGL (`glPushMatrix`, `glPushAttrib`), Vulkan, WebGL, and a program
with more than one GL context (the default vertex array is then one per context).
