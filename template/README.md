One sentence that says what mymodule lets a MicroPython program do.

# mymodule

## Install

Download the file for your board from the latest release, rename it to
`mymodule.mpy` and copy it to the board's `lib` folder. It needs MicroPython
v1.29.0.

| ARCH | Chips | File |
|---|---|---|
| `x64` | Unix port on x86-64 | `mymodule-x64.mpy` |
| `xtensawin` | ESP32, ESP32-S3 | `mymodule-xtensawin.mpy` |
| `rv32imc` | ESP32-C3, ESP32-C6, ESP32-P4 | `mymodule-rv32imc.mpy` |
| `armv6m` | RP2040 | `mymodule-armv6m.mpy` |
| `armv7emsp` | STM32 with an FPU | `mymodule-armv7emsp.mpy` |

A folder or a `.py` file named `mymodule` on the import path is found before
the `.mpy`.

## Use

```python
import mymodule

print(mymodule.double(21))
```

It prints `42`.

## Build

Install a MicroPython v1.29.0 checkout, the compiler for your `ARCH`, and
`pyelftools` and `ar` with pip. Then:

```sh
make -C natmod MPY_DIR=/path/to/micropython ARCH=x64
```

`.github/workflows/build.yml` does this for every `ARCH`. To release, push the
tag `vX.Y.Z` and run that workflow with the tag and the commit it points at.

The first build fetches the
[micropython-natmod](https://github.com/PyDevices/micropython-natmod) kit.
