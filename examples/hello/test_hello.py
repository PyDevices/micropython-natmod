# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT
"""Import the hello native module and call it.

Shows that a `.mpy` built with the kit loads on stock MicroPython and that
its function and its type work.

Needs: MicroPython v1.29.0 and `hello.mpy`, built for that machine, beside
this file.

Run it:

    micropython test_hello.py

Pass `--reject-repr` on the 32-bit Unix `longlong` variant with an x86
`hello.mpy` to check that the import raises `ImportError`.

Tested on: MicroPython v1.29.0 Unix x86-64 standard and x86 longlong.
"""

import sys

if sys.argv[1:] == ["--reject-repr"]:
    try:
        import hello
    except ImportError as error:
        assert str(error) == "hello.mpy needs object representation A", error
        assert "hello" not in sys.modules
        print("ImportError: %s" % error)
    else:
        raise AssertionError("hello.mpy imported on representation C")
else:
    import hello

    # The module that loaded should be the native file.
    assert hello.__file__.endswith(".mpy")

    # Call the function.
    assert hello.add(2, 3) == 5

    # Make a Counter and step it twice.
    counter = hello.Counter(40)
    counter.step()
    assert counter.step() == 42

    print("hello: all checks passed")
