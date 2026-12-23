# Debuggers in a project container (gdb, lldb)

**Reference document.** What stops a person from debugging a program inside a project's
container, and what each project that ships a debugger must do about it. Mirrored in
github.com/billsix/runCrushInContainer. From github.com/billsix/spimulator
(`tasks/archive/2026/12/23/debug-the-examples-in-the-container.md`, 2026-12-23) and
github.com/billsix/apue.

## Check these first: they look like a debugger fault and are not

1. **Does the debug binary exist where the person is?** A binary the image built into
   the project's folder is hidden once `make shell` mounts the checkout over that
   folder. Build it from `shell.sh`, or install it outside the mounted path.
2. **Was the program built with `-g`?** Without it the debugger stops, has no line to
   show, and the next step runs to the end. Every documented build command needs it, not
   only the Makefile's debug target.
3. **Does the function you break on exist, and is it C?** A freestanding program may
   have only `_start`, or an assembly `_start` that has no C lines.

In spimulator all three were wrong at once, and the failure was put down to address
randomization, which was only printing a warning.

## Address space layout randomization (ASLR)

By default both debuggers start the program with ASLR off, through the `personality`
system call. A container's seccomp filter may refuse that call.

| Debugger | When the call is refused | Message |
| -- | -- | -- |
| gdb | warns and carries on | `Error disabling address space randomization` |
| lldb | does not start the program | `personality set failed` |

There are two consistent ways to set a project up. **Choose the debugger's setting and
the run flags together**; one without the other is the bug.

|  | Debugger setting | Run flags | Use it when |
| -- | -- | -- | -- |
| **Leave ASLR on** (default) | gdb: `set disable-randomization off`; lldb: `settings set target.disable-aslr false` | none | almost always |
| **Let it be turned off** | the debuggers' defaults | `--security-opt seccomp=unconfined` | addresses must be the same on every run |

- With ASLR on, the stack and a position-independent program move between runs. A
  program linked at a fixed address (`-no-pie`, or `-static -nostdlib`) keeps its code
  addresses.
- apue also passes `--cap-add=SYS_ADMIN`. Whether that is needed was not tested; try
  without it first.
- Inside the sandbox, a nested container's own `seccomp=unconfined` changes nothing: the
  sandbox's filter still applies.
- The two settings go in `/root/.gdbinit` and `/root/.lldbinit`, through
  `entrypoint/dotfiles/`.

## Test it

A project that ships a debugger tests it, in batch mode, in its own suite: build a
program with the documented command, break, run, step, print a variable, and fail unless
the debugger stopped on two different source lines. The debugger's exit status is not
enough: `gdb -batch` exits 0 when it never stopped. `examples/tests/check-debugging.sh`
in spimulator is a working example.
