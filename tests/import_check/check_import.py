# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT

"""Check refusal and retry through the generated native import code."""

import builtins
import sys

original_import = builtins.__import__
seen_modules = []
allow_import = False


def observe_import(name, *args):
    if name == "natmod_import_probe":
        module = sys.modules["import_check"]
        assert not hasattr(module, "answer"), "an export was set before the probe"
        seen_modules.append(module)
        return allow_import
    return original_import(name, *args)


builtins.__import__ = observe_import
try:
    try:
        import import_check
    except ImportError as error:
        assert str(error) == "import_check.mpy rejected by probe", error
    else:
        raise AssertionError("expected ImportError from the native import probe")

    assert "import_check" not in sys.modules
    assert len(seen_modules) == 1
    assert not hasattr(seen_modules[0], "answer"), "the refused module kept an export"

    allow_import = True
    import import_check

    assert len(seen_modules) == 2
    assert seen_modules[1] is import_check
    assert import_check.answer == 42
finally:
    builtins.__import__ = original_import

print("native import probe refused before exports and allowed a retry")
