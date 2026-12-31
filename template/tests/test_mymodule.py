# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT
"""Check mymodule on stock MicroPython."""

import mymodule

assert mymodule.double(21) == 42
print("mymodule: all checks passed")
