# Native MicroPython module builds

Use this kit to build a C module as a native `.mpy` for stock MicroPython
v1.29.0. It uses MicroPython's `dynruntime.mk` and emits native `.mpy` 6.3.

## Set up a module

Keep the source list and feature flags in your module's Makefile. Set `MPY_DIR`
to a checkout of MicroPython v1.29.0, set `ARCH` to your target, and include
`natmod/natmod.mk` from this repository. Install `pyelftools` and `ar` in the
Python environment used by Make.

For bindings shared with a firmware build, list the files the generator reads
in `NATMOD_BINDINGS` and set `NATMOD_BINDING_OBJ` to the object that includes
`natmod_init.c`. Guard the firmware's table definitions with
`#if !MICROPY_ENABLE_DYNRUNTIME` and put native feature settings in
`NATMOD_CONFIG`. The generated tables follow the compiler's feature settings,
including nested conditions. Use `NATMOD_GLOBALS` if your globals table is
named differently from `<module>_module_globals_table`. Include headers with
table fragments and any source with their string objects in `NATMOD_BINDINGS`.

`NATMOD_BINDINGS` does two jobs: the generator reads its tables from those
files, and the qstr scan reads their strings. A source the scan has to see
but whose tables the generator must not read, such as one with tables only a
firmware build uses, stays out of the list and gets its own line after the
include:

```make
$(CONFIG_H): ../src/mymodule_enc.c
```

A module built this way has a small wrapper in `natmod/` that includes the
firmware binding and the generated `natmod_init.c`, and is named in
`NATMOD_BINDING_OBJ`. See [hello](../examples/hello/hello.c) for the generated
form and the [template](../template/src/mod_mymodule.c) for a hand-written
`mpy_init`.

```sh
make -C examples/hello MPY_DIR=/path/to/micropython ARCH=x64
```

Set `NATMOD_LIBM=1` if your module needs math functions. For builds that patch
static tables at import, `NATMOD_PATCH_TABLES` in the C flags exposes qstrs and
type symbols to your builder. You can use `natmod_config.h` as its
`MP_CONFIGFILE`. Use `merge.ld` for the partial link and
`merge_again.ld` to append fixups after the first link. The relocation check in
`merge_link.py` can also run on that final object before `mpy_ld`.

## Put a module in its own repository

Copy [template](../template) into a new repository and rename `mymodule`
throughout. It gives you:

- `src/` for the C, and `natmod/Makefile`, which names the kit tag in
  `NATMOD_KIT_REF` and fetches that tag on the first build.
- A `.gitignore` that keeps build output and the fetched kit out of the tree.
- A `package.json` with the module's `version` and a `native_release` entry:
  `micropython`, `mpy`, `archs`, `asset` and `module`.
- A README with the `ARCH` table. Say in yours which boards the module has
  run on, and that a package folder or `.py` of the same name wins over the
  `.mpy`.

## Text and floats

The kit's `strlen`, `memcmp` and `memchr` in
[`natmod_libc.c`](natmod_libc.c) count and compare bytes, and
`mp_obj_str_get_data` returns a byte length. A one-character string such as
`"é"` is two bytes long. If your binding takes Unicode text, decode the UTF-8
yourself in the `MICROPY_ENABLE_DYNRUNTIME` branch, and keep the firmware's
`utf8_get_char` in the other branch.

The RV32IMC build has no floating point unless the Makefile asks for it.
[`natmod_prefix.h`](natmod_prefix.h) routes `mp_obj_get_float` and
`mp_obj_new_float` through doubles on RISC-V once floats are on, so a binding
that takes or returns a float needs floats turned on and
the compiler's conversion helpers linked in. Put this before the line that
includes `natmod.mk`:

```make
ifeq ($(ARCH),rv32imc)
MICROPY_FLOAT_IMPL = float
LINK_RUNTIME = 1
endif
```

Leave `LINK_RUNTIME` out if you set `NATMOD_LIBM = 1`: that links the
helpers too.

To leave floats off, keep the value a Python float object and let the
interpreter do the arithmetic through `mp_binary_op`, converting only the
final result to an integer.

## Tables other modules call

One C module can call another's functions without the linker knowing about
it: the provider publishes a table of function pointers as its module
attribute `_api`, and the consumer finds it by import and calls through it.
[`include/module_api.h`](include/module_api.h) has the lookup and its rules,
and [`include/module_api_head.h`](include/module_api_head.h) the header every
table starts with, which says its version and size so a mismatched consumer is
refused rather than misled. `natmod.mk` puts `include/` on the include path, so
write `#include "module_api.h"`. A native module fills its table in
`mpy_init` and stores it with `mp_obj_new_bytearray_by_ref`, and names
`MP_QSTR__api` and `MP_QSTR_ImportError` in one of its own `.c` files;
[`tests/module_api`](../tests/module_api) is a small working example.

