# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT
#
# Run beside api_test.mpy on a stock Unix port.
import struct

import api_test

magic, version, size = struct.unpack_from("<IHH", api_test._api)
assert magic == 0x4950414D, hex(magic)
assert version == 1, version
assert size == len(api_test._api), (size, len(api_test._api))
assert api_test.call(20, 22) == 42
try:
    api_test.wrong_version()
except ImportError as e:
    assert "version mismatch" in str(e), e
else:
    raise AssertionError("a version mismatch was not refused")
print("module_api: all checks passed")
