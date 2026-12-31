# SPDX-FileCopyrightText: 2026 Brad Barnett
#
# SPDX-License-Identifier: MIT
"""Check the release helper refuses pins, tags and files that disagree."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools import natmod_release

PACKAGE = {
    "version": "1.2.3",
    "native_release": {
        "micropython": "v1.29.0", "mpy": "6.3", "archs": ["x64"],
        "asset": "demo-{arch}.mpy", "module": "demo.mpy",
    },
}
USES = "uses: PyDevices/micropython-natmod/.github/workflows/natmod-build.yml@%s\n"


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("package.json", json.dumps(PACKAGE))
        self.write("natmod/Makefile", "NATMOD_KIT_REF ?= v0.1.0\n")
        self.write(".github/workflows/build.yml", USES % "v0.1.0")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def plan(self, tag=""):
        return natmod_release.plan(self.root, ".", "natmod", "v0.1.0", tag)

    def test_plan_reads_package_json(self):
        outputs = self.plan("v1.2.3")
        self.assertEqual(outputs["name"], "demo")
        self.assertEqual(json.loads(outputs["archs"]), ["x64"])

    def test_tag_must_match_version(self):
        with self.assertRaisesRegex(ValueError, "version 1.2.3"):
            self.plan("v1.2.4")

    def test_makefile_pin_must_match(self):
        self.write("natmod/Makefile", "NATMOD_KIT_REF ?= v0.2.0\n")
        with self.assertRaisesRegex(ValueError, "NATMOD_KIT_REF is v0.2.0"):
            self.plan()

    def test_workflow_pin_must_match(self):
        self.write(".github/workflows/build.yml", USES % "main")
        with self.assertRaisesRegex(ValueError, "uses the kit at main"):
            self.plan()

    def test_header_must_name_the_arch(self):
        # .mpy 6.3 for x64, then for armv6m.
        built = self.root / "demo.mpy"
        built.write_bytes(bytes([ord("M"), 6, (2 << 2) | 3, 31]))
        natmod_release.check_header(built, "x64", self.root / "package.json")
        built.write_bytes(bytes([ord("M"), 6, (4 << 2) | 3, 31]))
        with self.assertRaisesRegex(ValueError, "for armv6m"):
            natmod_release.check_header(built, "x64", self.root / "package.json")

    def test_manifest_and_verify(self):
        dist = self.root / "dist"
        self.write("dist/demo-x64.mpy", "native")
        checksum = hashlib.sha256(b"native").hexdigest()
        self.write("dist/demo-x64.mpy.json", json.dumps({"sha256": checksum}))
        natmod_release.manifest(self.root / "package.json", dist, "o/demo", "abc", "v0.1.0", "")
        record = json.loads((dist / natmod_release.MANIFEST).read_text())
        self.assertTrue(record["dry_run"])
        self.assertEqual(record["assets"], {"demo-x64.mpy": checksum})
        natmod_release.verify(dist, "abc")
        with self.assertRaisesRegex(ValueError, "built from abc"):
            natmod_release.verify(dist, "def")
        self.write("dist/demo-x64.mpy", "changed")
        with self.assertRaisesRegex(ValueError, "doesn't match the manifest"):
            natmod_release.verify(dist, "abc")


if __name__ == "__main__":
    unittest.main()