## Traps

Native modules fail in ways a firmware build doesn't. These are grouped by
when you meet them.

### At build time

**A qstr isn't a constant.** In a native module `MP_QSTR_name` reads a table
the loader fills in at import, so it can't sit in a static initializer: the
compiler stops with `initializer element is not constant`. Build argument and
field tables as locals instead of `static`, with a macro that is `const` in a
native build and `static const` in firmware. For `mp_rom_map_elem_t` tables, [`gen_init.py`](gen_init.py)
writes the import-time code for you.

**`mpy_ld` finds qstrs by reading text.** It matches the literal `MP_QSTR_`
followed by a name on each line of the files it scans (your `SRC`,
`NATMOD_BINDINGS` and the kit's headers), comments included. A name made by
token pasting, such as `MP_QSTR_##name`, or by a macro that defines a type
never shows up, and the compiler reports the qstr as undeclared. Write each
such name out literally once in a scanned file, in a comment if you like.

**Link the math you call.** On x64 the kit's math library is MicroPython's
double-precision `lib/libm_dbl` plus single-precision wrappers
([`natmod_libm.c`](natmod_libm.c)). It has no `nearbyintf`, though MicroPython
supplies one in `lib/libm/nearbyintf.c`, so a call to it fails at link with
`undefined symbol: nearbyintf`. Add that file to `SRC` on x64.

**`NATMOD_CONFIG` is read before the kit's prefix.** `natmod.mk` forces each
file in `NATMOD_CONFIG` with `-include`, ahead of
[`natmod_prefix.h`](natmod_prefix.h). On windowed Xtensa the prefix selects
the setjmp-based `nlr_buf_t`, but `py/nlr.h` fixes that layout the first time
anything includes it. A config header that includes `py/nlr.h` first gets the
other layout, and the build stops with `has no member named 'jmpbuf'`. Define
the setjmp macro at the top of the header, as
[`natmod_config.h`](natmod_config.h) does, or keep `py/` headers out of it:

```c
#ifdef __XTENSA_WINDOWED_ABI__
#define MICROPY_NLR_SETJMP (1)
#endif
#include "py/nlr.h"
```

### At link time

**Mutable state must be a global in BSS.** `mpy_ld` can't load a `.data`
section (`.data non-empty`) and can't point code at a `static` BSS variable
(`fixed relocation to bss (bss variables can't be static)`). Declare the
storage without `static` and without an initializer, so it's zeroed at load
and reached through the GOT, and set any pointer or non-zero value in
`mpy_init`. Prefix the names with your module's, since they're global:

```c
int mymod_counts[4];        // not static, not initialized: zeroed at load
int *mymod_current;         // not "static int *cur = counts;"

mp_obj_t mpy_init(mp_obj_fun_bc_t *self, size_t n_args, size_t n_kw, mp_obj_t *args) {
    mymod_current = mymod_counts;
    // ...
}
```

### At load time

**Generated import code checks the object representation.** A module that
includes `natmod_init.c` raises `ImportError` before setting up its bindings
if the firmware uses a different representation. For example, the kit's
standard A build raises `hello.mpy needs object representation A` on the
Unix `longlong` variant, which uses C. The Arduino Giga, Portenta H7, Nicla
Vision, Opta, OpenMV N6 and AE3 also use C. If you write your own `mpy_init`,
include the check there. The `.mpy` header has no representation field.
The release evidence records the build's representation in its `.json`.

**Check an additional requirement before publishing your bindings.** Define
`NATMOD_IMPORT_CHECK` as the name of a `const char *` function that takes no
arguments, before you include `natmod_init.c`. Your function runs after the
object representation check and before the generated code sets up tables,
types or exports. Return `NULL` to continue the import, or a string literal
to raise `ImportError` with that message. Keep the check small so it can run
when the heap is tight.

A refused import doesn't give back the memory MicroPython's loader took for
the file, about the size of the `.mpy`, until the next soft reset: the loader
keeps a reference to the code before any of the module runs. On an RP2350
with 440 KB free, a 16.6 KB module refused 25 times ran the heap out. Import
a module once, and if it's refused, don't retry it in a loop.

**`ARCH` isn't the whole answer.** Check the chip, the firmware's float ABI
and the object representation:

| `ARCH` | Loads on | Doesn't |
|---|---|---|
| `x64` | Representation-A Unix port on x86-64 | Firmware with a different representation |
| `armv6m` | Cortex-M0 boards such as RP2040 | |
| `armv7emsp` | Representation-A Arm firmware built `-mfloat-abi=hard`, including RP2350 firmware that has MicroPython commit `7dea2c1e` | Representation-C STM32 firmware and RP2350 firmware before that commit, v1.29.0 included |
| `xtensawin` | ESP32, ESP32-S3 | ESP32-S2, if the file has float code |
| `rv32imc` | ESP32-C3, ESP32-C6, ESP32-P4 | |

Stock RP2350 Arm firmware before that commit is built `-mfloat-abi=softfp`,
which passes float arguments in integer registers. An `armv7emsp` file takes
them from float registers, so float code in it can't work there. A
`xtensawin` file with float code uses the ESP32's FPU instructions (`lsi`
and the like), which the ESP32-S2 doesn't have, so it can't run there. Each
module's README says which of these it has run on.

