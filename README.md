# MicroPython native module kit

Build a C module as a native `.mpy` that stock MicroPython v1.29.0 imports
from its filesystem, with no firmware rebuild.

The kit adds what MicroPython's `dynruntime.mk` leaves out: more of the
runtime API, the libc and math functions C code expects, linking of several
source files, and import code generated from a firmware module's own binding
tables.

## Quick start

On Linux, with `gcc`, `make`, `git`, `pkg-config` and `libffi-dev`:

```sh
git clone https://github.com/PyDevices/micropython-natmod
cd micropython-natmod
git clone --depth 1 --branch v1.29.0 https://github.com/micropython/micropython
make -C micropython/mpy-cross
make -C micropython/ports/unix submodules
make -C micropython/ports/unix

python3 -m venv .venv && . .venv/bin/activate
pip install pyelftools ar
make -C examples/hello MPY_DIR="$PWD/micropython" ARCH=x64
micropython/ports/unix/build-standard/micropython examples/hello/test_hello.py
```

The last command prints:

```text
hello: all checks passed
```

[examples/hello](examples/hello) is one function and one small type in C.

## Choose your ARCH

| `ARCH` | Boards | Compiler |
|---|---|---|
| `x64` | Unix port on x86-64 | the host's `gcc` |
| `xtensawin` | ESP32, ESP32-S3 | Espressif's `xtensa-esp-elf` |
| `rv32imc` | ESP32-C3, ESP32-C6, ESP32-P4 | `gcc-riscv64-unknown-elf` and `picolibc-riscv64-unknown-elf` |
| `armv6m` | RP2040 | `gcc-arm-none-eabi` and `libnewlib-arm-none-eabi` |
| `armv7emsp` | STM32 with an FPU | `gcc-arm-none-eabi` and `libnewlib-arm-none-eabi` |

`ARCH` isn't the whole answer: float ABI and object representation matter too.
Check [what each file loads on](natmod/README.md#at-load-time) before you
publish one.

Change `ARCH` with a clean tree (`make clean` first): the `.mpy` has the same
name for every one.

## Make your own module

Copy [template](template) into a new repository. Its Makefile names a tag of
this kit and fetches it on the first build:

```make
NATMOD_KIT_REF ?= v0.1.0
```

The [template's workflow](template/.github/workflows/build.yml) builds and tests
your module for every `ARCH` on each push, and releases a tag you name. To
move to a newer kit, change the tag in both files. The [build guide](natmod/README.md)
has the Makefile settings and the traps native modules fall into.

[Build guide](natmod/README.md) · [Examples](examples) · [Roadmap](ROADMAP.md)

Made by [PyDevices](https://pydevices.com).