**A native object can outlive its module.** Native code reads its qstrs
through a table that belongs to the module's load context. Pop the module
from `sys.modules` and collect, and the context is freed while a decoder or
other object you handed out still calls into your code. Its attribute lookups
then fail (`'QRDecoder' object has no attribute 'width'`). Keep the table
pointer in BSS, which stays rooted, and test it by using an object after
you've popped its module and collected:

```c
const uint16_t *volatile mymod_native_qstrs;   // a global in BSS, so rooted

mp_obj_t mpy_init(mp_obj_fun_bc_t *self, size_t n_args, size_t n_kw, mp_obj_t *args) {
    mymod_native_qstrs = mp_native_qstr_table;
    // ...
}
```

With the generated `mpy_init`, set the pointer in your `NATMOD_IMPORT_CHECK`
function just before it returns `NULL`. That function runs once, before the
bindings are set up, so define it even if it has nothing else to check.

### At run time

**A caller's globals can shadow builtins.** Upstream's `dynruntime.h` finds
exception types and `int`, `bytes` and the rest with `mp_load_global`, and
that runs in the globals of whoever called your function. A module that wrote
`float = int` or `TypeError = ValueError` changed what a native method raised
or computed. [`natmod_shims.h`](natmod_shims.h) looks `MemoryError`,
`ImportError`, `ZeroDivisionError`, `float`, `slice`, `staticmethod` and the
other types up in the `builtins` module, which it loads once and keeps in
BSS. A call you write as `mp_load_global(MP_QSTR_name)` is still shadowable.

**Inline helpers bind their lookups early.** `dynruntime.h` expands its
macros where it defines each inline helper, so redefining `m_malloc_fail`
later doesn't reach the allocators, and `mp_obj_len`, `mp_obj_get_array` and
`mp_raise_OSError` have their own lookups. The kit redefines those helpers
themselves. If you call another one that raises, check whether it needs the
same.

Test every path that can raise or build an exception, helpers included.
Rebind the builtin in the module that calls your native method and call the
method from there. A callback defined in another module sees that module's
globals and hides the bug.
[check_get_array.py](../tests/natmod/check_get_array.py) shows the pattern.

**There's no finaliser allocator.** A native module can't allocate with a
finaliser, so nothing runs when the collector frees your object. Memory from
`m_malloc` goes back with it, but a lock, a flag or a handle held elsewhere
doesn't. Give the type a `deinit()` that is safe to call twice.

**Test a retry after the heap runs out.** When you port an engine that
allocates through libc-style calls, fail each allocation in turn, catch the
`MemoryError`, and run the same operation again. An operation that takes a
lock before it allocates leaves it held when the allocation raises.

**Give big test suites a bigger heap.** If your tests allocate large buffers,
run them on the Unix port with `-X heapsize=16M` or more.

## Pin the kit

Name a kit tag in your module, never a branch, so a local build and CI use the
same inputs. The [template Makefile](../template/natmod/Makefile) does it:

```make
NATMOD_KIT_REF ?= v0.2.2
```

It clones that tag into `.natmod-v0.2.2/` the first time you build. To try a
kit checkout of your own, pass `NATMOD_DIR=/path/to/micropython-natmod/natmod`.

## Release evidence

Build a release asset and its `.json` evidence together with:

```sh
make -C examples/hello MPY_DIR=/path/to/micropython ARCH=x64 \
  natmod-evidence NATMOD_ASSET="$PWD/dist/hello-x64.mpy"
```

The target cleans and rebuilds the module, then checks the object representation
with the binding's compiler flags. It writes the asset's basename, SHA-256 and
object representation to `hello-x64.mpy.json`. Set `NATMOD_BINDING_OBJ` to the
binding object; its C source must have the same basename.
